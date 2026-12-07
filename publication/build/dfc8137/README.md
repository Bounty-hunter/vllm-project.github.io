# Readability revision validation

Blog head: `dfc81373c9d6ff18558e616f9f70329eb0713e73`.
Checked December 7, 2026, using the isolated Ruby/Jekyll environment documented
in [the original build record](../README.md).

The article now follows three images through chunking, per-sample conditioning,
full attention and changes in batch membership. Worked examples explain sequence
boundaries and average batch size. Code declarations and detailed measurement
methods follow the main discussion, with explicit links from the relevant sections.
The twelve-request trace is identified as a new experiment for the article,
separate from the earlier PR-reported A100 measurements.

- All 14 original tables, executable Bash/Python examples and 33 external link
  occurrences are preserved. All 11 added anchor targets resolve.
- The numerical examples were checked independently: cumulative sequence lengths
  0/4224/7424/10624, seven remaining chunk rows after removing B, and
  300/245 and 300/93 mean requests per batch execution.
- The production Jekyll build passed, exit 0, in 37.508 seconds. Official metadata
  checks passed for 185 posts. No site configuration, theme or workflow changes.
- Generated HTML/CSS/assets passed desktop (1280 px) and mobile (390 px) checks:
  seven figures, fourteen tables, correct metadata, no page-level overflow,
  missing local assets, broken fragments or JavaScript exceptions. Wide tables
  and existing code blocks use the theme's scrolling containers. The new condition
  mapping fits the mobile viewport. Example screenshots were visually inspected.
- The Chinese draft has matching numeric tables and runnable examples, seven
  Chinese figures, and working internal links. Its desktop/mobile checks passed.

The original measurement data, engine code and figures are unchanged. No GPU
experiments were rerun. The full Chinese Markdown-and-figures ZIP was regenerated
and checked against the delivered Markdown.

Logs have ANSI escapes and trailing spaces removed. Local page checks mount the
generated base path and stub external analytics/icon assets; they do not validate
the hosted Vercel renderer. Hosted statuses are tracked separately in the PR.
