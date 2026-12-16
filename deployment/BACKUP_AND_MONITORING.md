# Backup, Recovery, Spending Caps & Monitoring Specification

> **License:** **CC BY 4.0** | **Status:** Prepared locally (NOT deployed publicly).

## 1. Automated Spend & Abuse Circuit Breakers
- **Zero External Inference Spending:** RescueRisk AI ONNX (`2.04 MB`), Edge JSON (`5.3 KB`), and HTML5 Canvas `PawStudio` require `$0.00` external API keys, preventing runaway LLM/Vision API bills under traffic spikes.
- **API Sliding Rate Limit:** `RATE_LIMIT_PER_MIN=60` (configurable) per anonymized SHA-256 IP hash + route triggers `HTTP 429` automatically.
- **Upload Limits:** `MAX_UPLOAD_BYTES=5242880` (`5 MB`), JPEG/PNG magic-byte enforcement, and max `12,000px` dimension caps protect worker RAM.
- **Sponsor & Campaign Caps:** Server-side `DAILY_SPONSOR_CAP_MYR=10000`, `budget_cap_myr <= 25000`, and `target_myr <= 50000`.
- **Platform Payment Kill-Switch:** `ALLOW_REAL_PAYMENTS=false` + SQLite `CHECK (is_simulated = 1)` blocks live settlement until explicit legal & gateway sign-off.

## 2. Database Backup & Recovery (SQLite -> Postgres / Supabase)
1. **Daily Hot Snapshot (Local / Single-Node SQLite):**
   ```powershell
   sqlite3 C:\Users\mrush\Downloads\RescuePulse_AI\backend\rescuepulse_demo.db ".backup 'backup_$(Get-Date -Format yyyyMMdd_HHmm).db'"
   ```
2. **Object Storage Archival:** Sync compressed encrypted snapshots daily to Cloudflare R2 / S3-compatible bucket (`30-day` retention).
3. **Recovery Test Cadence:** Restore latest snapshot weekly into staging (`RESCUEPULSE_DB_PATH`) and verify row counts across `pets`, `campaigns`, `sponsorships`, and `audit_logs`.

## 3. Health Checks & Monitoring Alerts
- **Liveness Endpoint:** `GET /api/v1/health` returns `ml_loaded: true`, `demo_mode`, and `allow_real_payments`.
- **Key Alert Triggers:**
  1. `ml_loaded != true` -> alert Ops (fail-safe JS linear fallback continues operating in browser).
  2. Spike in `HTTP 429` or `manual_review_queue` `status='pending'` items -> alert Trust & Safety reviewer.
  3. Gateway webhook mismatch (once live payments are authorized) -> auto-pause campaign payout & queue human review.
