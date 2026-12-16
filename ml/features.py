import hashlib
import math
import re
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

# Canonical 75 deployable zero-cost features (NO 2019 Google Vision/NLP API dependencies!)
TABULAR_COLS = [
    "Type", "Age", "log_age", "Breed1", "Breed2", "Gender",
    "Color1", "Color2", "Color3", "n_colors", "MaturitySize", "FurLength",
    "Vaccinated", "Dewormed", "Sterilized", "Health", "Quantity",
    "Fee", "log_fee", "is_free", "State", "VideoAmt", "PhotoAmt",
    "has_name", "is_mixed_breed",
]

NLP_DIRECT_COLS = [
    "has_desc", "desc_char_len", "desc_word_cnt", "desc_sent_cnt", "desc_avg_word_len",
    "desc_excl_cnt", "desc_upper_ratio", "flesch_proxy", "kw_injury",
    "kw_adoption", "kw_urgency", "kw_malay", "has_non_ascii", "has_cjk",
]

CV_IMAGE_COLS = [
    "has_photo", "mean_width", "mean_height", "prim_aspect_ratio",
    "brightness_mean", "contrast_std", "laplacian_var", "saturation_mean",
    "colorfulness", "edge_density", "center_focus_ratio",
]

SVD_COLS = [f"tfidf_svd_{i}" for i in range(25)]

BROWSER_COLS = TABULAR_COLS + NLP_DIRECT_COLS + CV_IMAGE_COLS  # 50 100% browser-computable features
ALL_DEPLOYABLE_COLS = BROWSER_COLS + SVD_COLS  # 75 features (browser 50 + fold-safe TF-IDF SVD 25)

# Non-circular injury / acute vet-need keywords (strictly excludes "healthy"!)
INJURY_CARE_RE = re.compile(
    r"\b(?:injur|wound|broken|fractur|amput|blind|limp|parvo|fip|mange|fungus|"
    r"ulcer|bleed|tumor|cancer|infection|surgery|operated|hospital|paralys|"
    r"sick|illness|diarrhea|fever|abscess)\w*",
    re.I,
)
ADOPTION_RE = re.compile(
    r"\b(?:adopt|home|foster|rescue|abandoned|stray|shelter|loving|friendly|"
    r"playful|manja|toilet|litter|trained|indoor)\w*",
    re.I,
)
URGENCY_RE = re.compile(
    r"\b(?:urgent|asap|immediately|emergency|help|please|deadline|euthan|kicked out|relocat)\w*",
    re.I,
)
MALAY_RE = re.compile(
    r"\b(?:kucing|anjing|anak|comel|manja|vaksin|mandul|tolong|saya|boleh|umur|betina|jantan|untuk|cari|tuan)\b",
    re.I,
)


def _simple_flesch(text: str) -> float:
    words = re.findall(r"[A-Za-z]+", text)
    if len(words) < 5:
        return -1.0
    sents = max(1, len(re.findall(r"[.!?]+", text)))
    syllables = sum(max(1, len(re.findall(r"[aeiouyAEIOUY]+", w))) for w in words)
    return float(206.835 - 1.015 * (len(words) / sents) - 84.6 * (syllables / len(words)))


def extract_direct_text_features(description: str) -> Dict[str, float]:
    s = (description or "").strip()
    if not s:
        return {c: 0.0 for c in NLP_DIRECT_COLS} | {"flesch_proxy": -1.0}
    char_len = float(len(s))
    words = s.split()
    word_cnt = float(len(words))
    sent_cnt = float(len(re.findall(r"[.!?]+", s)) + 1)
    avg_w = char_len / max(word_cnt, 1.0)
    excl_cnt = float(s.count("!"))
    upper_ratio = sum(1 for ch in s if ch.isupper()) / max(char_len, 1.0)
    return {
        "has_desc": 1.0,
        "desc_char_len": char_len,
        "desc_word_cnt": word_cnt,
        "desc_sent_cnt": sent_cnt,
        "desc_avg_word_len": float(avg_w),
        "desc_excl_cnt": excl_cnt,
        "desc_upper_ratio": float(upper_ratio),
        "flesch_proxy": _simple_flesch(s),
        "kw_injury": 1.0 if INJURY_CARE_RE.search(s) else 0.0,
        "kw_adoption": 1.0 if ADOPTION_RE.search(s) else 0.0,
        "kw_urgency": 1.0 if URGENCY_RE.search(s) else 0.0,
        "kw_malay": 1.0 if MALAY_RE.search(s) else 0.0,
        "has_non_ascii": 1.0 if any(ord(ch) > 127 for ch in s) else 0.0,
        "has_cjk": 1.0 if any("\u4e00" <= ch <= "\u9fff" for ch in s) else 0.0,
    }


