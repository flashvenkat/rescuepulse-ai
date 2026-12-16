import json
import re
import zipfile
from pathlib import Path

PROJECT_ROOT = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI")
SUMMARY_V3_OUT = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI_Final_Summary_V3.txt")
ZIP_V3_OUT = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI_Final_Review_V3.zip")
ZIP_V1_PATH = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI_Final_Review.zip")
ZIP_V2_PATH = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI_Final_Review_V2.zip")

EXCLUDE_DIRS = {
    "node_modules", "dist", ".venv", "venv", ".pytest_cache", "__pycache__",
    "catboost_info", ".ipynb_checkpoints", ".git", ".vite", "clean_build_tmp",
}
EXCLUDE_SUFFIXES = {".db", ".sqlite", ".sqlite3", ".wasm", ".zip", ".log", ".tsbuildinfo"}
EXCLUDE_EXACT_NAMES = {".env", ".env.local"}


def update_writeup_word_count():
    md_path = PROJECT_ROOT / "submission" / "writeup" / "KAGGLE_WRITEUP_FINAL.md"
    txt_path = PROJECT_ROOT / "submission" / "writeup" / "KAGGLE_WRITEUP_FINAL.txt"
    wc_path = PROJECT_ROOT / "submission" / "writeup" / "WRITEUP_WORD_COUNT.txt"

    md = md_path.read_text(encoding="utf-8")
    plain = re.sub(r"[#>*`|]+", "", md)
    md_words = len(md.split())
    plain_words = len(plain.split())
    txt_path.write_text(plain, encoding="utf-8")
    wc_path.write_text(
        f"Markdown word count (whitespace tokens): {md_words}\n"
        f"Plain-text word count: {plain_words}\n"
        f"Strict Limit: 1500\n"
        f"Compliant: {md_words <= 1500 and plain_words <= 1500}\n",
        encoding="utf-8",
    )
    assert md_words <= 1500 and plain_words <= 1500, f"Writeup exceeds 1500 words: {md_words}/{plain_words}"
    return md_words, plain_words


def build_summary_txt(md_words: int, plain_words: int):
    kaggle_rep = json.loads((PROJECT_ROOT / "notebooks" / "kaggle_cloud_verification.json").read_text(encoding="utf-8"))
    docker_rep = json.loads((PROJECT_ROOT / "tests" / "docker_build_report.json").read_text(encoding="utf-8"))
    vid_rep = json.loads((PROJECT_ROOT / "tests" / "video_validation_report.json").read_text(encoding="utf-8"))
    parity = json.loads((PROJECT_ROOT / "tests" / "parity_120_cases_report.json").read_text(encoding="utf-8"))
    status_md = (PROJECT_ROOT / "FINAL_SUBMISSION_STATUS.md").read_text(encoding="utf-8").strip()

    text = f"""================================================================================
RESCUEPULSE AI — FINAL V3 SUBMISSION STATUS & CONSOLIDATED DOSSIER
================================================================================
Project Root: {PROJECT_ROOT}
GitHub Repo:  https://github.com/flashvenkat/rescuepulse-ai
Kaggle Cloud: {kaggle_rep['kernel_url']} ({kaggle_rep['status']}, {kaggle_rep['runtime_sec']}s, {kaggle_rep['traceback_or_error_count']} errors)
Writeup Size: {md_words} MD words / {plain_words} plain words (limit <= 1500)
Docker Image: {docker_rep['image_tag']} ({docker_rep['image_size_mb']} MB, Server {docker_rep['docker_server_version']})
Demo Video:   {vid_rep['file']} ({vid_rep['duration_sec']}s, {vid_rep['size_kb']} KB, H.264+AAC)
Edge Parity:  {parity['exact_match_count_1e4']}/{parity['n_cases']} cases exact (max_abs_diff={parity['max_abs_diff']})

{status_md}
"""
    SUMMARY_V3_OUT.write_text(text, encoding="utf-8")
    return SUMMARY_V3_OUT.stat().st_size


def should_include(path: Path) -> bool:
    rel_parts = path.relative_to(PROJECT_ROOT).parts
    if any(p in EXCLUDE_DIRS for p in rel_parts):
        return False
    if path.name in EXCLUDE_EXACT_NAMES:
        return False
    if path.suffix.lower() in EXCLUDE_SUFFIXES:
        return False
    return True


def build_zip():
    if ZIP_V3_OUT.exists():
        ZIP_V3_OUT.unlink()
    added = []
    with zipfile.ZipFile(ZIP_V3_OUT, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for p in sorted(PROJECT_ROOT.rglob("*")):
            if p.is_file() and should_include(p):
                arcname = f"RescuePulse_AI/{p.relative_to(PROJECT_ROOT).as_posix()}"
                zf.write(p, arcname=arcname)
                added.append(arcname)
        zf.write(SUMMARY_V3_OUT, arcname="RescuePulse_AI_Final_Summary_V3.txt")
        added.append("RescuePulse_AI_Final_Summary_V3.txt")

    with zipfile.ZipFile(ZIP_V3_OUT, "r") as zf:
        bad = zf.testzip()
        assert bad is None, f"V3 ZIP integrity failure on {bad}"
        names = zf.namelist()
        forbidden = [n for n in names if "node_modules/" in n or ".db" in n or ".wasm" in n or "petfinder-adoption-prediction" in n]
        assert not forbidden, f"Forbidden files found in V3 ZIP: {forbidden[:5]}"
        assert "RescuePulse_AI/FINAL_SUBMISSION_STATUS.md" in names
        assert "RescuePulse_AI/notebooks/kaggle_cloud_verification.json" in names

    size_mb = ZIP_V3_OUT.stat().st_size / (1024 * 1024)
    assert size_mb < 50.0, f"V3 ZIP size {size_mb:.2f} MB exceeds 50 MB!"
    assert ZIP_V1_PATH.exists(), "Original V1 backup ZIP missing!"
    assert ZIP_V2_PATH.exists(), "Original V2 backup ZIP missing!"
    return len(added), size_mb


if __name__ == "__main__":
    md_w, plain_w = update_writeup_word_count()
    txt_bytes = build_summary_txt(md_w, plain_w)
    cnt, mb = build_zip()
    print(f"Writeup words: MD={md_w}, Plain={plain_w} (limit 1500)")
    print(f"Summary TXT V3: {SUMMARY_V3_OUT} ({txt_bytes / 1024:.1f} KB)")
    print(f"Review ZIP V3:  {ZIP_V3_OUT} ({mb:.2f} MB, {cnt} entries, testzip=OK)")
    print(f"Backups intact: V1={ZIP_V1_PATH.stat().st_size / (1024*1024):.2f} MB, V2={ZIP_V2_PATH.stat().st_size / (1024*1024):.2f} MB")
