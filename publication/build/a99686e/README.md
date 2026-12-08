# Reader aids: grouping diagram and complete worked example

Blog head: `a99686e7f77e6623d2d47e8b174db2eebfb43461`.
Checked December 8, 2026, using the isolated Ruby/Jekyll environment documented
in [the original build record](../README.md).

This revision adds a schematic of three ordinary resolution groups versus one
shared MixFusion group. It does not encode elapsed time or GPU utilization.
The original detailed overview now accompanies a six-step worked example, using
the site's existing Note style. The example covers pixel-to-token conversion,
GCD, chunk rows, shared computation, full per-sample joint attention and output
restoration, including the repeated attention-boundary layout conversion.

The revision defines modulation before its first use, explains joint attention
before the detailed figure, and adds interpretation where it was missing in the
padding, layout-check and initial image-comparison tables. Existing explanations
remain. The chunk-length ablation moves to optional implementation notes; the
shared-runtime/model-adaptation structure stays in the main text.

Validation:

- All 14 original table blocks, executable examples and 33 external link
  occurrences are retained. The seven existing publication figures are unchanged.
- The English and Chinese versions contain eight body figures and a six-item
  worked example. Their tables and executable examples match. All 15 explicit
  anchors resolve, and figure captions follow reading order from 1 through 8.
- The new bilingual SVGs have identical geometry; all labels fit their canvases.
  Both diagrams and the worked-example screenshots were visually inspected.
- Full production Jekyll build: exit 0, 42.226 seconds. Official metadata checks
  passed for all 185 posts. The existing admonition plugin rendered the new Note.
- Generated HTML/CSS/assets passed desktop (1280 px) and mobile (390 px) checks:
  eight loaded figures, fourteen tables, six rendered example items, correct
  metadata, no page-level overflow, broken fragments, missing local assets or
  JavaScript exceptions. Wide tables and code retain the theme's scrolling.
- Chinese desktop/mobile preview checks passed. The ZIP contains one Markdown
  document, eight Chinese PNGs and seven editable SVGs, with verified image paths
  and an exact copy of the delivered Markdown.

No GPU experiments were rerun. Original raw measurements, model code, site
configuration and workflows are unchanged. Logs have ANSI escapes and trailing
spaces removed. Local page checks mount the generated base path and stub external
analytics/icon assets; they do not validate the hosted Vercel renderer. Hosted
statuses are tracked separately in the PR.
