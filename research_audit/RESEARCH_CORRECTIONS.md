# RESEARCH CORRECTIONS LOG (PHASE 1 AUDIT)

All corrections below supersede prior claims from `PetFinder_AI_Fur_Good_Research` and are strictly enforced across `RescuePulse_AI`:

1. **WITHDRAWN — Medical Keyword Model (`AUC = 0.99229`):**
   - *Cause:* Circular target leakage (`kw_health` regex included `"healthy"` and predicted itself from TF-IDF tokens).
   - *Replacement:* Non-circular TF-IDF LogisticRegression predicting independent tabular injury status `Health in {2,3}` (`ROC-AUC = 0.80471`, `PR-AUC = 0.27308`) plus transparent non-circular injury keyword extractor (`Precision 0.2211, Recall 0.4272, F1 0.2914`).
2. **CORRECTED — Historical Description PII Rate (`38.56%` -> `0.00%` unmasked phones/emails, `0.31%` URLs):**
   - *Cause:* Prior regex matched generic words (`call`, `contact`, `pm`, `whatsapp`, `sms`), whereas PetFinder.my had already stripped raw phone numbers and emails from the Kaggle export.
   - *Action:* Preserve PrivacyShield for **fresh live user inputs**, validated on a reproducible 30-case synthetic PII suite (`P=1.000, R=1.000, F1=1.000`).
3. **CORRECTED — Duplicate-Aware Validation Splits (`5,595` -> `5,579` connected components):**
   - *Cause:* `19` duplicate primary images and `7` duplicate descriptions (`>=25` chars) spanned distinct `RescuerID`s.
   - *Action:* All Phase 5 models (`CatBoost`, `LightGBM`, `Calibrated Logistic`) train and evaluate exclusively on **Connected-Component Duplicate-Aware GroupKFold** (`CatBoost QWK = 0.38042`; `Long-Stay Risk AUC = 0.75182`).
4. **CORRECTED — Probability Calibration & Subgroup Guardrails:**
   - *Cause:* Audit revealed tail overconfidence (`n=9` above `0.90` -> `0.5556` actual) and higher ECE outside Klang Valley (`0.0365` vs `0.0089`).
   - *Action:* Fit out-of-fold Isotonic calibration, report 95% confidence intervals, display missing-feature uncertainty notices, and avoid presenting `AdoptionSpeed == 4` as guaranteed fate.
5. **CORRECTED — Financial Stress Testing:**
   - *Action:* Distinguish checkout-page CVR (`M+R Benchmarks`) from MAU-level CVR hypotheses, separate pure ToyyibPay FPX (`RM1.00`) from Card (`3% + RM1.00`), and add Zero-Sponsor, Zero-Donation, and Traffic-Spike stress tests.
