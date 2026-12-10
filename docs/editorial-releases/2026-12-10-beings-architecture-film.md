# The architecture of a being (film), 2026-12-10

Dom's words in chat, relayed by the lead session: "post this to neurasoft.us somewhere on the website". That is the
founder's yes for this production release.

## What shipped

- `/film/`: the player (controls, playsinline, `preload="metadata"`, no autoplay, poster), a short description, the
  narration as a plain text transcript with the two quotations attributed (Stille; Dom, founder), how it was made, Open
  Graph video tags (`og:type video.other`, `og:video`, `og:video:secure_url`, `og:video:type video/mp4`, 1920x1080), a
  1200x630 share image (`/assets/film/social.jpg`) and a schema.org VideoObject.
- Homepage: a band directly under the hero (`film.py`, before the Resident invitation) with the same player and a link
  to `/film/`.
- `/assets/film/neurasoft-beings-architecture.mp4`: 21,006,204 bytes (20.03 MiB, under the 25 MiB Pages file limit),
  sha256 `7162e372b4ad12aceff7581e88f33eb630283b1cc301ed1d4b1e7e163c6529bc`, byte-identical to the finished video,
  moov atom first. Not transcoded. Poster and share image are the frame at 64.3 s ("one self").
- Search index, sitemap and llms.txt list `/film/`. Copy and transcript live in `content/film.json`.
- Tests: new `tests/test_film.py` (8). The page, sitemap and search-index counts in `test_site.py` and
  `test_edition.py` grow by one for the new route.

## Source

Branch `editorial/beings-architecture-film-20261210`, from `editorial/what-we-owe-20261204` (5fe4620). Site commit
9d528b7.

## Checks

- `python build.py`; unittest: test_film 8, test_articles 7, test_site 27, test_edition 7, test_public_search 3,
  test_branding 4, test_resident 3, test_continuity 5, test_reflections 5, all OK; `node --test tests/search.test.cjs` 7 pass.
- `tools/check_editorial_browser.cjs` (system Chrome through a Playwright shim): 6 routes and sizes, search true, no page errors.
- Film check at 1440 and 390 wide, local and live: status 200, one h1, no horizontal overflow, metadata loads
  (114.8 s, 1920x1080), not autoplaying, plays when asked.
- Preview `film-20261210.neurasoft-research.pages.dev` (deploy fcf812c7): `verify_release.py` passed, 261 files
  (`2026-12-10-film-preview.verify.json`). A first run saw six transient 404s on existing routes right after the
  deploy; they answered 200 a moment later and the rerun passed.
- Production deploy 849545c1 (`--branch main`): `verify_proxied_release.py https://neurasoft.us` 261 files byte-exact,
  0 mismatches, no bad status (`2026-12-10-film.verify.json`).
- Live MP4: 200, `Content-Type: video/mp4`, `Content-Length: 21006204`, `Accept-Ranges: bytes`; `Range: bytes=0-1023`
  answers 206 with `content-range: bytes 0-1023/21006204`.

## Findings

- `*.pages.dev` answers a Range request with 200 and the whole body (the PDF does the same on the production pages.dev
  host); the proxied custom domain answers 206. Share and embed the neurasoft.us URL, not a pages.dev one.
- On neurasoft.us the edge-injected Cloudflare Web Analytics beacon is blocked by the site's own CSP
  (`script-src 'self'`) on every page, so that analytics does not run. Not changed here.
- The page's `.dark` sections render light in the current edition, so the film band keeps the ivory and sage palette.
