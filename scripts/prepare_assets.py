import json
import shutil
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ML_ARTIFACTS = PROJECT_ROOT / "ml" / "artifacts"
FE_MODELS = PROJECT_ROOT / "frontend" / "public" / "models"

REQUIRED_BROWSER_MODELS = [
    "rescue_risk_browser_lgbm.json",
    "rescue_risk_lr50_fallback.json",
]

REQUIRED_SERVER_ARTIFACTS = [
    "lightgbm_browser50.joblib",
    "isotonic_calibrator_lgb50.joblib",
    "tfidf_vectorizer.joblib",
    "injury_tfidf_lr.joblib",
    "rescuer_isolation_forest.joblib",
    "training_summary.json",
    "rescue_risk_browser_lgbm.json",
    "rescue_risk_browser50_catboost.onnx",
]


def prepare_frontend_models() -> None:
    FE_MODELS.mkdir(parents=True, exist_ok=True)
    for fname in REQUIRED_BROWSER_MODELS:
        src = ML_ARTIFACTS / fname
        if not src.exists():
            raise FileNotFoundError(f"Missing ML browser artifact: {src}. Run `python -m ml.train_pipeline` first.")
        dst = FE_MODELS / fname
        shutil.copy2(src, dst)
        data = json.loads(dst.read_text(encoding="utf-8"))
        assert len(data) > 0
        print(f"Synced browser model -> {dst} ({dst.stat().st_size / 1024:.1f} KB)")


def verify_server_artifacts() -> None:
    for fname in REQUIRED_SERVER_ARTIFACTS:
        p = ML_ARTIFACTS / fname
        if not p.exists():
            raise FileNotFoundError(f"Missing server ML artifact: {p}")
    print(f"Verified all {len(REQUIRED_SERVER_ARTIFACTS)} server ML artifacts in {ML_ARTIFACTS}")


if __name__ == "__main__":
    frontend_only = "--frontend-only" in sys.argv
    prepare_frontend_models()
    if not frontend_only:
        verify_server_artifacts()
