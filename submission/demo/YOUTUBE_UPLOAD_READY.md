# YouTube Demo Upload Package (Ready for User Approval)

## 1. Validated Video Artifact
- **File:** `submission/demo/RescuePulse_AI_Demo_Walkthrough.mp4`
- **Duration:** `149.32s` (`02:29.32`, strictly `<= 03:00` Kaggle limit)
- **Format:** `1280×720`, `25 fps`, H.264 video (`yuv420p`) + AAC stereo audio (`mean_volume: -23.5 dB`, `max_volume: -4.6 dB`)
- **Captions File:** `submission/demo/DEMO_SUBTITLES.srt` (6 synchronized scenes)
- **Visual & Audio Audit:** All 6 keyframes extracted and visually inspected (`scene_0.png`..`scene_5.png`); persistent `"DEMO MODE ACTIVE"` banner visible cleanly; spoken audio synthesized from audited `DEMO_VOICEOVER.txt` via Windows SAPI `Microsoft Zira Desktop`.
- **Authenticated Channel Observed:** `Built & Broken` (`https://studio.youtube.com/channel/UCgmN9g5Oe5MA1M1JAwMDVcw`) — upload held strictly pending your explicit approval of the video.

## 2. Recommended YouTube Metadata
- **Title:** `RescuePulse AI — Edge ML & Virtual Fostering for Malaysian Animal Rescues (Kaggle AI Fur Good)`
- **Visibility:** `Unlisted` or `Public` (Kaggle judges require unrestricted playback through judging)
- **Category:** `Science & Technology`
- **Captions Track:** Upload `submission/demo/DEMO_SUBTITLES.srt` (`English`)
- **Description:**
```text
RescuePulse AI — Adopt. Sponsor. Save Lives.
Entry for Kaggle PetFinder.my — AI Fur Good Hackathon (Main Track + Budget Deployment Award)

In Malaysia's historical PetFinder.my archive (14,993 train / 3,972 test listings), 27.99% of rescued pets stayed unadopted past 100 days (AdoptionSpeed == 4) and 67.61% of rescuers posted solo. RescuePulse AI pairs zero-WASM Browser-50 LightGBM inference with an Adopt or Sponsor workflow converting non-adopting visitors into transparent monthly Virtual Fosters (RM15 / RM25 / RM50) backed by budget-capped CSR pools.

Verified Benchmarks:
- LightGBM Browser-50 + Nested Isotonic (5x3 GroupKFold, 5,579 groups): 0.76308 ROC-AUC (0.76138 in Kaggle Cloud Python 3.13 / lgbm 4.6.0), 0.54497 PR-AUC, 0.00544 ECE
- Exact Server/Browser Parity: 120/120 test cases (0.0000 max diff), 27.3 KB gzipped JSON, 0.00 MB WASM
- Base Infrastructure Cost: $5.50/mo per 1,000 MAUs ($31/mo zero-free-tier stress test)

Links & Disclosure:
- Live Application: https://rescuepulse-ai.onrender.com
- GitHub (MIT Code / CC BY 4.0 Docs): https://github.com/flashvenkat/rescuepulse-ai
- Kaggle Notebook: https://www.kaggle.com/code/rushendrasagar/rescuepulse-ai-v2-leak-free
- Simulation Notice: All payment rails, receipts, and sponsor matches in this walkthrough operate strictly in sandbox simulation mode (ALLOW_REAL_PAYMENTS=false). Predicted prolonged-stay risk never hides pets or estimates donation propensity. Zero external human pilot participants were surveyed (n=0).
```
