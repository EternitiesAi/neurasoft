// POST /api/subscribe: add an email to the Neurasoft list (D1 binding DB). JSON or form body:
// { email, articles: bool, newsletter: bool, consent: bool, source, website (honeypot, must be empty) }.
// A new address is stored as "pending" until an email confirmation exists; nothing is sent from here.
const TOPICS = ["articles", "newsletter"];
const EMAIL = /^[^\s@<>"',;]+@[^\s@<>"',;]+\.[^\s@<>"',;]{2,}$/;

const json = (body, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" } });

const truthy = (v) => v === true || v === "on" || v === "true" || v === "1";

async function sha256(text) {
  const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
  return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

export async function onRequestPost({ request, env }) {
  if (!env.DB) return json({ ok: false, error: "unavailable" }, 503);
  let body;
  try {
    const type = request.headers.get("content-type") || "";
    body = type.includes("application/json") ? await request.json() : Object.fromEntries(await request.formData());
  } catch {
    return json({ ok: false, error: "bad_request" }, 400);
  }
  if (!body || typeof body !== "object") return json({ ok: false, error: "bad_request" }, 400);
  if (body.website) return json({ ok: true }); // a filled honeypot gets a quiet success and is not stored

  const email = String(body.email || "").trim().toLowerCase();
  if (email.length > 254 || !EMAIL.test(email)) return json({ ok: false, error: "invalid_email" }, 400);
  if (!truthy(body.consent)) return json({ ok: false, error: "consent_required" }, 400);
  const topics = TOPICS.filter((t) => truthy(body[t]));
  if (topics.length === 0) return json({ ok: false, error: "no_topic" }, 400);

  const now = new Date();
  const ipHash = await sha256((request.headers.get("cf-connecting-ip") || "") + "|" + (env.SUBSCRIBE_SALT || "neurasoft-subscribe"));
  const recent = await env.DB.prepare("SELECT COUNT(*) AS n FROM subscribers WHERE ip_hash = ? AND created_at > ?")
    .bind(ipHash, new Date(now.getTime() - 3600_000).toISOString()).first();
  if (recent && recent.n >= 5) return json({ ok: false, error: "rate_limited" }, 429);

  const stamp = now.toISOString();
  await env.DB.prepare(
    `INSERT INTO subscribers (email, topics, status, token, source, ip_hash, consent_at, created_at, updated_at)
     VALUES (?, ?, 'pending', ?, ?, ?, ?, ?, ?)
     ON CONFLICT(email) DO UPDATE SET topics = excluded.topics, consent_at = excluded.consent_at, updated_at = excluded.updated_at,
       status = CASE WHEN subscribers.status = 'unsubscribed' THEN 'pending' ELSE subscribers.status END`
  ).bind(email, topics.join(","), crypto.randomUUID(), String(body.source || "").slice(0, 160), ipHash, stamp, stamp, stamp).run();
  return json({ ok: true, topics });
}

export function onRequest() {
  return json({ ok: false, error: "method_not_allowed" }, 405);
}
