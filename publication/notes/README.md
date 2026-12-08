# Editorial review follow-up, December 8, 2026

Reviewed blog baseline: `5010b2db945a06f14459ba7a305132a6bcbe18ff`.

The main article is reorganized around problem, example, results, runtime abstractions, costs and adoption. Detailed tables and methods are preserved in the adjacent notes and a downloadable copy distributed with the post. The original 16 tables, nine figure assets, pinned source/evidence URLs, runnable examples and measurement ZIP are retained across the two documents. The post gains one compact methods index table. No new measurements or model changes are introduced.

Accepted review suggestions: move results earlier; expose shared denoising-time accounting and uniform-resolution overhead; compare A100/H200 scope explicitly; shorten figure captions; centralize unfinished human quality evaluation; shorten the PR description.

Three suggested formulations exceed the evidence and are not adopted. There is no documented initial belief that GEMM efficiency would dominate. Stage-profiled per-request denoising time is a different experiment from both the twelve-request scheduler trace and the unprofiled HTTP latency comparison. A100 aggregate P99 increases do not establish which image sizes regressed. The rewrite follows the observed measurements without those causal shortcuts.

The public PR was already Ready, rather than Draft, when this review was processed. Its existing state is preserved. This records repository state, not a claim of visual-quality acceptance or publishing approval.
