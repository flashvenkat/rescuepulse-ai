# MODEL VALIDATION & CALIBRATION AUDIT

**Target Audited:** Long-Stay Stagnation Risk (`AdoptionSpeed == 4`, `27.99%` positive base rate, `n = 14,993`)  
**Validation Strategy:** 5-Fold **Duplicate-Aware Connected-Component `GroupKFold`** (`5,579` groups bridging `RescuerID`, primary image `SHA-256`, and identical normalized descriptions).

---

## 1. Overall Calibration & Discrimination Metrics (Out-of-Fold)

- **ROC-AUC:** **`0.75182`** (`95% Bootstrap CI: [0.74455, 0.76071]`, `n_boot=400`)
- **PR-AUC:** **`0.53040`** (`95% Bootstrap CI: [0.51572, 0.54746]`, vs `0.2799` prevalence)
- **Brier Score:** **`0.16923`**
- **Expected Calibration Error (10-bin ECE):** **`0.01321`**
- **Operating Point `0.50` Confusion Matrix (`[[TN, FP], [FN, TP]]`):** `[[9828, 968], [2756, 1441]]` -> Precision `0.5982`, Recall `0.3433`, F1 `0.4363`.

### 10-Bin Reliability Table
| Prob Bin | Count | Observed Rate | Mean Predicted Prob | Calibration Note |
|---|---:|---:|---:|---|
| `0.0–0.1` | 3,025 | 0.0724 | 0.0646 | Well calibrated |
| `0.1–0.2` | 3,776 | 0.1589 | 0.1473 | Well calibrated |
| `0.2–0.3` | 2,493 | 0.2651 | 0.2476 | Slight under-prediction |
| `0.3–0.4` | 1,847 | 0.3470 | 0.3489 | Well calibrated |
| `0.4–0.5` | 1,443 | 0.4401 | 0.4475 | Well calibrated |
| `0.5–0.6` | 1,118 | 0.5483 | 0.5475 | Well calibrated |
| `0.6–0.7` | 748 | 0.6070 | 0.6469 | Slight over-confidence |
| `0.7–0.8` | 422 | 0.6635 | 0.7447 | Over-confident (+0.081) |
| `0.8–0.9` | 112 | 0.7946 | 0.8308 | Slight over-confidence |
| `0.9–1.0` | **9** | **0.5556** | **0.9212** | **Extreme small-sample tail overconfidence — clip/isotonic calibrate in prod!** |

---

## 2. Subgroup Performance & Fairness Audit (`research_audit/subgroup_calibration.csv`)

| Dimension | Subgroup | N | Pos Rate (%) | Mean Pred Prob | ROC-AUC | PR-AUC | Brier | ECE |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **Species** | Dog | 8,132 | 29.69% | 0.3030 | 0.7546 | 0.5535 | 0.1735 | 0.0106 |
| **Species** | Cat | 6,861 | 25.99% | 0.2488 | 0.7463 | 0.4980 | 0.1642 | 0.0150 |
| **AgeGroup** | `0–3m` (Baby) | 7,952 | 18.46% | 0.1939 | 0.7110 | 0.3713 | 0.1372 | 0.0181 |
| **AgeGroup** | `4–12m` (Young) | 4,259 | 38.08% | 0.3709 | **0.7004** | 0.5676 | 0.2096 | 0.0271 |
| **AgeGroup** | `13–36m` (Adult) | 1,824 | 42.82% | 0.4024 | 0.7430 | 0.6465 | 0.2037 | 0.0323 |
| **AgeGroup** | `>36m` (Senior) | 958 | 34.03% | 0.3283 | 0.7440 | 0.5688 | 0.1902 | **0.0390** |
| **Region** | Klang Valley (Selangor+KL) | 12,559 | 26.63% | 0.2694 | 0.7533 | 0.5158 | 0.1644 | 0.0089 |
| **Region** | **Other States** | **2,434** | **35.05%** | **0.3236** | **0.7346** | **0.5879** | **0.1942** | **0.0365** |

**Audit Findings & Required Product Mitigations:**
1. **Tail Overconfidence (`>0.85`):** Because `n=9` extreme predictions (`>0.90`) only realized `55.6%` positive rate, our production `ml/` pipeline applies **out-of-fold Isotonic / Platt calibration + explicit uncertainty bands** and **caps displayed confidence narratives below `90%`**.
2. **Regional Under-Prediction Outside Klang Valley:** Outside Selangor/KL, actual stagnation is `35.05%` vs `32.36%` predicted (`ECE = 0.0365`), and `Perlis (41380)` never appeared in train. UI warnings must flag regional uncertainty for non-Klang-Valley listings.
3. **Missing-Input Degradation (Fold 4):** Complete multimodal `0.7365` AUC degrades to `0.7066` without photos/Vision, `0.7210` without text/sentiment, and `0.6757` on tabular-only (`-0.0608` drop). Thus, live API & UI surface **explicit missing-data warnings and confidence widening** whenever photos or descriptions are absent.
4. **Ethical Restriction:** `AdoptionSpeed == 4` is right-censored historical non-adoption after 100 days — **never** a guaranteed future outcome, medical need, or pet quality metric.
