# Review follow-up: result framing and portable data

Blog head: `d5f150212f6bfe2d9500f4b46cdc182e66006293`. Checked December 8, 2026.
Baseline: `a99686e7f77e6623d2d47e8b174db2eebfb43461`.

The TL;DR distinguishes scheduler grouping from throughput and states the HTTP sample sizes. Ordinary batching sensitivity is surfaced without excusing additional MixFusion differences. Shared-step accounting precedes the denoising-time numbers and retains their actual latency implications. Repeated explanations and diagnostic details are shorter; existing tables, runnable examples and figures are unchanged. The post now has an explicit UTC timestamp.

The new site asset `assets/figures/mixfusion/measurement-data.zip` contains 20 original JSON files, the extended protocol, a README and SHA-256 checksums. Its 21 copied files match evidence commit `916e314079642816d45f9c963f2026df94149723` byte-for-byte. The package is 319,344 bytes, SHA-256 `4672bd64e507173c14d47ba80c04f8ff7c540988ae38f11dbc6c68a5e59c4c9b`. It contains no executable scripts or automatic Python startup hooks. The full reproduction harness, traces and history remain in the pinned author archive; the numeric evidence now also travels with the post.

Validation:

- Full production Jekyll build passed: exit 0, 41.292 seconds. Official metadata checks passed all 185 posts. The isolated toolchain is documented in [the original build record](../README.md).
- Actual generated HTML/CSS/assets passed desktop (1280 px) and mobile (390 px) checks: eight figures, fourteen tables, six example items, correct metadata and working internal links. There was no page-level overflow, missing local asset or JavaScript exception. Wide tables and code use the theme's internal scrolling.
- The data-package link returned HTTP 200 from the local preview in both viewports; downloaded bytes matched the built asset's SHA-256.
- All fourteen table blocks, runnable Bash/Python examples and eight body figures are unchanged from the baseline. All fifteen explicit anchors resolve. The share-card PNG and body overview SVG were visually checked for matching content; generated desktop/mobile pages were inspected.
- Approximate English prose count, excluding code and link addresses: 6,909 to 6,688 words. This remains a long-form technical article, with detailed notes optional for a first reading.

No GPU experiments were rerun. No model code, site configuration, theme or workflows changed. External analytics/icon assets were stubbed and the generated base path mounted locally. This does not validate the hosted Vercel renderer. Hosted statuses are reported separately in the PR. Build logs have ANSI sequences and trailing spaces removed.
