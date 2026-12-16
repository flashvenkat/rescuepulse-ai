# Performance & Browser Wire Footprint Report (Audited V2)

> **Benchmark Sources:** `docs/INFERENCE_BENCHMARKS.csv`, `tests/e2e_report.json`, Chrome DevTools Protocol trace `tests/accessibility_and_network_report.json`.

## 1. Before-vs-After Browser Wire Size & Speed (Desktop vs Throttled 750 kbps 3G Mobile)

| Optimization Milestone | Landing Total Wire (KB) | Landing ML / WASM (KB) | `/risk-ai` Wire Incremental (KB) | `/risk-ai` Model Wire (KB) | Desktop Landing ms | 3G Mobile Landing ms | 3G `/risk-ai` + Infer ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **V1 Shipped** (`CatBoost 2.09 MB + 29.52 MB WASM`) | ~`800+` JS + `29.52 MB` WASM if eager | Up to `29.52 MB` WASM | `2,089.6 KB` ONNX + WASM | `~2,090+ KB` | `1,158 ms` | *Heavy mobile drag* | — |
| **V2 Phase A** (Pure-JS LGBM + Lazy Splitting, pre-GZip PNGs) | `2,088.01 KB` (`4` raw PNGs `1.78 MB`) | **`0.00 KB`** | `137.11 KB` | `112.71 KB` (raw JSON) | `681.3 ms` | `23,215.2 ms` | `2,914.4 ms` |
| **V2 Final (`GZipMiddleware` + Quantized PNGs + Lazy Splitting)** | **`498.88 KB`** | **`0.00 KB`** | **`41.50 KB`** | **`27.97 KB` gz** | **`628.3 ms`** | **`6,254.4 ms`** (`-73%`) | **`1,817.9 ms`** |

- **Vite Bundle Breakdown (`1.72s` clean build):** Core shell `index-*.js` reduced from `795.44 KB` (`228.07 KB` gz) -> **`283.01 KB` (`90.31 KB` gz)**; each secondary page lazily loads as a tiny **`1.5–4.9 KB` gzipped** chunk.
- **Browser Caching:** Immutable hashed assets (`/assets/*`) emit `Cache-Control: public, max-age=31536000, immutable`; `/models/*` and `/pet-media/*` emit `Cache-Control: public, max-age=86400`.

## 2. Inference Latency & Server/Browser Parity (`tests/parity_120_cases_report.json`)

| Runtime | Artifact Size | Cold (ms) | Warm (ms) | Parity Delta (`120` Fresh Cases) |
| --- | ---: | ---: | ---: | --- |
| **Server LightGBM Browser-50 (`CPU`)** | `314.3 KB` (`joblib`) | `0.747` (py raw) | `0.511` (`18.1 ms` full API w/ drivers) | Reference |
| **Browser Pure-JS LightGBM (`edgeMl.ts` Live E2E)** | `112.1 KB` (`27.97 KB` gz wire) | **`39.6 ms`** (E2E) | **`0.1 ms`** (E2E) | **`max_abs_diff = 0.0000` (`120/120` exact)** |
| **CatBoost Browser-50 ONNX (`Server Audit Check`)** | `696.2 KB` (requires `29.52 MB` WASM if browser) | `2.308` (CPU) | `0.352` (CPU) | `1.2e-7` vs native CatBoost |
| **Pure-JS Logistic Fallback (`LR-50`)** | `1.5 KB` (`0.8 KB` gz) | `0.501` | `0.165` | `5.0e-8` vs Python LR |