def extract_browser50_vector(payload: Dict[str, Any]) -> Tuple[np.ndarray, List[str]]:
    """
    Build the canonical 50-feature vector (25 tabular + 14 direct NLP + 11 CV photo).
    Implemented identically in frontend/src/lib/edgeMl.ts for bit-exact browser/server parity.
    """
    vec75, warnings = build_single_feature_vector(payload, tfidf_vectorizer=None, svd_model=None)
    return vec75[:, :50].copy(), warnings


def build_single_feature_vector(
    payload: Dict[str, Any],
    tfidf_vectorizer: Any = None,
    svd_model: Any = None,
) -> Tuple[np.ndarray, List[str]]:
    """
    Build the canonical 75-feature vector for fresh live inference.
    Returns (feature_vector_1x75_float32, missing_data_warnings).
    """
    warnings: List[str] = []
    name = str(payload.get("name") or "").strip()
    has_name = 0.0 if (not name or any(k in name.lower() for k in ("no name", "unnamed", "unknown"))) else 1.0
    if has_name == 0.0:
        warnings.append("Missing or placeholder pet name (named profiles build stronger donor connection).")

    age = float(max(0.0, min(300.0, float(payload.get("age_months", 6)))))
    breed1 = float(payload.get("breed1", 307))
    breed2 = float(payload.get("breed2", 0))
    c1 = float(payload.get("color1", 1))
    c2 = float(payload.get("color2", 0))
    c3 = float(payload.get("color3", 0))
    fee = float(max(0.0, float(payload.get("fee", 0))))
    photo_amt = float(max(0.0, float(payload.get("photo_amt", 0))))

    vacc = float(payload.get("vaccinated", 3))
    deworm = float(payload.get("dewormed", 3))
    steril = float(payload.get("sterilized", 3))
    if vacc == 3 or deworm == 3 or steril == 3:
        warnings.append("One or more medical fields are marked 'Not Sure' (update after vet check to boost donor trust).")

    tab_map = {
        "Type": float(payload.get("species", 1)),
        "Age": age,
        "log_age": math.log1p(age),
        "Breed1": breed1,
        "Breed2": breed2,
        "Gender": float(payload.get("gender", 1)),
        "Color1": c1,
        "Color2": c2,
        "Color3": c3,
        "n_colors": float((c1 > 0) + (c2 > 0) + (c3 > 0)),
        "MaturitySize": float(payload.get("maturity_size", 2)),
        "FurLength": float(payload.get("fur_length", 1)),
        "Vaccinated": vacc,
        "Dewormed": deworm,
        "Sterilized": steril,
        "Health": float(payload.get("health", 1)),
        "Quantity": float(max(1.0, float(payload.get("quantity", 1)))),
        "Fee": fee,
        "log_fee": math.log1p(fee),
        "is_free": 1.0 if fee == 0.0 else 0.0,
        "State": float(payload.get("state_id", 41326)),
        "VideoAmt": float(max(0.0, float(payload.get("video_amt", 0)))),
        "PhotoAmt": photo_amt,
        "has_name": has_name,
        "is_mixed_breed": 1.0 if (breed1 == 307 or breed2 > 0) else 0.0,
    }

    desc = str(payload.get("description") or "").strip()
    if len(desc) < 20:
        warnings.append("Description is missing or very short (<20 chars); adding rescue story & temperament improves clarity.")
    nlp_map = extract_direct_text_features(desc)

    img_q = payload.get("photo_quality") or {}
    has_photo = 1.0 if (photo_amt > 0 or bool(img_q)) else 0.0
    if not has_photo:
        warnings.append("No photograph metrics supplied; visual quality signals defaulted to missing (-1), widening uncertainty.")
    cv_map = {
        "has_photo": has_photo,
        "mean_width": float(img_q.get("width", -1.0)) if img_q else -1.0,
        "mean_height": float(img_q.get("height", -1.0)) if img_q else -1.0,
        "prim_aspect_ratio": float(img_q.get("aspect_ratio", -1.0)) if img_q else -1.0,
        "brightness_mean": float(img_q.get("brightness_mean", -1.0)) if img_q else -1.0,
        "contrast_std": float(img_q.get("contrast_std", -1.0)) if img_q else -1.0,
        "laplacian_var": float(img_q.get("laplacian_var", -1.0)) if img_q else -1.0,
        "saturation_mean": float(img_q.get("saturation_mean", -1.0)) if img_q else -1.0,
        "colorfulness": float(img_q.get("colorfulness", -1.0)) if img_q else -1.0,
        "edge_density": float(img_q.get("edge_density", -1.0)) if img_q else -1.0,
        "center_focus_ratio": float(img_q.get("center_focus_ratio", -1.0)) if img_q else -1.0,
    }

    if img_q:
        if float(img_q.get("brightness_mean", 120)) < 65:
            warnings.append("Primary photo appears underexposed/dark; consider PawStudio brightness boost.")
        if float(img_q.get("laplacian_var", 500)) < 100:
            warnings.append("Primary photo sharpness is low (Laplacian variance < 100); upload a clearer portrait if available.")
        if float(img_q.get("center_focus_ratio", 1.1)) < 0.9:
            warnings.append("Background edges overpower center subject; crop closer around the animal's face.")

    if float(payload.get("state_id", 41326)) not in (41326, 41401):
        warnings.append("Non-Klang Valley region: historical calibration error is slightly higher (ECE ~0.0254 vs 0.0069).")

    svd_vals = np.zeros(25, dtype=np.float32)
    if tfidf_vectorizer is not None and svd_model is not None and desc:
        Z = tfidf_vectorizer.transform([desc])
        svd_vals = svd_model.transform(Z).ravel().astype(np.float32)

    base_vals = [tab_map[c] for c in TABULAR_COLS] + [nlp_map[c] for c in NLP_DIRECT_COLS] + [cv_map[c] for c in CV_IMAGE_COLS]
    vec = np.array(base_vals + svd_vals.tolist(), dtype=np.float32).reshape(1, -1)
    return vec, warnings


