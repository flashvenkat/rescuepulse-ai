# Public Deployment Verification Report — RescuePulse AI V3

**GitHub Source:** https://github.com/flashvenkat/rescuepulse-ai (`main` @ `1646f12`)  
**Live Public HTTPS URL:** `[DEPLOYED_APP_URL_PENDING — Blocked on external PaaS auth/free-tier gate]`  
**Verification Date:** 2026-12-16

---

## 1. Hosting Provider Attempts & Observed Results

### Option 1: Hugging Face Docker Spaces (`mepokemon/rescuepulse-ai`) — **STOPPED (`402 Payment Required`)**
- Verified CLI login: `hf auth whoami` -> `user=mepokemon`, `canPay=False`, `auth_type=oauth`.
- Verified hardware catalog: `cpu-basic` (`2 vCPU`, `16 GB RAM`) lists `$0/minute`.
- Executed `HfApi.create_repo(repo_id="mepokemon/rescuepulse-ai", repo_type="space", space_sdk="docker", space_hardware="cpu-basic", private=False)` via `scripts/10_deploy_hf_space.py`.
- **Actual API Response:** `HTTP 402 Payment Required` — *"Static Spaces are free for everyone, but hosting Gradio and Docker Spaces on free cpu-basic requires a PRO subscription. Subscribe at https://huggingface.co/pro"*.
- **Compliance Action:** Stopped immediately; did not subscribe or pay.

### Option 2: Render Free Web Service (`$0/mo`, Docker Runtime) — **BLOCKED (`LOGIN_REQUIRED`)**
- Created reproducible Blueprint [`deployment/render.yaml`](../deployment/render.yaml) targeting `https://github.com/flashvenkat/rescuepulse-ai` (`branch: main`, `runtime: docker`, `plan: free`, `dockerfilePath: ./deployment/Dockerfile`, `healthCheckPath: /api/v1/health`, `PORT=8000`, `APP_ENV=production`, `DEMO_MODE=true`, `ALLOW_PUBLIC_DEMO_SHOWCASE=true`, `ALLOW_REAL_PAYMENTS=false`, `RESCUEPULSE_DB_PATH=/tmp/rescuepulse_demo.db`, `AUTH_SECRET_KEY: generateValue=true`).
- Checked `https://dashboard.render.com/` via browser subagent (`final_step_2.png`): redirected to `https://dashboard.render.com/login-next` (**`LOGIN_REQUIRED`**, offers GitHub/Google/SSO/Email sign-in; zero active session).
- **Documented Render Free Web Service Limits (verified 2026-12-16):** `$0/mo`, `512 MB` RAM, `<1 CPU`, `750` free instance hours/month, `5 GB` outbound bandwidth, **auto-spins down after 15 minutes of inactivity (~30–60s cold-start recovery)**, no persistent disks on free tier (ephemeral `/tmp/rescuepulse_demo.db` cleanly re-seeds showcase demo data on cold start).

---

## 2. Local Production Container Verification (`tests/docker_build_report.json`)

While public PaaS login awaits user action, the exact production Docker image (`deployment/Dockerfile`) passed end-to-end verification locally on Docker `29.9.3`:
- **Image:** `rescuepulse-ai:v2` (`936.81 MB`, multi-stage `node:20-slim` + `python:3.12-slim`, non-root `appuser`).
- **Port & Showcase Mode (`PORT=7860`, `APP_ENV=production`, `DEMO_MODE=true`, `ALLOW_PUBLIC_DEMO_SHOWCASE=true`, `/tmp/rescuepulse_demo.db`):**
  - `/api/v1/health`: `{"status": "ok", "demo_mode": true, "allow_real_payments": false, "ml_loaded": true}`
  - `/api/v1/pets`: `6` showcase animals seeded cleanly
  - `/models/rescue_risk_browser_lgbm.json`: `114,828` bytes served
  - `POST /api/v1/ml/assess-risk`: `0.6932` calibrated probability in **`6.992 ms`**
- **Fail-Closed Prod Secret Check:** `APP_ENV=production` + weak `AUTH_SECRET_KEY=dev-secret` rejected startup cleanly (`exit=1`).
- **Known Limitations:** Ephemeral `/tmp` SQLite resets on container restart/cold-start; real payments remain hard-disabled (`ALLOW_REAL_PAYMENTS=false`).
