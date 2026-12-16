import hashlib
import json
import os
import re
from collections import Counter, defaultdict
from pathlib import Path

import catboost as cb
import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.calibration import calibration_curve
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    brier_score_loss,
    cohen_kappa_score,
    confusion_matrix,
    f1_score,
    mean_absolute_error,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import GroupKFold

DATASET_ROOT = Path(r"C:\Users\mrush\Downloads\petfinder-adoption-prediction")
PRIOR_RESEARCH = Path(r"C:\Users\mrush\Downloads\PetFinder_AI_Fur_Good_Research")
PROJECT_ROOT = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI")
AUDIT_DIR = PROJECT_ROOT / "research_audit"
AUDIT_DIR.mkdir(parents=True, exist_ok=True)


class UnionFind:
    def __init__(self, n):
        self.parent = list(range(n))

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[rb] = ra


def expected_calibration_error(y_true, probs, n_bins=10):
    bins = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    n = len(y_true)
    bin_rows = []
    for i in range(n_bins):
        if i < n_bins - 1:
            mask = (probs >= bins[i]) & (probs < bins[i + 1])
        else:
            mask = (probs >= bins[i]) & (probs <= bins[i + 1])
        cnt = int(mask.sum())
        if cnt > 0:
            acc = float(y_true[mask].mean())
            conf = float(probs[mask].mean())
            ece += (cnt / n) * abs(acc - conf)
            bin_rows.append({"bin": i, "low": round(bins[i], 2), "high": round(bins[i+1], 2), "count": cnt, "obs_rate": round(acc, 4), "mean_pred": round(conf, 4)})
    return round(float(ece), 5), bin_rows


def bootstrap_ci(y_true, probs, metric_fn, n_boot=500, seed=42):
    rng = np.random.default_rng(seed)
    vals = []
    n = len(y_true)
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        if len(np.unique(y_true[idx])) < 2:
            continue
        vals.append(metric_fn(y_true[idx], probs[idx]))
    lo, hi = np.percentile(vals, [2.5, 97.5])
    return round(float(lo), 5), round(float(hi), 5)


