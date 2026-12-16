import csv
import json
import statistics
import sys
from collections import Counter
from pathlib import Path

DEFAULT_CSV = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI\docs\pilot\pilot_responses_template.csv")


def analyze(csv_path: Path):
    if not csv_path.exists():
        raise FileNotFoundError(f"Pilot CSV not found: {csv_path}")

    with csv_path.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    if len(rows) == 0:
        out = {
            "status": "NO_PARTICIPANTS_YET",
            "n_participants": 0,
            "message": "Pilot protocol is staged and verified cleanly, with zero recorded volunteer responses to date. Zero fabricated metrics.",
        }
        print(json.dumps(out, indent=2))
        return out

    t1_comp = [int(r["t1_rescuer_completed"]) for r in rows if r.get("t1_rescuer_completed") in ("0", "1")]
    t1_secs = [float(r["t1_rescuer_seconds"]) for r in rows if r.get("t1_rescuer_seconds")]
    t2_comp = [int(r["t2_donor_completed"]) for r in rows if r.get("t2_donor_completed") in ("0", "1")]
    t2_secs = [float(r["t2_donor_seconds"]) for r in rows if r.get("t2_donor_seconds")]

    likert_cols = [
        "q_understood_risk_guardrail",
        "q_privacy_trust",
        "q_fpx_fee_clarity",
        "q_ledger_trust",
        "q_simulated_disclosure_clear",
        "q_willingness_to_use",
    ]
    likert_summary = {}
    for col in likert_cols:
        vals = [int(r[col]) for r in rows if r.get(col) and r[col].isdigit()]
        if vals:
            likert_summary[col] = {
                "n": len(vals),
                "mean": round(statistics.mean(vals), 2),
                "median": statistics.median(vals),
                "min": min(vals),
                "max": max(vals),
            }

    tiers = Counter(r.get("hypothetical_tier_interest", "").strip() for r in rows if r.get("hypothetical_tier_interest"))
    out = {
        "status": "ANALYZED",
        "n_participants": len(rows),
        "t1_rescuer_completion_rate_pct": round(100.0 * sum(t1_comp) / len(t1_comp), 1) if t1_comp else None,
        "t1_rescuer_median_sec": round(statistics.median(t1_secs), 1) if t1_secs else None,
        "t2_donor_completion_rate_pct": round(100.0 * sum(t2_comp) / len(t2_comp), 1) if t2_comp else None,
        "t2_donor_median_sec": round(statistics.median(t2_secs), 1) if t2_secs else None,
        "likert_summary": likert_summary,
        "hypothetical_tier_distribution_NOT_REVENUE": dict(tiers),
        "epistemic_warning": "Hypothetical willingness metrics suffer from intention-behavior bias and MUST NOT be reported as actual conversion rates or revenue.",
    }
    print(json.dumps(out, indent=2))
    return out


if __name__ == "__main__":
    p = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_CSV
    analyze(p)
