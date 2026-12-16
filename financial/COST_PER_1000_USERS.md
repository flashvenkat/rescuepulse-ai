# Operating Cost Breakdown per 1,000 Monthly Active Users (Audited V2)

> **License:** **CC BY 4.0** | **Reference FX:** `1 USD = 4.45 MYR` | **Source CSV:** [`financial/COST_BENCHMARKS.csv`](COST_BENCHMARKS.csv)

| Cost Component per 1k MAUs | Conservative | Base | Zero-Sponsor | Zero-Donation | Zero-Free-Tier (All Paid) | Optimistic | 10k MAUs (per 1k) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Cloud Infra Subtotal (USD)** | **$0.00** | **$5.50** | **$5.50** | **$0.00** | **`$31.00`** | `$36.50` | **`$4.90`** |
| Hosting | `$0.00` | `$5.00` | `$5.00` | `$0.00` | `$5.00` | `$10.00` | `$2.00` |
| Database & Object Storage | `$0.00` | `$0.00` | `$0.00` | `$0.00` | `$25.00` | `$25.00` | `$2.50` |
| ML & CV Inference | `$0.00` | `$0.50` | `$0.50` | `$0.00` | `$1.00` | `$1.50` | `$0.40` |
| **Est. Moderation & Maint (USD)** | `$30.00` | `$50.00` | `$40.00` | `$15.00` | `$50.00` | `$85.00` | `$27.00` |
| **Total Operating Cost (USD / MYR)** | `$30.00` / RM133.50 | `$55.50` / RM246.98 | `$45.50` / RM202.47 | `$15.00` / RM66.75 | `$81.00` / RM360.45 | `$121.50` / RM540.68 | `$31.90` / RM141.96 |
| **Cost per MAU (USD)** | `$0.0300` | `$0.0555` | `$0.0455` | `$0.0150` | `$0.0810` | `$0.1215` | **`$0.0319`** |
| **Cost per Sponsorship (USD)** | `$2.50` | `$1.61` | `$1.65` | `N/A` | `$2.35` | `$1.56` | **`$0.92`** |

*Key Cost Guarantee:* Pure-JS LightGBM Browser-50 execution eliminates both third-party GPU/LLM API charges (`$0.00`) AND unnecessary multi-megabyte client WASM transfers on non-inference routes.
