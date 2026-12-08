# Ascend Qwen-Image paired execution measurements

Measured December 8, 2026. Authors: Yunyang Deng, Desen Sun, Yongxing Ren, Fuyin Wang.

## Environment

One Ascend 910B1 (65,452,113,920 total bytes reported by torch-npu), inside the existing dyy container, allocated with npu run. The task used device 6, with a 60-minute runtime limit and 20-minute queue limit; it completed successfully and released its reservation. No other job or shared checkout was modified.

Source is a clean git archive of vllm-omni bb35947c6c629b495ed214e26d21544eaeec2761, imported through the isolated source directory on PYTHONPATH. It excludes the shared checkout's unrelated WIP. PyTorch 2.10.0+cpu, torch-npu 2.10.0.post7, vLLM 0.34.0, Diffusers 0.42.0 and MindIE-SD 3.3.0. Full distribution strings are in environment.json. The older H200 snapshot f56cd71 was incompatible with this installed vLLM's import APIs; no dependencies were replaced or patched to force it to run.

The 27 model-component files in checkpoint-sha256.txt all match the original H200 Qwen-Image checkpoint. This does not make NPU and CUDA random draws identical; all quality comparisons are between independent state clones on the same NPU runtime.

## Protocol

Qwen-Image, eager BF16, TP=1, sequential true CFG=4.0, negative prompt "blurry, low quality, distorted". Four-image cap in both modes. Mixed shapes are 512x512, 1024x768, 768x1024, 1024x1024; homogeneous shapes are four 768x768 images. Prompts and seeds 6711+i are recorded in model-probe.py. Prompt encoding, input preparation and local model loading are outside timing. No model downloads or CPU offload are used.

Ordinary execution groups by the original height/width (four forwards per CFG branch for mixed shapes, one for homogeneous). MixFusion uses the production driver and shared attention path. The measured boundary includes InputBatch construction, driver validation and both CFG DiT forwards. NPU synchronization brackets the wall timer; it excludes scheduler updates, VAE, HTTP, queueing and prompt encoding. These are denoising-step measurements, not serving throughput.

For each workload, each mode is warmed twice, then eight pairs alternate execution order. All raw samples are kept. Peak allocated memory is reset per timed step; it includes weights/live tensors and is not reserved memory. Every timed step uses the same prepared initial state. Changing the batch does not change weights, dtype, CFG, prompts or intended arithmetic.

The generator state, encoded prompts and request scheduler states are cloned independently for two complete 20-step trajectories. Each mode produces all eight images (four per layout), with finite latents at every step. Final PSNR uses clamped float RGB in [0,1] before PNG quantization. The 25 dB flags are historical numerical references, not quality pass/fail. No blinded human assessment or NPU same-configuration repeat-quality control was performed. PNG pairs are in the archive's images directory; no pickle-based latent files are shipped in the website data ZIP.

## Fresh-process homogeneous check

A second model process repeats the same homogeneous inputs with two warmups per mode and twelve alternating pairs. The initial latent hashes and valid text lengths match the first run. The repeated approximately 28.4% elapsed-time increase is much larger than within-mode spread; see repeat-summary.json. Both runs exited 0.

Only after the uninstrumented measurements, an independent diagnostic step per mode records NPU Event ranges and tensor shapes. These intervals include intervening waits, the host ranges are inclusive, and the ranges nest. They are not pure kernel time, cannot be summed, and must not be subtracted from the uninstrumented gain as an exact causal decomposition. The homogeneous regression is being investigated separately; these records describe the unmodified source, not a proposed fix.

## Reproduction and scope

Run model-probe.py under the existing NPU scheduler with --model /dataset/models/Qwen-Image --output OUTPUT --steps 20 --repeats 8 --skip-profile. The reproduction copy of environment.json must be available at the explicit environment-file path recorded by the script, and the clean source must resolve to the documented isolated path. Run recheck.py with --scenario homogeneous --repeats 12 and the same other arguments; attribution.py must be beside it. These scripts reuse the original H200 harness with NPU device, synchronization and HCCL changes. Diagnostics are disabled in the main measurement and enabled only in the fresh-process check.

The website ZIP contains JSON results, summaries, environment, checkpoint hashes and this protocol, with a SHA-256 manifest. Full scripts, paired PNGs and workload logs remain in the pinned evidence branch. Scheduler inventories of unrelated users/jobs have been removed from the shared logs. Original H200/A100 files are unchanged. This is one device and two small workloads; it is not a hardware ranking or a service SLO claim.
