# RescuePulse AI — Financial Viability Analysis (Audited V2, MYR & USD)

> **License:** **CC BY 4.0** | **FX Reference (`[REFERENCE ASSUMPTION]`):** `1 USD = 4.45 MYR` | **Provider Verification Date:** `2026-12-16`  
> **Audit Changes Applied:** Removed unbuilt digital keepsake revenue (`Premium_Keepsake_MYR = RM0.00` across all scenarios), added a **`Zero-Free-Tier Stress (All Paid Infra = $31/mo)`** scenario, replaced hardcoded chart break-evens with live workbook calculations, and strictly separated **Measured Technical Costs**, **Public Provider Rates**, **Estimated Operating Reserves**, and **Hypothetical Revenue**.

---

## 1. Audited Scenario Matrix (Per 1,000 MAUs unless noted)

| Scenario | MAUs | CVR (%) | Donation Tx | Avg Gift (MYR) | Gross Total (MYR) | Gateway Fees (MYR) | Infra Subtotal (USD) | Full Op Cost (USD / MYR) | Net Welfare (MYR / USD) | Ratio (Rev / Infra) | Full Break-Even Tx |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Conservative** | 1,000 | 1.2% | 12.0 | RM20.00 | RM240.00 | RM13.20 | `$0.00` | `$30.00` / RM133.50 | **RM93.30** (`$20.97`) | `N/A` (`$0` infra) | `7.1 tx` |
| **Base** | 1,000 | 3.0% | 34.5 | RM35.00 | **RM1,507.50** | RM41.74 | `$5.50` | `$55.50` / RM246.98 | **RM1,218.78** (`$273.88`) | **61.59x** | `7.3 tx` |
| **Optimistic** | 1,000 | 6.0% | 78.0 | RM50.00 | RM4,900.00 | RM109.20 | `$36.50` | `$121.50` / RM540.68 | **RM4,250.12** (`$955.08`) | `30.17x` | `11.1 tx` |
| **Zero-Sponsor Stress** | 1,000 | 2.5% | 27.5 | RM30.00 | RM825.00 | RM31.63 | `$5.50` | `$45.50` / RM202.47 | **RM590.90** (`$132.79`) | `33.71x` | `7.0 tx` |
| **Zero-Donation Stress** | 1,000 | 0.0% | 0.0 | RM0.00 | RM0.00 | RM0.00 | `$0.00` | `$15.00` / RM66.75 | **-RM66.75** (`-$15.00`) | `0.0x` | — |
| **Zero-Free-Tier Stress** | 1,000 | 3.0% | 34.5 | RM35.00 | RM1,507.50 | RM41.74 | **`$31.00`** | `$81.00` / RM360.45 | **RM1,105.31** (`$248.38`) | `10.93x` | **`10.7 tx`** |
| **10x Traffic Stress** | 10,000 | 3.0% | 345.0 | RM35.00 | RM14,575.00 | RM417.45 | `$49.00` | `$319.00` / RM1,419.55 | **RM12,738.00** (`$2,862.47`) | **66.84x** | `42.0 tx` |

*Source:* Programmatically exported from `scripts/03_build_financial_model.py` into `financial/FINANCIAL_MODEL.xlsx` and `financial/COST_BENCHMARKS.csv`. Zero unimplemented keepsake revenue included (`RM0.00`).

---

## 2. Explicit Classification of Costs vs Revenue

| Category | Exact Assumption / Measurement | Epistemic Class | Verification Date & Source |
| --- | --- | --- | --- |
| **Edge Inference & Canvas CV** | Pure-JS LightGBM Browser-50 JSON + HTML5 Canvas QA (`0.00 MB` WASM, `<1 ms` CPU) | **`[MEASURED TECHNICAL COST]`** | Benchmarked locally `2026-12-16` (`ml/train_pipeline.py`) |
| **Static Hosting & Compute** | Cloudflare Pages `$0` / Workers Paid `$5/mo` (`10M` req) | **`[PUBLIC PROVIDER RATE]`** | Cloudflare published pricing (`2026-12-16`) |
| **Database & Object Storage** | Supabase Free (`$0`, pauses idle) -> Paid Postgres Pro (`$25/mo`) modeled in `Zero-Free-Tier` & `Optimistic` | **`[PUBLIC PROVIDER RATE]`** | Supabase published pricing (`2026-12-16`) |
| **Malaysian FPX & Card Rails** | ToyyibPay `RM1.00` flat, Billplz `RM1.25` Basic, Stripe MY `3.0% + RM1.00` | **`[PUBLIC PROVIDER RATE]`** | Gateway published rate schedules (`2026-12-16`) |
| **Manual Shelter KYC & Maint** | `$15–$85/mo` per 1,000 MAUs (`$270/mo` at 10k MAUs) | **`[ESTIMATED OPERATING COST]`** | Engineering allowance (unobserved operational invoice) |
| **Donor CVR, Gift & CSR Match** | `1.2%–6.0%` MAU CVR, `RM20–RM50` avg gift, `RM0–RM1,000` CSR pool, `RM0` keepsakes | **`[HYPOTHETICAL REVENUE]`** | Unverified hypothesis; historical data has `0` donation records |

---

## 3. Free-Tier Non-Permanence & Stress Protection
- **What happens if free database/hosting tiers are discontinued?** Under **`Zero-Free-Tier Stress`**, replacing free tiers with `$5/mo` compute + `$25/mo` managed PostgreSQL + `$1/mo` light server CPU (`$31/mo` infra) only lifts full break-even from `7.3` to **`10.7` sponsorships/month**, keeping `Base` monthly Net Welfare positive at **`RM1,105.31` (`$248.38`)**.
- **What happens at zero donations?** Fixed tech inference API costs remain `$0.00` (`-$15/mo` conservative admin ceiling).
