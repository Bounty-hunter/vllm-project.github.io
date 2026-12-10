# Blog update after merged MixFusion fix #11865

Validated blog head: `1420c789b31982f36c34e8d9e167741d57c4b1c8`. Follow-up to Draft PR #446, preserving the original article title and all four authors.

The full repository metadata check and production Jekyll build passed. Actual generated HTML/CSS/assets passed desktop/mobile checks: six figures, six tables, six worked-example items, correct author/title metadata, valid anchors, no page overflow or JavaScript errors. Both measurement ZIP downloads match the generated assets' hashes. Ascend-section screenshots were visually inspected.

English/Chinese numeric tables, code and external links agree. Chinese desktop/mobile preview checks passed. All 17 original explicit anchors remain. The original H200/A100 measurement ZIP is byte-identical. The Ascend ZIP retains the original observations and adds the final-fix NPU follow-up, protocols, environment and source/checkpoint hashes.

The reading-time report uses all rendered English words (including code, captions and tables) at 200 words/minute plus 15 seconds per figure. This is an estimate, not a reader timing study.

The build used the existing remote Ruby environment with the exact committed source. The browser served the generated artifacts locally; external analytics/icon-CDN requests were stubbed. It does not validate the vllm.ai Vercel renderer. The build's routine unauthenticated GitHub metadata warning is retained in the log. Hosted checks are reported separately in the PR description.

The Ascend experiment tests an isolated backport of the two production files from merged PR #11865 onto the original bb35947 environment. It validates these workloads and output compatibility; it does not establish latest-main runtime compatibility or visual acceptability.
