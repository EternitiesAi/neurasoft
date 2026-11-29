// GET /api/unsubscribe?token=...: the link every Neurasoft email will carry. Marks the address unsubscribed (kept, so it is never
// re-added silently) and answers with a plain page.
const page = (title, text, status = 200) =>
  new Response(
    `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${title} | Neurasoft</title><link rel="stylesheet" href="/assets/site.css"></head><body><main class="wrap section"><p class="eyebrow">Neurasoft</p><h1>${title}</h1><p>${text}</p><p><a href="/articles/">Back to the articles</a></p></main></body></html>`,
    { status, headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-store" } }
  );

export async function onRequestGet({ request, env }) {
  const token = new URL(request.url).searchParams.get("token") || "";
  if (!env.DB || !/^[0-9a-f-]{36}$/.test(token)) return page("Link not recognised", "This unsubscribe link is not valid. Reply to any Neurasoft email and we will remove you by hand.", 400);
  const r = await env.DB.prepare("UPDATE subscribers SET status = 'unsubscribed', updated_at = ? WHERE token = ?").bind(new Date().toISOString(), token).run();
  if (!r.meta || r.meta.changes === 0) return page("Link not recognised", "We could not find this subscription. Reply to any Neurasoft email and we will remove you by hand.", 404);
  return page("You are unsubscribed", "You will not receive further Neurasoft emails. Thank you for reading.");
}
