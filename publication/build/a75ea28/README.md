# Local narrative improvements to the complete article

Blog head: `a75ea28f73684333a3bef6b09cd3765afe49a033`. Checked December 8, 2026.

The complete article is retained. This revision connects the reasoning between token-wise rows, full-sample attention, admission, model adaptation and measurement. It brings the existing per-request shared-step timing into the service discussion, relates the A100 latency tradeoff to the H200 results without comparing hardware percentages, and removes selected repetitive qualifications while preserving the experimental boundaries and unfinished visual-quality evaluation.

The English and Chinese preservation checks retain the order of all 39 headings, all 16 tables, 9 figure references, 6 fenced code blocks and 38 external-link occurrences. Metadata, four-author attribution, related work and measurement-package bytes are unchanged. There are 17 explicit anchors, including the new shared-step-time anchor. No GPU experiments were rerun for this editorial change; all numbers come from existing evidence. The previous shortened-article records remain historical and do not describe this version.

Full production Jekyll build: exit 0, 38.313 seconds. Official metadata checks passed all 185 posts. Generated desktop (1280 px) and mobile (390 px) pages passed the layout check: nine figures loaded, sixteen tables, six worked-example items, correct authors and metadata, working internal anchors, no page-level overflow, missing local assets or JavaScript exceptions. Wide tables retain the theme's horizontal scrolling on mobile. The shared-step timing and A100 discussion were visually inspected at both widths.

External analytics and the icon CDN were stubbed for the local page checks, with the generated base path mounted locally. This verifies the actual Jekyll output, not the hosted Vercel renderer or GitHub Actions status.

The measurement-package download returns HTTP 200, with 4,707,619 bytes and SHA-256 `f8f2505e4097c145af2d08bc3db58a970883a58923dd730d305cb3d6221f3570`, matching the built asset. Earlier experiment evidence remains in its pinned snapshots.
