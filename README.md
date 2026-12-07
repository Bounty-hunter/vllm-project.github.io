# MixFusion evaluation archive

This branch holds the reproducibility materials for vLLM blog PR #433 separately
from the website's publication tree. Implementation snapshot:
`vllm-project/vllm-omni@f56cd7103dfbded4c39e1ffb5404b484fed376fa`.

The original assets were copied byte for byte from blog commit
`1c2582176f54ae7f01711a66f38cd63a74679a4a`. `snapshot-manifest.json` records their
SHA-256 hashes. Raw observations and historical result flags remain unchanged.

## Hardware identification — December 7 update

The host operator confirmed that the GPU used for these experiments is an
**NVIDIA H200**. The publication now identifies the hardware accordingly.
This identification comes from the operator, rather than inference from the
runtime's device name or capability fields.

The archived diagnostics are preserved as observed: CUDA reported
`NVIDIA L20X`, capability 9.0 and 139.8 GiB visible memory, while NVML reported
capability 8.9. Earlier prose left the physical SKU unidentified because only
those conflicting runtime fields were available. The operator's confirmation
supersedes that uncertainty; it does not change any measured timings, memory
values, numerical results, raw JSON or hashes. No experiment was rerun for this
identification update.

- [Methods and commands](assets/figures/mixfusion/reproduce/README.md)
- [Fixed additional protocol](assets/figures/mixfusion/reproduce/extended-protocol.md)
- [Original article and historical interpretations](article-at-measurement.md)
- [Raw quality observations](assets/figures/mixfusion/reproduce/quality-results.json)
- [Unprofiled HTTP replay](assets/figures/mixfusion/reproduce/serving-unprofiled-results.json)
- [Trace summary](assets/figures/mixfusion/reproduce/serving-summary.json)

## Reading the historical quality fields

The 25 dB threshold is retained as a numerical-agreement reference, not a
validated visual-quality acceptance criterion. Fields such as
`meets_prior_25db_gate` preserve the original calculation; they do not certify
that an image is usable or unusable. A dense batch-size change also produces
below-reference cases. PSNR measures pixelwise differences and does not identify
which output better follows the prompt or has fewer artifacts. This work has no
blinded human preference study and no validated task-level quality policy.
Lower PSNR is still useful for investigating regressions; no observation or
threshold was altered to turn a historical below-threshold case into a pass.

## Observer isolation

`observer/sitecustomize.py` is an exact record of the harness used for the trace.
Python can auto-import it only when **that observer directory** is on
`PYTHONPATH`; patch installation additionally requires `MIXFUSION_BLOG_TRACE_DIR`.
The serving harness sets both only for `--trace-only` child servers. Do not add
the observer directory to a general shell or production environment. Keeping the
original harness here preserves the measured protocol; the website tree does
not contain it or execute it.

## Rounding clarification

The float64 attention error is `6.661338147750939e-16`, or **6.66e-16** to three
significant figures. The archived article/notes' 6.67e-16 is a display-rounding
error. The step medians differ by `108.6224978789687 ms`, which rounds to
108.6 ms; subtracting the separately rounded 793.1 and 684.4 gives 108.7 ms.
The revised article uses approximately 109 ms.

The plots and old prose in this snapshot document the measurement stage. The
current publication draft revises the wording of the 25 dB reference and uses
the same unchanged results. These materials do not establish a deployment SLO
or universal image-quality acceptance.
