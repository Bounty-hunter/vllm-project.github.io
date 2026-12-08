"""Analyze bounded NVTX ranges; overlapping CUDA activities are unioned, not summed."""
from collections import Counter, defaultdict
import argparse
import hashlib
import json
from pathlib import Path
import sqlite3
import statistics


def union(intervals):
    result=[]
    for a,b in sorted(intervals):
        if b<=a:
            continue
        if result and a<=result[-1][1]:
            result[-1]=(result[-1][0],max(result[-1][1],b))
        else:
            result.append((a,b))
    return result


def duration(intervals):
    return sum(b-a for a,b in union(intervals))


def intersect(a,b):
    a,b=union(a),union(b)
    i=j=0; result=[]
    while i<len(a) and j<len(b):
        lo=max(a[i][0],b[j][0]); hi=min(a[i][1],b[j][1])
        if hi>lo: result.append((lo,hi))
        if a[i][1]<b[j][1]: i+=1
        else: j+=1
    return result


def complement(intervals,lo,hi):
    result=[]; cursor=lo
    for a,b in union((max(lo,a),min(hi,b)) for a,b in intervals if b>lo and a<hi):
        if a>cursor: result.append((cursor,a))
        cursor=max(cursor,b)
    if cursor<hi: result.append((cursor,hi))
    return result


def self_check():
    # Overlap/concurrency, nesting, clipping, empty activity and intersections.
    assert union([(0,4),(2,6),(8,10),(3,5)])==[(0,6),(8,10)]
    assert duration([(0,4),(2,6)])==6
    assert complement([(-2,2),(5,12)],0,10)==[(2,5)]
    assert complement([],0,10)==[(0,10)]
    assert intersect([(0,4),(5,9)],[(2,6)])==[(2,4),(5,6)]
    matched=submission_gaps([(1,7)],[{'start':7,'end':9,'correlationId':1}],
                            [{'start':4,'end':5,'correlationId':1}])
    assert matched=={'before_next_submission_ms':3e-6,'inside_next_submission_ms':1e-6,
                     'after_next_submission_ms':2e-6,'unmatched_ms':0}


def submission_gaps(gaps,activity,apis):
    by_start=defaultdict(list); by_correlation=defaultdict(list)
    for r in activity: by_start[r['start']].append(r)
    for r in apis: by_correlation[r.get('correlationId')].append(r)
    result={'before_next_submission_ns':0,'inside_next_submission_ns':0,'after_next_submission_ns':0,'unmatched_ns':0}
    for a,b in gaps:
        candidates=[api for event in by_start.get(b,[]) for api in by_correlation.get(event.get('correlationId'),[]) if api['start']<=b]
        if not candidates:
            result['unmatched_ns']+=b-a
            continue
        # Earliest matching submission is conservative if equal-start events overlap.
        api=min(candidates,key=lambda x:x['start'])
        before=max(0,min(b,api['start'])-a)
        during=max(0,min(b,api['end'])-max(a,api['start']))
        after=max(0,b-max(a,api['end']))
        assert before+during+after==b-a
        result['before_next_submission_ns']+=before
        result['inside_next_submission_ns']+=during
        result['after_next_submission_ns']+=after
    assert sum(result.values())==duration(gaps)
    return {k.replace('_ns','_ms'):v/1e6 for k,v in result.items()}


