# YouTube Demonstration Video Final Status

**Video File:** `submission/demo/RescuePulse_AI_Demo_Walkthrough.mp4`  
**Captions File:** `submission/demo/DEMO_SUBTITLES.srt`  
**Upload Metadata Guide:** `submission/demo/YOUTUBE_UPLOAD_READY.md`  
**Target Channel:** `Built & Broken` (`https://studio.youtube.com/channel/UCgmN9g5Oe5MA1M1JAwMDVcw`)  
**Publish Status:** **`BLOCKED (Browser Sandbox File-Upload Policy)`**  
**Actual YouTube URL:** `[DEMO_VIDEO_URL_PENDING]`

---

## 1. Pre-Upload Verification Results (Passed)

- **Format & Duration (`ffprobe`):** `149.32s` (`02:29.32 <= 180s`), `4,799,035` bytes (`4,686.6 KB`), `1280×720`, `25 fps`, H.264 + AAC (`mean_volume: -23.5 dB`, `max_volume: -4.6 dB`).
- **Content & Accuracy Check:** All `6` live Playwright Chromium scenes verified (`scene_0.png`..`scene_5.png`); persistent `DEMO MODE ACTIVE` banner visible; metrics match V2/V3 artifacts; zero personal data, credentials, or fabricated donations; description in `YOUTUBE_UPLOAD_READY.md` updated with `https://rescuepulse-ai.onrender.com`.

## 2. Exact Upload Blocker & Resolution Steps
- Browser subagent verified signed-in access to **Built & Broken** on `https://studio.youtube.com` and opened **Create -> Upload videos**.
- Attempting automated file attachment on `studio.youtube.com` was blocked by the browser sandbox policy (`NAVIGATION_NEEDS_PERMISSION`: *"File upload is blocked on protected authentication pages"*).
- **Resolution:** Select `submission/demo/RescuePulse_AI_Demo_Walkthrough.mp4` directly in the open YouTube Studio upload dialog (files are also staged in `browser_sandbox/uploads/`), paste the Title & Description from `submission/demo/YOUTUBE_UPLOAD_READY.md`, attach `DEMO_SUBTITLES.srt`, set **Public** (`Science & Technology`, `Not made for kids`), publish, and update `[DEMO_VIDEO_URL_PENDING]` in `KAGGLE_WRITEUP_FINAL.md`.
