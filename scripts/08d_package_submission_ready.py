import json
import re
import zipfile
from pathlib import Path

PROJECT_ROOT = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI")
OUT_ZIP = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI_Final_Submission_Ready.zip")
BACKUP_ZIPS = [
    Path(r"C:\Users\mrush\Downloads\RescuePulse_AI_Final_Review.zip"),
    Path(r"C:\Users\mrush\Downloads\RescuePulse_AI_Final_Review_V2.zip"),
    Path(r"C:\Users\mrush\Downloads\RescuePulse_AI_Final_Review_V3.zip"),
]

EXCLUDE_DIRS = {
    "node_modules", "dist", ".venv", "venv", ".pytest_cache", "__pycache__",
    "catboost_info", ".ipynb_checkpoints", ".git", ".vite", "clean_build_tmp",
}
EXCLUDE_SUFFIXES = {".db", ".sqlite", ".sqlite3", ".wasm", ".zip", ".log", ".tsbuildinfo"}
EXCLUDE_EXACT_NAMES = {".env", ".env.local"}


def should_include(path: Path) -> bool:
    rel_parts = path.relative_to(PROJECT_ROOT).parts
    if any(p in EXCLUDE_DIRS for p in rel_parts):
        return False
    if path.name in EXCLUDE_EXACT_NAMES or "Draft_Demo" in path.name:
        return False
    if path.suffix.lower() in EXCLUDE_SUFFIXES:
        return False
    return True


def main():
    md_path = PROJECT_ROOT / "submission" / "writeup" / "KAGGLE_WRITEUP_FINAL.md"
    txt_path = PROJECT_ROOT / "submission" / "writeup" / "KAGGLE_WRITEUP_FINAL.txt"
    wc_path = PROJECT_ROOT / "submission" / "writeup" / "WRITEUP_WORD_COUNT.txt"

    md = md_path.read_text(encoding="utf-8")
    plain = re.sub(r"[#>*`|]+", "", md)
    md_w, plain_w = len(md.split()), len(plain.split())
    txt_path.write_text(plain, encoding="utf-8")
    wc_path.write_text(
        f"Markdown word count (whitespace tokens): {md_w}\n"
        f"Plain-text word count: {plain_w}\n"
        f"Strict Limit: 1500\n"
        f"Compliant: {md_w <= 1500 and plain_w <= 1500}\n",
        encoding="utf-8",
    )
    assert md_w <= 1500 and plain_w <= 1500

    if OUT_ZIP.exists():
        OUT_ZIP.unlink()
    added = []
    with zipfile.ZipFile(OUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for p in sorted(PROJECT_ROOT.rglob("*")):
            if p.is_file() and should_include(p):
                arcname = f"RescuePulse_AI/{p.relative_to(PROJECT_ROOT).as_posix()}"
                zf.write(p, arcname=arcname)
                added.append(arcname)

    with zipfile.ZipFile(OUT_ZIP, "r") as zf:
        bad = zf.testzip()
        assert bad is None, f"ZIP integrity failure on {bad}"
        names = zf.namelist()
        forbidden = [n for n in names if "node_modules/" in n or ".db" in n or ".wasm" in n or "petfinder-adoption-prediction" in n]
        assert not forbidden, f"Forbidden files found: {forbidden[:5]}"
        for req in [
            "RescuePulse_AI/FINAL_SUBMISSION_STATUS.md",
            "RescuePulse_AI/FINAL_SUBMISSION_CHECKLIST.md",
            "RescuePulse_AI/FINAL_DEPLOYMENT_REPORT.md",
            "RescuePulse_AI/docs/PUBLIC_DEPLOYMENT_VERIFICATION.md",
            "RescuePulse_AI/docs/YOUTUBE_VIDEO_FINAL_STATUS.md",
            "RescuePulse_AI/deployment/render.yaml",
        ]:
            assert req in names, f"Missing required submission file: {req}"

    size_mb = OUT_ZIP.stat().st_size / (1024 * 1024)
    assert size_mb < 50.0, f"ZIP size {size_mb:.2f} MB exceeds 50 MB!"
    for b in BACKUP_ZIPS:
        assert b.exists(), f"Preserved backup missing: {b}"

    print(json.dumps({
        "writeup_md_words": md_w,
        "writeup_plain_words": plain_w,
        "submission_zip": str(OUT_ZIP),
        "size_mb": round(size_mb, 2),
        "entries": len(added),
        "testzip": "OK",
        "preserved_backups_mb": {b.name: round(b.stat().st_size / (1024 * 1024), 2) for b in BACKUP_ZIPS},
    }, indent=2))


if __name__ == "__main__":
    main()
