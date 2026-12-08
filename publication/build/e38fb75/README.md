# Blog narrative revision

Blog head: `e38fb758eff5f02dccccc808acb7b5b6f31e6155`. Checked December 8, 2026.
Baseline: `5010b2db945a06f14459ba7a305132a6bcbe18ff`.

The main article now follows the problem, three-image example, execution/HTTP results, shared runtime, costs and adoption. Results precede detailed GCD admission policy. Shared per-request denoising time is discussed in the main text with its separate measurement boundary. A100 and H200 are reconciled without turning aggregate A100 P99 into a per-resolution claim. The mechanism explanation follows observations without inventing an initial hypothesis or quantifying an unsupported causal split. Human evaluation remains an explicit open issue.

Under the same whitespace-token count, the English main file shrank from 8,753 to 3,888 words (including Markdown/code). Headings fell from 39 to 15. Seven figures and seven tables remain in the article; the detailed notes contain two figures and ten tables. The 16 original tables, runnable examples, all 31 distinct pinned/source URLs, nine original image assets and unchanged measurement ZIP are preserved across article and notes. Related work is unchanged. One compact methods table was added. English and Chinese table numbers, runnable code and explicit anchor structure agree.

The readable [technical notes](../../notes/mixfusion-technical-notes.md) are also pinned from the article and distributed as a local Markdown download. The Chinese delivery includes a translated notes file and all nine figures. No experiment or model source changed, and no GPU measurements were rerun.

Full production Jekyll build passed, exit 0, 35.466 seconds; official metadata checks passed all 185 posts. Generated desktop and mobile pages have no page-level overflow, broken anchors, missing images or JavaScript exceptions. Both notes and measurement downloads match built SHA-256 values. Separate English/Chinese note previews pass at desktop and mobile widths. External analytics/icon assets were stubbed; hosted checks are reported in the PR.

The PR was already Ready at the baseline and that state is preserved. This is repository workflow state, not a quality-acceptance claim. The text, figures and experiment harness were prepared with AI assistance.
