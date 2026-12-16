# VALIDATION REPORT — RescuePulse AI Models (Audited V2)

**Pipeline:** `ml/train_pipeline.py` (`SEED=42`) | **Notebook:** `notebooks/RescuePulse_AI_Kaggle_Notebook.ipynb`  
**Validation Design:** **5-Fold Outer x 3-Fold Inner Nested Duplicate-Aware `GroupKFold`** across **`5,579` connected groups** (`14,993` listings; zero `RescuerID`, primary photo SHA-256, or `>=25`-char description overlap between any train and validation folds).

---

## 1. Comprehensive Nested Model Comparison (`docs/MODEL_COMPARISON_WITH_CI.csv`)

95% confidence intervals computed via **500 group-cluster bootstrap replicates** across the `5,579` duplicate-aware clusters:

| Model | Features | ROC-AUC [95% CI] | PR-AUC [95% CI] | Brier | 10-bin ECE | Warm CPU (ms) | Artifact KB | WASM (MB) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Majority Prior Baseline | None (`0`) | `0.47889` | `0.26932` | `0.20170` | `0.00000` | `0.004` | `0.2` | `0.00` |
| Logistic Regression (L2) | Tabular (`25`) | `0.71450` `[0.698, 0.731]` | `0.48594` | `0.17806` | `0.01689` | `0.161` | `1.8` | `0.00` |
| Logistic Regression (L2) | Browser (`50`) | `0.73224` `[0.718, 0.746]` | `0.50979` | `0.17393` | `0.01172` | `0.147` | `2.5` | `0.00` |
| Logistic Regression (L2, Fold SVD) | Multimodal (`75`) | `0.73129` `[0.716, 0.746]` | `0.50999` | `0.17414` | `0.01302` | `0.210` | `3.5` | `0.00` |
| Decision Tree (`depth=5`) | Browser (`50`) | `0.70206` | `0.46590` | `0.18076` | `0.02067` | `0.052` | `8.6` | `0.00` |
| Random Forest (`160 trees, d=10`) | Browser (`50`) | `0.74672` `[0.733, 0.759]` | `0.52447` | `0.17147` | `0.03619` | `15.408` | `7,449.1` | `0.00` |
| LightGBM (`Tabular 25 + Iso`) | Tabular (`25`) | `0.75616` `[0.742, 0.771]` | `0.53504` | `0.16757` | `0.00762` | `0.582` | `312.0` | `0.00` |
| **LightGBM Browser-50 + Nested Iso [SELECTED]** | **Browser (`50`)** | **`0.76308` `[0.749, 0.777]`** | **`0.54497`** | **`0.16550`** | **`0.00544`** | `0.634` | **`112.1` JS (`27.3 gz`)** | **`0.00`** |
| LightGBM Multimodal-75 (Fold SVD + Iso) | Multimodal (`75`) | `0.75652` `[0.743, 0.771]` | `0.53408` | `0.16770` | `0.00780` | `0.720` | `900.0` | `0.00` |
| XGBoost Classifier | Browser (`50`) | `0.76402` `[0.750, 0.777]` | `0.54667` | `0.16553` | `0.00681` | `0.391` | `555.6` | `0.00` |
| CatBoost Browser-50 + Nested Iso (ONNX) | Browser (`50`) | `0.76422` `[0.751, 0.777]` | `0.54655` | `0.16524` | `0.00494` | `0.250` | `696.2` ONNX | `29.52` |
| CatBoost Multimodal-75 (Fold SVD + ONNX) | Multimodal (`75`) | `0.75900` `[0.746, 0.772]` | `0.54302` | `0.16649` | `0.00591` | `0.300` | `2,089.6` | `29.52` |

## 2. Explicit ONNX Tensor Inspection & Pure-JS Server/Browser Parity
- **CatBoost ONNX Audit (`rescue_risk_browser50_catboost.onnx`):** Inspected input tensor `'features'` (`shape=['N', 50], tensor(float)`) and output tensor `'predictions'` (`shape=['N'], tensor(float)`); explicit verification function `verify_onnx_positive_output()` forbids blind `outputs[0]` indexing (`max diff = 1.2e-7` vs native CatBoost).
- **Why LightGBM Browser-50 Won Over CatBoost ONNX:** Statistically tied with CatBoost Browser-50 (`0.76308` vs `0.76422`, overlapping `95% CI` `[0.749, 0.777]`), while serializing cleanly to **`112.1 KB` raw JSON (`27.3 KB` gzipped)** vs **`696.2 KB` ONNX + `29.52 MB` WASM**.
- **120-Case Server-vs-Browser Parity (`tests/parity_120_cases_report.json`):** Running all 120 fresh cases across Python `RescueMLService` and TypeScript `edgeMl.ts` via Vite SSR yielded **`max_abs_diff = 0.0000`** (`120 / 120` exact match within `1e-4`).

## 3. Subgroup Performance & Missing-Input Robustness (`docs/SUBGROUP_METRICS_V2.csv`, `MISSING_INPUT_ROBUSTNESS.csv`)
- **Subgroups (`LightGBM Browser-50 + Iso`):**
  - `Dogs` (`n=8,132`): `AUC 0.7705`, `PR-AUC 0.5702`, `ECE 0.0063`
  - `Cats` (`n=6,861`): `AUC 0.7512`, `PR-AUC 0.5065`, `ECE 0.0052`
  - `Klang Valley (Selangor+KL)` (`n=12,559`): `AUC 0.7629`, `ECE 0.0069`
  - `Other Malaysian States` (`n=2,434`): `AUC 0.7519`, `ECE 0.0254` (calibration gap narrowed vs V1 `0.0365`, UI warning retained)
- **Missing-Input Ablation (Held-Out Fold 4, `n=2,998`):** Complete `AUC 0.7458` (`Brier 0.1756`) -> Missing Medicals `AUC 0.7320` (`Brier 0.1807`) -> Missing Description `AUC 0.7422` (`Brier 0.1829`) -> Missing Photos/CV `AUC 0.7111` (`Brier 0.2724`). Confirms photos provide substantial signal, justifying automated missing-photo UI warnings and PawStudio diagnostics.
