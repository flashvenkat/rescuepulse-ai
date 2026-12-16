import hashlib
import json
import time
from pathlib import Path
from typing import Any, Dict

import cv2
import joblib
import numpy as np

from backend.app.config import ML_ARTIFACTS_DIR
from ml.features import (
    BROWSER_COLS,
    INJURY_CARE_RE,
    extract_browser50_vector,
    profile_improvement_tips,
)

STATE_NAMES = {
    41336: "Johor",
    41325: "Kedah",
    41367: "Kelantan",
    41401: "Kuala Lumpur",
    41415: "Labuan",
    41324: "Melaka",
    41332: "Negeri Sembilan",
    41335: "Pahang",
    41330: "Perak",
    41380: "Perlis",
    41327: "Pulau Pinang",
    41345: "Sabah",
    41342: "Sarawak",
    41326: "Selangor",
    41361: "Terengganu",
}


class RescueMLService:
    """
    Production inference service powered by the nested-CV winning lightweight model:
    LightGBM Classifier (Browser-50 computable features) + Inner-OOF Isotonic Calibrator.
    Uses identical 50 features and identical trained tree splits as frontend/src/lib/edgeMl.ts.
    """

    def __init__(self, artifacts_dir: Path = ML_ARTIFACTS_DIR):
        self.artifacts_dir = artifacts_dir
        self.loaded = False
        self.lgb_model = None
        self.iso_cal = None
        self.tfidf = None
        self.inj_lr = None
        self.resc_if = None
        self.training_summary: Dict[str, Any] = {}
        self.edge_json: Dict[str, Any] = {}
        self._load()

    def _load(self):
        lgb_p = self.artifacts_dir / "lightgbm_browser50.joblib"
        if not lgb_p.exists():
            return
        self.lgb_model = joblib.load(lgb_p)
        self.iso_cal = joblib.load(self.artifacts_dir / "isotonic_calibrator_lgb50.joblib")
        self.tfidf = joblib.load(self.artifacts_dir / "tfidf_vectorizer.joblib")
        self.inj_lr = joblib.load(self.artifacts_dir / "injury_tfidf_lr.joblib")
        self.resc_if = joblib.load(self.artifacts_dir / "rescuer_isolation_forest.joblib")
        sum_p = self.artifacts_dir / "training_summary.json"
        if sum_p.exists():
            self.training_summary = json.loads(sum_p.read_text(encoding="utf-8"))
        edge_p = self.artifacts_dir / "rescue_risk_browser_lgbm.json"
        if edge_p.exists():
            self.edge_json = json.loads(edge_p.read_text(encoding="utf-8"))
        self.loaded = True

    def assess_risk(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        if not self.loaded:
            raise RuntimeError("ML artifacts are not loaded.")

        t0 = time.perf_counter()
        vec50, warnings = extract_browser50_vector(payload)
        raw_prob = float(self.lgb_model.predict_proba(vec50)[0, 1])
        prob = float(np.clip(self.iso_cal.predict([raw_prob])[0], 0.01, 0.92))
        latency_ms = round((time.perf_counter() - t0) * 1000.0, 3)

        # Uncertainty margin widens when inputs are missing or outside Klang Valley
        half_width = 0.08
        if not payload.get("photo_quality") and float(payload.get("photo_amt", 0)) == 0:
            half_width += 0.05
        if len(str(payload.get("description") or "").strip()) < 20:
            half_width += 0.04
        if int(payload.get("state_id", 41326)) not in (41326, 41401):
            half_width += 0.03
        ci_low = round(max(0.01, prob - half_width), 4)
        ci_high = round(min(0.95, prob + half_width), 4)

        if prob >= 0.55:
            band = "High Priority"
        elif prob >= 0.38:
            band = "Elevated"
        elif prob >= 0.22:
            band = "Moderate"
        else:
            band = "Low"

        # Perturbation-based interpretable local drivers across key Browser-50 features
        idx_lookup = {c: i for i, c in enumerate(BROWSER_COLS)}
        key_indices = [
            ("Age (months)", idx_lookup["Age"], 3.0),
            ("Mixed / Breed ID", idx_lookup["Breed1"], 266.0),
            ("Vaccinated Status", idx_lookup["Vaccinated"], 1.0),
            ("Sterilized Status", idx_lookup["Sterilized"], 2.0),
            ("Health Status", idx_lookup["Health"], 1.0),
            ("Quantity (Litter Size)", idx_lookup["Quantity"], 1.0),
            ("Photo Count", idx_lookup["PhotoAmt"], 4.0),
            ("Description Presence", idx_lookup["has_desc"], 1.0),
            ("Photo Sharpness / Quality", idx_lookup["has_photo"], 1.0),
        ]
        drivers = []
        for label, idx, neutral_val in key_indices:
            alt = vec50.copy()
            if alt[0, idx] != neutral_val:
                alt[0, idx] = neutral_val
                if label == "Age (months)":
                    alt[0, idx_lookup["log_age"]] = float(np.log1p(neutral_val))
                alt_raw = float(self.lgb_model.predict_proba(alt)[0, 1])
                alt_prob = float(np.clip(self.iso_cal.predict([alt_raw])[0], 0.01, 0.92))
                delta = round(prob - alt_prob, 4)
                if abs(delta) >= 0.005:
                    drivers.append({"factor": label, "impact_on_risk": delta, "direction": "increases_risk" if delta > 0 else "reduces_risk"})
        drivers.sort(key=lambda d: abs(d["impact_on_risk"]), reverse=True)

        desc = str(payload.get("description") or "").strip()
        injury_prob = 0.0
        injury_cue = False
        if desc:
            Z = self.tfidf.transform([desc])
            injury_prob = round(float(self.inj_lr.predict_proba(Z)[0, 1]), 4)
            injury_cue = bool(INJURY_CARE_RE.search(desc))

        return {
            "model_used": "LightGBM Browser-50 + Nested Isotonic Calibrator (Server CPU)",
            "prolonged_stay_prob": round(prob, 4),
            "raw_model_score": round(raw_prob, 4),
            "uncertainty_interval": [ci_low, ci_high],
            "risk_band": band,
            "top_contributing_factors": drivers[:6],
            "missing_data_warnings": warnings,
            "profile_improvement_tips": profile_improvement_tips(payload, prob),
            "injury_text_indicator": {"tfidf_injury_prob": injury_prob, "explicit_injury_keywords": injury_cue},
            "server_inference_ms": latency_ms,
            "limitation_notice": (
                "Estimates prolonged adoption stay (>100 days in historical data) to prioritize supportive Virtual Foster visibility. "
                "Uses 50 verified browser/server features (0.7631 OOF ROC-AUC, 0.0054 ECE). "
                "Does NOT predict donation conversion, medical urgency, or animal worth, and NEVER hides any listing."
            ),
        }

    def analyze_photo_bytes(self, raw_bytes: bytes) -> Dict[str, Any]:
        arr = np.frombuffer(raw_bytes, dtype=np.uint8)
        img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError("Unable to decode image.")
        h, w = img.shape[:2]
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

        brightness_mean = float(gray.mean())
        contrast_std = float(gray.std())
        laplacian_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
        saturation_mean = float(hsv[:, :, 1].mean())

        b, g, r = cv2.split(img.astype(np.float32))
        rg = np.abs(r - g)
        yb = np.abs(0.5 * (r + g) - b)
        colorfulness = float(np.sqrt(rg.std() ** 2 + yb.std() ** 2) + 0.3 * np.sqrt(rg.mean() ** 2 + yb.mean() ** 2))
        edges = cv2.Canny(gray, 100, 200)
        edge_density = float((edges > 0).mean())

        ch0, ch1 = int(h * 0.25), int(h * 0.75)
        cw0, cw1 = int(w * 0.25), int(w * 0.75)
        center = gray[ch0:ch1, cw0:cw1]
        center_lap = float(cv2.Laplacian(center, cv2.CV_64F).var()) if center.size > 0 else laplacian_var
        center_focus_ratio = round(center_lap / (laplacian_var + 1e-6), 4)

        small = cv2.resize(gray, (9, 8), interpolation=cv2.INTER_AREA)
        diff = small[:, 1:] > small[:, :-1]
        dhash_hex = f"{int(''.join('1' if bit else '0' for bit in diff.flatten()), 2):016x}"
        sha = hashlib.sha256(raw_bytes).hexdigest()

        issues = []
        if w < 300 or h < 300:
            issues.append("Low resolution (<300px on a side)")
        if laplacian_var < 100:
            issues.append("Possible motion blur (Laplacian variance < 100)")
        if brightness_mean < 60:
            issues.append("Underexposed / dark photo (mean brightness < 60)")
        elif brightness_mean > 205:
            issues.append("Overexposed / washed-out highlights")
        if center_focus_ratio < 0.9:
            issues.append("Cluttered background relative to center subject")

        return {
            "width": int(w),
            "height": int(h),
            "aspect_ratio": round(w / max(h, 1), 4),
            "brightness_mean": round(brightness_mean, 2),
            "contrast_std": round(contrast_std, 2),
            "laplacian_var": round(laplacian_var, 2),
            "saturation_mean": round(saturation_mean, 2),
            "colorfulness": round(colorfulness, 2),
            "edge_density": round(edge_density, 5),
            "center_focus_ratio": center_focus_ratio,
            "sha256": sha,
            "dhash": dhash_hex,
            "issues": issues,
            "passes_basic_clarity": len(issues) == 0,
        }

    def score_rescuer_pattern(self, listings_cnt: int, mean_fee: float, mean_photo: float, mean_desc_len: float, pct_free: float, pct_mixed: float) -> Dict[str, Any]:
        if not self.loaded or self.resc_if is None:
            return {"suspicious_pattern_indicator": False, "anomaly_score": 0.0, "notice": "Model unavailable"}
        vec = np.array([[listings_cnt, mean_fee, mean_photo, mean_desc_len, pct_free, pct_mixed]], dtype=np.float64)
        pred = int(self.resc_if.predict(vec)[0])
        score = float(self.resc_if.decision_function(vec)[0])
        return {
            "suspicious_pattern_indicator": pred == -1,
            "anomaly_score": round(score, 4),
            "notice": "Unsupervised IsolationForest statistical pattern indicator ONLY — NOT proof of fraud. Routed to human review.",
        }
