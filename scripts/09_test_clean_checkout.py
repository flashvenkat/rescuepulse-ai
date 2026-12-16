import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

PROJECT_ROOT = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI")


def main():
    """Verify a fresh clean-source checkout prepares model assets, builds frontend dist, boots backend, and scores fresh input."""
    with tempfile.TemporaryDirectory(prefix="rp_clean_build_") as tmp:
        stage = Path(tmp) / "RescuePulse_AI_Clean"
        stage.mkdir()

        # Copy clean tracked source tree (strictly excluding dist, node_modules, .db, raw data)
        for rel in [
            "backend",
            "scripts/prepare_assets.py",
            "frontend/package.json",
            "frontend/package-lock.json",
            "frontend/index.html",
            "frontend/tsconfig.json",
            "frontend/vite.config.ts",
            "frontend/src",
            "frontend/public/pet-media",
            "ml/__init__.py",
            "ml/features.py",
            "ml/artifacts",
            "research_audit/independent_audit_results.json",
        ]:
            src = PROJECT_ROOT / rel
            dst = stage / rel
            if src.is_dir():
                shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.db", "*.pyc", "node_modules", "dist"))
            else:
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)

        t0 = time.perf_counter()
        # 1. Sync model assets cleanly
        subprocess.run([sys.executable, "scripts/prepare_assets.py"], cwd=str(stage), check=True)
        # 2. Install frontend deps cleanly with npm ci --offline (or standard npm ci)
        npm_bin = "npm.cmd" if os.name == "nt" else "npm"
        subprocess.run([npm_bin, "ci", "--no-audit", "--no-fund", "--offline"], cwd=str(stage / "frontend"), check=True)
        # 3. Compile frontend dist
        subprocess.run([npm_bin, "run", "build"], cwd=str(stage / "frontend"), check=True)
        build_sec = round(time.perf_counter() - t0, 2)

        assert (stage / "frontend" / "dist" / "index.html").exists()
        assert (stage / "frontend" / "dist" / "models" / "rescue_risk_browser_lgbm.json").exists()

        # 4. Boot uvicorn from clean staged dir on ephemeral port 8019 and test health + fresh risk inference
        env = os.environ.copy()
        env["RESCUEPULSE_DB_PATH"] = str(Path(tmp) / "clean.db")
        env["APP_ENV"] = "development"
        env["DEMO_MODE"] = "true"
        logf = open(Path(tmp) / "clean_uv.log", "w", encoding="utf-8")
        proc = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "backend.app.main:app", "--host", "127.0.0.1", "--port", "8019"],
            cwd=str(stage),
            env=env,
            stdout=logf,
            stderr=subprocess.STDOUT,
        )
        try:
            ok = False
            for _ in range(40):
                try:
                    with urllib.request.urlopen("http://127.0.0.1:8019/api/v1/health", timeout=2) as r:
                        if r.status == 200:
                            ok = True
                            break
                except Exception:
                    time.sleep(0.35)
            assert ok, "Clean staged backend failed to start"

            # Check SPA root + model JSON + fresh ML assessment
            with urllib.request.urlopen("http://127.0.0.1:8019/", timeout=3) as r:
                assert r.status == 200 and b"RescuePulse" in r.read()
            with urllib.request.urlopen("http://127.0.0.1:8019/models/rescue_risk_browser_lgbm.json", timeout=3) as r:
                assert r.status == 200 and len(r.read()) > 50000

            req = urllib.request.Request(
                "http://127.0.0.1:8019/api/v1/ml/assess-risk",
                data=json.dumps({"name": "CleanBuildDog", "species": 1, "age_months": 30, "description": "Calm dog in Penang.", "state_id": 41327, "photo_amt": 2}).encode(),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=3) as r:
                pred = json.loads(r.read().decode())
                assert 0.01 <= pred["prolonged_stay_prob"] <= 0.92
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except Exception:
                proc.kill()
            logf.close()

    res = {
        "clean_checkout_status": "PASSED",
        "prepare_npm_ci_vite_sec": build_sec,
        "frontend_models_synced": True,
        "fresh_inference_verified": True,
        "docker_daemon_available": False,
        "docker_note": "Docker CLI v29.9.3 installed locally, but Docker Desktop daemon is offline (//./pipe/dockerDesktopLinuxEngine unavailable); live container build unexecuted.",
    }
    (PROJECT_ROOT / "tests" / "clean_build_report.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
