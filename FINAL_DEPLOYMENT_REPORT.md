# FINAL DEPLOYMENT REPORT — RESCUEPULSE AI V3

**Live Public HTTPS URL:** https://rescuepulse-ai.onrender.com  
**Render Dashboard:** `https://dashboard.render.com/web/srv-dch5au2vcj2c739v4srg`  
**GitHub Source:** https://github.com/flashvenkat/rescuepulse-ai (`main` @ `1d5c831`)  
**Dockerfile:** `deployment/Dockerfile` (multi-stage `node:20-slim` + `python:3.12-slim`, non-root `appuser`, `${PORT:-8000}`)  
**Render Blueprint:** `deployment/render.yaml` (`plan: free`, `runtime: docker`, `healthCheckPath: /api/v1/health`)

---

## 1. Deployment Outcomes

| Target | Outcome | Details |
| --- | --- | --- |
| **Render Free Web Service (`https://rescuepulse-ai.onrender.com`)** | **PASSED (`Live`)** | Deployed via Blueprint `exs-dch5amdg1s2s73bcusc0` (`deploy dep-dch5auqvcj2c739v4uk0`, `1m 49s`, `$0/mo Free`). All **7/7 Playwright E2E workflows**, `HTTP 422` validation, security headers, `0.0000` Server/Browser ML parity, `409` idempotency guard, and `390×844` mobile drawer verified live over HTTPS (`0` unexpected console errors, `0` failed requests). |
| **Local Linux Docker Container (`rescuepulse-ai:v2`)** | **PASSED** | Verified on Docker `29.9.3` (`936.81 MB`) at `PORT=7860` (`6` showcase pets, `/api/v1/ml/assess-risk` `0.6932` in `6.992 ms`, fail-closed weak prod secret `exit=1`). |
| **Hugging Face Docker Space (`mepokemon/rescuepulse-ai`)** | **STOPPED (`402`)** | `api.create_repo` returned `HTTP 402 Payment Required` (Docker/Gradio Spaces require HF PRO). Stopped per no-paid-upgrade rule. |

## 2. Free-Tier Operational Notes
- Render Free Web Services (`512 MB` RAM, `<1 CPU`) spin down after 15 minutes of inactivity (~30–60s cold-start recovery) and reset ephemeral `/tmp/rescuepulse_demo.db` on restart, automatically re-seeding the 6 showcase demo pets.
- Real payments remain permanently disabled (`ALLOW_REAL_PAYMENTS=false`).
