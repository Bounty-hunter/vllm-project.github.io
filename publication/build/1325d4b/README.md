# Ascend and shorter-article build validation

Validated blog head: `1325d4ba7827a0ecf56b34303d8df5ffb7f94f8d`.
Baseline: merged PR #433, `2fbca9299bad0499338f5c71a2bdd205b1925dfb`.

- Repository metadata checks passed for all 186 posts.
- Full production Jekyll build exited 0 in 43.515 seconds.
- Actual generated Jekyll HTML, CSS and local assets passed desktop/mobile browser checks: title, all four authors, six figures, six tables, six worked-example items, valid anchors, no page overflow or JavaScript errors.
- The mobile command block scrolls within its container; it does not overflow the page. Desktop/mobile Ascend-section screenshots were visually inspected.
- Both measurement ZIP downloads returned successfully and matched the built assets' SHA-256 hashes. The original measurement ZIP is unchanged.
- Chinese desktop/mobile checks passed. English/Chinese numeric tables, code and external links agree. All 17 original explicit anchors are retained.
- All 27 model component SHA-256 hashes in the Ascend environment match the original H200 checkpoint.

Rendered English length falls from 8,433 to 2,589 words. The reading estimate is 14.445 minutes: all rendered words, including code, captions and tables, at 200 words/minute, plus 15 seconds per figure. This is an estimate, not a reader timing study.

The build ran on the existing remote Ruby environment, using the exact committed source. The preview served the actual generated artifacts locally. External analytics and icon-CDN requests were stubbed. These checks do not establish success of the hosted GitHub workflow or Vercel renderer. The build has the usual unauthenticated GitHub metadata warning.

The article records the unmodified Ascend `bb35947` measurements, including the reproduced same-size regression. Performance-fix work proceeds separately and is not substituted for these results.
