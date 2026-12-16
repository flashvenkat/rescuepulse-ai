# PHASE 2 — FINAL PROJECT DEFINITION & SCOPE MATRIX

**Working Project Name:** **RESCUEPULSE AI**  
**Tagline:** *Adopt. Sponsor. Save Lives.*  
**Primary Objective:** Strong **Main Track ($20,000)** entry targeting the **Budget Deployment Award ($5,000)** (with secondary alignment to Community Engagement and Premium Feature via optional zero-cost modules).  
**Core Concept:** A lean, low-cost digital fundraising platform that helps shelters and individual rescuers sustain animals facing prolonged adoption stays (`AdoptionSpeed = 4`) by converting non-adopting portal visitors into **Virtual Foster** supporters, backed by calibrated adoption-stagnation ML, deterministic PrivacyShield PII protection, browser-side PawStudio photo QA, and a transparent simulated Impact Ledger.

> **Ethical & Scientific Guardrail:** RescuePulse AI **never** equates predicted prolonged-adoption risk with medical urgency, donation conversion probability, or an animal's inherent worth, and **never** automatically hides or penalizes any animal based on model predictions.

---

## Feature Scope Classification & Rubric Mapping

| Feature / Module | Priority Tier | Primary Target Rubric Impact | Scope Decision & Engineering Justification |
|---|---|---|---|
| **Module 1: RescueRisk AI** (Calibrated Long-Stay Risk + Uncertainty + Profile Tips) | **MANDATORY** | Data Science (30), UX (20) | Uses validated `5-fold Duplicate-Aware GroupKFold` LightGBM/CatBoost/Logistic calibrated probabilities, Brier/ECE metrics, missing-data warnings, and actionable profile tips on fresh inputs. |
| **Module 2: Adopt or Sponsor Discovery** (Browse, Filter, Adoption Inquiry vs Virtual Foster) | **MANDATORY** | Impact (30), UX (20) | Converts browsing traffic who cannot adopt into monthly/one-time simulated virtual foster sponsors with transparent fee/allocation visibility. |
| **Module 3: Virtual Foster Checkout Sim** (RM15/25/50/Custom, Recurring Sim, Receipts, Cancel) | **MANDATORY** | Impact (30), Cost (10) | Provider-independent adapter demonstrating FPX `RM1.00` flat vs Card `3% + RM1.00` economics, idempotent receipts, failure simulation, and preference/cancellation management. |
| **Module 4: Smart Campaign Builder** (Field-locked EN/BM Story, Care Milestones, Preview) | **MANDATORY** | Impact (30), UX (20) | Deterministic bilingual EN/BM story structuring grounded strictly in verified form fields (zero hallucinated vet claims), itemized care goals, accessibility checks, and human review gate. |
| **Module 5: PrivacyShield PII Guard** (Phone, Email, WhatsApp, Handle, Address, IC Detection) | **MANDATORY** | Safety/Compliance, UX (20) | Real-time regex + human-reviewable redaction protecting rescuers from exposing personal contact info; evaluated on reproducible precision/recall benchmark. |
| **Module 6: Impact Ledger** (Simulated Contributions vs Reported Expenses, Milestones, Audit Trail) | **MANDATORY** | Impact (30), Trust | Transparently separates `[SIMULATED CONTRIBUTION]` from `[RESCUER-REPORTED EXPENSE]` and `[INDEPENDENTLY VERIFIED EXPENSE]`, avoiding misleading blockchain claims. |
| **Module 7: Sponsor Dashboard** (Campaign Selection, Budget Caps, Verified Action Allocation, Export) | **RECOMMENDED** | Impact (30), Community ($5k) | Demonstrates corporate CSR / pet-brand matched micro-grant allocation with strict daily/campaign budget caps and CSV/JSON export. |
| **Module 8: Abuse Prevention** (Rate Limit, Idempotency, Replay Guard, RBAC, Review Queue, IsolationForest) | **MANDATORY** | Safety, Impact (30) | Protects simulated payment flows and listings with idempotency keys, server-side RBAC, SHA-256/dHash duplicate photo screening, and `IsolationForest` *suspicious-pattern indicators* routed to manual review. |
| **Module 9: PawStudio (Browser CV QA & Card Preview)** (Blur, Brightness, Contrast, Res, Crop, Keepsake) | **RECOMMENDED** | UX (20), Premium ($5k) | Implemented purely client-side via HTML5 Canvas + JS convolution (`$0` server GPU) to detect blur/darkness/low-res and generate non-deceptive exposure enhancement + shareable keepsake cards. |
| **Module 10: Edge AI Engine** (ONNX Runtime / ONNX Runtime Web / Browser JS Parity Benchmarks) | **MANDATORY** | Cost (10), Budget ($5k), DS (30) | Benchmarks Python CPU vs ONNX Runtime vs Browser JS quantized inference (`<1 MB` artifacts, `<2 ms` latency, `<1e-5` parity) so operating cost stays near `$0–$5.50/mo` per 1k MAUs. |
| **Real Payment Gateway Live Keys / Production Settlement** | **DEFERRED** | N/A (Restricted) | Explicitly deferred per competition & safety rules; requires KYC, verified charity escrow, and explicit user authorization. |
| **Collaborative Filtering Donor Recommender** | **DEFERRED** | Data Science (30) | Deferred honestly because historical dataset contains zero user click/donation logs; content-based matching only until live opt-in telemetry exists. |
| **Cloud GPU Diffusion Pet Portraits / Hosted LLM Copywriter** | **DEFERRED** | Cost (10) | Deferred intentionally — hosted LLM/GPU APIs burn `~13%` of gross inflows and break the Budget Deployment `<$5/mo` margin goal. |
