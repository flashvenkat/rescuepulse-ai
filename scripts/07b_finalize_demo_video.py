import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

PROJECT_ROOT = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI")
DEMO_DIR = PROJECT_ROOT / "submission" / "demo"
DEMO_DIR.mkdir(parents=True, exist_ok=True)
OUT_MP4 = DEMO_DIR / "RescuePulse_AI_Demo_Walkthrough.mp4"
SRT_OUT = DEMO_DIR / "DEMO_SUBTITLES.srt"
REPORT_OUT = PROJECT_ROOT / "tests" / "video_validation_report.json"

BASE_URL = "http://127.0.0.1:8000"

CAPTION_SHORT = [
    "27.99% of PetFinder pets waited >100d; 67.61% rescuers solo. RescuePulse AI -> Virtual Fosters.",
    "LightGBM Browser-50 (0.7631 AUC, 0.0054 ECE): 27.3 KB gz JS, 0 MB WASM, 120/120 exact parity.",
    "Canvas PawStudio ($0 GPU) + PrivacyShield (1.00 F1 synth) protect donors & solo rescuers.",
    "Adopt or Sponsor: RM15-RM50 FPX sim (RM24 net / RM25) with strict HTTP 409 replay locks.",
    "Model Transparency documents V1->V2 leakage removal (no svd_oof, CIs, missing-photo ablation).",
    "$5.50/mo Base infra per 1k MAUs ($31 zero-free-tier stress). MIT Code | CC BY 4.0 Docs.",
]


def fmt_srt_time(secs: float) -> str:
    ms = int(round((secs - int(secs)) * 1000))
    total_s = int(secs)
    if ms >= 1000:
        ms -= 1000
        total_s += 1
    hrs = total_s // 3600
    mins = (total_s % 3600) // 60
    s = total_s % 60
    return f"{hrs:02d}:{mins:02d}:{s:02d},{ms:03d}"


def ffprobe_duration(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
        text=True,
    ).strip()
    return float(out)


def ensure_dark_blurry_fixture(fixtures_dir: Path) -> Path:
    fixtures_dir.mkdir(parents=True, exist_ok=True)
    p = fixtures_dir / "test_dark_blurry_pet.jpg"
    if not p.exists():
        img = Image.new("RGB", (640, 480), (22, 24, 28))
        draw = ImageDraw.Draw(img)
        draw.ellipse([210, 140, 430, 340], fill=(42, 38, 36))
        img.save(p, format="JPEG", quality=70)
    return p


def synthesize_tts_wavs(voice_lines: list[str], tmp_dir: Path) -> list[Path]:
    wavs = []
    ps_lines = [
        "Add-Type -AssemblyName System.Speech",
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer",
        '$s.SelectVoice("Microsoft Zira Desktop")',
        "$s.Rate = 0",
    ]
    for i, text in enumerate(voice_lines):
        wav_path = tmp_dir / f"voice_{i}.wav"
        wavs.append(wav_path)
        escaped = text.replace("'", "''")
        ps_lines.append(f"$s.SetOutputToWaveFile('{str(wav_path)}')")
        ps_lines.append(f"$s.Speak('{escaped}')")
        ps_lines.append("$s.SetOutputToNull()")
    ps_script = tmp_dir / "make_tts.ps1"
    ps_script.write_text("\n".join(ps_lines), encoding="utf-8")
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps_script)], check=True)
    return wavs


def wait_remaining(elapsed_start: float, target_dur: float, page):
    rem_ms = int(max(400, (target_dur - (time.perf_counter() - elapsed_start)) * 1000))
    page.wait_for_timeout(rem_ms)


