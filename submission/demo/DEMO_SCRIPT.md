# RescuePulse AI — Final 3-Minute Live Walkthrough Script (V2 Audited)

**Runtime Target:** `02:55` (Strictly <= `03:00`)  
**Companion Recording:** Real live Playwright browser capture saved at [`submission/demo/RescuePulse_AI_Demo_Walkthrough.mp4`](RescuePulse_AI_Demo_Walkthrough.mp4).

---

### [0:00–0:20] Landing & Problem Statement (`/`)
- **Action:** Show `/` landing hero (`498.88 KB` initial load, `0 KB` ML runtime) + persistent `"DEMO MODE ACTIVE"` banner + four metric tiles (`27.99%` stays `>100d`, `0.0054 ECE`, `$5.50/mo`, `PrivacyShield`).
- **Voiceover:** *"In Malaysia's historical PetFinder.my dataset of 14,993 listings, 27.99% of pets waited over 100 days unadopted and 67.61% of rescuers posted alone. RescuePulse AI helps non-adopting visitors become transparent monthly Virtual Fosters—with zero paid inference APIs."*

### [0:20–0:50] Fresh Inputs, Live Edge Parity & Missing-Photo Detection (`/risk-ai`)
- **Action:** Navigate to `/risk-ai`, upload dark/blurry test JPEG, click **Evaluate Prolonged-Stay Risk**. Show **`Server LightGBM CPU` (`0.6659`, `18.1 ms`)** matching **`Pure JS LightGBM Browser-50` (`0.6659`, `39.6 ms` cold / `0.1 ms` warm, Delta `0.0000`)** on `27.97 KB` gzipped JSON (`0 MB` WASM), plus dark-photo & Klang Valley/state calibration warnings.
- **Voiceover:** *"On fresh inputs, our nested-CV LightGBM Browser-50 model evaluates identically on server CPU and right inside browser JavaScript—27.3 kilobytes gzipped with zero WASM downloads and exact zero-delta parity across 120 test cases. It surfaces uncertainty bands and ethical guardrails so pets are never hidden."*

### [0:50–1:25] Solo Rescuer Campaign Builder, PrivacyShield & PawStudio (`/demo` -> `/builder`)
- **Action:** Switch to Demo Rescuer, upload pet portrait for HTML5 Canvas QA (`sharpness`, `exposure`, `crop`), show `012-345 6789` / `rescue@mail.com` auto-redacted cleanly, generate bilingual EN/BM draft, check confirmation box, and click **Publish Verified Campaign** -> `/pets/pet_*`.
- **Voiceover:** *"Solo rescuers get zero-GPU Canvas photo QA, bilingual structured drafts without fabricated vet claims, and PrivacyShield redacting personal phone numbers and emails before human confirmation."*

### [1:25–1:55] Adopt or Sponsor & Simulated FPX Checkout (`/discover` -> `/adopt-or-sponsor` -> `/sponsor/checkout`)
- **Action:** Show Discovery filter, Adopt or Sponsor decision screen, switch to Demo Supporter, run `RM25` ToyyibPay FPX (`RM24.00 net`), click **Test Duplicate Replay Rejection** -> live `HTTP 409 Conflict` alert!
- **Voiceover:** *"Visitors who cannot adopt today pledge RM15 to RM50 monthly toward itemized vaccines or kibble. Simulated Malaysian FPX preserves RM24 of a RM25 gift, and Idempotency-Key locks reject duplicate replays with 409 Conflict."*

### [1:55–2:30] Impact Ledger & V2 Leak-Free Audit (`/ledger` -> `/transparency`)
- **Action:** Show separated Ledger tiers (`Simulated Contributions` vs `Rescuer-Reported Expenses`), then open `/transparency` highlighting V1 -> V2 leakage removal (`0.76308` AUC, `0.00544` ECE, `0.0000` parity, cluster bootstrap CIs, and held-out missing-input ablation).
- **Voiceover:** *"Our Impact Ledger strictly separates simulated gifts from self-reported expenses. And our Model Transparency dashboard documents every audit correction—eliminating V1 cross-fold SVD leakage, removing 29.5 MB WASM overhead, and proving calibration without fake metrics."*

### [2:30–3:00] Budget Deployment Economics & Honest Close (`/calculator` -> `/`)
- **Action:** Show `/calculator` interactive sliders (`$5.50/mo` Base infra per 1,000 MAUs vs `$31/mo` Zero-Free-Tier fallback stress vs `$63/mo` hosted LLM baseline).
- **Voiceover:** *"At $5.50 Base infrastructure per thousand active users—remaining sustainable even under zero free tiers—RescuePulse AI is MIT open-source, pilot-ready, and built honestly for Malaysian animal welfare."*
