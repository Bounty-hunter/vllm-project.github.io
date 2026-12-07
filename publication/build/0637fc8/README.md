# Reading-flow revision validation

Blog head: `0637fc87618ee53cb49cf32fe97aca3bb495fb0d`.
Checked December 7, 2026, using the isolated Ruby/Jekyll environment documented
in [the original build record](../README.md).

The main article now follows six questions: why resolutions split batches; how
three images share computation; which new requests can join; how the shared
runtime and model adaptation divide responsibilities; what execution, serving
and quality experiments establish; and how to evaluate the feature in a service.
The complete chunk-to-attention example precedes the comparison of alternatives.
Configuration follows the results. Earlier A100 measurements move to supplementary
notes, with a link from the main text. Figure numbers and forward references follow
the new ordering.

- All 14 tables, seven figure assets, executable examples and 33 external link
  occurrences are preserved. Table and figure order changed; their data did not.
- English and Chinese headings, numeric tables and runnable examples agree.
  All 13 explicit anchors resolve; captions are numbered 1 through 7 in reading order.
- Full production Jekyll build passed, exit 0, in 35.065 seconds. Official metadata
  checks passed for all 185 posts. No site configuration or workflow changes.
- Generated HTML/CSS/assets passed desktop (1280 px) and mobile (390 px) checks:
  correct metadata, seven loaded figures, fourteen tables, no page-level overflow,
  missing local assets, broken internal links or JavaScript exceptions. Wide tables
  and code blocks use the theme's scrolling containers. Section screenshots were
  visually inspected. The Chinese preview passed the same layout checks.
- The Chinese Markdown-and-figures ZIP was regenerated and checked against the
  delivered Markdown. It retains seven Chinese figures and editable SVG assets.

No GPU experiments were rerun; raw measurements and implementation code are
unchanged. Logs have ANSI escapes and trailing spaces removed. Local layout checks
mount the generated base path and stub external analytics/icon assets, so they do
not validate the hosted Vercel renderer. Hosted statuses are tracked in the PR.
