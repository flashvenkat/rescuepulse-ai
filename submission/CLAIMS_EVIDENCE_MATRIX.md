# V2 Claims-to-Evidence Traceability Matrix

Every quantitative and engineering claim across `KAGGLE_WRITEUP_FINAL.md`, `DEMO_SCRIPT.md`, and the web UI maps directly to an executed file inside `RescuePulse_AI`:

| Claim | Exact V2 Verified Metric / Fact | Verifiable Local Artifact |
| --- | --- | --- |
| Historical dataset inventory | `163,871` files; `14,993` train / `3,972` test; `5,595` train rescuers; `27.99%` `AdoptionSpeed == 4`; `67.61%` solo rescuers | `research_audit/independent_audit_results.json` |
| Circular medical AUC withdrawal | Withdrawn `0.99229` (`kw_health` P `0.049`); replaced by non-circular TF-IDF `Health in {2,3}` (`ROC-AUC 0.80471`, `PR-AUC 0.27308`) | `research_audit/RESEARCH_AUDIT.md`, `independent_audit_results.json` |
| Historical PII & PrivacyShield | Historical raw strict phones/emails `0.00%` (URLs/FB `0.31%`); PrivacyShield `1.0000 F1` (`TP=18, FP=0, FN=0, TN=12` on `30` synthetic cases) | `research_audit/independent_audit_results.json`, `privacy_shield_synthetic_eval.json` |
| Nested duplicate-aware CV | `5,579` groups (`19` shared primary images + `7` shared descriptions merged); `5x3` outer/inner nested `GroupKFold`, zero `svd_oof` leakage | `ml/artifacts/training_summary.json`, `docs/LEAKAGE_CORRECTION_REPORT.md` |
| Selected `LightGBM Browser-50 + Nested Iso` | `ROC-AUC = 0.76308 [0.74869, 0.77686]`, `PR-AUC = 0.54497`, `Brier = 0.16550`, **`ECE = 0.00544`**, `112.1 KB` JS (`27.3 KB` gz), **`0.00 MB` WASM** | `docs/MODEL_COMPARISON_WITH_CI.csv`, `docs/INFERENCE_BENCHMARKS.csv` |
| Before -> After vs V1 CatBoost | `0.74614 -> 0.76308` ROC-AUC (`+0.01694`), `0.51461 -> 0.54497` PR-AUC, `0.00868 -> 0.00544` ECE, `29.52 MB -> 0.00 MB` client WASM | `docs/MODEL_COMPARISON_V1_BEFORE_FIX.csv`, `docs/MODEL_COMPARISON_WITH_CI.csv` |
| V2 Subgroup & Ablation checks | Dogs `0.7705`/`0.0063`, Cats `0.7512`/`0.00518`, Klang Valley `0.7629`/`0.00690`, Other States `0.7519`/`0.02544`; Fold 4 zero-photo drop `0.7458 -> 0.7111` | `docs/SUBGROUP_METRICS_V2.csv`, `docs/MISSING_INPUT_ROBUSTNESS.csv` |
| 120-case Server/Browser parity | **`max_abs_diff = 0.0000`** (`120/120` exact); ONNX separate CatBoost tensor `'predictions'` diff `1.2e-07` | `tests/parity_120_cases_report.json`, `ml/artifacts/training_summary.json` |
| Live Browser E2E & Lazy Network | Landing `/` **`498.88 KB` (`0.0 KB` ML, `628.3 ms` desktop / `6.25s` 3G)**; `/risk-ai` **`41.50 KB` inc. (`27.97 KB` gz model)**; Chrome E2E `0.6659` vs `0.6659` (`Delta 0.0000`, `39.6 ms` cold / `0.1 ms` warm, Server `18.133 ms`) | `tests/accessibility_and_network_report.json`, `tests/e2e_report.json` |
| Automated QA, Security, Clean Build | `14/14` Pytest, `3/3` Vitest, Vite build `1.67s`, `12/12` E2E, **`0` `axe-core` violations across 15 routes**, clean-checkout `11.88s`, Notebook `5/5` (`110.64s`), `0` prod `npm` vulns | `tests/TEST_RESULTS.md`, `tests/clean_build_report.json`, `notebooks/notebook_smoke_test.json` |
| Financial Audited Scenarios & Pilot | Base `$5.50` infra (`RM1,218.78` net, `7.3` BE tx), Zero-Free-Tier **`$31.00`** (`RM1,105.31` net, `10.7` BE tx), Keepsake **`RM0.00`**, Pilot `n=0` (`NO_PARTICIPANTS_YET`) | `financial/COST_BENCHMARKS.csv`, `docs/pilot/pilot_responses_template.csv` |
