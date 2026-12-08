"""Called by the existing model_probe harness; no production-source mutation."""
from contextlib import contextmanager
import functools
import hashlib
import json
import math
import os
from pathlib import Path
import statistics
import subprocess
import time

import torch


def telemetry():
    try:
        return subprocess.check_output([
            'nvidia-smi', '--query-gpu=index,uuid,name,memory.used,utilization.gpu,clocks.sm,clocks.mem,temperature.gpu,power.draw',
            '--format=csv,noheader'], text=True)
    except Exception as exc:
        return str(exc)


def summarize(values):
    return {'samples':values,'median':statistics.median(values),'min':min(values),'max':max(values)}


def first_tensor(value):
    return value[0] if isinstance(value, tuple) else value


@contextmanager
def nvtx(name):
    torch.cuda.nvtx.range_push(name)
    try:
        yield
    finally:
        torch.cuda.nvtx.range_pop()


def run_suite(args, pipeline, context, prepare, step, error, tensor_hash, report, save):
    phase = os.environ.get('MIXFUSION_MECHANISM_PHASE', 'measure')
    out = args.output
    result = {'phase':phase,'environment':report['environment'],
              'protocol':'protocol.md','cuda_visible_devices':os.environ.get('CUDA_VISIBLE_DEVICES'),
              'telemetry_before':telemetry(),'operators':[]}
    def persist():
        (out/'mechanism-results.json').write_text(json.dumps(result,indent=2)+'\n')
    shapes = [(512,512),(1024,768),(768,1024),(1024,1024)]
    states = prepare(shapes)
    hashes = [tensor_hash(s.latents) for s in states]
    result['state'] = {'shapes':shapes,'image_tokens':[s.latents.shape[1] for s in states],
                       'initial_latent_sha256':hashes,
                       'text_lengths':[int(s.prompt_embeds_mask.sum()) for s in states],
                       'negative_text_lengths':[int(s.negative_prompt_embeds_mask.sum()) for s in states]}
    assert result['state']['image_tokens'] == [1024,3072,3072,4096]
    for _ in range(3):
        for mode in ('dense','mixfusion'):
            step(states,mode)
    torch.cuda.synchronize()
    if phase == 'measure':
        times = {'dense':[],'mixfusion':[]}
        for rep in range(12):
            order = ('dense','mixfusion') if rep%2 == 0 else ('mixfusion','dense')
            for mode in order:
                torch.cuda.synchronize()
                start = time.perf_counter()
                pred = step(states,mode)
                torch.cuda.synchronize()
                times[mode].append(1000*(time.perf_counter()-start))
                del pred
        result['full_step_wall_ms'] = {mode:summarize(v) for mode,v in times.items()}
        persist()
        print('full_step',result['full_step_wall_ms'],flush=True)

    block = pipeline.transformer.transformer_blocks[0]
    modules = {'qkv':block.attn.to_qkv,'mlp':block.img_mlp}
    dim = block.dim
    result['operator_scope'] = {'block':0,'hidden_dim':dim,'synthetic_input_seed':6711,
       'packing_timed':False,'graph_repetitions':4,
       'graph_scope':'isolated operator only; full pipeline CUDA Graph support is not implied',
       'flops':'2 * total_tokens * sum(two-dimensional weight elements); excludes activation/bias FLOPs'}
    result['operator_weights'] = {
        label:[{'name':n,'shape':list(p.shape),'sha256':tensor_hash(p)}
               for n,p in module.named_parameters() if p.ndim==2]
        for label,module in modules.items()}
    persist()

    if phase == 'trace':
        replaced=[]
        def wrap(owner,label):
            original=owner.forward
            @functools.wraps(original)
            def forward(*a,**kw):
                with nvtx('module|'+label):
                    return original(*a,**kw)
            owner.forward=forward
            replaced.append((owner,'forward',original))
        for b in pipeline.transformer.transformer_blocks:
            wrap(b.attn.to_qkv,'qkv')
            wrap(b.img_mlp,'mlp')
            wrap(b.attn,'joint_attention')
        adapter=pipeline.mixfusion_driver.adapter
        original_pack=adapter.pack_inputs
        @functools.wraps(original_pack)
        def pack(*a,**kw):
            with nvtx('module|pack_inputs'):
                return original_pack(*a,**kw)
        adapter.pack_inputs=pack
        replaced.append((adapter,'pack_inputs',original_pack))
        torch.cuda.profiler.start()
        try:
            for rep in range(3):
                order=('dense','mixfusion') if rep%2==0 else ('mixfusion','dense')
                for mode in order:
                    torch.cuda.synchronize()
                    with nvtx(f'full_step|{mode}|{rep}'):
                        pred=step(states,mode)
                        torch.cuda.synchronize()
                    del pred
        finally:
            for owner,name,original in reversed(replaced):
                setattr(owner,name,original)

    for scale_name, divisor, multiplier in [('1_16',16,1),('1_4',4,1),('1',1,1),('2',1,2)]:
        lengths=[n//divisor*multiplier for n in [1024,3072,3072,4096]]
        total=sum(lengths)
        chunk=math.gcd(*lengths)
        gen=torch.Generator(device='cuda').manual_seed(6711)
        x=torch.randn(total,dim,device='cuda',dtype=torch.bfloat16,generator=gen)
        split=[a.unsqueeze(0) for a in x.split(lengths)]
        packed=x.view(total//chunk,chunk,dim)
        for label,module in modules.items():
            def grouped():
                return [first_tensor(module(a)) for a in split]
            def combined():
                return first_tensor(module(packed))
            funcs={'separate':grouped,'combined':combined}
            flops=2*total*sum(p.numel() for p in module.parameters() if p.ndim==2)
            row={'operator':label,'scale':scale_name,'lengths':lengths,'total_tokens':total,
                 'chunk_tokens':chunk,'gemm_flops':flops,'input_sha256':tensor_hash(x),'timings':{}}
            with context():
                for _ in range(8):
                    grouped(); combined()
                ref=torch.cat([a.reshape(-1,a.shape[-1]) for a in grouped()],dim=0)
                got=combined().reshape(total,-1)
                row['output_difference']=error(got,ref)
                del ref,got
                if phase=='measure':
                    wall={k:[] for k in funcs}; events={k:[] for k in funcs}
                    for rep in range(20):
                        order=('separate','combined') if rep%2==0 else ('combined','separate')
                        for name in order:
                            a=torch.cuda.Event(enable_timing=True); b=torch.cuda.Event(enable_timing=True)
                            torch.cuda.synchronize()
                            start=time.perf_counter()
                            value=funcs[name]()
                            torch.cuda.synchronize()
                            wall[name].append(1000*(time.perf_counter()-start))
                            del value
                            a.record()
                            value=funcs[name]()
                            b.record(); b.synchronize()
                            events[name].append(a.elapsed_time(b)); del value
                    row['timings']['eager_wall_ms']={k:summarize(v) for k,v in wall.items()}
                    row['timings']['eager_event_ms']={k:summarize(v) for k,v in events.items()}
                else:
                    for name,fn in funcs.items():
                        torch.cuda.synchronize()
                        with nvtx(f'operator|{label}|{scale_name}|{name}|eager'):
                            value=fn(); torch.cuda.synchronize()
                        del value

                # Isolate host submission from operator execution without altering the pipeline.
                graphs={}; outputs={}
                for name,fn in funcs.items():
                    stream=torch.cuda.Stream()
                    stream.wait_stream(torch.cuda.current_stream())
                    with torch.cuda.stream(stream):
                        for _ in range(3):
                            fn()
                    torch.cuda.current_stream().wait_stream(stream)
                    torch.cuda.synchronize()
                    graph=torch.cuda.CUDAGraph()
                    with torch.cuda.graph(graph,stream=stream):
                        for _ in range(4):
                            outputs[name]=fn()
                    graphs[name]=graph
                for _ in range(4):
                    for graph in graphs.values(): graph.replay()
                torch.cuda.synchronize()
                if phase=='measure':
                    graph_times={k:[] for k in graphs}
                    for rep in range(20):
                        order=('separate','combined') if rep%2==0 else ('combined','separate')
                        for name in order:
                            a=torch.cuda.Event(enable_timing=True); b=torch.cuda.Event(enable_timing=True)
                            a.record(); graphs[name].replay(); b.record(); b.synchronize()
                            graph_times[name].append(a.elapsed_time(b)/4)
                    row['timings']['graph_event_ms_per_operator']={k:summarize(v) for k,v in graph_times.items()}
                    row['effective_graph_tflops']={k:flops/(statistics.median(v)*1e9) for k,v in graph_times.items()}
                else:
                    for name,graph in graphs.items():
                        torch.cuda.synchronize()
                        with nvtx(f'operator|{label}|{scale_name}|{name}|graph4'):
                            graph.replay(); torch.cuda.synchronize()
                del graphs,outputs,graph
            result['operators'].append(row); persist()
            print('operator',label,scale_name,row.get('effective_graph_tflops'),flush=True)
        del x,split,packed
    if phase=='trace':
        torch.cuda.synchronize()
        torch.cuda.profiler.stop()
    result['final_latent_sha256']=[tensor_hash(s.latents) for s in states]
    assert result['final_latent_sha256']==hashes,'Benchmark unexpectedly mutated input latents'
    result['telemetry_after']=telemetry()
    result['complete']=True
    persist()
