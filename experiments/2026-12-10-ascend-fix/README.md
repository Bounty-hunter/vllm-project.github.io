# Ascend verification of merged MixFusion fix #11865

Measured December 10, 2026, following the original December 8 measurements.
PR: https://github.com/vllm-project/vllm-omni/pull/11865
Merge: `57b4214fb9aae8d5a247b56018e2dca410450aa5`.

## Source and environment

The installed vLLM-Omni environment remains compatible with baseline `bb35947c6c629b495ed214e26d21544eaeec2761`. To isolate the fix without replacing shared dependencies, we extracted two clean baseline archives and replaced only the fixed archive's `packed_attention.py` and `execution_plan.py` with the exact files downloaded from the merge commit. Both are byte-identical to PR candidate `aa5ffcafb`. Two CPU regression-test files are also copied from that candidate. `source-manifest.json` records every hash. This validates the fix as an isolated backport; it does not validate the entire latest-main runtime.

One Ascend 910B1, physical device 6, existing dyy container. Both independent model processes ran consecutively in one `npu run` allocation, fixed then baseline, with a 45-minute runtime limit and 20-minute queue limit. The task completed with exit 0 and released its reservation. Shared source and unrelated tasks were not changed.

Python 3.12.13, PyTorch 2.10.0+cpu, torch-npu 2.10.0.post7, vLLM 0.34.0, Diffusers 0.42.0 and MindIE-SD 3.3.0; see environment.json. The attention backend reports mask support and no native multi-document varlen capability. All 27 model component hashes were rechecked after timing and match the original H200 checkpoint.

## Protocol

Qwen-Image, BF16 eager, TP=1, sequential CFG=4, four-image cap. Homogeneous: four 768x768 images. Mixed: 512x512, 1024x768, 768x1024, 1024x1024. Prompts and seeds 6711+i are in probe.py. The source-path assertion verifies the imported isolated archive. No weights are downloaded.

Each process uses two warmups per mode, then eight pairs alternating ordinary and MixFusion order. The synchronized wall timer includes InputBatch construction, driver validation and both CFG DiT forwards; excludes prompt encoding, scheduler updates, VAE, HTTP and queueing. Ordinary mixed-resolution execution retains original resolution grouping. Every timed call uses the same prepared states. These are within-process timing samples, not eight independent process replicates. Fixed-versus-baseline comparisons use separate processes on the same device; ordinary timing is reported in both.

After timing, separate diagnostics record inclusive ranges. NPU event intervals can include host waits; nested ranges cannot be added as pure kernel time. They are not used to apportion the measured speedup. The probe is the prior side-chat harness with only the environment-record path changed; the production forward and timed loop are unchanged.

Both modes complete 20 denoising steps for all eight images in each process. Raw per-step errors and clamped-float-RGB PSNR observations are retained. The fixed and baseline processes use identical initial latent hashes and positive/negative text lengths. The local audit compares saved tensor metadata and all raw storage bytes without executing pickle, independently decodes all 32 PNGs and compares pixels and bytes. Per-step error records also match exactly. This preserves pre-fix output behavior for these workloads; existing MixFusion-versus-ordinary differences and the need for visual-quality evaluation remain.

## Files and reproduction

`summary.json` recomputes medians, ranges, changes and compatibility assertions from both raw model-results.json files. Baseline/fixed PNGs are included; pickle-based latent archives are retained locally and excluded from this public archive and website ZIP. `manifest.json` authenticates the published files. The log omits the scheduler's unrelated-user inventory.

Under the existing NPU scheduler, prepare the two source archives as described above, set PYTHONPATH and MIXFUSION_SOURCE_ROOT to the selected archive and MIXFUSION_SOURCE_REVISION to its recorded identity, then run `probe.py --model /dataset/models/Qwen-Image --output OUTPUT --steps 20 --repeats 8 --scenario all --skip-profile`. `attribution.py` must be beside the probe and the environment record must exist at the explicit path recorded there. workload.sh records the actual order and CPU test command. The fixed archive's 243 CPU regression tests passed with zero skips before model execution.

An initial attempt completed CPU tests and mixed-layout denoising, then failed at VAE decoding because the task script had replaced PYTHONPATH and removed CANN's tbe search path. The rerun retains the original container paths and uses fresh directories and model processes. Initial-attempt samples are excluded from these paired comparisons; its failure log and exit code are retained separately.

These results cover one NPU, two small layouts and an isolated fix. They do not establish NPU HTTP throughput, other attention backends, compiled execution, parallel configurations or visual acceptability. Original December 8 observations remain available in the previous archive and in the root of the website data ZIP.
