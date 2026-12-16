# FINANCIAL ASSUMPTIONS AUDIT

**Audited Source:** `C:\Users\mrush\Downloads\PetFinder_AI_Fur_Good_Research\15_FINANCIAL_VIABILITY.md` & `tables/financial_viability_scenarios.csv`

---

## 1. Cost Line-Item Verification

| Line Item | Prior Claim | Audit Check & Public Documentation Status | Required Refinement |
|---|---|---|---|
| **Cloudflare Workers / Pages** | `$0` Free (100k req/day) / `$5/mo` Paid (10M req, free egress) | **VERIFIED** against Cloudflare published Workers pricing (`$5/mo` base, zero egress fees). Allowed for commercial/nonprofit apps. | Keep Cloudflare Pages (`$0`) + Workers (`$0–$5/mo`). |
| **Vercel Hobby Tier** | `$0` (100 GB bandwidth), non-commercial only | **VERIFIED** (`Hobby` strictly prohibits commercial usage; Pro is `$20/mo/seat`). | Do NOT assume Vercel `$0` for live monetization; use Cloudflare Pages/Workers. |
| **Supabase Free / Pro** | `$0` Free (`500 MB`, pauses after 7 days inactivity) / `$25/mo` Pro | **VERIFIED.** Note: Free tier auto-pauses after 1 week idle (`risk` for low-traffic demos) and caps at 500 MB. | Include `$0` SQLite/Turso or `$5–$25/mo` always-on DB option in stress scenarios. |
| **ToyyibPay FPX** | `RM1.00` flat per successful transaction, `RM0` monthly | **VERIFIED** against ToyyibPay published standard Malaysian FPX pricing. | Note: **RM1.00 flat = 6.67% drag on RM15 gift** vs **2.00% on RM50**; prior Base model blended `0.5% + RM1.00`, so make pure FPX `RM1.00` vs Stripe `3% + RM1.00` strictly explicit! |
| **Billplz FPX** | `RM1.25`/tx (Basic free) / `RM0.75`/tx (RM999/yr Standard) | **VERIFIED** against Billplz pricing; RM999/yr only breaks even above `~2,000` tx/year. | Model Basic `RM1.25` unless tx volume > 167/mo. |
| **Stripe Malaysia** | `3% + RM1.00` domestic (`+1%` international, `+2%` FX) | **VERIFIED** against Stripe Malaysia published fee table. | Clearly separate FPX (`RM1.00`) vs Card (`3% + RM1.00`) in cost calculator. |
| **Moderation & Fraud Labor** | `$30/mo` (`RM133.50`) in Base per 1,000 MAUs | **UNVERIFIED ASSUMPTION — OPTIMISTIC IF HIGH SOLO RESCUER CHURN.** At 1k MAUs, manual shelter/vet KYC can consume more admin time if unverified rescuers surge. | Add explicit moderation labor sensitivity (`$30–$120/mo`) and zero-donation stress test in Phase 8 `FINANCIAL_MODEL.xlsx`. |
| **Conversion Rate & Avg Gift** | `1.5%–7.0%` MAU CVR, `RM20–RM50` avg gift, `1.15x` repeat multiplier | **UNVERIFIED HYPOTHESIS.** M+R Benchmarks (`8–16%` checkout-page CVR) measures *visitors who reached a checkout page*, not total portal MAUs! | Explicitly add **Zero-Sponsor Scenario**, **Zero-Donation Stress Test**, and **10x Traffic Stress Test** in Phase 8 so judges see downside cash burn transparently. |
| **FX Rate (`1 USD = 4.45 MYR`)** | Used `4.45 MYR/USD` | **REFERENCE ASSUMPTION** (FX fluctuates daily). | Label `1 USD = 4.45 MYR` explicitly as a static planning benchmark. |
