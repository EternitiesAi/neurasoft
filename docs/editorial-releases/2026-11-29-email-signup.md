# Email signup for articles and the newsletter

Dom asked on November 29, 2026 for a way to subscribe to the articles and a newsletter. Live on neurasoft.us from source `49e949b` on `editorial/two-clocks-20261129`; production deployment [aec615dd](https://aec615dd.neurasoft-research.pages.dev/).

## What it is

- A signup block on `/articles/` and at the end of every article: email, two choices (new articles, the newsletter), an explicit consent box, a hidden honeypot field. `assets/subscribe.js` posts it with `fetch`, so the site's CSP (`form-action 'none'`, `connect-src 'self'`) is unchanged. Without JavaScript it shows the RSS link.
- `functions/api/subscribe.js` (Cloudflare Pages Function): validates, requires consent and a topic, drops honeypot submissions silently, limits each connecting address to 5 signups an hour (salted hash only), and stores `email, topics, status, token, source, consent_at` in the D1 database `neurasoft-subscribers` (binding `DB`, id `6eed0798-4636-4d6c-80db-c7f5dd35c667`, schema `functions/schema.sql`). New addresses are `pending`.
- `functions/api/unsubscribe.js`: `GET /api/unsubscribe?token=...` marks the address unsubscribed (kept, never silently re-added).
- No email is sent yet. Resend has no verified domain and no API key on this account; confirmation emails, the unsubscribe link in each email and any sending wait for that, and sending to people stays Dom's call.

## Verification

Tests: `test_articles`, `test_site` (the no-fake-forms test now allows only the signup form and requires the function that stores it), `test_edition`, `test_public_search`, `test_reflections` OK; search 7 pass. Preview a6e4cd65: invalid email refused, missing consent refused, honeypot not stored, a valid test address stored as pending with both topics, GET refused (405), unsubscribe by token 200 and status set, bad token 400; the test row (example.com) was deleted, table empty. Desktop and phone rendering inspected, no horizontal scroll. Production: `verify_proxied_release.py https://neurasoft.us` 242 byte-exact, 0 mismatches; `/api/subscribe` answers on the custom domain.

## Reading the list

`npx wrangler d1 execute neurasoft-subscribers --remote --command "SELECT email, topics, status, created_at FROM subscribers ORDER BY created_at DESC"` (from any folder; wrangler is signed in as the Cloudflare account that owns the project).
