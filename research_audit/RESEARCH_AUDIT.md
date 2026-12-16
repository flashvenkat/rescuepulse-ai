# RESEARCH AUDIT — INDEPENDENT VERIFICATION OF PRIOR REPORT

**Audited Source:** `C:\Users\mrush\Downloads\PetFinder_AI_Fur_Good_Research` vs raw dataset `C:\Users\mrush\Downloads\petfinder-adoption-prediction`  
**Audit Script:** `scripts/01_independent_audit.py` & `scripts/01b_privacy_eval_audit.py`  
**Output Evidence:** `research_audit/independent_audit_results.json`, `research_audit/subgroup_calibration.csv`, `research_audit/privacy_shield_synthetic_eval.json`

---

## 1. Independent Verification of Core Dataset Claims

| Claimed Statistic in Prior Research | Independent Audit Measurement | Verification Verdict |
|---|---|---|
| `163,871` total files | `163,871` files | **VERIFIED** |
| `14,993` training pet records | `14,993` rows | **VERIFIED** |
| `3,972` testing pet records | `3,972` rows | **VERIFIED** |
| `72,776` images (`58,311` train + `14,465` test) | `72,776` image files | **VERIFIED** |
| `72,776` image metadata records | `72,776` JSON files | **VERIFIED** |
| `18,307` sentiment records | `18,307` JSON files | **VERIFIED** |
| `5,595` unique training rescuers | `5,595` unique `RescuerID`s | **VERIFIED** |
| `27.99%` of training records `AdoptionSpeed == 4` | `27.99%` (`4,197 / 14,993`) | **VERIFIED** |
| `67.61%` of training rescuers with 1 listing | `67.61%` (`3,783 / 5,595`) | **VERIFIED** |
| `38.56%` of descriptions contain potential contact PII | `38.56%` broad word regex (`call/whatsapp/contact/pm`); **`0.00%` strict unmasked phone/email**, **`0.31%` URLs** | **REFUTED / OVERSTATED** (Prior regex flagged generic words; PetFinder.my had already scrubbed raw phones/emails) |

---

## 2. Independent Verification of Prior Model Claims

| Claimed Result in Prior Research | Independent Audit Measurement | Verification Verdict |
|---|---|---|
| CatBoost multimodal QWK: `0.3816`, Acc `36.11%`, MAE `0.9087` | On Rescuer-only GroupKFold: `0.38159` / `36.11%` / `0.9087`. On **Duplicate-Aware GroupKFold**: **`0.38042`** / `35.66%` / `0.9102` | **VERIFIED (minor `-0.00117` duplicate adjustment)** |
| Long-stay risk (`Speed == 4`) ROC-AUC `0.75008`, PR-AUC `0.52569` | On **Duplicate-Aware GroupKFold**: ROC-AUC **`0.75182`** (`95% CI [0.7446, 0.7607]`), PR-AUC **`0.53040`** (`95% CI [0.5157, 0.5475]`) | **VERIFIED** |
| Medical keyword model ROC-AUC: `0.99229` | **100% CIRCULAR TARGET:** predicted `kw_health` regex (which even matched `"healthy"`!) from TF-IDF tokens. Non-circular prediction of `Health in {2,3}` yields **ROC-AUC `0.80471`**, **PR-AUC `0.27308`** | **WITHDRAWN & REPLACED** |
| Rescuer anomaly flags: `112` out of `5,595` | `IsolationForest(contamination=0.02)` deterministically flags `2%` (`112`) of `5,595`; **zero fraud ground truth exists** | **VERIFIED (must be labeled suspicious-pattern indicator only, not fraud)** |

---

## 3. Audit Gate Decision

All critical issues identified in Phase 1 have been corrected and documented in `DATA_LEAKAGE_AUDIT.md`, `MODEL_VALIDATION_AUDIT.md`, `FINANCIAL_ASSUMPTIONS_AUDIT.md`, and `RESEARCH_CORRECTIONS.md`. **Proceeding to Phase 2–15 implementation using strictly non-circular, duplicate-aware validated pipelines.**
