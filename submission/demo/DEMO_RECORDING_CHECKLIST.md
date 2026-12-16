# Demo Video Recording & Compliance Checklist (Verified)

- [x] **Length <= 180 seconds:** Verified **`149.32s`** (`2 min 29.32s`) via `ffprobe` (`tests/video_validation_report.json`).
- [x] **720p clean viewport (`1280×720`, 25 fps, H.264 + AAC):** Live Playwright Chromium UI capture across `/`, `/risk-ai`, `/builder`, `/discover`, `/adopt-or-sponsor`, `/sponsor/checkout`, `/ledger`, `/transparency`, and `/calculator`.
- [x] **Visible Demo Mode Banner stays on screen:** `"DEMO MODE ACTIVE — All contributions, receipts & sponsor pools shown are SIMULATED. No real payments are processed."` verified on extracted frames.
- [x] **Zero raw historical Kaggle images or PII shown:** Only quantized project-generated portraits (`pet-media/*.png`) and synthetic test fixtures.
- [x] **Honesty & safeguard checks:** Shows `[REDACTED_PHONE_MY]` redaction, `0.0000` Server/Browser `LightGBM Browser-50` parity, and live `409 Conflict` duplicate checkout rejection.
- [x] **Synchronized Narration & Subtitles:** Clean audio narration synthesized via Windows SAPI (`Microsoft Zira Desktop`) verbatim from audited `DEMO_VOICEOVER.txt`, paired with matched `DEMO_SUBTITLES.srt` (recommended optional upgrade: re-record human voice narration prior to final public YouTube upload).
- [x] **Manual Upload Gate:** Video validated locally at `submission/demo/RescuePulse_AI_Demo_Walkthrough.mp4` (`4,686.6 KB`); NOT uploaded to YouTube pending user approval.
