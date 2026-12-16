# MODEL CARD — RescueRisk AI V2 (`LightGBM Browser-50 + Nested Isotonic`)

- **Model Architecture:** `LGBMClassifier(n_estimators=180, num_leaves=15, learning_rate=0.04, min_child_samples=40, colsample_bytree=0.8, subsample=0.8)` selected via nested `5 x 3` duplicate-aware `GroupKFold`, wrapped with OOF empirical `IsotonicRegression` calibration clipped safely to `[0.01, 0.92]`.
- **Runtimes Shipped:**
  1. Server CPU (`backend/app/ml_service.py`): `lightgbm_browser50.joblib` (`314.3 KB`, `0.5111 ms` warm native / sub-10 ms incl. perturbation explanations).
  2. Browser Edge (`frontend/src/lib/edgeMl.ts`): `rescue_risk_browser_lgbm.json` (`112.1 KB` raw, **`27.3 KB` gzipped**, **`0.00 MB` WASM**, `0.8384 ms` warm Python parity reference; lazy-loaded only on `/risk-ai`).
  3. Zero-fetch emergency fallback (`rescue_risk_lr50_fallback.json`, `1.5 KB` raw / `0.8 KB` gzipped).
- **Inputs (`50` Zero-API Browser/Server Features):** `25` Tabular (`Type`, `Age`, `Breed`, `Health`, `Vaccinated`, `Dewormed`, `Sterilized`, `Fee`, `State`, `Quantity`, `PhotoAmt`, etc.) + `14` deterministic EN/BM/CJK NLP features + `11` classical resolution/brightness/contrast/Laplacian sharpness/center-focus CV metrics.
- **Intended Use:** Prioritize outreach support and suggest **Virtual Foster** fundraising goals for animals statistically at higher risk of prolonged shelter stays (`>100` days).
- **Prohibited Uses & Limitations:**
  - NEVER hide, filter out, or suppress lower-risk animals.
  - NEVER interpret prolonged-stay probability as medical acuity, euthanasia priority, or donation conversion probability.
  - Regional calibration gap remains wider outside Selangor/KL (`ECE 0.0254` vs `0.0069`); historical 2019 pre-COVID patterns require recalibration during live NGO onboarding.
