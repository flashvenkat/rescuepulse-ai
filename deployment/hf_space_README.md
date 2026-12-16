---
title: RescuePulse AI — Adopt. Sponsor. Save Lives.
emoji: 🐾
colorFrom: green
colorTo: teal
sdk: docker
app_port: 8000
pinned: false
license: mit
short_description: Leak-free Browser-50 ML & Virtual Foster fundraising demo
---

# RescuePulse AI (Hugging Face Docker Space Configuration)

Copy this YAML header to the Space `README.md`, configure Space Secrets / Variables:
- **Secret:** `AUTH_SECRET_KEY` = random `>=32`-char string (fail-closed enforcement verified)
- **Variables:**
  - `APP_ENV=production`
  - `DEMO_MODE=true`
  - `ALLOW_PUBLIC_DEMO_SHOWCASE=true`
  - `RESCUEPULSE_DB_PATH=/tmp/rescuepulse_demo.db`
  - `PORT=8000`
