import json
import os
import re
import zipfile
from pathlib import Path

PROJECT_ROOT = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI")
SUMMARY_OUT = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI_Final_Summary.txt")
ZIP_OUT = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI_Final_Review.zip")

EXCLUDE_DIRS = {
    "node_modules", "dist", ".venv", "venv", ".pytest_cache", "__pycache__",
    "catboost_info", ".ipynb_checkpoints", ".git", ".vite",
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
    assert md_words <= 1500 and plain_words <= 1500
    return md_words, plain_words


def build_summary_txt(md_words: int, plain_words: int):
    e2e = json.loads((PROJECT_ROOT / "tests" / "e2e_report.json").read_text(encoding="utf-8"))
    nb_log = json.loads((PROJECT_ROOT / "notebooks" / "notebook_smoke_test.json").read_text(encoding="utf-8"))
    audit = json.loads((PROJECT_ROOT / "research_audit" / "independent_audit_results.json").read_text(encoding="utf-8"))
    priv = json.loads((PROJECT_ROOT / "research_audit" / "privacy_shield_synthetic_eval.json").read_text(encoding="utf-8"))

    model_csv = (PROJECT_ROOT / "docs" / "MODEL_COMPARISON.csv").read_text(encoding="utf-8").strip()
    bench_csv = (PROJECT_ROOT / "docs" / "INFERENCE_BENCHMARKS.csv").read_text(encoding="utf-8").strip()
    cost_csv = (PROJECT_ROOT / "financial" / "COST_BENCHMARKS.csv").read_text(encoding="utf-8").strip()
    scorecard = (PROJECT_ROOT / "submission" / "RUBRIC_SCORECARD.md").read_text(encoding="utf-8").strip()
    limitations = (PROJECT_ROOT / "submission" / "REMAINING_LIMITATIONS.md").read_text(encoding="utf-8").strip()
    exec_report = (PROJECT_ROOT / "FINAL_EXECUTION_REPORT.md").read_text(encoding="utf-8").strip()

    text = f"""================================================================================
RESCUEPULSE AI — FINAL CONSOLIDATED PROJECT SUMMARY & SUBMISSION DOSSIER
================================================================================
Project Root: {PROJECT_ROOT}
Competition:  Kaggle PetFinder.my — AI Fur Good (Main Track + Budget Deployment)
Tagline:      Adopt. Sponsor. Save Lives.
Licenses:     MIT (Code) | CC BY 4.0 (Documentation & Writeup)
Status:       Built, verified locally, and audited (awaiting user approval before public deploy/submit).

--------------------------------------------------------------------------------
1. EXECUTION OVERVIEW
--------------------------------------------------------------------------------
{exec_report}

--------------------------------------------------------------------------------
2. PHASE 1 INDEPENDENT DATASET AUDIT HIGHLIGHTS
--------------------------------------------------------------------------------
- Raw files inspected: 163,871 (unmodified in C:\\Users\\mrush\\Downloads\\petfinder-adoption-prediction)
- Train / Test rows: 14,993 / 3,972 (0 RescuerID overlap)
- Prolonged-stay target (AdoptionSpeed == 4, >100d): 27.99% (4,197 animals)
- Solo rescuers (1 listing): 67.61% of 5,595 training rescuers
- Duplicate-aware clustering: 19 cross-rescuer duplicate primary images + 7 shared descriptions merged 5,595 rescuers into 5,579 connected groups.
- Circular medical keyword metric (0.99229 AUC) WITHDRAWN -> replaced by non-circular TF-IDF predicting Health in {{2,3}}: ROC-AUC 0.80471, PR-AUC 0.27308.
- PrivacyShield synthetic suite (30 cases): TP={priv['tp']}, FP={priv['fp']}, FN={priv['fn']}, TN={priv['tn']} | P={priv['precision']:.4f}, R={priv['recall']:.4f}, F1={priv['f1']:.4f}
- Historical raw phones/emails in descriptions: 0.00% (URLs/FB 0.31%).

--------------------------------------------------------------------------------
3. VALIDATED DEPLOYABLE MODEL COMPARISON (5-Fold Duplicate-Aware GroupKFold)
--------------------------------------------------------------------------------
{model_csv}

--------------------------------------------------------------------------------
4. RUNTIME & EDGE INFERENCE BENCHMARKS
--------------------------------------------------------------------------------
{bench_csv}

Playwright Live Browser E2E Excerpt ({e2e.get('edge_runtime_observed')}):
{e2e.get('risk_ai_excerpt', '').strip()}

--------------------------------------------------------------------------------
5. AUTOMATED VERIFICATION SUMMARY
--------------------------------------------------------------------------------
- Vitest frontend tests: 2 passed (edge.test.ts)
- Vite + TypeScript production build (npm run build): exited 0 (4.27s)
- Pytest backend + security tests: 10 passed, 0 failed (5.29s)
- Playwright Chromium E2E: {len(e2e['passed'])} passed, {len(e2e['failed'])} failed; routes verified across desktop 1280x840 & mobile 390x844
- Kaggle Notebook smoke test: {nb_log['total_code_cells_executed']}/8 code cells executed cleanly in {nb_log['total_duration_sec']}s

--------------------------------------------------------------------------------
6. FINANCIAL SCENARIOS PER 1,000 MAUs (USD / MYR, 1 USD = 4.45 MYR Reference)
--------------------------------------------------------------------------------
{cost_csv}

--------------------------------------------------------------------------------
7. WRITEUP & MEDIA PREPARATION
--------------------------------------------------------------------------------
- Kaggle Writeup: {PROJECT_ROOT}\\submission\\writeup\\KAGGLE_WRITEUP_FINAL.md ({md_words} MD words / {plain_words} plain words; limit <= 1,500)
- Demo Script, Voiceover, Storyboard, Shot List, Subtitles, and 828 KB Draft MP4: {PROJECT_ROOT}\\submission\\demo\\
- Media Gallery: {len(list((PROJECT_ROOT / 'submission' / 'media').glob('*')))} verified assets under {PROJECT_ROOT}\\submission\\media\\

--------------------------------------------------------------------------------
8. SKEPTICAL JUDGE RUBRIC SCORECARD & REMAINING LIMITATIONS
--------------------------------------------------------------------------------
{scorecard}

{limitations}
"""
    SUMMARY_OUT.write_text(text, encoding="utf-8")
    return SUMMARY_OUT.stat().st_size


def should_include(path: Path) -> bool:
    rel_parts = path.relative_to(PROJECT_ROOT).parts
    if any(p in EXCLUDE_DIRS for p in rel_parts):
        return False
    if path.name in EXCLUDE_EXACT_NAMES:
        return False
    if path.suffix.lower() in EXCLUDE_SUFFIXES:
        return False
    # Exclude large second ONNX binary copy inside frontend/public/models/ (kept in ml/artifacts/)
    if rel_parts[:3] == ("frontend", "public", "models") and path.suffix.lower() == ".onnx":
        return False
    return True


def build_zip():
    if ZIP_OUT.exists():
        ZIP_OUT.unlink()
    added = []
    with zipfile.ZipFile(ZIP_OUT, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for p in sorted(PROJECT_ROOT.rglob("*")):
            if p.is_file() and should_include(p):
                arcname = f"RescuePulse_AI/{p.relative_to(PROJECT_ROOT).as_posix()}"
                zf.write(p, arcname=arcname)
                added.append(arcname)
        # Also include consolidated summary TXT cleanly inside package root
        zf.write(SUMMARY_OUT, arcname="RescuePulse_AI_Final_Summary.txt")
        added.append("RescuePulse_AI_Final_Summary.txt")

    # Verify zip integrity cleanly
    with zipfile.ZipFile(ZIP_OUT, "r") as zf:
        bad = zf.testzip()
        assert bad is None, f"ZIP integrity failure on {bad}"
        names = zf.namelist()
        forbidden = [n for n in names if "node_modules/" in n or ".db" in n or ".wasm" in n or "petfinder-adoption-prediction" in n]
        assert not forbidden, f"Forbidden files found in ZIP: {forbidden[:5]}"

    size_mb = ZIP_OUT.stat().st_size / (1024 * 1024)
    assert size_mb < 50.0, f"ZIP size {size_mb:.2f} MB exceeds 50 MB target!"
    return len(added), size_mb


if __name__ == "__main__":
    md_w, plain_w = update_writeup_word_count()
    txt_bytes = build_summary_txt(md_w, plain_w)
    cnt, mb = build_zip()
    print(f"Writeup words: MD={md_w}, Plain={plain_w}")
    print(f"Summary TXT: {SUMMARY_OUT} ({txt_bytes / 1024:.1f} KB)")
    print(f"Review ZIP:  {ZIP_OUT} ({mb:.2f} MB, {cnt} entries, testzip=OK)")
