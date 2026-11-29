-- neurasoft.us subscribers (D1 database neurasoft-subscribers). Apply with:
--   npx wrangler d1 execute neurasoft-subscribers --remote --file functions/schema.sql
-- status: pending (signed up, not yet confirmed by email), active (confirmed), unsubscribed.
-- topics: comma list of articles,newsletter. ip_hash is a salted SHA-256 of the connecting address, kept only for rate limiting.
CREATE TABLE IF NOT EXISTS subscribers (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  email TEXT NOT NULL UNIQUE,
  topics TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'pending',
  token TEXT NOT NULL,
  source TEXT,
  ip_hash TEXT,
  consent_at TEXT NOT NULL,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS subscribers_ip_time ON subscribers (ip_hash, created_at);
