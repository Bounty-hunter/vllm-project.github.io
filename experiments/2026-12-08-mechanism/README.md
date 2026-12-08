# Performance-mechanism follow-up

Measured December 8, 2026, on one operator-confirmed H200 reserved through canhazgpu. The original runtime name (L20X), compute capability, telemetry and software versions are retained in the JSON. The implementation remains `vllm-omni@f56cd7103dfbded4c39e1ffb5404b484fed376fa`; the runtime is PyTorch 2.14.0+cu130, vLLM 0.33.0, Python 3.12.13 and cuDNN 9.24. Nsight Systems is 2026.1.3.425. Other GPUs on the host were in use; clocks were not locked. Every timing sample is retained.

Read [protocol.md](protocol.md) for the measurement plan. No production model source was edited. `model_probe.py` is the existing harness with its optional experiment dispatch pointed at `mechanism_probe.py`. Qwen-Image's complete weights are loaded from the same local checkpoint. Initial latent hashes match the original four-image mixed experiment. The measurement and trace processes also have identical encoded-state metadata and block-0 operator weight hashes.

## Results and their scope

- Twelve alternating unprofiled step pairs: median 790.753 ms ordinary → 687.960 ms MixFusion, a 13.0% elapsed-time reduction. This is a new execution measurement; it does not replace the original 793.069 → 684.446 ms result or establish HTTP throughput.
- The operator test uses the actual pretrained block-0 QKV and image MLP, with fixed synthetic BF16 inputs. At 11,264 total tokens, the isolated graph-replay interval drops by 3.2% for QKV and 3.6% for MLP. At 704 tokens, the drops are 22.1% and 40.5%. All grouped/combined output comparisons are identical on these inputs. The two modes have equal GEMM FLOPs. Twenty samples per shape and mode, eager wall/event results and all effective TFLOPS are in `measure-results.json`.
- CUDA Graph replay here covers only the isolated operator, repeating it four times per replay and dividing the measured interval by four. It reduces Python submission gaps but still includes graph/device scheduling between kernels. It does not demonstrate full-pipeline CUDA Graph support. GEMM FLOPs exclude bias and GELU; MLP timing includes them. These warm block-0 measurements omit attention, layout conversion and the weight/cache behavior of the full 60-layer transformer. Effective TFLOPS do not establish Tensor Core or bandwidth saturation.
- Three Nsight step pairs: kernel counts are 17,116 ordinary versus 6,976–6,982 MixFusion. The median union of traced CUDA activity is 659.368 → 674.326 ms, while the median complement within the synchronized step is 213.020 → 17.815 ms. Activity includes kernels, copies and memsets; overlapping events are counted once. The complement means no recorded activity for this process, not proof of a particular CPU bottleneck.
- Nsight perturbs the result: traced wall medians are 873.169 → 692.141 ms, versus 790.753 → 687.960 ms without tracing. The first ordinary trace is 999.855 ms; the next two are 872.387 and 873.169 ms. All three are retained, with no post-hoc exclusion. Therefore the gap reduction is not a decomposition of the historical 109 ms gain. Most of the no-activity span is outside synchronization API calls, but without CPU sampling this cannot be assigned specifically to Python dispatch rather than other host work or scheduling.

Correlation IDs also link the next GPU activity after each internal gap to its CUDA submission API. The median amount of gap time before that API begins is 155.560 ms ordinary versus 4.517 ms MixFusion, with every internal gap matched. This is direct evidence of waiting for host submission in the instrumented runs. It does not distinguish Python work, other host work, OS scheduling and profiler overhead before the API. If multiple equal-start activities are present, the earliest matching API is used conservatively. The remaining gap is partitioned into time inside and after the submission API; these components exactly sum to each internal gap.

The evidence supports both workload-dependent isolated-operator gains and fewer submission-related gaps in the full-step trace. It does not support attributing all acceleration to GEMM efficiency or assigning an exact fraction to dispatch/launch. Nsight Compute was not needed for these limited conclusions; no hardware-counter utilization claim is made.

## Reproduce the analysis

`timeline-events.sqlite` retains the exact CUDA kernel/copy/memset/API rows and experiment NVTX ranges needed for analysis. Environment and process metadata are omitted. `timeline-events.manifest.json` records the source/export hashes and counts. The full Nsight report and original SQLite are retained with the experiment; the public event export gives identical results for every analyzed range, checked in `validation.json`.

```bash
python analyze_timeline.py timeline-events.sqlite --output timeline-recomputed.json
```

The recomputed file also includes the expanded interval list used for plotting. `timeline-analysis.json` omits that redundant list; the underlying timestamps remain in SQLite. Each row satisfies wall span = activity union + complement. Per-column medians need not sum, since their middle samples can differ. Actual module counts and CUDA kernel counts are recorded separately.

To rerun on the original host, reserve one GPU through canhazgpu and run `run_all.sh`. `run.sh` documents the exact runtime paths and Nsight options. Adapt paths on another machine. The two phases are independent processes: `measure` runs without Nsight; `trace` starts collection only after warmup. Optional DeepEP/FlashInfer package warnings were emitted by the shared environment but neither stopped execution; the selected diffusion backend remained FlashAttention. No optional library was patched or installed.

Scripts are explicit entry points. No automatic Python startup hook is included.
