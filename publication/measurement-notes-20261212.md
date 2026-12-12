# MixFusion measurement notes

These notes accompany the December 12 editorial revision of the MixFusion blog. They preserve measurement definitions and supporting observations while the article focuses on results and execution mechanisms. No new accelerator experiment was performed for this revision.

## Tested code and environment

H200 measurements use Qwen-Image at `f56cd7103dfbded4c39e1ffb5404b484fed376fa`, eager BF16, FlashAttention, TP=1 and sequential true CFG=4.0. The operator of the host confirmed H200 hardware. Original conflicting runtime identifiers and diagnostics remain in the archived environment records.

The Ascend results use one 910B1, eager BF16, TP=1, sequential CFG=4, PyTorch/torch-npu 2.10 and MindIE-SD 3.3.0. The actual test snapshot is clean `bb35947c6c629b495ed214e26d21544eaeec2761` with the two production files from merged PR #11865 (`57b4214fb9aae8d5a247b56018e2dca410450aa5`). Those files are byte-identical to candidate `aa5ffcafb`. This isolates the fix while retaining the installed software stack; the complete latest-main runtime was not tested by this experiment. The article's `bb35947 + #11865 (57b4214)` label identifies that measured combination.

Both configurations allow four images per step. The mixed workload is 512x512, 1024x768, 768x1024 and 1024x1024; the homogeneous control is four 768x768 images. These are separate hardware/software datasets, rather than a cross-device benchmark.

## Step-time boundaries

The synchronized full-step wall timer includes InputBatch construction, validation/driver work and both sequential CFG DiT forwards. It excludes prompt encoding, scheduler updates, VAE decoding, HTTP and queueing.

The original H200 comparison records six alternating samples after warmup. The Ascend follow-up records two warmups per mode and eight alternating timing pairs per layout and process. Baseline and fixed NPU processes ran consecutively in a single scheduler allocation on physical device 6, using identical starting latent hashes and positive/negative text lengths. The samples within a process are not independent process replicates.

The Ascend fix retains ordinary resolution grouping in the control and the production driver, positional encoding, conditioning and both CFG branches in MixFusion. No benchmark-only homogeneous bypass was used. All 27 model component hashes match the original H200 checkpoint. Both model processes and the runner exited 0. The initial environment-path failure is retained separately and excluded from the successful comparison.

## Original profile and mechanism tests

The original H200 profile records QKV and MLP calls dropping from 480 to 120 while their accumulated device times are nearly unchanged. Its inclusive CPU ranges contain nested operations and waits; they cannot be treated as pure dispatch overhead or directly subtracted from an unprofiled step. A separate packed-attention outer boundary increases from 85.59 to 144.22 ms. Packing/layout conversion therefore has a measured cost, included in full-step timing.

The independent operator tests fix block-0 weights, total token count, dtype and intended computation. They compare separate groups with consolidated execution through graph replay. QKV/MLP intervals fall 3.2%/3.6% at 11,264 tokens and 22.1%/40.5% at 704 tokens. They establish size-dependent operator efficiency in those controlled tests; they do not establish that all full-model GEMMs become faster or quantify a precise share of the original step-time gain.

Three paired Nsight Systems captures record 17,116 versus 6,976–6,982 kernels per step. The median gap before the host enters the next submission API is 155.6 versus 4.5 ms. This is the defined host-submission gap metric, not the entire GPU idle interval. Accumulated CUDA activity is slightly higher in the MixFusion captures. Activity bars in Figure 4 summarize durations rather than reconstructing chronological event order.

A separate twelve-pair unprofiled comparison reproduces a 13.0% full-step reduction. Profiling perturbs timing, and the operator tests and timelines measure different execution components; they are not an additive decomposition of the original roughly 109 ms reduction. Full-model performance results in the article are eager. Isolated-operator graph replay does not establish full-pipeline CUDA Graph support.

## HTTP latency, admission and stage accounting

The two H200 HTTP rounds each replay 32 requests per mode with batch cap and concurrency four, reversing mode order. All 128 requests succeed. End-to-end latency spans HTTP dispatch through response parsing. Throughput improves 5.9–6.6%; the 512x512 median falls from 29.9–30.3 to 20.5–20.6 seconds, while the 1536x1536 median rises from 40.5–40.7 to 49.5–49.6 seconds. Each leg contains three large images, insufficient for a tail-latency guarantee.

The twelve-request scheduler trace is an independent experiment with the same cap and concurrency. Both modes complete 300 requested denoising steps. Execution counts fall from 245 to 93, average batch membership rises from 1.22 to 3.23, and median scheduler admission wait falls from 14.33 to 0.63 seconds. Admission wait is not end-to-end request latency or a throughput multiplier. Figure 5's execution counts are not time-weighted.

A separate stage profile records per-request median denoising time rising from 6.16–6.18 to 19.80–19.87 seconds. Each request is charged the full duration of the shared steps it participates in; summing these per-request durations double-counts shared work. Stage, trace and HTTP medians are from different runs and cannot be combined as a latency decomposition.

Earlier A100 results in PR #6711 also improve throughput while increasing P99 in all four comparisons. Their hardware, parallelism and runtime differ from the fresh H200/Ascend datasets. The original full implementation and measurement notes preserve their setup and rows.

## Numerical outputs and evaluation scope

The original validation includes 286 upstream CPU tests, 12,288 independent admission cases and 20 attention-reference seeds. The H200 full-model comparison covers eight prompts, two seed sets and two layouts, using final float RGB outputs from identical starting states.

Ordinary batch-size changes also produce image differences, while same-configuration repeats are identical. That control does not explain every additional MixFusion difference. BF16 kernel shapes and memory layouts affect floating-point rounding; layer diagnostics locate the first differences in joint attention and additional differences in projection layouts. PSNR measures pixel agreement, not prompt adherence or visual acceptability. The 25 dB values in original files are historical numerical references, not quality acceptance gates.

The Ascend fix preserves baseline final latent tensor metadata and storage bytes, per-step error records and all PNG pixels/bytes after 20 steps for the eight images. It preserves the pre-existing MixFusion-versus-ordinary differences. This is output compatibility evidence for the fix, rather than proof that MixFusion and ordinary batching are numerically identical or that every image has equal perceptual quality. Blinded human evaluation has not been completed in the archived work. Paired outputs support evaluation of adherence, artifacts and preference alongside numerical checks.

## Source records

- [Full original implementation and measurement notes](https://github.com/vllm-project/vllm-project.github.io/blob/2fbca9299bad0499338f5c71a2bdd205b1925dfb/_posts/2026-12-07-mixfusion.md#implementation-and-measurement-notes)
- [Original measurement download](https://raw.githubusercontent.com/vllm-project/vllm-project.github.io/2fbca9299bad0499338f5c71a2bdd205b1925dfb/assets/figures/mixfusion/measurement-data.zip)
- [Operator and timeline scripts](https://github.com/Bounty-hunter/vllm-project.github.io/tree/41f66e4388bdf8a0adc573d08b3bdc63d88ea14a/experiments/2026-12-08-mechanism)
- [Ascend fix raw results, protocol, source hashes and paired images](https://github.com/Bounty-hunter/vllm-project.github.io/tree/92356282e628b7b56fb4371019c9325610d04e0e/experiments/2026-12-10-ascend-fix)
- [Ascend data download, including original and fix observations](https://raw.githubusercontent.com/vllm-project/vllm-project.github.io/1420c789b31982f36c34e8d9e167741d57c4b1c8/assets/figures/mixfusion/ascend-measurements.zip)
