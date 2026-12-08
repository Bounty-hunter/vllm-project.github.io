# Operator and timeline follow-up: publication validation

Blog head: `b6628d7f4888327ed38cd3a75b23372fa2e5a969`. Checked December 8, 2026.
Baseline: `d5f150212f6bfe2d9500f4b46cdc182e66006293`.

The post now distinguishes equal arithmetic from equal runtime, and instrumented module calls from CUDA kernel counts. New [H200 experiments](../../../experiments/2026-12-08-mechanism) test isolated QKV/MLP at four token scales, twelve unprofiled full-step pairs, and three paired Nsight Systems captures. Correlation IDs connect gaps to the next submission API. The post retains all captures, explains profiler perturbation and avoids assigning a fraction of the unprofiled speedup to either mechanism. New methods and a figure accompany the results.

Validation:

- Full production Jekyll build passed: exit 0, 40.657 seconds. Official metadata checks passed all 185 posts. The isolated toolchain is documented in [the original build record](../README.md).
- Generated HTML/CSS/assets passed desktop (1280 px) and mobile (390 px) checks: nine figures, sixteen tables, six example items, correct metadata and working internal links. No page-level overflow, missing local assets or JavaScript exceptions. Wide tables and code use the theme's internal scrolling.
- The downloadable data package returns HTTP 200 and matches its built SHA-256 in both viewports. It contains 32 files, 4,707,593 bytes; SHA-256 `4699cb10788a611d964a07d6cc7ceba13332d72c4516518cdbe3e66574d8aaed`. All checksums passed. The original 20 JSON files and extended protocol remain byte-identical; the follow-up adds measurements, protocols, derived summaries and exact activity-only SQLite events. No executable scripts or startup hooks are included.
- All fourteen original table blocks, runnable examples and eight original body figures are unchanged. The two new tables and new figure are additional evidence. All sixteen explicit anchors resolve. The generated mechanism figure and surrounding text were visually inspected.
- The evidence snapshot for the new experiments is `41f66e4388bdf8a0adc573d08b3bdc63d88ea14a`; it contains the explicit-entry-point harness and event analysis. The archived events reproduce the original Nsight analysis.

External analytics/icon assets were stubbed and the generated base path mounted locally. These checks do not validate hosted Vercel rendering. Hosted statuses are reported separately in the PR. No production model source, site configuration, theme or workflows changed. Build logs have ANSI sequences and trailing spaces removed.
