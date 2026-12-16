# Kaggle Cloud Notebook Publication Verification

**Notebook URL:** https://www.kaggle.com/code/rushendrasagar/rescuepulse-ai-v2-leak-free  
**Verified Version:** **`Version 1 of 1`** (`KernelWorkerStatus.COMPLETE`, `1,458.5s` run successful, `0` errors)  
**Visibility:** **`PUBLIC`** (verified in Share dialog + header + signed-out HTTP `200`; `No submissions found` — competition entry NOT submitted)

---

## 1. Pre-Publication Audit of Version 1 Cloud Output (`notebooks/kaggle_cloud_verification.json`)

- **Execution Status:** `KernelWorkerStatus.COMPLETE` (`0` exceptions across all `5` code cells).
- **Dataset Discovery:** `/kaggle/input/competitions/petfinder-ai-fur-good/petfinder-adoption-prediction` (`14,993` train / `3,972` test, `0` RescuerID overlap; zero restricted competition data exported in outputs).
- **Verified Cloud Metrics (`lgbm 4.6.0`, Python `3.13`, 5×3 Nested Duplicate-Aware `GroupKFold`, `5,579` groups):**
  - `LightGBM Browser-50 + Nested Isotonic [SELECTED]`: **`ROC-AUC = 0.76138`**, **`PR-AUC = 0.54572`**, **`Brier = 0.16599`**, **`ECE = 0.00675`** (`112.6 KB` raw / `27.1 KB` gzipped pure-JS export, `0.00 MB` WASM).
  - Subgroups: Dogs `0.7702` (`0.0102` ECE), Cats `0.7481` (`0.0099` ECE), Klang Valley `0.7595` (`0.0078` ECE), Other States `0.7582` (`0.0279` ECE).
- **Secrets / PII Audit:** `0` API keys, tokens, or raw historical descriptions exposed in notebook source or outputs.
