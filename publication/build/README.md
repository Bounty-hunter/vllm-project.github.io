# Full Jekyll build and rendered-page check

Blog PR #433 head: `43bfdab027edcacc8f7c255808f2e0118a088d57`.
Base main: `189330f97c960c6a33bc36656f81a26342afba39`.
Validation date: December 7, 2026.

The complete official repository was checked out at the exact blog head and
built in an isolated Linux directory, using its unchanged Gemfile, site
configuration, plugins and remote theme. No shared system Ruby or GPU runtime
was modified. This checks the Jekyll build used by Blog CI; it is not the
separate vllm.ai Vercel renderer or a hosted deployment.

## Build

- Ruby 3.4.13, Bundler 4.1.1, Jekyll 3.10.0, github-pages 232.
- UTF-8 locale (`LANG=C.UTF-8`, `LC_ALL=C.UTF-8`). The first attempt stopped in
  the summary script because the SSH shell defaulted to ASCII; no article
  changes were needed to correct that environment issue.
- The final exact dependency resolution is recorded in `Gemfile.lock`.

```bash
ruby scripts/check-blog-summaries.rb --all
JEKYLL_ENV=production \
  PAGES_REPO_NWO=vllm-project/vllm-project.github.io \
  bundle exec jekyll build --trace
```

The official metadata script checked all 185 posts successfully. The full
Jekyll build completed in 36.691 seconds with exit 0; see `build.log` and
`build.exit`. Non-fatal warnings mention optional Faraday retry middleware and
the absence of GitHub API authentication. No credentials were added to the
build environment.

## Generated output

`rendered-validation.json` records the generated title, author, date, social
image, seven body figures and SHA-256 hashes of the HTML and required local
assets. The CI-style build inferred a `/pages/vllm-project` base path; the local
preview server mounted that generated prefix as well as root-relative assets.
It did not rewrite the HTML or CSS. This does not verify production routing.

Playwright checked the generated HTML/CSS/assets at desktop 1280×1000 and
mobile 390×844. Both loaded all seven figures and the stylesheet, had no
page-level horizontal overflow, missing local assets, broken fragment links
or JavaScript exceptions. Fourteen tables are present; wide tables/code use
the theme's horizontal scrolling. `layout-validation.json` includes these
checks. External analytics and the icon CDN were stubbed, so their operation
is outside the check. The desktop and mobile screenshots were visually
inspected.

This evidence does not turn GitHub `action_required` or Vercel
`startup_failure` into successful hosted checks. Hosted status is recorded
separately in the PR description for its current head.
