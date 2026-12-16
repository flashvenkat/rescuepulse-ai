# RescuePulse AI — Adopt. Sponsor. Save Lives.

**Submission Target:** Kaggle PetFinder.my — AI Fur Good Hackathon (Main Track + Budget Deployment Award)  
**Live App:** https://rescuepulse-ai.onrender.com  
**3-Min Demo Video:** https://youtu.be/RQVNXcgaTSg  
**Repository:** https://github.com/flashvenkat/rescuepulse-ai  
**Code License:** MIT ([LICENSE](LICENSE)) | **Documentation & Research License:** CC BY 4.0

> **Simulation & Ethics Notice:** All transactions, payment checkouts, donation counters, and corporate sponsor pools operate strictly in **local demonstration simulation mode** (`ALLOW_REAL_PAYMENTS=false`). Historical Kaggle PetFinder.my records are NOT redistributed inside this repository. Prolonged-stay risk scores never hide listings, imply medical severity, or claim donation propensity.

## 1. What RescuePulse AI Does

In the historical Malaysian PetFinder.my dataset (`14,993` train / `3,972` test listings across `5,595` rescuers), **27.99% of pets** stayed unadopted beyond 100 days (`AdoptionSpeed == 4`) while **67.61% of rescuers** posted single listings without shelter backing. **RescuePulse AI** pairs **zero-WASM, zero-API-bill browser ML (`LightGBM Browser-50`)** with an **Adopt or Sponsor** workflow that converts non-adopting portal visitors into transparent monthly **Virtual Fosters** (`RM15`, `RM25`, `RM50`, or custom) matched by budget-capped CSR pools, alongside bilingual `EN/BM` structured campaigns, HTML5 Canvas photo QA (`PawStudio`), and automated contact redaction (`PrivacyShield`).

## 2. Validated V2 Results (Leak-Free Nested CV & Exact Server/Browser Parity)

| Metric / Benchmark | V2 Measured Result | Verification Scope |
| --- | --- | --- |
| **Selected: `LightGBM Browser-50 + Nested Isotonic`** | **`ROC-AUC = 0.76308`** `[0.74869, 0.77686]`, `PR-AUC = 0.54497`, **`ECE = 0.00544`** | 5×3 nested duplicate-aware `GroupKFold` (`5,579` groups, 500-bootstrap CIs) |
| **Pure-JS Browser Model Artifact** | `112.1 KB` raw / **`27.3 KB` gzipped**, **`0.00 MB` WASM** | Lazy-loaded strictly on `/risk-ai` (`0.0 KB` ML on `/`) |
| **Server-vs-Browser Parity Suite** | **`120 / 120` exact** (`max_abs_diff = 0.0000`) | Python CPU (`0.5111 ms` warm) vs Browser JS (`0.1 ms` warm, `39.6 ms` cold E2E) |
| **Wire Payload (Clean Browser Trace)** | Landing `/`: **`498.88 KB`** (`628.3 ms` desktop); `/risk-ai`: **`41.50 KB`** incremental | Vite code-splitting + FastAPI GZip + quantized portraits |
| **Non-Circular Injury Extraction** | `ROC-AUC = 0.80471`, `PR-AUC = 0.27308` | Withdrew V1 circular keyword artifact (`0.99229`); predicts tabular `Health in {2,3}` |
| **PrivacyShield PII Filter (Synthetic Suite)** | `Precision = 1.00`, `Recall = 1.00`, `F1 = 1.00` | 30 synthetic Malaysian/international contact test strings |
| **Audited Operating Cost (1,000 MAUs)** | **`$0.00/mo`** (Conservative) / **`$5.50/mo`** (Base) / **`$31.00/mo`** (Zero-Free-Tier) | Base full op w/ human KYC `$55.50/mo`, break-even `7.3` tx (`RM0.00` keepsake) |
| **Accessibility & Security Tests** | **`0` `axe-core` WCAG 2.1 AA violations** (`15/15` routes), `14/14` Pytest, `3/3` Vitest | Fail-closed prod auth, atomic CSR/refund locks, `409` idempotency, `429` limits |

## 3. Quick Local Setup & Verification

### Prerequisites
- Python 3.12+, Node.js 20+ (or Docker Engine)

### Start Locally (Unified Port `8000`)
```powershell
pip install -r requirements.txt
python scripts/prepare_assets.py
cd frontend
npm ci
npm run build
cd ..
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```
Open **`http://127.0.0.1:8000`** (visit `/demo` for 1-click Demo Supporter, Rescuer, Sponsor, and Admin sign-in).

### Docker Container Build & Run
```powershell
docker build -f deployment/Dockerfile -t rescuepulse-ai:v2 .
docker run -d --name rescuepulse-v2 -p 8000:8000 rescuepulse-ai:v2
```

### Reproducing ML Pipeline & Tests
```powershell
python -m ml.train_pipeline
python scripts/prepare_assets.py
python scripts/03_build_financial_model.py
pytest tests/ -v
cd frontend; npm test
```

## 4. Repository Structure
- `backend/` — FastAPI server, SQLite WAL persistence, fail-closed auth (`AUTH_SECRET_KEY`), atomic CSR/refund locks, PrivacyShield, simulated FPX/Stripe adapter, LightGBM Browser-50 inference.
- `frontend/` — React 19 + TypeScript + Tailwind CSS lazy-split SPA (`15` accessible routes) + Pure-JS LightGBM evaluator (`edgeMl.ts`) + HTML5 Canvas PawStudio.
- `ml/` — Leak-free 5×3 nested duplicate-aware `GroupKFold` training, isotonic calibration, cluster bootstrap CIs, ONNX tensor validation, and Pure-JS model export.
- `notebooks/` — Portable Kaggle Notebook `RescuePulse_AI_Kaggle_Notebook.ipynb`.
- `research_audit/`, `financial/`, `security/`, `deployment/`, `docs/`, `submission/`, `tests/`, `scripts/`.
