# 2026-12-03 — discovery: llms.txt, Organization JSON-LD, Eternities links, www to apex

Asked by Outreach, relaying dom ("fix our seo geo because we are drowning"); dom said yes to the production deploy in the
neurasoft session. Branch `editorial/seo-20261203` from `editorial/the-hours-you-keep-20261202`.

## What changed
- `discovery.py` (new, installed last in build.py, so it wraps the finished footer and shell):
  - footer intro: "Neurasoft is the research lab of Eternities Inc." with eternities.ai linked (was "Part of Eternities
    Inc., alongside Lunari.");
  - footer bottom: Eternities ↗ (eternities.ai), Lunari One ↗ (lunari.one; lunari.pro already 301s there), Neurasoft;
  - every shell page: Organization JSON-LD (`@id` https://neurasoft.us/#organization, parentOrganization
    https://eternities.ai/#organization, sameAs the LinkedIn showcase linkedin.com/showcase/neurasoft-lab);
  - `/llms.txt` (llmstxt.org): what Neurasoft is, the open-question line on consciousness, all 17 published articles, the
    research pages, the Eternities family, feed and sitemap; passed through `branding.public_name` like every page.
- `functions/_middleware.js` (new): www.neurasoft.us answers 301 to the apex, path and query kept.
- `tests/test_site.py`: the no-inline-executable-script test allows the one non-executable JSON-LD data block.
- Not changed: the three research papers under /assets/papers/ (kept byte-for-byte against their manifest, so they carry no
  JSON-LD).

## Verification
- Build: 59 HTML pages, 56 with the JSON-LD and footer (the 3 papers excepted). Unit tests 61 pass (the one error is the
  known optional playwright test); search tests 7/7.
- Preview `seo-20261203.neurasoft-research.pages.dev` (deploy 271e7bb4): verify_release passed, 251 files.
- Production (deploy 5c1b3282): verify_proxied_release on https://neurasoft.us: 251 byte-exact, 0 real mismatch
  (`2026-12-03-discovery-verify.json`). Live: /llms.txt 200 text/plain; www.neurasoft.us/ → 301 https://neurasoft.us/ (and
  /articles/the-hours-you-keep/?x=1 keeps path and query); home has the JSON-LD and the footer links; /api/subscribe GET
  answers 405 as before.
- Note: verify_proxied_release.py needs a second argument (the report path) or it raises IndexError after printing its
  verdict.
