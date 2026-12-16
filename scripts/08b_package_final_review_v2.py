import json
import re
import zipfile
from pathlib import Path

PROJECT_ROOT = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI")
SUMMARY_V2_OUT = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI_Final_Summary_V2.txt")
ZIP_V2_OUT = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI_Final_Review_V2.zip")
ZIP_V1_PATH = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI_Final_Review.zip")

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
    e2e = json.loads((PROJECT_ROOT / "tests" / "e2e_report.json").read_text(encoding="utf-8"))
    nb_log = json.loads((PROJECT_ROOT / "notebooks" / "notebook_smoke_test.json").read_text(encoding="utf-8"))
    priv = json.loads((PROJECT_ROOT / "research_audit" / "privacy_shield_synthetic_eval.json").read_text(encoding="utf-8"))
    net = json.loads((PROJECT_ROOT / "tests" / "accessibility_and_network_report.json").read_text(encoding="utf-8"))
    parity = json.loads((PROJECT_ROOT / "tests" / "parity_120_cases_report.json").read_text(encoding="utf-8"))
    clean_bld = json.loads((PROJECT_ROOT / "tests" / "clean_build_report.json").read_text(encoding="utf-8"))
    docker_rep = json.loads((PROJECT_ROOT / "tests" / "docker_build_report.json").read_text(encoding="utf-8"))
    vid_rep = json.loads((PROJECT_ROOT / "tests" / "video_validation_report.json").read_text(encoding="utf-8"))

    model_ci_csv = (PROJECT_ROOT / "docs" / "MODEL_COMPARISON_WITH_CI.csv").read_text(encoding="utf-8").strip()
    model_v1_csv = (PROJECT_ROOT / "docs" / "MODEL_COMPARISON_V1_BEFORE_FIX.csv").read_text(encoding="utf-8").strip()
    bench_csv = (PROJECT_ROOT / "docs" / "INFERENCE_BENCHMARKS.csv").read_text(encoding="utf-8").strip()
    subgroup_csv = (PROJECT_ROOT / "docs" / "SUBGROUP_METRICS_V2.csv").read_text(encoding="utf-8").strip()
    ablation_csv = (PROJECT_ROOT / "docs" / "MISSING_INPUT_ROBUSTNESS.csv").read_text(encoding="utf-8").strip()
    cost_csv = (PROJECT_ROOT / "financial" / "COST_BENCHMARKS.csv").read_text(encoding="utf-8").strip()
    scorecard = (PROJECT_ROOT / "submission" / "RUBRIC_SCORECARD.md").read_text(encoding="utf-8").strip()
    limitations = (PROJECT_ROOT / "submission" / "REMAINING_LIMITATIONS.md").read_text(encoding="utf-8").strip()
    exec_report = (PROJECT_ROOT / "FINAL_EXECUTION_REPORT.md").read_text(encoding="utf-8").strip()

    desk = net["network_transfers"]["desktop_broadband"]
    mob = net["network_transfers"]["low_end_mobile_3g"]
    walkthrough_kb = (PROJECT_ROOT / "submission" / "demo" / "RescuePulse_AI_Demo_Walkthrough.mp4").stat().st_size / 1024.0

    text = f"""================================================================================
RESCUEPULSE AI — FINAL V2 AUDITED PROJECT SUMMARY & SUBMISSION DOSSIER
================================================================================
Project Root: {PROJECT_ROOT}
GitHub Repo:  https://github.com/flashvenkat/rescuepulse-ai
Kaggle Cloud: https://www.kaggle.com/code/rushendrasagar/rescuepulse-ai-v2-leak-free
Competition:  Kaggle PetFinder.my — AI Fur Good (Main Track + Budget Deployment)
Tagline:      Adopt. Sponsor. Save Lives.
Licenses:     MIT (Code) | CC BY 4.0 (Documentation & Writeup)
Status:       V2 Audited, Docker-Verified, GitHub-Published & Packaged (competition submit held pending approval).

--------------------------------------------------------------------------------
1. V2 EXECUTION OVERVIEW
--------------------------------------------------------------------------------
{exec_report}

--------------------------------------------------------------------------------
2. HISTORICAL DATASET & PRIVACY AUDIT HIGHLIGHTS
--------------------------------------------------------------------------------
- Raw files inspected: 163,871 (unmodified in C:\\Users\\mrush\\Downloads\\petfinder-adoption-prediction)
- Train / Test rows: 14,993 / 3,972 (0 RescuerID overlap)
- Prolonged-stay target (AdoptionSpeed == 4, >100d): 27.99% (4,197 animals)
- Solo rescuers (1 listing): 67.61% of 5,595 training rescuers
- Duplicate-aware clustering: 19 shared primary images + 7 shared descriptions merged 5,595 rescuers into 5,579 connected groups.
- Circular medical keyword metric (0.99229 AUC) WITHDRAWN -> non-circular TF-IDF Health in {{2,3}}: ROC-AUC 0.80471, PR-AUC 0.27308.
- PrivacyShield synthetic suite (30 cases): TP={priv['tp']}, FP={priv['fp']}, FN={priv['fn']}, TN={priv['tn']} | P={priv['precision']:.4f}, R={priv['recall']:.4f}, F1={priv['f1']:.4f}

--------------------------------------------------------------------------------
3. BEFORE-AND-AFTER MODEL COMPARISON (V1 LEAKY vs V2 5x3 NESTED GROUPKFOLD)
--------------------------------------------------------------------------------
[V1 Retired Reference (docs/MODEL_COMPARISON_V1_BEFORE_FIX.csv)]
{model_v1_csv}

[V2 Leak-Free Nested Cross-Validation With 500-Resample Cluster 95% CIs (docs/MODEL_COMPARISON_WITH_CI.csv)]
{model_ci_csv}

[V2 Subgroup Metrics — LightGBM Browser-50 + Nested Isotonic]
{subgroup_csv}

[V2 Held-Out Fold 4 Missing-Input Ablation]
{ablation_csv}

--------------------------------------------------------------------------------
4. SERVER/BROWSER PARITY, RUNTIME SPEED & WIRE FOOTPRINT
--------------------------------------------------------------------------------
{bench_csv}

- 120-Case Parity Suite: {parity['exact_match_count_1e4']}/{parity['n_cases']} cases exact, max_abs_diff={parity['max_abs_diff']}, mean_abs_diff={parity['mean_abs_diff']}
- Desktop Landing (/): {desk['landing_total_transfer_kb']} KB transfer, {desk['landing_ml_or_wasm_kb']} KB ML/WASM, {desk['landing_load_ms']} ms load
- Desktop /risk-ai nav+infer: {desk['risk_ai_incremental_transfer_kb']} KB incremental ({desk['risk_ai_model_transfer_kb']} KB gz model), {desk['risk_ai_nav_plus_infer_ms']} ms
- Emulated 3G Landing (/): {mob['landing_load_ms']} ms | /risk-ai nav+infer: {mob['risk_ai_nav_plus_infer_ms']} ms

Playwright Live Chromium E2E Excerpt ({e2e.get('edge_runtime_observed')}):
{e2e.get('risk_ai_excerpt', '').strip()}

--------------------------------------------------------------------------------
5. V2 AUTOMATED TESTING, ACCESSIBILITY & CLEAN-BUILD RESULTS
--------------------------------------------------------------------------------
- Frontend Vitest: 3 passed, 0 failed (3.03s)
- Frontend TypeScript + Vite build: Clean exit 0 (4.13s)
- Backend + Security + Concurrency + Parity Pytest: 14 passed, 0 failed (12.11s)
- Playwright Chromium E2E: {len(e2e['passed'])} passed, {len(e2e['failed'])} failed (incl. mobile 390x844 & HTTP 409 lock)
- Automated axe-core WCAG 2.1 AA audit: {net['total_axe_violations']} violations across {len(net['route_audits'])} routes
- Clean-Checkout Verification: {clean_bld['clean_checkout_status']} in {clean_bld['prepare_npm_ci_vite_sec']}s (frontend_models_synced={clean_bld['frontend_models_synced']}, fresh_inference_verified={clean_bld['fresh_inference_verified']})
- Docker Container Verification: Server {docker_rep['docker_server_version']}, image {docker_rep['image_tag']} ({docker_rep['image_size_mb']} MB), health={docker_rep['health_status']['status']}, /api/v1/ml/assess-risk prob={docker_rep['risk_assess_prob']} ({docker_rep['risk_server_ms']} ms), prod weak-secret exit={docker_rep['prod_weak_secret_exit_code']}
- Portable Kaggle Notebook Smoke Test: {nb_log['total_code_cells_executed']}/5 cells passed in {nb_log['total_duration_sec']}s (cloud run pushed to rushendrasagar/rescuepulse-ai-v2-leak-free)
- Volunteer Pilot Kit Status: NO_PARTICIPANTS_YET (n=0, ready under docs/pilot/)

--------------------------------------------------------------------------------
6. AUDITED FINANCIAL SCENARIOS PER 1,000 MAUs (1 USD = 4.45 MYR; Keepsake = RM0.00)
--------------------------------------------------------------------------------
{cost_csv}

--------------------------------------------------------------------------------
7. WRITEUP, LIVE DEMO RECORDING & MEDIA GALLERY
--------------------------------------------------------------------------------
- Kaggle Writeup: {PROJECT_ROOT}\\submission\\writeup\\KAGGLE_WRITEUP_FINAL.md ({md_words} MD words / {plain_words} plain words; limit <= 1,500)
- Live Walkthrough Video: {PROJECT_ROOT}\\submission\\demo\\RescuePulse_AI_Demo_Walkthrough.mp4 ({walkthrough_kb:.1f} KB, {vid_rep['duration_sec']}s, H.264+AAC narrated)
- Media Gallery: {len(list((PROJECT_ROOT / 'submission' / 'media').glob('*.png')))} PNGs + 1 MANIFEST under {PROJECT_ROOT}\\submission\\media\\

--------------------------------------------------------------------------------
8. SKEPTICAL JUDGE SCORECARD & REMAINING BLOCKERS
--------------------------------------------------------------------------------
{scorecard}

{limitations}
"""
    SUMMARY_V2_OUT.write_text(text, encoding="utf-8")
    return SUMMARY_V2_OUT.stat().st_size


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
    if ZIP_V2_OUT.exists():
        ZIP_V2_OUT.unlink()
    added = []
    with zipfile.ZipFile(ZIP_V2_OUT, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for p in sorted(PROJECT_ROOT.rglob("*")):
            if p.is_file() and should_include(p):
                arcname = f"RescuePulse_AI/{p.relative_to(PROJECT_ROOT).as_posix()}"
                zf.write(p, arcname=arcname)
                added.append(arcname)
        zf.write(SUMMARY_V2_OUT, arcname="RescuePulse_AI_Final_Summary_V2.txt")
        added.append("RescuePulse_AI_Final_Summary_V2.txt")

    with zipfile.ZipFile(ZIP_V2_OUT, "r") as zf:
        bad = zf.testzip()
        assert bad is None, f"V2 ZIP integrity failure on {bad}"
        names = zf.namelist()
        forbidden = [n for n in names if "node_modules/" in n or ".db" in n or ".wasm" in n or "petfinder-adoption-prediction" in n]
        assert not forbidden, f"Forbidden files found in V2 ZIP: {forbidden[:5]}"
        required_models = [
            "RescuePulse_AI/frontend/public/models/rescue_risk_browser_lgbm.json",
            "RescuePulse_AI/frontend/public/models/rescue_risk_lr50_fallback.json",
        ]
        for rm in required_models:
            assert rm in names, f"Missing required browser asset in V2 ZIP: {rm}"

    size_mb = ZIP_V2_OUT.stat().st_size / (1024 * 1024)
    assert size_mb < 50.0, f"V2 ZIP size {size_mb:.2f} MB exceeds 50 MB target!"
    assert ZIP_V1_PATH.exists(), "Original V1 Review ZIP missing — must never overwrite or delete!"
    return len(added), size_mb


if __name__ == "__main__":
    md_w, plain_w = update_writeup_word_count()
    txt_bytes = build_summary_txt(md_w, plain_w)
    cnt, mb = build_zip()
    v1_mb = ZIP_V1_PATH.stat().st_size / (1024 * 1024)
    print(f"Writeup words: MD={md_w}, Plain={plain_w} (limit 1500)")
    print(f"Summary TXT V2: {SUMMARY_V2_OUT} ({txt_bytes / 1024:.1f} KB)")
    print(f"Review ZIP V2:  {ZIP_V2_OUT} ({mb:.2f} MB, {cnt} entries, testzip=OK)")
    print(f"Original V1 preserved: {ZIP_V1_PATH} ({v1_mb:.2f} MB)")
