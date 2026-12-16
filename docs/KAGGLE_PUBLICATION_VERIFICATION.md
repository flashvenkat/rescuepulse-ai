# Kaggle Cloud Notebook Publication Verification

**Notebook URL:** https://www.kaggle.com/code/rushendrasagar/rescuepulse-ai-v2-leak-free  
**Verified Version:** Version 1 (`KernelWorkerStatus.COMPLETE`, `1,457.37s`, `0` errors)  
**Current Visibility:** **`Private`** (`BLOCKED / AUTH_REQUIRED` in browser pane — Kaggle browser session not signed in as `rushendrasagar`)  
**Competition Submission:** **NOT SUBMITTED** (`No submissions found`)

---

## 1. Pre-Publication Audit of Version 1 Cloud Output (`notebooks/kaggle_cloud_verification.json`)

- **Execution Status:** `KernelWorkerStatus.COMPLETE` (`0` tracebacks or execution errors across `1,457.37s`).
- **Dataset Discovery:** `/kaggle/input/competitions/petfinder-ai-fur-good/petfinder-adoption-prediction` (`14,993` train / `3,972` test, `0` RescuerID overlap; zero restricted competition data exported in outputs).
- **Verified Cloud Metrics (`lgbm 4.6.0`, Python `3.13`, 5×3 Nested Duplicate-Aware `GroupKFold`, `5,579` groups):**
  - `LightGBM Browser-50 + Nested Isotonic [SELECTED]`: **`ROC-AUC = 0.76138`**, **`PR-AUC = 0.54572`**, **`Brier = 0.16599`**, **`ECE = 0.00675`** (`112.6 KB` raw / `27.1 KB` gzipped pure-JS export, `0.00 MB` WASM).
  - Subgroups: Dogs `0.7702` (`0.0102` ECE), Cats `0.7481` (`0.0099` ECE), Klang Valley `0.7595` (`0.0078` ECE), Other States `0.7582` (`0.0279` ECE).
- **Secrets / PII Audit:** `0` API keys, tokens, or raw historical descriptions exposed in notebook source or logs.

## 2. Public Sharing Blocker & Exact Fix
- Browser check at `https://www.kaggle.com/code/rushendrasagar/rescuepulse-ai-v2-leak-free` returned `404` because the browser pane is not logged into Kaggle (`Login` / `Sign Up` shown).
- Note: We deliberately did **not** push `--no-run` (`Quick Save`) via CLI to avoid overwriting Version 1's executed outputs.
- **To make Version 1 Public:** Sign in as `rushendrasagar` at `https://www.kaggle.com/`, open `https://www.kaggle.com/code/rushendrasagar/rescuepulse-ai-v2-leak-free`, and click **Share -> Public -> Save** (or confirm login so the browser session can complete the toggle).
