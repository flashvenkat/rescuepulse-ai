# RescuePulse AI — Adopt. Sponsor. Save Lives.

**Competition:** Kaggle PetFinder.my — AI Fur Good Hackathon (Main Track & Budget Deployment Award)  
**Repository:** https://github.com/flashvenkat/rescuepulse-ai (MIT Code / CC BY 4.0 Docs) | **Live App:** https://rescuepulse-ai.onrender.com | **3-Min Demo:** https://youtu.be/RQVNXcgaTSg  
**Kaggle Notebook:** https://www.kaggle.com/code/rushendrasagar/rescuepulse-ai-v2-leak-free (`KernelWorkerStatus.COMPLETE`, `0` errors)

---

## 1. Problem & Digital Fundraising Mechanism

In the historical PetFinder.my archive (`14,993` train / `3,972` test records across `5,595` rescuers), **27.99% of rescued pets** remained unadopted past 100 days (`AdoptionSpeed == 4`), while **67.61%** of rescuers listed only a single pet. Meanwhile, thousands of empathetic city residents browse adoption feeds daily knowing apartment rules or travel stop them from adopting right away.

**RescuePulse AI** solves both constraints via an **Adopt or Sponsor** engine paired with zero-API-cost edge intelligence: it flags animals statistically at risk of prolonged stays, assists solo rescuers in building safe bilingual (`English / Bahasa Melayu`) structured campaigns with instant contact-number redaction, and converts non-adopting visitors into simulated **Virtual Fosters** (`RM15`, `RM25`, `RM50`, or custom) matched by budget-capped CSR pools. **Strict Ethical Guardrail:** Predicted stay-risk never hides animals, implies veterinary urgency, or predicts donation revenue.

---

## 2. Independent Audits & Corrected ML Methodology

Independent review of our V1 prototype identified cross-fold `TruncatedSVD` basis inconsistency (`svd_oof`), post-hoc calibration sharing outer validation labels, and an architectural browser/server mismatch where client inference zeroed `25` SVD dimensions while loading a `29.52 MB` ONNX WASM binary.

We rebuilt the pipeline (`ml/train_pipeline.py`, `notebooks/RescuePulse_AI_Kaggle_Notebook.ipynb`) cleanly around **5-Fold Outer x 3-Fold Inner Nested Duplicate-Aware `GroupKFold`** across **`5,579` connected components** (linking shared `RescuerID`, identical primary photo SHA-256, and identical normalized descriptions `>=25` chars):
- Zero `TfidfVectorizer` or `TruncatedSVD` information leaves training splits (`tr`); all hyperparameter tuning and `IsotonicRegression` calibration fit strictly inside inner `tr` folds.
- We withdrew V1's circular `0.99229` medical keyword score and kept non-circular `LogisticRegression + TF-IDF` predicting independent tabular injury (`Health in {2,3}`, `ROC-AUC = 0.80471`, `PR-AUC = 0.27308`).
- We benchmarked Logistic Regression, Decision Tree, Random Forest, LightGBM, XGBoost, and CatBoost (`ONNX`) head-to-head across `Tabular-25`, `Browser-50` (`25` tabular + `14` direct NLP + `11` Canvas/OpenCV CV, zero external APIs), and `Multimodal-75` (fold-safe SVD), adding 500-resample cluster bootstrap 95% CIs.

### Validated Model Selection & Before-vs-After Evidence (`n = 14,993`)

| Model & Feature Scope | ROC-AUC [95% CI] | PR-AUC | Brier | 10-bin ECE | Artifact Size | WASM Download |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| *Retired V1 (`svd_oof` leaky CatBoost 75 + Iso)* | `0.74614` | `0.51461` | `0.17040` | `0.00868` | `2,089.6 KB` | `29.52 MB` |
| Majority Prior Baseline (`0` feats) | `0.47889` | `0.26932` | `0.20170` | `0.00000` | `0.2 KB` | `0.00 MB` |
| Logistic Regression (`Browser-50`) | `0.73224` `[0.718, 0.746]` | `0.50979` | `0.17393` | `0.01172` | `2.5 KB` | `0.00 MB` |
| LightGBM (`Multimodal-75`, Fold SVD + Iso) | `0.75652` `[0.743, 0.771]` | `0.53408` | `0.16770` | `0.00780` | `900.0 KB` | `0.00 MB` |
| CatBoost ONNX (`Browser-50` + Nested Iso) | `0.76422` `[0.751, 0.777]` | `0.54655` | `0.16524` | `0.00494` | `696.2 KB` | `29.52 MB` |
| **Selected: LightGBM (`Browser-50` + Nested Iso)** | **`0.76308` `[0.749, 0.777]`** | **`0.54497`** | **`0.16550`** | **`0.00544`** | **`112.1 KB` (`27.3` gz)** | **`0.00 MB`** |

Selecting **LightGBM `Browser-50`** (`180` trees, `15` leaves, `lr=0.04`) outperformed V1 (`+0.01694` ROC-AUC, `+0.03036` PR-AUC, ECE down `0.00868 -> 0.00544`), improved non-Klang Valley calibration (`ECE 0.0254` vs `0.0069` in KL/Selangor; Dogs `0.7705` / Cats `0.7512`), and exported to **pure JavaScript tree arrays** (`112.1 KB` raw / **`27.3 KB` gzipped**), eliminating all `29.52 MB` client WASM bloat. Held-out Fold 4 missing-input ablation verified graceful degradation from `0.7458` complete AUC down to `0.7111` without photo CV signals—directly validating missing-photo UI prompts.