def profile_improvement_tips(payload: Dict[str, Any], risk_prob: float) -> List[str]:
    tips: List[str] = []
    if not str(payload.get("name") or "").strip():
        tips.append("Add a clear, memorable pet name (unnamed profiles convert poorly in discovery feeds).")
    if float(payload.get("photo_amt", 0)) < 3:
        tips.append("Upload 3–5 bright, front-facing photos showing personality and outdoor/indoor comfort.")
    desc = str(payload.get("description") or "").strip()
    if len(desc) < 120:
        tips.append("Expand description to 45–100 words covering temperament, litter/leash habits, and rescue background.")
    if int(payload.get("vaccinated", 3)) == 3 or int(payload.get("sterilized", 3)) == 3:
        tips.append("Confirm vaccination & sterilization status (or fund them via a RM35/RM80 Virtual Foster milestone).")
    img_q = payload.get("photo_quality") or {}
    if img_q and float(img_q.get("center_focus_ratio", 1.2)) < 1.0:
        tips.append("Use PawStudio smart crop to center the animal and reduce cage/background clutter.")
    if risk_prob >= 0.40:
        tips.append("High prolonged-stay risk detected: enable a Virtual Foster monthly sponsorship goal (RM25/mo) immediately.")
    if not tips:
        tips.append("Profile completeness is strong; enable a Virtual Foster milestone card to sustain monthly care.")
    return tips
