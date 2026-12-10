"""Event intervals for a separate diagnostic step; nested ranges are not additive."""
from collections import Counter, defaultdict
import functools
import time
import torch


def capture(run_step, pipeline):
    import vllm_omni.diffusion.attention.layer as attention_layer
    import vllm_omni.diffusion.mixfusion.packed_attention as packing
    import vllm_omni.diffusion.models.qwen_image.qwen_image_transformer as qwen

    replacements = []
    records = []
    shapes = Counter()

    def describe(args, kwargs):
        values = [(str(i), x) for i, x in enumerate(args)] + list(kwargs.items())
        return tuple((name, tuple(x.shape), tuple(x.stride())) for name, x in values if isinstance(x, torch.Tensor))

    def wrap(owner, name, label):
        original = getattr(owner, name)
        @functools.wraps(original)
        def measured(*args, **kwargs):
            shapes[(label, describe(args, kwargs))] += 1
            start, end = torch.npu.Event(enable_timing=True), torch.npu.Event(enable_timing=True)
            host_start = time.perf_counter()
            start.record()
            try:
                return original(*args, **kwargs)
            finally:
                end.record()
                records.append((label, start, end, (time.perf_counter() - host_start) * 1000))
        setattr(owner, name, measured)
        replacements.append((owner, name, original))

    wrap(pipeline.transformer.image_rope_prepare, 'forward', 'image_preparation')
    wrap(pipeline.mixfusion_driver.adapter, 'pack_inputs', 'pack_inputs')
    wrap(attention_layer, 'run_mixfusion_packed_attention', 'pack_attention_restore')
    wrap(packing, '_packed_dense_with_text_mask', 'masked_group_build_and_attention')
    if hasattr(packing, '_uniform_dense_attention'):
        wrap(packing, '_uniform_dense_attention', 'uniform_dense_attention')
    wrap(packing, '_stream_rows', 'gather_one_sample')
    wrap(qwen, '_qwen_image_qk_norm_rope', 'qk_norm_and_rope')
    for block in pipeline.transformer.transformer_blocks:
        wrap(block.attn.to_qkv, 'forward', 'image_qkv')
        wrap(block.img_mlp, 'forward', 'image_mlp')
        wrap(block.attn.to_out, 'forward', 'image_output_projection')
        wrap(block.attn, 'forward', 'joint_attention_module')
    # Class-level wrapper distinguishes packed re-entry from the outer boundary.
    original = attention_layer.Attention.forward
    depth = 0
    @functools.wraps(original)
    def attention(self, *args, **kwargs):
        nonlocal depth
        label = 'inner_backend_attention' if depth else 'outer_attention'
        metadata = args[3] if len(args) > 3 else kwargs.get('attn_metadata')
        mask = getattr(metadata, 'attn_mask', None)
        shapes[(label, describe(args, kwargs) + (('mask_shape', tuple(mask.shape) if mask is not None else (), ()),))] += 1
        start, end = torch.npu.Event(enable_timing=True), torch.npu.Event(enable_timing=True)
        host_start = time.perf_counter()
        start.record()
        depth += 1
        try:
            return original(self, *args, **kwargs)
        finally:
            depth -= 1
            end.record()
            records.append((label, start, end, (time.perf_counter() - host_start) * 1000))
    attention_layer.Attention.forward = attention
    replacements.append((attention_layer.Attention, 'forward', original))
    try:
        torch.npu.synchronize()
        begin = time.perf_counter()
        run_step()
        torch.npu.synchronize()
        elapsed = (time.perf_counter() - begin) * 1000
        result = defaultdict(lambda: {'calls': 0, 'event_interval_ms': 0., 'inclusive_host_ms': 0.})
        for label, start, end, host in records:
            result[label]['calls'] += 1
            result[label]['event_interval_ms'] += start.elapsed_time(end)
            result[label]['inclusive_host_ms'] += host
        return {'instrumented_step_ms': elapsed, 'ranges': dict(result),
                'shapes': [{'label': label, 'arguments': args, 'calls': count} for (label, args), count in shapes.items()],
                'scope': 'Separate event-instrumented step. Intervals include intervening host/device waits; nested ranges are not additive and are not pure kernel time.'}
    finally:
        for owner, name, original in reversed(replacements):
            setattr(owner, name, original)