def analyze(path):
    db=sqlite3.connect(path); db.row_factory=sqlite3.Row
    tables={r[0] for r in db.execute("select name from sqlite_master where type='table'")}
    strings={r[0]:r[1] for r in db.execute('select id,value from StringIds')}
    def records(table):
        return [dict(r) for r in db.execute(f'SELECT * FROM "{table}"')] if table in tables else []
    def name(row,fields=('text','textId')):
        for field in fields:
            v=row.get(field)
            if isinstance(v,str) and v: return v
            if v is not None and v in strings: return strings[v]
        return ''
    nvtx=records('NVTX_EVENTS')
    for r in nvtx: r['label']=name(r)
    tops=[r for r in nvtx if r['label'].startswith(('full_step|','operator|')) and r.get('end')]
    assert len([r for r in tops if r['label'].startswith('full_step|')])==6
    kernels=records('CUPTI_ACTIVITY_KIND_KERNEL')
    assert kernels,'No kernel activities in Nsight export'
    memory=records('CUPTI_ACTIVITY_KIND_MEMCPY')+records('CUPTI_ACTIVITY_KIND_MEMSET')
    apis=records('CUPTI_ACTIVITY_KIND_RUNTIME')+records('CUPTI_ACTIVITY_KIND_DRIVER')
    for r in apis: r['label']=name(r,('nameId','name'))
    activity=kernels+memory
    output=[]
    for top in tops:
        lo,hi=top['start'],top['end']
        inside=lambda r:r['start']<hi and r['end']>lo
        ks=[r for r in kernels if inside(r)]
        ms=[r for r in memory if inside(r)]
        aa=[r for r in apis if inside(r) and r.get('globalTid')==top.get('globalTid')]
        assert ks
        devices=sorted({r['deviceId'] for r in ks})
        assert len(devices)==1,devices
        gpu=union((max(lo,r['start']),min(hi,r['end'])) for r in ks+ms)
        gaps=complement(gpu,lo,hi)
        interior=complement(gpu,gpu[0][0],gpu[-1][1])
        submission=submission_gaps(interior,ks+ms,aa)
        sync=[(max(lo,r['start']),min(hi,r['end'])) for r in aa if 'Synchronize' in r['label']]
        launch=[r for r in aa if 'Launch' in r['label']]
        launch_intervals=[(max(lo,r['start']),min(hi,r['end'])) for r in launch]
        api_intervals=[(max(lo,r['start']),min(hi,r['end'])) for r in aa]
        mod=Counter(r['label'].removeprefix('module|') for r in nvtx
                    if r['label'].startswith('module|') and r.get('end') and r['start']>=lo and r['end']<=hi)
        groups=defaultdict(lambda:{'calls':0,'sum_ms':0.0})
        for k in ks:
            label=name(k,('shortName','demangledName','nameId'))
            groups[label]['calls']+=1
            groups[label]['sum_ms']+=(min(hi,k['end'])-max(lo,k['start']))/1e6
        result={'range':top['label'],'wall_ms':(hi-lo)/1e6,'device_ids':devices,
           'kernel_count':len(ks),'memory_activity_count':len(ms),
           'kernel_sum_ms':sum(min(hi,r['end'])-max(lo,r['start']) for r in ks)/1e6,
           'gpu_activity_union_ms':duration(gpu)/1e6,'no_traced_gpu_activity_ms':duration(gaps)/1e6,
           'interior_gap_ms':duration(interior)/1e6,
           'leading_host_ms':(gpu[0][0]-lo)/1e6,'trailing_host_ms':(hi-gpu[-1][1])/1e6,
           'sync_api_union_ms':duration(sync)/1e6,
           'gap_overlapping_sync_api_ms':duration(intersect(gaps,sync))/1e6,
           'gap_overlapping_launch_api_ms':duration(intersect(gaps,launch_intervals))/1e6,
           'gap_outside_cuda_api_ms':(duration(gaps)-duration(intersect(gaps,api_intervals)))/1e6,
           'launch_api_calls':len(launch),'runtime_api_counts':dict(Counter(r['label'] for r in aa)),
           'module_calls':dict(mod),'top_kernel_groups':sorted(groups.items(),key=lambda x:-x[1]['sum_ms'])[:12],
           'interior_gap_submission_attribution':submission,
           'longest_gaps':[{'start_ms':(a-lo)/1e6,'duration_ms':(b-a)/1e6,
                 'overlapping_apis':sorted({r['label'] for r in aa if r['start']<b and r['end']>a})}
                 for a,b in sorted(gaps,key=lambda ab:ab[1]-ab[0],reverse=True)[:12]],
           'gpu_activity_intervals_ms':[[round((a-lo)/1e6,6),round((b-lo)/1e6,6)] for a,b in gpu]}
        assert abs(result['wall_ms']-result['gpu_activity_union_ms']-result['no_traced_gpu_activity_ms'])<1e-6
        output.append(result)
    medians={}
    keys=['wall_ms','kernel_count','kernel_sum_ms','gpu_activity_union_ms','no_traced_gpu_activity_ms',
          'interior_gap_ms','leading_host_ms','trailing_host_ms','sync_api_union_ms','gap_overlapping_sync_api_ms','launch_api_calls']
    for mode in ('dense','mixfusion'):
        rows=[r for r in output if r['range'].startswith('full_step|'+mode+'|')]
        assert len(rows)==3
        medians[mode]={k:statistics.median(r[k] for r in rows) for k in keys}
    for mode in medians:
        rows=[r for r in output if r['range'].startswith('full_step|'+mode+'|')]
        medians[mode]['before_next_submission_ms']=statistics.median(r['interior_gap_submission_attribution']['before_next_submission_ms'] for r in rows)
    return {'sqlite_sha256':hashlib.sha256(Path(path).read_bytes()).hexdigest(),
       'scope':'Nsight diagnostic only; CUDA activity of the traced process. Gaps are not automatically launch overhead. Medians are computed independently and need not sum.',
       'full_step_medians':medians,'ranges':output,'table_schemas':{t:[dict(r) for r in db.execute(f'PRAGMA table_info("{t}")')]
           for t in sorted(tables) if t in ('NVTX_EVENTS','CUPTI_ACTIVITY_KIND_KERNEL','CUPTI_ACTIVITY_KIND_RUNTIME')}}


if __name__=='__main__':
    self_check()
    parser=argparse.ArgumentParser()
    parser.add_argument('sqlite',nargs='?'); parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    if args.sqlite:
        report=analyze(args.sqlite)
        args.output.write_text(json.dumps(report,indent=2)+'\n')
        print(json.dumps(report['full_step_medians'],indent=2))
    else:
        print('Interval aggregation checks passed')
