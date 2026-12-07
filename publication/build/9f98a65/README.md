# Shared-framework clarification: build verification

Blog PR #433 head: `9f98a65b9ecae30d69ac752a3c0ee6212a6971ee`.
Checked December 7, 2026, using the same isolated toolchain, dependency lock,
commands and unchanged site configuration documented in [the parent build
record](../README.md).

This revision clarifies that MixFusion is reusable framework machinery and
Qwen-Image is the currently adapted model at implementation snapshot f56cd71.
The article and architecture figure distinguish shared scheduling, execution,
packing plans, hooks and attention routing from model-specific contracts.
No implementation or experimental results changed.

- The official metadata checker passed for all 185 posts.
- Full production Jekyll build: exit 0, 38.974 seconds.
- Exact generated HTML/CSS/assets passed at desktop 1280×1000 and mobile
  390×844: seven images loaded, fourteen tables, no page-level overflow,
  missing local resources, broken fragment links or JavaScript exceptions.
- The updated architecture figure was visually inspected. See
  `desktop-design.png`.

The log has ANSI colors and trailing spaces removed. The JSON files record
the generated metadata, asset hashes, head and layout checks. As before,
external analytics and the icon CDN were stubbed for layout inspection;
production routing and the separate Vercel renderer are outside this check.
