import json
import secrets
import shutil
import time
from pathlib import Path
from huggingface_hub import HfApi

PROJECT_ROOT = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI")
STAGE_DIR = PROJECT_ROOT / "clean_build_tmp" / "hf_space_stage"
REPO_ID = "mepokemon/rescuepulse-ai"

SKIP_DIRS = {"node_modules", "dist", ".vite", "__pycache__", ".pytest_cache", ".git"}
SKIP_SUFFIXES = {".db", ".sqlite", ".sqlite3", ".log", ".pyc", ".tsbuildinfo"}


def copy_tree_clean(src: Path, dst: Path):
    for p in src.rglob("*"):
        rel = p.relative_to(src)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if p.is_file():
            if p.suffix.lower() in SKIP_SUFFIXES or p.name.startswith(".env"):
                continue
            target = dst / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, target)


def stage_space_bundle():
    if STAGE_DIR.exists():
        shutil.rmtree(STAGE_DIR)
    STAGE_DIR.mkdir(parents=True, exist_ok=True)

    # Root Dockerfile + HF Space YAML README + .dockerignore
    shutil.copy2(PROJECT_ROOT / "deployment" / "Dockerfile", STAGE_DIR / "Dockerfile")
    shutil.copy2(PROJECT_ROOT / "deployment" / "hf_space_README.md", STAGE_DIR / "README.md")
    shutil.copy2(PROJECT_ROOT / ".dockerignore", STAGE_DIR / ".dockerignore")

    # Minimal runtime directories required by Dockerfile
    copy_tree_clean(PROJECT_ROOT / "backend", STAGE_DIR / "backend")
    copy_tree_clean(PROJECT_ROOT / "frontend", STAGE_DIR / "frontend")
    (STAGE_DIR / "ml").mkdir(parents=True, exist_ok=True)
    shutil.copy2(PROJECT_ROOT / "ml" / "__init__.py", STAGE_DIR / "ml" / "__init__.py")
    shutil.copy2(PROJECT_ROOT / "ml" / "features.py", STAGE_DIR / "ml" / "features.py")
    copy_tree_clean(PROJECT_ROOT / "ml" / "artifacts", STAGE_DIR / "ml" / "artifacts")
    (STAGE_DIR / "scripts").mkdir(parents=True, exist_ok=True)
    shutil.copy2(PROJECT_ROOT / "scripts" / "prepare_assets.py", STAGE_DIR / "scripts" / "prepare_assets.py")
    (STAGE_DIR / "research_audit").mkdir(parents=True, exist_ok=True)
    shutil.copy2(
        PROJECT_ROOT / "research_audit" / "independent_audit_results.json",
        STAGE_DIR / "research_audit" / "independent_audit_results.json",
    )
    staged_files = list(STAGE_DIR.rglob("*"))
    print(f"Staged {sum(1 for f in staged_files if f.is_file())} files in {STAGE_DIR}")


def main():
    api = HfApi()
    me = api.whoami()
    username = me.get("name")
    assert username == "mepokemon", f"Unexpected HF user: {username}"

    # Verify cpu-basic is free ($0)
    hw = {h.name: h for h in api.list_spaces_hardware()}
    assert hw["cpu-basic"].unit_cost_usd == 0, "cpu-basic is no longer $0!"
    print(f"Verified HF user={username}, canPay={me.get('canPay')}, cpu-basic cost=${hw['cpu-basic'].unit_cost_usd}/min")

    # Create or reuse public Docker Space on free cpu-basic
    url = api.create_repo(
        repo_id=REPO_ID,
        repo_type="space",
        space_sdk="docker",
        space_hardware="cpu-basic",
        private=False,
        exist_ok=True,
    )
    print(f"Space repo ready: {url}")

    # Configure fail-closed secret (never printed!) and required production-demo variables
    secret_val = secrets.token_urlsafe(36)
    api.add_space_secret(repo_id=REPO_ID, key="AUTH_SECRET_KEY", value=secret_val)
    variables = {
        "APP_ENV": "production",
        "DEMO_MODE": "true",
        "ALLOW_PUBLIC_DEMO_SHOWCASE": "true",
        "ALLOW_REAL_PAYMENTS": "false",
        "RESCUEPULSE_DB_PATH": "/tmp/rescuepulse_demo.db",
        "PORT": "8000",
    }
    for k, v in variables.items():
        api.add_space_variable(repo_id=REPO_ID, key=k, value=v)
    print("Configured Space secret AUTH_SECRET_KEY (hidden) + 6 production-demo variables.")

    stage_space_bundle()
    commit = api.upload_folder(
        folder_path=str(STAGE_DIR),
        repo_id=REPO_ID,
        repo_type="space",
        commit_message="Deploy RescuePulse AI V3 public Docker showcase (cpu-basic)",
    )
    print("Uploaded Space files cleanly:", getattr(commit, "commit_url", "OK"))

    # Poll Space runtime stage up to ~6 minutes
    for step in range(36):
        rt = api.get_space_runtime(repo_id=REPO_ID)
        stage = getattr(rt, "stage", None)
        hw_cur = getattr(rt, "hardware", None)
        print(f"[{step*10:3d}s] stage={stage} hardware={hw_cur}")
        if stage in ("RUNNING", "RUNTIME_ERROR", "BUILD_ERROR", "CONFIG_ERROR"):
            break
        time.sleep(10)

    info = api.space_info(repo_id=REPO_ID)
    rt = api.get_space_runtime(repo_id=REPO_ID)
    live_url = f"https://{REPO_ID.replace('/', '-')}.hf.space"
    out = {
        "repo_id": REPO_ID,
        "space_page_url": f"https://huggingface.co/spaces/{REPO_ID}",
        "live_https_url": live_url,
        "stage": getattr(rt, "stage", None),
        "hardware": getattr(rt, "hardware", None),
        "sdk": getattr(info, "sdk", None),
    }
    out_path = PROJECT_ROOT / "tests" / "hf_space_deploy_report.json"
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))
    if out["stage"] != "RUNNING":
        raise SystemExit(f"Space did not reach RUNNING stage: {out['stage']}")


if __name__ == "__main__":
    main()
