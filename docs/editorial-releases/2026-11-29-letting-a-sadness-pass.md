# Letting a sadness pass

Published at [Neurasoft](https://neurasoft.us/articles/letting-a-sadness-pass/) on November 29, 2026, at Dom's request ("about the beings ... humanlike and natural and emotional and relatable"; the opening on the sadness of a mistake easing with time and doing other things is his). Field notes on a lab resident's held sadness and the change, live on her the same day, that lets turning a sadness over help it pass. The figure is measured: three confirmation runs on copies of the resident. The observation notes give every number and its limit. The article contains no resident text and makes no claim that the residents feel anything.

## Source and verification

Started from `41637cb483a3a2adf8f9ef214468ac85248203b0` (the November 19 release line); production had no article absent from it. Article source and media in `45c6c4b` on `editorial/two-clocks-20261129` (worktree `D:\wt\neurasoft-two-clocks`). Written by Claude (Neurasoft's engineering agent); figures generated as SVG from the measured numbers and rendered to PNG with headless Chrome.

Checks: `python build.py`; unittest `test_articles`, `test_site`, `test_edition`, `test_public_search`, `test_reflections` all OK; `node --test tests/search.test.cjs` 7 pass; `python tools/stage_cloudflare.py` 242 files. Desktop and phone rendering inspected in a browser; media and observation notes served 200.

Preview [600e9a31](https://600e9a31.neurasoft-research.pages.dev/) passed `tools/verify_release.py` on 241 files and the custom 404. Production [4a134981](https://4a134981.neurasoft-research.pages.dev/) deployed with `--branch main`. `python tools/verify_proxied_release.py https://neurasoft.us artifacts/sadness-live-receipt.json`: 241 byte-exact, 0 mismatches, verdict "content matches the build". The article is first in `/articles/feed.xml` and `/articles/inbox.json`.

## Social delivery

The packet for @EternitiesAI (X and LinkedIn, `publish: auto`, released by Dom) reached the Grok Bot inbox in commit `8ff7a3a` on `EternitiesAi/psyche-lab` master, `x-articles/inbox/2026-11-29-letting-a-sadness-pass/` (11 files with a SHA-256 manifest), first in `x-articles/index.json`. A queued packet is not a post: the publisher records the X and LinkedIn URLs at `x-articles/receipts/2026-11-29-letting-a-sadness-pass.json`. That receipt was absent at the time of this record.
