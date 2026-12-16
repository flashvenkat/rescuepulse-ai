# ML Cross-Validation Leakage & Feature Parity Audit Report (V1 -> V2)

> **Audit Trigger:** Independent peer review of `RescuePulse_AI_Final_Review.zip` (Priority 1, 2 & 3).  
> **Code & Pipeline Updated:** `ml/features.py`, `ml/train_pipeline.py`, `backend/app/ml_service.py`, `frontend/src/lib/edgeMl.ts`, and `notebooks/RescuePulse_AI_Kaggle_Notebook.ipynb`.

---

## 1. Scientific Defects Identified in V1 (`ml/train_pipeline.py`)

1. **Inconsistent SVD Coordinate Systems (`svd_oof` Basis Drift & Indirect Leakage):**
   - **V1 Implementation:** Fitted 5 separate `TfidfVectorizer + TruncatedSVD(25)` models per fold, stored each validation fold's transformed matrix into a combined array `svd_oof`, and stacked `svd_oof` into one single `X_full` before training across folds.
   - **Why It Failed:** Each training fold (`tr`) contained SVD coordinates computed in **4 different latent subspaces** from the other 4 folds (`svd` basis vectors are sign- and permutation-arbitrary across folds), causing indirect validation leakage and geometric inconsistency.
2. **Post-Hoc Out-of-Fold Calibration Sharing Outer Validation Labels:**
   - **V1 Implementation:** `IsotonicRegression` was calibrated outside a strict inner training CV split and `XGBoost`/`LightGBM`/`CatBoost` hyperparameters were not selected via inner nested grouped folds.
3. **Browser vs Server Feature-Zeroing Mismatch (`edgeMl.ts`):**
   - **V1 Implementation:** Server scored the `75`-feature CatBoost ONNX model (`50` tabular/NLP/CV + `25` TF-IDF SVD), while browser `edgeMl.ts` hardcoded `arr[50..74] = 0.0`, approximated `flesch_proxy = 60.0`, and used shortened keyword regexes—creating divergent server vs browser predictions (`0.4926` vs `0.4841`) while still shipping a `29.52 MB` WASM binary.

---

## 2. Clean V2 Corrections Applied

1. **Nested 5x3 Duplicate-Aware `GroupKFold` (`5,579` Connected Groups):**
   - Split strictly on duplicate-aware connected components (linking `RescuerID`, primary photo `SHA-256`, and descriptions `>=25` chars).
   - Within EVERY outer fold `f`: `TfidfVectorizer + TruncatedSVD(25)` is fitted **ONLY on outer `tr`** (and inside each of the 3 inner subfolds for `Multimodal-75` models), hyperparameters are chosen strictly on inner `tr` CV, and `IsotonicRegression` is fitted ONLY on inner `tr` OOF predictions before ever touching held-out outer `va`.
2. **Model Re-Selection for Budget Deployment (`LightGBM Browser-50 + Nested Isotonic`):**
   - Validated **`Browser-50`** (`25` tabular + `14` direct NLP + `11` Canvas/OpenCV CV, ZERO SVD) independently from `Multimodal-75` (`Fold SVD`) and `Tabular-25`.
   - `LightGBM Browser-50 + Nested Isotonic` (`180` trees, `15` leaves, `lr=0.04`) matched or beat all heavier SVD & ONNX alternatives while exporting cleanly as **`112.1 KB` raw JSON (`27.3 KB` gzipped)** with **`0.00 MB` WASM** and **`120/120` bit-exact (`max diff = 0.0000`) Python-vs-TypeScript parity** (`tests/parity_120_cases_report.json`).

---

## 3. Exact Before-vs-After Metric Comparison

| Pipeline / Model | Features & Runtime | ROC-AUC (OOF) | PR-AUC (OOF) | Brier | 10-bin ECE | Browser WASM |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **V1 Shipped (Retired):** CatBoost `svd_oof` + Isotonic | `75` feats (`25` zeroed in browser) | `0.74614` | `0.51461` | `0.17040` | `0.00868` | `29.52 MB` |
| **V1 Baseline:** LightGBM `svd_oof` Raw `75` | `75` feats (`svd_oof`) | `0.74528` | `0.51816` | `0.17125` | `0.01558` | — |
| **V2 Leak-Free:** LightGBM Multimodal-75 (Nested Fold SVD + Iso) | `75` feats (strict fold SVD) | `0.75652` | `0.53408` | `0.16770` | `0.00780` | `0.00 MB` (CPU only) |
| **V2 Leak-Free:** CatBoost Multimodal-75 (Nested Fold SVD + Iso ONNX) | `75` feats (`2.09 MB` ONNX) | `0.75900` | `0.54302` | `0.16649` | `0.00591` | `29.52 MB` |
| **V2 Selected Production Winner:** **LightGBM Browser-50 + Nested Isotonic** | **`50` identical browser/server feats (`27.3 KB` gz JS)** | **`0.76308`** | **`0.54497`** | **`0.16550`** | **`0.00544`** | **`0.00 MB`** |

*Scientific Insight:* Removing noisy cross-fold `svd_oof` embeddings and replacing CatBoost 75 with cleanly calibrated **`LightGBM Browser-50`** improved **ROC-AUC by `+0.01694` (`0.74614 -> 0.76308`)**, **PR-AUC by `+0.03036`**, cut **ECE from `0.00868 -> 0.00544`**, eliminated regional `Other States` ECE drift (`0.0365 -> 0.0254`), achieved `0.0000` Server-vs-Browser prediction delta, and removed `29.52 MB` of WASM bloat.
