# Production Deployment Guide (Prepared — Not Yet Deployed)

> **Important:** Per project safety rules, **nothing has been publicly deployed or pushed to external repositories.** This guide provides verified instructions once explicit approval is granted.

## Option A — Near-Zero-Cost Edge Split (Recommended Budget Deployment)
1. **Frontend (`$0/mo` Cloudflare Pages Free):**
   - Deploy `frontend/dist/` directly to Cloudflare Pages using `deployment/cloudflare_pages.json`.
   - Browser executes **Edge Risk Inference** (`5.3 KB` JSON / `2.04 MB` ONNX Web) and **PawStudio Canvas CV** locally with zero server compute.
2. **Backend API (`$0–$5/mo` Fly.io / Render / Railway or Cloudflare Worker + D1/Supabase):**
   - Build & run `deployment/Dockerfile`:
     ```bash
     docker build -f deployment/Dockerfile -t rescuepulse-ai:1.0 .
     docker run -p 8000:8000 -e AUTH_SECRET_KEY="$(openssl rand -hex 32)" -e DEMO_MODE=false rescuepulse-ai:1.0
     ```
   - Apply schema from `deployment/migration_001.sql`.
3. **Pre-Production Mandatory Checklist:**
   - Replace demo `.demo` accounts with Shelter KYC-verified credentials and strong `AUTH_SECRET_KEY`.
   - Keep `ALLOW_REAL_PAYMENTS=false` until licensed NGO split-settlement approval (ToyyibPay / Billplz FPX webhook signature verification + ledger `Verified Gateway` tier) is audited.
