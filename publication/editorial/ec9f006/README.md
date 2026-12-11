# Summary and Ascend benefit wording, December 11

Blog head: `ec9f006cfc1b09a0974ad3013ca3dc5184d6d78a`. Parent: `2c7d5406bb28706aa01f61170cce577a54ce74dd`.

This editorial change replaces the TL;DR heading with Summary while retaining the legacy #tldr anchor, describes NVIDIA H200 and Ascend 910B1 as the measurement platforms, and states both denoising-step time reductions in the opening: 13.7% on H200 and 5.8% on Ascend 910B1. The 5.9–6.6% HTTP throughput improvement is explicitly limited to H200. Attention-routing details remain in the implementation section.

The existing measurements, images and source links are unchanged. No new accelerator run was needed for this prose change. The 910B1 observation remains the December 10 isolated backport of merged PR #11865, not a newly measured full latest-main runtime.

Hosted metadata checks, Jekyll build, DCO and Vercel Preview all passed for the new commit. Separate browser checks verify the deployed head, Summary as an H2, the two headline benefits, H200-only HTTP wording, the legacy anchor and no page overflow on desktop/mobile. Summary screenshots were visually inspected. English/Chinese tables, code and external links still agree, and the Chinese preview passes both viewports. The rendered English article is 2,597 words with six figures, estimating 14.485 minutes at 200 words/minute plus 15 seconds per figure.

The full original page/download checks and NPU validation remain available in the parent revision's build archive and experiments/2026-12-10-ascend-fix.
