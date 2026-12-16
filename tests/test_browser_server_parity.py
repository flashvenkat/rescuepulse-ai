import json
import random
import subprocess
from pathlib import Path

from backend.app.ml_service import RescueMLService

PROJECT_ROOT = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI")


def build_120_fresh_inputs():
    rng = random.Random(2026)
    descs = [
        "",
        "Short rescue note",
        "Gentle senior mixed breed waiting in Penang! Vaccinated, sterilized, loves soft bedding and walks nicely.",
        "URGENT!! Puppy found with minor wound and fever near Klang market. Tolong bantu kucing atau anjing ini! 我很乖",
        "Playful 4-month calico kitten, litter trained, friendly around kids. Needs booster shot before home adoption.",
        "Calm adult cat resting indoors after surgery. Very manja and affectionate with quiet owners!",
    ]
    states = [41326, 41401, 41327, 41336, 41324, 41342, 41345]
    breeds = [307, 266, 179, 285, 265, 254]
    cases = []
    for i in range(120):
        has_pq = (i % 4 != 0)
        pq = (
            {
                "width": rng.choice([256, 480, 640, 1024]),
                "height": rng.choice([256, 480, 720, 1024]),
                "aspect_ratio": round(rng.uniform(0.7, 1.5), 4),
                "brightness_mean": round(rng.uniform(42.0, 215.0), 2),
                "contrast_std": round(rng.uniform(18.0, 78.0), 2),
                "laplacian_var": round(rng.uniform(35.0, 820.0), 2),
                "saturation_mean": round(rng.uniform(15.0, 125.0), 2),
                "colorfulness": round(rng.uniform(10.0, 65.0), 2),
                "edge_density": round(rng.uniform(0.01, 0.14), 5),
                "center_focus_ratio": round(rng.uniform(0.65, 1.45), 4),
            }
            if has_pq
            else None
        )
        cases.append(
            {
                "name": "" if i % 7 == 0 else ("Unnamed Puppy" if i % 11 == 0 else f"PetCase_{i}"),
                "species": 1 if i % 2 == 0 else 2,
                "age_months": rng.choice([1, 2, 3, 6, 12, 24, 48, 84, 140]),
                "breed1": rng.choice(breeds),
                "breed2": rng.choice([0, 0, 307]),
                "gender": rng.choice([1, 2, 3]),
                "maturity_size": rng.choice([1, 2, 3, 4]),
                "fur_length": rng.choice([1, 2, 3]),
                "vaccinated": rng.choice([1, 2, 3]),
                "dewormed": rng.choice([1, 2, 3]),
                "sterilized": rng.choice([1, 2, 3]),
                "health": rng.choice([1, 1, 1, 2, 3]),
                "quantity": rng.choice([1, 1, 1, 2, 4]),
                "fee": rng.choice([0, 0, 0, 20, 50, 150]),
                "state_id": rng.choice(states),
                "photo_amt": rng.choice([0, 1, 3, 6]) if has_pq else 0,
                "description": rng.choice(descs),
                "photo_quality": pq,
            }
        )
    return cases


def test_browser_server_120_fresh_input_parity():
    svc = RescueMLService()
    assert svc.loaded
    cases = build_120_fresh_inputs()
    srv_probs = [svc.assess_risk(c)["prolonged_stay_prob"] for c in cases]

    # Run the EXACT TypeScript module (frontend/src/lib/edgeMl.ts) via Vitest/Node runner using a lightweight Node ESM script on built or Vite transform
    # Use Node + TypeScript strippable check via Vite ssrLoadModule / vitest node script cleanly
    node_script = r"""
import fs from 'node:fs';
import { createServer } from 'vite';

const server = await createServer({ root: process.cwd(), server: { middlewareMode: true }, appType: 'custom' });
try {
  const mod = await server.ssrLoadModule('/src/lib/edgeMl.ts');
  const modelJson = JSON.parse(fs.readFileSync('./public/models/rescue_risk_browser_lgbm.json', 'utf8'));
  const cases = JSON.parse(fs.readFileSync(process.env.CASES_PATH, 'utf8'));
  const results = cases.map((c) => {
    const vec = mod.extractBrowser50Features(c);
    const { calProb } = mod.evaluateLgbmJson(modelJson, vec);
    return Number(calProb.toFixed(4));
  });
  process.stdout.write(JSON.stringify(results));
} finally {
  await server.close();
}
"""
    tmp_cases = PROJECT_ROOT / "tests" / "_tmp_parity_cases.json"
    tmp_script = PROJECT_ROOT / "frontend" / "_tmp_parity_runner.mjs"
    try:
        tmp_cases.write_text(json.dumps(cases), encoding="utf-8")
        tmp_script.write_text(node_script, encoding="utf-8")
        proc = subprocess.run(
            ["node", str(tmp_script)],
            cwd=str(PROJECT_ROOT / "frontend"),
            env={**__import__("os").environ, "CASES_PATH": str(tmp_cases)},
            capture_output=True,
            text=True,
            check=True,
        )
        js_probs = json.loads(proc.stdout.strip())
    finally:
        tmp_cases.unlink(missing_ok=True)
        tmp_script.unlink(missing_ok=True)

    assert len(js_probs) == 120
    diffs = [round(abs(a - b), 6) for a, b in zip(srv_probs, js_probs)]
    max_diff = max(diffs)
    mean_diff = sum(diffs) / len(diffs)

    report = {
        "n_cases": len(cases),
        "server_runtime": "LightGBM Browser-50 + Nested Isotonic (Python CPU)",
        "browser_runtime": "Pure JS LightGBM Browser-50 + Isotonic (edgeMl.ts via Vite SSR)",
        "max_abs_diff": max_diff,
        "mean_abs_diff": round(mean_diff, 8),
        "exact_match_count_1e4": sum(1 for d in diffs if d <= 0.0001),
        "sample_pairs": [{"case": i, "server": srv_probs[i], "browser": js_probs[i], "diff": diffs[i]} for i in range(10)],
    }
    (PROJECT_ROOT / "tests" / "parity_120_cases_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    assert max_diff <= 0.0002, f"Browser/server parity mismatch: max_diff={max_diff}, report={report['sample_pairs']}"