def record_scene(browser, scene_idx: int, target_dur: float, tmp_dir: Path, dark_jpg: Path) -> Path:
    vid_dir = tmp_dir / f"vid_{scene_idx}"
    vid_dir.mkdir(parents=True, exist_ok=True)
    ctx = browser.new_context(
        viewport={"width": 1280, "height": 720},
        record_video_dir=str(vid_dir),
        record_video_size={"width": 1280, "height": 720},
    )
    page = ctx.new_page()
    t0 = time.perf_counter()

    if scene_idx == 0:
        page.goto(f"{BASE_URL}/", wait_until="networkidle")
        page.wait_for_timeout(3500)
        page.evaluate("window.scrollBy({top: 320, behavior: 'smooth'})")
        page.wait_for_timeout(5000)
        page.evaluate("window.scrollBy({top: 320, behavior: 'smooth'})")
        page.wait_for_timeout(5000)
        page.evaluate("window.scrollTo({top: 0, behavior: 'smooth'})")
        wait_remaining(t0, target_dur, page)

    elif scene_idx == 1:
        page.goto(f"{BASE_URL}/risk-ai", wait_until="networkidle")
        page.wait_for_timeout(1500)
        page.set_input_files("input[type='file']", str(dark_jpg))
        page.wait_for_timeout(1200)
        page.click("button:has-text('Evaluate Prolonged-Stay Risk')")
        page.wait_for_selector("text=Server/Browser Delta:", timeout=12000)
        page.wait_for_timeout(4000)
        page.evaluate("window.scrollBy({top: 300, behavior: 'smooth'})")
        page.wait_for_timeout(4500)
        wait_remaining(t0, target_dur, page)

    elif scene_idx == 2:
        page.goto(f"{BASE_URL}/demo", wait_until="networkidle")
        page.click("button:has-text('Sign In as Rescuer')")
        page.wait_for_function("() => { try { return JSON.parse(localStorage.getItem('rp_user') || '{}').role === 'rescuer'; } catch { return false; } }", timeout=8000)
        page.goto(f"{BASE_URL}/builder", wait_until="networkidle")
        page.wait_for_selector("input[type='file']", timeout=10000)
        page.set_input_files("input[type='file']", str(PROJECT_ROOT / "frontend" / "public" / "pet-media" / "pet_tuah.png"))
        page.wait_for_selector("text=Client Canvas Latency", timeout=10000)
        page.click("button:has-text('Generate Structured Draft')")
        page.wait_for_selector("text=Human Review & Publish Preview", timeout=8000)
        page.wait_for_timeout(1500)
        page.locator("input[type='checkbox']").scroll_into_view_if_needed()
        page.locator("input[type='checkbox']").click()
        page.wait_for_timeout(600)
        page.click("button:has-text('Publish Verified Campaign')")
        page.wait_for_selector("text=[REDACTED_PHONE_MY]", timeout=10000)
        wait_remaining(t0, target_dur, page)

    elif scene_idx == 3:
        page.goto(f"{BASE_URL}/discover", wait_until="networkidle")
        page.wait_for_timeout(2000)
        page.goto(f"{BASE_URL}/adopt-or-sponsor/pet_demo_tuah", wait_until="networkidle")
        page.wait_for_timeout(2500)
        page.goto(f"{BASE_URL}/demo", wait_until="networkidle")
        page.click("button:has-text('Sign In as Supporter')")
        page.wait_for_function("() => { try { return JSON.parse(localStorage.getItem('rp_user') || '{}').role === 'supporter'; } catch { return false; } }", timeout=8000)
        page.goto(f"{BASE_URL}/sponsor/checkout/cmp_tuah?amount=25", wait_until="networkidle")
        page.wait_for_timeout(1000)
        page.click("button:has-text('Complete Simulated Sponsorship')")
        page.wait_for_selector("text=simulated_succeeded", timeout=8000)
        page.wait_for_timeout(1200)
        page.click("button:has-text('Test Duplicate Replay Rejection')")
        page.wait_for_selector("text=Duplicate transaction rejected", timeout=5000)
        wait_remaining(t0, target_dur, page)

    elif scene_idx == 4:
        page.goto(f"{BASE_URL}/ledger", wait_until="networkidle")
        page.wait_for_timeout(3500)
        page.evaluate("window.scrollBy({top: 300, behavior: 'smooth'})")
        page.wait_for_timeout(3500)
        page.goto(f"{BASE_URL}/transparency", wait_until="networkidle")
        page.wait_for_timeout(4500)
        page.evaluate("window.scrollBy({top: 380, behavior: 'smooth'})")
        wait_remaining(t0, target_dur, page)

    elif scene_idx == 5:
        page.goto(f"{BASE_URL}/calculator", wait_until="networkidle")
        page.wait_for_timeout(4000)
        page.evaluate("window.scrollBy({top: 280, behavior: 'smooth'})")
        page.wait_for_timeout(5000)
        page.goto(f"{BASE_URL}/", wait_until="networkidle")
        wait_remaining(t0, target_dur, page)

    raw_vid = Path(page.video.path())
    ctx.close()
    return raw_vid


