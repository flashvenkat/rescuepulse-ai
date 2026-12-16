# Executing RescuePulse AI Notebook on Kaggle Cloud

> **Local Smoke Status:** All `5` code cells of `RescuePulse_AI_Kaggle_Notebook.ipynb` executed cleanly locally (`110.64s`) using portable dataset path discovery against the extracted historical PetFinder archive. Live execution inside Kaggle's hosted cloud container remains unverified until manual user upload/submission.

## Exact Step-by-Step Kaggle Execution Guide
1. Open [Kaggle Notebooks](https://www.kaggle.com/code) and click **New Notebook** -> **File -> Import Notebook** -> select `notebooks/RescuePulse_AI_Kaggle_Notebook.ipynb`.
2. In the right-hand **Input** panel, click **+ Add Input** -> search **`petfinder-adoption-prediction`** (`PetFinder.my Adoption Prediction`) -> attach it so `/kaggle/input/petfinder-adoption-prediction` mounts cleanly.
3. Under **Settings**:
   - **Accelerator:** `None` (pure CPU runs smoothly in ~2 minutes; GPU NOT required).
   - **Internet:** Can remain `Off` (all libraries `numpy`, `pandas`, `scikit-learn`, `lightgbm`, `catboost`, `cv2` are preinstalled in Kaggle's default Python CPU container).
4. Click **Run All** and verify:
   - Cell 2 prints `Dataset discovered cleanly at: /kaggle/input/petfinder-adoption-prediction`.
   - Cell 8 verifies `Unique Rescuers: 5595 | Connected Groups: 5579` and prints nested V2 validation (`LightGBM Browser-50 + Nested Isotonic`).
   - Cell 10 exports `rescue_risk_browser_lgbm.json` (`~112 KB raw / ~27 KB gzipped`) without any hardcoded paths or credentials.
5. Wait for approval before setting Kaggle Notebook sharing to **Public** or attaching to the competition writeup.
