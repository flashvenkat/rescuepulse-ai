from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

PROJECT_ROOT = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI")
MEDIA_DIR = PROJECT_ROOT / "submission" / "media"
PET_MEDIA_DIR = PROJECT_ROOT / "frontend" / "public" / "pet-media"
MEDIA_DIR.mkdir(parents=True, exist_ok=True)


def get_font(size: int, bold: bool = False):
    candidates = [
        "C:\\Windows\\Fonts\\arialbd.ttf" if bold else "C:\\Windows\\Fonts\\arial.ttf",
        "C:\\Windows\\Fonts\\segoeuib.ttf" if bold else "C:\\Windows\\Fonts\\segoeui.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def build_logo():
    size = 512
    img = Image.new("RGBA", (size, size), (24, 77, 55, 255))  # Deep forest green #184D37
    draw = ImageDraw.Draw(img)

    # Outer badge ring cleanly framed above title text
    draw.ellipse([76, 36, 436, 396], fill=(32, 98, 70, 255), outline=(134, 239, 172, 255), width=8)

    # Stylized paw pad + pulse motif centered at (256, 216)
    draw.ellipse([178, 214, 334, 352], fill=(250, 248, 244, 255))
    draw.ellipse([136, 150, 196, 214], fill=(250, 248, 244, 255))
    draw.ellipse([200, 112, 256, 174], fill=(250, 248, 244, 255))
    draw.ellipse([260, 112, 316, 174], fill=(250, 248, 244, 255))
    draw.ellipse([320, 150, 380, 214], fill=(250, 248, 244, 255))

    # Crisp ECG pulse line across main pad in deep teal
    pts = [(154, 282), (204, 282), (226, 240), (254, 326), (282, 262), (304, 282), (358, 282)]
    draw.line(pts, fill=(42, 123, 118, 255), width=11, joint="curve")

    f_title = get_font(42, bold=True)
    draw.text((256, 448), "RescuePulse AI", font=f_title, fill=(250, 248, 244, 255), anchor="mm")
    img.convert("RGB").save(MEDIA_DIR / "logo.png", quality=95)


def build_cover():
    w, h = 1280, 720
    img = Image.new("RGB", (w, h), (250, 248, 244))  # #FAF8F4 warm off-white
    draw = ImageDraw.Draw(img)

    # Deep green left accent band + subtle top bar
    draw.rectangle([0, 0, w, 18], fill=(24, 77, 55))
    draw.rectangle([0, h - 54, w, h], fill=(24, 77, 55))

    f_kicker = get_font(20, bold=True)
    f_h1 = get_font(58, bold=True)
    f_tag = get_font(28, bold=True)
    f_body = get_font(22, bold=False)
    f_stat = get_font(28, bold=True)
    f_lbl = get_font(16, bold=False)
    f_foot = get_font(18, bold=False)

    draw.text((70, 74), "KAGGLE PETFINDER.MY  |  AI FUR GOOD HACKATHON", font=f_kicker, fill=(42, 123, 118))
    draw.text((70, 118), "RescuePulse AI", font=f_h1, fill=(20, 61, 43))
    draw.text((70, 192), "Adopt. Sponsor. Save Lives.", font=f_tag, fill=(42, 123, 118))
    draw.text(
        (70, 244),
        "Zero-API-cost Edge ML & Virtual Fostering infrastructure turning\n"
        "non-adopting visitors into transparent monthly care supporters.",
        font=f_body,
        fill=(50, 70, 63),
    )

    # 4 Empirically verified metric cards
    cards = [
        ("0.0054 ECE", "Pure-JS LGBM Browser-50 + Iso\n(Nested OOF ROC-AUC 0.7631)"),
        ("27.3 KB gz", "Zero-WASM Browser Edge ML\n(120/120 bit-exact Python parity)"),
        ("1.00 F1", "PrivacyShield PII Filter\n(30 synthetic test cases)"),
        ("$5.50 / 1k MAUs", "Base Cloud Infra Cost\n(Local Simulation Only)"),
    ]
    cx, cy, cw, ch, gap = 70, 355, 290, 130, 24
    for i, (val, desc) in enumerate(cards):
        col = i % 2
        row = i // 2
        x0 = cx + col * (cw + gap)
        y0 = cy + row * (ch + 18)
        draw.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=16, fill=(255, 255, 255), outline=(212, 223, 217), width=2)
        draw.text((x0 + 20, y0 + 22), val, font=f_stat, fill=(24, 77, 55))
        draw.text((x0 + 20, y0 + 64), desc, font=f_lbl, fill=(75, 93, 86))

    # Right 2x2 grid of clean project-owned animal portraits
    portraits = ["pet_tuah.png", "pet_oyen.png", "pet_kopi.png", "pet_boba.png"]
    gx, gy, psize, pgap = 740, 82, 232, 18
    for idx, fname in enumerate(portraits):
        p = PET_MEDIA_DIR / fname
        if p.exists():
            tile = Image.open(p).convert("RGB").resize((psize, psize), Image.Resampling.LANCZOS)
            px = gx + (idx % 2) * (psize + pgap)
            py = gy + (idx // 2) * (psize + pgap)
            draw.rounded_rectangle([px - 4, py - 4, px + psize + 4, py + psize + 4], radius=18, fill=(212, 223, 217))
            img.paste(tile, (px, py))

    draw.text(
        (70, h - 27),
        "Open-Source Code: MIT   |   Docs: CC BY 4.0   |   Demo Mode Only (Zero raw Kaggle PII redistributed)",
        font=f_foot,
        fill=(250, 248, 244),
        anchor="lm",
    )
    img.save(MEDIA_DIR / "cover_image.png", quality=95)


if __name__ == "__main__":
    build_logo()
    build_cover()
    print("Generated logo.png and cover_image.png cleanly in", MEDIA_DIR)
