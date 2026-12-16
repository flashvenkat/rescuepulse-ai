# YouTube Demonstration Video Final Status

**Video File:** `submission/demo/RescuePulse_AI_Demo_Walkthrough.mp4`  
**Captions File:** `submission/demo/DEMO_SUBTITLES.srt`  
**Upload Metadata Guide:** `submission/demo/YOUTUBE_UPLOAD_READY.md`  
**Authenticated Channel Checked:** `Built & Broken` (`https://studio.youtube.com/channel/UCgmN9g5Oe5MA1M1JAwMDVcw`)  
**Publish Status:** **`PENDING APPROVAL`** *(Held privately locally; NOT uploaded to YouTube without explicit user approval)*

---

## 1. Technical & Content Verification Results

- **Format & Duration (`tests/video_validation_report.json`):** `149.32s` (`02:29.32`, strictly `< 180s` Kaggle Top-100 screening cap), `4,686.6 KB`, `1280×720`, `25 fps`, H.264 (`yuv420p`) + AAC stereo.
- **Audio Levels (`ffmpeg -af volumedetect`):** `mean_volume: -23.5 dB`, `max_volume: -4.6 dB` (clear narration synthesized verbatim from `DEMO_VOICEOVER.txt` via Windows SAPI `Microsoft Zira Desktop`; zero silent/clipped audio).
- **Visual Frame Audit (`scene_0.png`..`scene_5.png` inspected):**
  - All 6 scenes render crisp UI without blank/broken screens.
  - Persistent `DEMO MODE ACTIVE` banner visible cleanly.
  - Verified metrics match audited artifacts (`27.99%` prolonged stays, `0.0054 ECE`, `0.763` AUC, `$5.50/mo` Base infra, `120/120` parity, `[REDACTED_PHONE_MY]`, `RM24.00` net FPX simulation, `HTTP 409` duplicate rejection).
  - Zero raw historical PetFinder images, credentials, or PII displayed.

## 2. Next Step Upon User Approval
1. Confirm you approve uploading `RescuePulse_AI_Demo_Walkthrough.mp4` (or provide a human-narrated replacement).
2. Confirm desired YouTube visibility (`Unlisted` or `Public`) for channel **Built & Broken**.
3. Upload with `DEMO_SUBTITLES.srt` and update `[DEMO_VIDEO_URL_PENDING]` in `submission/writeup/KAGGLE_WRITEUP_FINAL.md`.