### Verified Server-vs-Browser Parity, Speed & Wire Footprint
- **120-Case Parity Suite (`tests/test_browser_server_parity.py`):** Running identical inputs through Python `LightGBM` (`0.5111 ms` warm CPU) and TypeScript `edgeMl.ts` (`39.6 ms` cold, `0.1 ms` warm in live Chromium E2E) achieved **`max_abs_diff = 0.0000`** (`120/120` exact).
- **Inspecting ONNX Output Tensors:** Separate CatBoost ONNX audit explicitly checked input `'features'` and output `'predictions'` float tensor shape (`max diff = 1.2e-7`), rejecting blind `outputs[0]` indexing assumptions.
- **Lazy Code Splitting + GZip:** Landing Page (`/`) transfers **`498.88 KB`** total (`628.3 ms` desktop / `6.25s` emulated 750 kbps 3G) with **`0.0 KB` ML model payload**. Navigating to `/risk-ai` lazily fetches only **`41.50 KB` incremental transfer (`27.97 KB` gzipped model; `667.3 ms` desktop / `1,817.9 ms` 3G)**.

---

## 3. Product Architecture, Security Hardening & QA

Built on **FastAPI + SQLite WAL + React 19 + TypeScript + Tailwind** across 15 accessible routes:
- **Virtual Foster Simulation & Impact Ledger:** Models Malaysian FPX (`ToyyibPay RM1.00` retaining `RM24.00` on `RM25`, `Billplz RM1.25`) vs Card (`3% + RM1.00`) strictly with `ALLOW_REAL_PAYMENTS=false` and SQLite `CHECK (is_simulated = 1)`. Separates Simulated Contributions, Rescuer-Reported Expenses, and Independently Verified Expenses (`0` in demo).
- **Production Security Hardening (`tests/test_security_suite.py`):** Fail-closed `validate_auth_secret()` rejects missing/short/known weak secrets in non-demo/production modes and generates ephemeral CSPRNG dev secrets; production DB init skips `.demo` seed accounts; `DB_WRITE_LOCK` + atomic SQL conditions prevent concurrent sponsor pool overspending and double-refund balance races (`2/2` legal matches + `1/4` refund verified under concurrent threads); PBKDF2-SHA256 + strict HS256 JWT (`alg:none` blocked), `script-src 'self'` CSP, JPEG/PNG magic-byte checks, `HTTP 429` rate limit, and PrivacyShield (`1.00 F1` on `30` synthetic tests; `0.00%` raw phones/emails in historical CSVs) protect all endpoints.
- **Verification Counts:** **`14/14`** Pytest (incl. 120-case parity & concurrency tests), **`3/3`** Vitest, Vite production build clean, **`12/12`** Playwright E2E + mobile `390x844` drawer, **`0` `axe-core` WCAG 2.1 AA violations across 15 routes**, narrated **`149.32s` (`4,686.6 KB`, `1280x720 H.264 + AAC`)** walkthrough MP4, Docker `29.9.3` Linux container (`rescuepulse-ai:v2`, `936.81 MB`, live `/api/v1/ml/assess-risk` `8.68 ms`, fail-closed prod `exit=1`), clean-checkout build (`11.88s`), **Kaggle Cloud notebook verified (`KernelWorkerStatus.COMPLETE` in `1,457.37s`, `LightGBM Browser-50` `0.76138` AUC / `0.00675` ECE)**, `0` prod `npm` vulnerabilities (`3` dev-only Vitest advisories).

---

## 4. Budget Viability & Honest Limitations (`1 USD = 4.45 MYR`)

| Scenario (1k MAUs except 10x) | Gross (Hyp.) | Cloud Infra | Full Op Cost | Net Welfare | Full BE Tx |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Conservative** (`1.2%` CVR, RM20) | RM240.00 | `$0.00` | `$30.00` | RM93.30 | `7.1` |
| **Base** (`3.0%` CVR, RM35 + RM300 CSR) | RM1,507.50 | **`$5.50`** | `$55.50` | **RM1,218.78** | **`7.3`** |
| **Zero-Sponsor Stress** (`RM0` CSR) | RM825.00 | `$5.50` | `$45.50` | RM590.90 | `7.0` |
| **Zero-Donation Stress** (`0` tx) | RM0.00 | `$0.00` | `$15.00` | -RM66.75 | — |
| **Zero-Free-Tier Paid Stress** | RM1,507.50 | **`$31.00`** | `$81.00` | RM1,105.31 | `10.7` |
| **10x Traffic (`10k` MAUs)** | RM14,575.00 | `$49.00` | `$319.00` | RM12,738.00 | `42.0` |

*Transparency Disclosure:* Zero unbuilt digital keepsake revenue is claimed (`RM0.00`). Historical PetFinder data has **no donation labels**, and `0` live shelter volunteers were surveyed prior to submission (a 10–20 volunteer usability protocol and analysis script are staged in `docs/pilot/`). All code is **MIT**-licensed and documentation **CC BY 4.0**.
