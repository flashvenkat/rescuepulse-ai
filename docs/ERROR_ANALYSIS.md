# ERROR ANALYSIS — RescueRisk AI V2 (`LightGBM Browser-50 + Nested Isotonic`)

## 1. Confusion Matrix & Error Rates (Threshold 0.45)

Generated from 5-fold outer x 3-fold inner nested duplicate-aware `GroupKFold` (`n = 14,993` listings across `5,579` groups; `docs/CONFUSION_MATRIX.png`, `ml/artifacts/training_summary.json`):
- **True Negatives (`TN`):** `9,217` | **False Positives (`FP`):** `1,579`
- **False Negatives (`FN`):** `2,156` | **True Positives (`TP`):** `2,041`
- **Precision @ 0.45:** `56.38%` | **Recall @ 0.45:** `48.63%` (Precision `0.6171`, Recall `0.3190`, F1 `0.4206` at default `0.50` cutoff)
- **Overall Discrimination & Calibration:** `ROC-AUC = 0.76308 [0.74869, 0.77686]`, `PR-AUC = 0.54497 [0.51817, 0.57420]`, `Brier = 0.16550 [0.15530, 0.17582]`, **`10-bin ECE = 0.00544 [0.00641, 0.02298]`**.

## 2. Where & Why the Model Struggles Most

1. **Adolescent Dogs & Cats (`4–12 months`, `n = 4,259`, `AUC = 0.7119`):** Lowest discrimination among age bands (`0–3m`: `0.7269`, `13–36m`: `0.7443`, `>36m`: `0.7486`). Young adults (`38.08%` prolonged stay) sit between immediate puppy/kitten adoption surges (`18.46%`) and mature adult stagnation (`42.82%`), where offline rescuer charm drives outcomes absent from tabular fields.
2. **Adults (`13–36 months`, `n = 1,824`, `ECE = 0.0213`) & Non-Klang Valley States (`n = 2,434`, `ECE = 0.02544` vs `0.00690` in Selangor/KL):** Regional supply-demand gaps across outer Malaysian states (`35.05%` vs `26.63%` stay risk) raise calibration error despite nested isotonic fitting, triggering automatic state calibration disclosures in `/risk-ai`.
3. **Right-Censoring Label Noise:** Rescuers who rehome an animal offline without closing their listing create irreducible `AdoptionSpeed == 4` false positives that static features cannot resolve.
4. **Missing Modality Sensitivity (Held-Out Fold 4 Ablation, `n = 2,998`):**
   - Complete inputs: `ROC-AUC = 0.7458`, `Brier = 0.1756`
   - Zero description / NLP features: `ROC-AUC = 0.7422`, `Brier = 0.1829`
   - All medical fields set `'Not Sure' (3)`: `ROC-AUC = 0.7320`, `Brier = 0.1807`
   - Zero all photo / CV features: `ROC-AUC = 0.7111`, `Brier = 0.2724` (`-0.0347` AUC, `+0.0968` Brier penalty) — empirically justifying our UI warnings encouraging rescuers to upload bright, sharp photographs rather than relying blindly on sparse-input scores.
