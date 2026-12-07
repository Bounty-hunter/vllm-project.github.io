# H200 attribution and prose revision

Blog head: `b7cf86c63f7dfdda38f089672e38334aa2af083e`.
Checked December 7, 2026 with the isolated Ruby/Jekyll environment documented
in [the original build record](../README.md).

The host operator confirmed NVIDIA H200 hardware. The article and three
figure subtitles now use that identification; the archive retains the
original runtime diagnostics. The prose was shortened by removing repeated
qualifications and connecting the design explanation to the measured results.

Validation:

- All 14 table blocks and all 6 code/formula blocks are byte-for-byte identical
  to the preceding article after newline normalization.
- All 33 external link occurrences are retained; evidence links now pin the
  archive revision containing the operator's hardware confirmation.
- The three revised plots have identical geometry; only labels changed.
- Full production Jekyll build: exit 0, 33.958 seconds. Official metadata
  checks passed for all 185 posts. No site configuration or workflow changes.
- Generated HTML/CSS/assets passed desktop and mobile checks: seven figures,
  fourteen tables, no page-level overflow, missing local resources, broken
  fragment links or JavaScript exceptions. The rendered page identifies H200.

The complete Chinese draft and its seven Chinese figures were updated as
well. Its numeric tables and runnable examples match the English version.
The original measurement data and harness are unchanged; no GPU experiments
were rerun for this revision.

Logs have ANSI color and trailing spaces removed. Local layout checks mount
the generated base path and stub external analytics/icon assets, as in the
original build. Hosted Blog CI and Vercel status are tracked in the PR.
