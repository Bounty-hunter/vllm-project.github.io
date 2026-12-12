# Results-focused measurement narrative

December 12 editorial revision. Blog head: `b0a003709fc313e3e20a43fc5532cb1bd04bc071`. Parent: `e7ea8faff0b299d5135263d699cde134dc79629e`.

The measurement chapter now presents H200 and Ascend step-time gains first, explains matrix-size effects and submission frequency with the existing operator/timeline evidence, then connects HTTP throughput to admission and batch occupancy. Ascend is presented as test configuration, code identity and measured results. Chronological setup/backport narration is removed from the main text.

All six numeric tables retain the parent's numbers. The six figures, measurement downloads, homogeneous controls and per-resolution latency tradeoff remain. In particular, the 1536-square latency increase from 40.5–40.7 to 49.5–49.6 seconds remains in the article. Detailed inclusive/device-counter definitions, attention packing costs, stage-accounting interpretation, software preparation and evaluation scope are preserved in the pinned publication/measurement-notes-20261212.md.

The numerical-validation subsection states observations and how to interpret PSNR; it does not claim guaranteed perceptual-quality equivalence. The operator tests remain controlled operator measurements, and the timeline's gap remains the defined host-submission metric. No new accelerator run was needed for this prose change.

The hosted metadata check, Jekyll build, DCO and Vercel Preview passed. Browser checks verify the deployed head, ordered chapter headings, both platform benefits, mechanism evidence, retained large-image latency values, test-code labels, six loaded figures, six tables, working anchors and no page overflow or JavaScript errors on desktop/mobile. The screenshots were visually inspected. English/Chinese tables, code and external links match, and the Chinese preview passes both viewports.

The 2,417 rendered English words and six figures give an estimated 13.585 minutes at 200 words/minute plus 15 seconds per figure. This is a reading estimate rather than a reader timing study.
