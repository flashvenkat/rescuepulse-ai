# Architecture Decisions Record (Audited V2)

| ADR # | Decision | Alternatives Rejected | Measured Justification (V2 Audit) |
| --- | --- | --- | --- |
| **ADR-01** | **Pure-JS LightGBM Browser-50 (`112.1 KB` / `27.3 KB` gz) over Browser ONNX WASM** | V1 `CatBoost 75` + `29.52 MB` WASM (`2.09 MB` ONNX) | `LightGBM Browser-50 + Nested Iso` scored higher ROC-AUC (`0.76308` vs `0.74614` V1) & lower ECE (`0.00544` vs `0.00868`), achieved **`0.0000` parity delta across 120 cases**, and eliminated **`29.52 MB`** browser WASM bloat completely. |
| **ADR-02** | **Route-Level `React.lazy` Splitting + FastAPI `GZipMiddleware` + Quantized PNGs** | Monolithic Vite JS bundle + uncompressed lossless PNGs | Cut clean-session Landing Page transfer from **`2,088 KB` -> `498.87 KB` (`0 KB` ML model payload)** and throttled 3G load from `23.2s` -> `6.26s`, loading only `27.97 KB` gzipped JSON upon `/risk-ai` navigation. |
| **ADR-03** | **Fail-Closed Secret Enforcement & Ephemeral Dev Key** | Static hardcoded dev fallback in `config.py` | Rejects weak/short/placeholder `AUTH_SECRET_KEY` when `APP_ENV=production` or `DEMO_MODE=false`; uses per-process CSPRNG key in local dev & suppresses `.demo` account seeding in prod. |
| **ADR-04** | **SQLite WAL + `DB_WRITE_LOCK` + Conditional SQL Atomic Guards** | Unlocked read-then-write updates | Prevents concurrent sponsor pool overspend (`budget_cap_myr`) and double-refund deduction races, verified by multi-threaded tests (`test_security_suite.py`). |
| **ADR-05** | **Exclude Unbuilt Keepsake Revenue (`RM0.00`) & Add Zero-Free-Tier Stress** | Phantom `RM100–RM800` keepsake line items | Enforces strict alignment between implemented UI features and modeled cash flows (`Zero-Free-Tier Paid Infra` stays profitable at `10.7` tx break-even). |