def main():
    print("=== PHASE 1 INDEPENDENT AUDIT ===")
    # 1. Independently verify raw dataset file counts & tabular claims
    total_files = sum(len(files) for _, _, files in os.walk(DATASET_ROOT))
    train = pd.read_csv(DATASET_ROOT / "train" / "train.csv")
    test = pd.read_csv(DATASET_ROOT / "test" / "test.csv")
    tr_imgs = list((DATASET_ROOT / "train_images").iterdir())
    te_imgs = list((DATASET_ROOT / "test_images").iterdir())
    tr_meta = list((DATASET_ROOT / "train_metadata").iterdir())
    te_meta = list((DATASET_ROOT / "test_metadata").iterdir())
    tr_sent = list((DATASET_ROOT / "train_sentiment").iterdir())
    te_sent = list((DATASET_ROOT / "test_sentiment").iterdir())

    resc_counts = train["RescuerID"].value_counts()
    pct_speed4 = float((train["AdoptionSpeed"] == 4).mean() * 100.0)
    pct_single_rescuer = float((resc_counts == 1).mean() * 100.0)

    # Verify PII contact regex rate independently
    descs = train["Description"].fillna("").astype(str)
    pii_pat = re.compile(r"(?:\b01\d[-\s]?\d{6,8}\b|\bwhatsapp\b|\bcall\b|\bsms\b|\bpm\b|\bcontact\b|@)", re.I)
    pct_pii_broad = float(descs.map(lambda s: bool(pii_pat.search(s))).mean() * 100.0)
    # Distinguish ACTUAL contact info (phone number, email, URL) vs generic words like 'call'/'contact'/'pm'
    strict_phone_pat = re.compile(r"(?:\+?6?01\d[-\s.]?\d{3,4}[-\s.]?\d{4}|\b0[3-9][-\s.]?\d{7,8}\b)")
    strict_email_pat = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
    masked_or_partial_phone_pat = re.compile(r"(?:\b01[\dXx*]{6,10}\b|\b01\d[-\s]*[Xx*]{3,})")
    url_pat = re.compile(r"(?:https?://\S+|www\.\S+|facebook\.com/\S+)", re.I)
    pct_strict_phone = float(descs.map(lambda s: bool(strict_phone_pat.search(s))).mean() * 100.0)
    pct_strict_email = float(descs.map(lambda s: bool(strict_email_pat.search(s))).mean() * 100.0)
    pct_masked_phone = float(descs.map(lambda s: bool(masked_or_partial_phone_pat.search(s))).mean() * 100.0)
    pct_url = float(descs.map(lambda s: bool(url_pat.search(s))).mean() * 100.0)
    pct_strict_any = float(descs.map(lambda s: bool(strict_phone_pat.search(s) or strict_email_pat.search(s))).mean() * 100.0)

    verified_counts = {
        "total_files": total_files,
        "train_rows": int(len(train)),
        "test_rows": int(len(test)),
        "total_images": len(tr_imgs) + len(te_imgs),
        "total_metadata": len(tr_meta) + len(te_meta),
        "total_sentiment": len(tr_sent) + len(te_sent),
        "unique_train_rescuers": int(train["RescuerID"].nunique()),
        "pct_adoption_speed_4": round(pct_speed4, 2),
        "pct_single_listing_rescuers": round(pct_single_rescuer, 2),
        "pct_broad_contact_regex_reported": round(pct_pii_broad, 2),
        "pct_strict_phone_regex": round(pct_strict_phone, 2),
        "pct_strict_email_regex": round(pct_strict_email, 2),
        "pct_masked_phone_regex": round(pct_masked_phone, 2),
        "pct_url_or_fb_regex": round(pct_url, 2),
        "pct_strict_phone_or_email": round(pct_strict_any, 2),
    }
    print("Verified base counts:", json.dumps(verified_counts, indent=2))

    # 2. Audit Cross-Rescuer Duplicate Images & Descriptions (Leakage check!)
    prim_sha = {}
    for p in tr_imgs:
        if p.stem.endswith("-1"):
            pid = p.stem[:-2]
            prim_sha[pid] = hashlib.sha256(p.read_bytes()).hexdigest()

    train["prim_sha256"] = train["PetID"].map(prim_sha)
    train["norm_desc"] = descs.str.lower().str.replace(r"\s+", " ", regex=True).str.strip()

    # Connected components linking RescuerID, identical prim_sha256, or identical norm_desc (len>=25)
    uf = UnionFind(len(train))
    by_resc = defaultdict(list)
    by_sha = defaultdict(list)
    by_desc = defaultdict(list)
    for idx, row in enumerate(train.itertuples()):
        by_resc[row.RescuerID].append(idx)
        if pd.notna(row.prim_sha256):
            by_sha[row.prim_sha256].append(idx)
        if isinstance(row.norm_desc, str) and len(row.norm_desc) >= 25:
            by_desc[row.norm_desc].append(idx)

    for grp_map in [by_resc, by_sha, by_desc]:
        for indices in grp_map.values():
            if len(indices) > 1:
                first = indices[0]
                for other in indices[1:]:
                    uf.union(first, other)

    dup_aware_groups = np.array([uf.find(i) for i in range(len(train))])
    rescuer_only_groups = train["RescuerID"].to_numpy()

    # Quantify how many cross-rescuer duplicate primary images & descriptions existed in prior GroupKFold
    cross_resc_img_dups = sum(1 for sha, idxs in by_sha.items() if train.loc[idxs, "RescuerID"].nunique() > 1)
    cross_resc_desc_dups = sum(1 for d, idxs in by_desc.items() if train.loc[idxs, "RescuerID"].nunique() > 1)

    # 3. Audit Circular Medical Keyword Task (0.99229) vs True Independent Health Labels
    # Prior research built y_health_txt from regex kw_health (which EVEN matched 'healthy'!) and predicted it with TF-IDF!
    # Check correlation/overlap with actual tabular Health in {2, 3} (Minor/Serious Injury)
    old_health_re = re.compile(r"\b(?:vaccin|neuter|spay|deworm|steriliz|healthy|injur|wound|sick|vet|clinic|medical|parvo|fip|tick|flea|blind|limp|recover)\w*", re.I)
    old_kw = descs.map(lambda s: int(bool(old_health_re.search(s))))
    true_injured = train["Health"].isin([2, 3]).astype(int)

    # Honest non-circular injury/urgent medical extractor (strictly EXCLUDES 'healthy' and routine 'vaccin/spay/deworm')
    injury_care_re = re.compile(r"\b(?:injur|wound|broken|fractur|amput|blind|limp|parvo|fip|mange|fungus|ulcer|bleed|tumor|cancer|infection|surgery|operated|hospital|paralys|sick|illness|diarrhea|fever|abscess)\w*", re.I)
    rule_injured_pred = descs.map(lambda s: int(bool(injury_care_re.search(s))))

    # Also train a TF-IDF LR model directly on INDEPENDENT tabular label Health in {2,3} (using strict dup-aware GroupKFold!)
    gkf = GroupKFold(n_splits=5)
    dup_folds = np.zeros(len(train), dtype=int)
    for f, (_, va) in enumerate(gkf.split(train, train["AdoptionSpeed"], dup_aware_groups)):
        dup_folds[va] = f

    oof_injury_tfidf = np.zeros(len(train))
    desc_arr = descs.to_numpy()
    for f in range(5):
        tr, va = dup_folds != f, dup_folds == f
        vec = TfidfVectorizer(max_features=3000, ngram_range=(1, 2), min_df=5, stop_words="english")
        Ztr = vec.fit_transform(desc_arr[tr])
        Zva = vec.transform(desc_arr[va])
        clf = LogisticRegression(max_iter=400, class_weight="balanced").fit(Ztr, true_injured.iloc[tr])
        oof_injury_tfidf[va] = clf.predict_proba(Zva)[:, 1]

    med_audit = {
        "prior_circular_kw_health_positive_rate_pct": round(float(old_kw.mean() * 100), 2),
        "prior_circular_kw_health_match_with_word_healthy_pct": round(float(descs.str.lower().str.contains(r"\bhealthy\b", regex=True).mean() * 100), 2),
        "true_tabular_injured_rate_pct": round(float(true_injured.mean() * 100), 2),
        "old_kw_health_precision_vs_true_injured": round(float(precision_score(true_injured, old_kw)), 4),
        "old_kw_health_recall_vs_true_injured": round(float(recall_score(true_injured, old_kw)), 4),
        "non_circular_injury_regex_precision_vs_true_injured": round(float(precision_score(true_injured, rule_injured_pred)), 4),
        "non_circular_injury_regex_recall_vs_true_injured": round(float(recall_score(true_injured, rule_injured_pred)), 4),
        "non_circular_injury_regex_f1_vs_true_injured": round(float(f1_score(true_injured, rule_injured_pred)), 4),
        "non_circular_tfidf_predicting_true_Health_2_3_roc_auc": round(float(roc_auc_score(true_injured, oof_injury_tfidf)), 5),
        "non_circular_tfidf_predicting_true_Health_2_3_pr_auc": round(float(average_precision_score(true_injured, oof_injury_tfidf)), 5),
    }
    print("Medical task audit:", json.dumps(med_audit, indent=2))

    # 4. Load engineered multimodal tables & audit Long-Stay Risk (Speed==4) under Duplicate-Aware GroupKFold
    nlp_df = pd.read_parquet(PRIOR_RESEARCH / "tables" / "pet_description_nlp_features.parquet")
    sent_df = pd.read_parquet(PRIOR_RESEARCH / "tables" / "pet_sentiment_features.parquet")
    meta_df = pd.read_parquet(PRIOR_RESEARCH / "tables" / "pet_vision_metadata_features.parquet")
    img_df = pd.read_parquet(PRIOR_RESEARCH / "tables" / "pet_image_features.parquet")

    df = train.merge(nlp_df[nlp_df["split"] == "train"].drop(columns=["split"]), on="PetID", how="left")
    df = df.merge(sent_df[sent_df["split"] == "train"].drop(columns=["split"]), left_on="PetID", right_on="pet_id", how="left").drop(columns=["pet_id"], errors="ignore")
    df = df.merge(meta_df[meta_df["split"] == "train"].drop(columns=["split", "meta_prim_top_label"]), left_on="PetID", right_on="pet_id", how="left").drop(columns=["pet_id"], errors="ignore")
    df = df.merge(img_df[img_df["split"] == "train"].drop(columns=["split", "dhash"]), left_on="PetID", right_on="pet_id", how="left").drop(columns=["pet_id"], errors="ignore")

    df["has_name"] = (~df["Name"].isna() & (df["Name"].astype(str).str.strip() != "")).astype(int)
    df["is_free"] = (df["Fee"] == 0).astype(int)
    df["is_mixed_breed"] = ((df["Breed1"] == 307) | (df["Breed2"] > 0)).astype(int)
    df["n_colors"] = ((df["Color1"] > 0).astype(int) + (df["Color2"] > 0).astype(int) + (df["Color3"] > 0).astype(int))
    df["log_age"] = np.log1p(df["Age"].clip(lower=0))
    df["log_fee"] = np.log1p(df["Fee"].clip(lower=0))

    tab_cols = [
        "Type", "Age", "log_age", "Breed1", "Breed2", "Gender",
        "Color1", "Color2", "Color3", "n_colors", "MaturitySize", "FurLength",
        "Vaccinated", "Dewormed", "Sterilized", "Health", "Quantity",
        "Fee", "log_fee", "is_free", "State", "VideoAmt", "PhotoAmt",
        "has_name", "is_mixed_breed"
    ]
    nlp_cols = [
        "desc_char_len", "desc_word_cnt", "desc_sent_cnt", "desc_avg_word_len",
        "desc_excl_cnt", "desc_upper_ratio", "flesch_proxy", "kw_health",
        "kw_adoption", "kw_urgency", "kw_contact_mention", "kw_malay",
        "has_non_ascii", "has_cjk", "doc_score", "doc_magnitude", "n_sentences", "n_entities"
    ]
    vision_cols = [
        "meta_mean_labels", "meta_max_top_score", "meta_any_dog_label", "meta_any_cat_label",
        "meta_mean_crop_conf", "meta_mean_crop_imp", "meta_prim_dom_r", "meta_prim_dom_g",
        "meta_prim_dom_b", "meta_prim_dom_pixfrac",
        "mean_img_bytes", "mean_width", "mean_height", "prim_aspect_ratio",
        "brightness_mean", "contrast_std", "laplacian_var", "saturation_mean",
        "colorfulness", "edge_density", "center_focus_ratio"
    ]
    for c in tab_cols + nlp_cols + vision_cols:
        df[c] = df[c].astype(float).fillna(-1.0)

    # Fold-safe SVD
    svd_oof = np.zeros((len(df), 25), dtype=np.float32)
    for f in range(5):
        tr, va = dup_folds != f, dup_folds == f
        vec = TfidfVectorizer(max_features=3000, ngram_range=(1, 2), min_df=5, stop_words="english")
        Ztr = vec.fit_transform(desc_arr[tr])
        Zva = vec.transform(desc_arr[va])
        svd = TruncatedSVD(n_components=25, random_state=42).fit(Ztr)
        svd_oof[va] = svd.transform(Zva)

    X_multi = np.hstack([df[tab_cols + nlp_cols + vision_cols].to_numpy(dtype=np.float32), svd_oof])
    y_speed = df["AdoptionSpeed"].to_numpy(dtype=int)
    y_slow4 = (y_speed == 4).astype(int)

    # CatBoost QWK under Duplicate-Aware GroupKFold
    oof_cb = np.zeros(len(df))
    for f in range(5):
        tr, va = dup_folds != f, dup_folds == f
        m = cb.CatBoostRegressor(iterations=450, learning_rate=0.05, depth=6, random_seed=42, verbose=0)
        m.fit(X_multi[tr], y_speed[tr])
        oof_cb[va] = m.predict(X_multi[va])
    # Nested threshold QWK
    from scipy.optimize import minimize
    oof_cb_cls = np.zeros(len(df), dtype=int)
    for f in range(5):
        tr, va = dup_folds != f, dup_folds == f
        def loss(c):
            return -cohen_kappa_score(y_speed[tr], np.digitize(oof_cb[tr], np.sort(c)), weights="quadratic")
        th = np.sort(minimize(loss, [0.5, 1.5, 2.5, 3.5], method="Nelder-Mead", options={"maxiter": 400}).x)
        oof_cb_cls[va] = np.digitize(oof_cb[va], th)

    cb_dup_qwk = round(float(cohen_kappa_score(y_speed, oof_cb_cls, weights="quadratic")), 5)
    cb_dup_acc = round(float(accuracy_score(y_speed, oof_cb_cls)), 5)
    cb_dup_mae = round(float(mean_absolute_error(y_speed, oof_cb)), 5)

    # Long-stay binary classifier (AdoptionSpeed == 4) under Duplicate-Aware GroupKFold
    oof_slow4 = np.zeros(len(df))
    for f in range(5):
        tr, va = dup_folds != f, dup_folds == f
        mdl = lgb.LGBMClassifier(n_estimators=300, learning_rate=0.04, num_leaves=31, colsample_bytree=0.8, subsample=0.8, random_state=42, verbose=-1)
        mdl.fit(X_multi[tr], y_slow4[tr])
        oof_slow4[va] = mdl.predict_proba(X_multi[va])[:, 1]

    roc_auc = round(float(roc_auc_score(y_slow4, oof_slow4)), 5)
    pr_auc = round(float(average_precision_score(y_slow4, oof_slow4)), 5)
    brier = round(float(brier_score_loss(y_slow4, oof_slow4)), 5)
    ece, cal_bins = expected_calibration_error(y_slow4, oof_slow4, 10)
    auc_ci = bootstrap_ci(y_slow4, oof_slow4, roc_auc_score, 400, 42)
    pr_ci = bootstrap_ci(y_slow4, oof_slow4, average_precision_score, 400, 42)

    pred_05 = (oof_slow4 >= 0.5).astype(int)
    cm = confusion_matrix(y_slow4, pred_05).tolist()
    prec_05 = round(float(precision_score(y_slow4, pred_05)), 4)
    rec_05 = round(float(recall_score(y_slow4, pred_05)), 4)
    f1_05 = round(float(f1_score(y_slow4, pred_05)), 4)

    # Subgroup calibration & metrics
    subgroups = []
    df["age_grp"] = pd.cut(df["Age"], bins=[-1, 3, 12, 36, 999], labels=["0-3m (Baby)", "4-12m (Young)", "13-36m (Adult)", ">36m (Senior)"])
    df["region_grp"] = np.where(df["State"].isin([41326, 41401]), "Klang Valley (Selangor+KL)", "Other States")
    for col_name, slices in [
        ("Species", [(1, "Dog"), (2, "Cat")]),
        ("AgeGroup", [("0-3m (Baby)", "0-3m (Baby)"), ("4-12m (Young)", "4-12m (Young)"), ("13-36m (Adult)", "13-36m (Adult)"), (">36m (Senior)", ">36m (Senior)")]),
        ("Region", [("Klang Valley (Selangor+KL)", "Klang Valley (Selangor+KL)"), ("Other States", "Other States")]),
    ]:
        src_col = {"Species": "Type", "AgeGroup": "age_grp", "Region": "region_grp"}[col_name]
        for key, label in slices:
            mask = (df[src_col] == key).to_numpy()
            if mask.sum() > 20 and len(np.unique(y_slow4[mask])) == 2:
                sub_ece, _ = expected_calibration_error(y_slow4[mask], oof_slow4[mask], 5)
                subgroups.append({
                    "dimension": col_name,
                    "subgroup": label,
                    "n": int(mask.sum()),
                    "pos_rate_pct": round(float(y_slow4[mask].mean() * 100), 2),
                    "mean_pred_prob": round(float(oof_slow4[mask].mean()), 4),
                    "roc_auc": round(float(roc_auc_score(y_slow4[mask], oof_slow4[mask])), 4),
                    "pr_auc": round(float(average_precision_score(y_slow4[mask], oof_slow4[mask])), 4),
                    "brier": round(float(brier_score_loss(y_slow4[mask], oof_slow4[mask])), 4),
                    "ece": sub_ece,
                })

    # Missing input degradation test on fold-4 validation set
    va_mask = dup_folds == 4
    tr_mask = dup_folds != 4
    mdl_full = lgb.LGBMClassifier(n_estimators=300, learning_rate=0.04, num_leaves=31, colsample_bytree=0.8, subsample=0.8, random_state=42, verbose=-1).fit(X_multi[tr_mask], y_slow4[tr_mask])
    X_va = X_multi[va_mask].copy()
    p_base = mdl_full.predict_proba(X_va)[:, 1]
    base_va_auc = round(float(roc_auc_score(y_slow4[va_mask], p_base)), 4)

    # Zero out / set -1 for image+vision cols, NLP cols, or health flags
    n_tab = len(tab_cols)
    n_nlp = len(nlp_cols)
    n_vis = len(vision_cols)
    X_no_img = X_va.copy()
    X_no_img[:, n_tab + n_nlp : n_tab + n_nlp + n_vis] = -1.0
    no_img_auc = round(float(roc_auc_score(y_slow4[va_mask], mdl_full.predict_proba(X_no_img)[:, 1])), 4)

    X_no_txt = X_va.copy()
    X_no_txt[:, n_tab : n_tab + n_nlp] = -1.0
    X_no_txt[:, n_tab + n_nlp + n_vis :] = 0.0
    no_txt_auc = round(float(roc_auc_score(y_slow4[va_mask], mdl_full.predict_proba(X_no_txt)[:, 1])), 4)

    X_tab_only_mask = X_va.copy()
    X_tab_only_mask[:, n_tab:] = -1.0
    tab_mask_auc = round(float(roc_auc_score(y_slow4[va_mask], mdl_full.predict_proba(X_tab_only_mask)[:, 1])), 4)

    audit_results = {
        "verified_base_counts": verified_counts,
        "duplicate_aware_split": {
            "rescuer_only_unique_groups": int(train["RescuerID"].nunique()),
            "duplicate_aware_connected_components": int(len(np.unique(dup_aware_groups))),
            "cross_rescuer_duplicate_primary_images": cross_resc_img_dups,
            "cross_rescuer_duplicate_descriptions_ge25ch": cross_resc_desc_dups,
        },
        "medical_keyword_audit": med_audit,
        "catboost_duplicate_aware_cv": {
            "qwk": cb_dup_qwk,
            "accuracy": cb_dup_acc,
            "mae": cb_dup_mae,
            "prior_reported_rescuer_cv_qwk": 0.38159,
        },
        "long_stay_risk_calibration": {
            "roc_auc": roc_auc,
            "roc_auc_95ci": list(auc_ci),
            "pr_auc": pr_auc,
            "pr_auc_95ci": list(pr_ci),
            "brier_score": brier,
            "ece_10bin": ece,
            "calibration_bins": cal_bins,
            "threshold_0_5": {"precision": prec_05, "recall": rec_05, "f1": f1_05, "confusion_matrix_tn_fp_fn_tp": cm},
            "subgroup_metrics": subgroups,
            "missing_input_degradation_fold4": {
                "complete_multimodal_auc": base_va_auc,
                "missing_images_and_vision_auc": no_img_auc,
                "missing_text_and_sentiment_auc": no_txt_auc,
                "tabular_only_missing_all_unstructured_auc": tab_mask_auc,
            },
        },
    }
    (AUDIT_DIR / "independent_audit_results.json").write_text(json.dumps(audit_results, indent=2), encoding="utf-8")
    pd.DataFrame(subgroups).to_csv(AUDIT_DIR / "subgroup_calibration.csv", index=False)
    print("Independent audit complete! Saved to research_audit/independent_audit_results.json")


if __name__ == "__main__":
    main()