def main():
    voice_lines = [line.strip() for line in (DEMO_DIR / "DEMO_VOICEOVER.txt").read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(voice_lines) == 6, f"Expected 6 voiceover scenes, got {len(voice_lines)}"

    srv_env = os.environ.copy()
    srv_env["APP_ENV"] = "development"
    srv_env["DEMO_MODE"] = "true"
    srv = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "backend.app.main:app", "--host", "127.0.0.1", "--port", "8000"],
        cwd=str(PROJECT_ROOT),
        env=srv_env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    time.sleep(3.5)

    try:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            dark_jpg = ensure_dark_blurry_fixture(PROJECT_ROOT / "clean_build_tmp" / "video_fixtures")
            tts_wavs = synthesize_tts_wavs(voice_lines, tmp_dir)

            # First measure audio clip lengths (+1.2s breathing room per scene)
            audio_durs = [ffprobe_duration(w) for w in tts_wavs]
            target_durs = [max(d + 1.2, 16.0 if idx == 2 else d + 1.2) for idx, d in enumerate(audio_durs)]

            raw_clips = []
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                for idx in range(6):
                    raw_clips.append(record_scene(browser, idx, target_durs[idx], tmp_dir, dark_jpg))
                browser.close()

            # Build per-scene synchronized MP4 clips (video trimmed/padded to exact audio+1.2s, audio padded with 1.2s silence)
            norm_clips = []
            srt_blocks = []
            cursor = 0.0
            for idx, (clip, wav) in enumerate(zip(raw_clips, tts_wavs)):
                clip_dur = max(ffprobe_duration(clip), audio_durs[idx] + 1.0)
                seg_mp4 = tmp_dir / f"seg_{idx}.mp4"
                cmd = [
                    "ffmpeg", "-y",
                    "-i", str(clip),
                    "-i", str(wav),
                    "-filter_complex", f"[1:a]apad=whole_dur={clip_dur:.3f}[a]",
                    "-map", "0:v:0", "-map", "[a]",
                    "-t", f"{clip_dur:.3f}",
                    "-c:v", "libx264", "-r", "25", "-pix_fmt", "yuv420p", "-crf", "24", "-preset", "medium",
                    "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2",
                    str(seg_mp4),
                ]
                subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                norm_clips.append(seg_mp4)
                end_t = cursor + clip_dur
                srt_blocks.append(f"{idx + 1}\n{fmt_srt_time(cursor)} --> {fmt_srt_time(end_t)}\n{CAPTION_SHORT[idx]}\n")
                cursor = end_t

            SRT_OUT.write_text("\n".join(srt_blocks), encoding="utf-8")

            concat_txt = tmp_dir / "concat.txt"
            concat_txt.write_text("\n".join(f"file '{c.as_posix()}'" for c in norm_clips), encoding="utf-8")
            subprocess.run(
                [
                    "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "24", "-movflags", "+faststart",
                    "-c:a", "aac", "-b:a", "128k",
                    str(OUT_MP4),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )

            # Extract 3 verification frames for visual sanity check
            frame_dir = PROJECT_ROOT / "clean_build_tmp" / "video_frames"
            frame_dir.mkdir(parents=True, exist_ok=True)
            for label, ts in [("landing", 3), ("risk_ai", 29), ("transparency", 85)]:
                subprocess.run(
                    ["ffmpeg", "-y", "-ss", str(ts), "-i", str(OUT_MP4), "-frames:v", "1", str(frame_dir / f"{label}.png")],
                    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                )

            probe = json.loads(subprocess.check_output(
                ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(OUT_MP4)],
                text=True,
            ))
            dur_final = float(probe["format"]["duration"])
            assert dur_final <= 180.0, f"Demo duration {dur_final:.2f}s exceeds 180s limit!"
            rep = {
                "file": str(OUT_MP4),
                "size_kb": round(OUT_MP4.stat().st_size / 1024, 1),
                "duration_sec": round(dur_final, 2),
                "within_3min_limit": dur_final <= 180.0,
                "streams": [{"type": s["codec_type"], "codec": s["codec_name"], "width": s.get("width"), "height": s.get("height")} for s in probe["streams"]],
                "narration_source": "Windows SAPI Microsoft Zira Desktop synthesized verbatim from DEMO_VOICEOVER.txt; visuals 100% live Chromium E2E capture",
                "subtitles_file": str(SRT_OUT),
            }
            REPORT_OUT.write_text(json.dumps(rep, indent=2), encoding="utf-8")
            print(json.dumps(rep, indent=2))
    finally:
        srv.terminate()
        srv.wait(timeout=5)


if __name__ == "__main__":
    main()
