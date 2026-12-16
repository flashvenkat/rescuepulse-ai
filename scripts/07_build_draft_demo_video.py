import subprocess
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

PROJECT_ROOT = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI")
MEDIA_DIR = PROJECT_ROOT / "submission" / "media"
DEMO_DIR = PROJECT_ROOT / "submission" / "demo"
DEMO_DIR.mkdir(parents=True, exist_ok=True)
OUT_MP4 = DEMO_DIR / "RescuePulse_AI_Draft_Demo.mp4"

SCENES = [
    ("desktop_home.png", 20, "[0:00-0:20] Problem: 27.99% prolonged stays (>100d); 67.61% solo rescuers -> Virtual Fosters"),
    ("adoption_risk_assessment.png", 25, "[0:20-0:45] RescueRisk AI: CatBoost ONNX in Browser WASM (11.1 ms warm) + CPU ONNX (20.9 ms)"),
    ("campaign_builder_pawstudio.png", 30, "[0:45-1:15] Smart Campaign Builder + PrivacyShield (1.00 F1 synth) + Canvas PawStudio ($0 GPU)"),
    ("adopt_or_sponsor.png", 30, "[1:15-1:45] Adopt or Sponsor: Express Adoption Interest OR RM15/RM25/RM50 Monthly Virtual Foster"),
    ("virtual_sponsorship_checkout.png", 25, "[1:45-2:10] ToyyibPay FPX Sim (RM24 net) + HTTP 409 Idempotency Guard + Impact Ledger"),
    ("model_transparency.png", 25, "[2:10-2:35] Phase 1 Audit: Withdrew circular 0.992 AUC -> Duplicate-Aware GroupKFold (0.00868 ECE)"),
    ("cost_calculator.png", 15, "[2:35-2:50] Budget Deployment: $0-$5.50/mo infra per 1,000 MAUs (vs $63+ LLM APIs)"),
    ("cover_image.png", 10, "[2:50-3:00] RescuePulse AI — Adopt. Sponsor. Save Lives. (MIT Code | CC BY 4.0 Docs)"),
]


def load_font(sz: int):
    for p in ["C:\\Windows\\Fonts\\arialbd.ttf", "C:\\Windows\\Fonts\\segoeui.ttf"]:
        if Path(p).exists():
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def render_slide(src_path: Path, caption: str, out_path: Path):
    canvas = Image.new("RGB", (1280, 720), (250, 248, 244))
    src = Image.open(src_path).convert("RGB")
    # Crop top/fit neatly above 64px subtitle bar
    avail_w, avail_h = 1280, 656
    ratio = min(avail_w / src.width, avail_h / src.height)
    nw, nh = max(1, int(src.width * ratio)), max(1, int(src.height * ratio))
    resized = src.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas.paste(resized, ((avail_w - nw) // 2, (avail_h - nh) // 2))

    draw = ImageDraw.Draw(canvas)
    draw.rectangle([0, 656, 1280, 720], fill=(24, 77, 55))
    draw.text((28, 688), caption, font=load_font(20), fill=(250, 248, 244), anchor="lm")
    canvas.save(out_path, quality=92)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        concat_lines = []
        for idx, (fname, secs, caption) in enumerate(SCENES):
            slide_p = tmp_dir / f"slide_{idx:02d}.png"
            render_slide(MEDIA_DIR / fname, caption, slide_p)
            concat_lines.append(f"file '{slide_p.as_posix()}'")
            concat_lines.append(f"duration {secs}")
        # ffmpeg concat demuxer requires last file repeated once
        concat_lines.append(f"file '{(tmp_dir / f'slide_{len(SCENES)-1:02d}.png').as_posix()}'")
        list_path = tmp_dir / "slides.txt"
        list_path.write_text("\n".join(concat_lines), encoding="utf-8")

        cmd = [
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0", "-i", str(list_path),
            "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
            "-shortest",
            "-c:v", "libx264", "-r", "2", "-pix_fmt", "yuv420p", "-crf", "28",
            "-c:a", "aac", "-b:a", "64k",
            str(OUT_MP4),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(res.stderr)

    print(f"Generated {OUT_MP4} ({OUT_MP4.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
