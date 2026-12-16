import os
import secrets
from pathlib import Path
from typing import Optional

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ML_ARTIFACTS_DIR = PROJECT_ROOT / "ml" / "artifacts"
FRONTEND_DIST_DIR = PROJECT_ROOT / "frontend" / "dist"

KNOWN_WEAK_SECRETS = {
    "",
    "rescuepulse_local_dev_only_secret_key_change_in_prod",
    "change_me_local_dev_only_random_hex_secret",
    "changeme",
    "secret",
    "password",
    "dev",
    "test",
    "rescuepulse",
}


def validate_auth_secret(app_env: str, demo_mode: bool, raw_secret: Optional[str]) -> str:
    """
    Fail-closed production secret enforcement.
    - In production / non-demo mode: rejects missing, short (<32 chars), low-entropy (<10 unique chars),
      or known dev fallback secrets.
    - In local development / test mode when omitted: generates a random ephemeral per-process CSPRNG key
      rather than using any predictable static string.
    """
    is_local_dev = app_env.lower() in ("development", "test", "ci") and demo_mode
    val = (raw_secret or "").strip()

    if not is_local_dev:
        if not val:
            raise RuntimeError("FAIL-CLOSED SECURITY ERROR: AUTH_SECRET_KEY must be set in production or non-demo environments.")
        if val.lower() in KNOWN_WEAK_SECRETS or "change_me" in val.lower() or "local_dev" in val.lower():
            raise RuntimeError("FAIL-CLOSED SECURITY ERROR: Known weak or development AUTH_SECRET_KEY rejected in production.")
        if len(val) < 32:
            raise RuntimeError("FAIL-CLOSED SECURITY ERROR: AUTH_SECRET_KEY must be at least 32 characters in production.")
        if len(set(val)) < 10:
            raise RuntimeError("FAIL-CLOSED SECURITY ERROR: AUTH_SECRET_KEY has insufficient character entropy.")
        return val

    if not val:
        return secrets.token_hex(32)
    if val.lower() in KNOWN_WEAK_SECRETS:
        return secrets.token_hex(32)
    return val


APP_ENV = os.getenv("APP_ENV", "development").strip().lower()
DEMO_MODE = os.getenv("DEMO_MODE", "true").lower() == "true"
ALLOW_PUBLIC_DEMO_SHOWCASE = os.getenv("ALLOW_PUBLIC_DEMO_SHOWCASE", "false").lower() == "true"
ALLOW_REAL_PAYMENTS = False  # Hard-disabled across competition builds regardless of env vars

AUTH_SECRET_KEY = validate_auth_secret(APP_ENV, DEMO_MODE, os.getenv("AUTH_SECRET_KEY"))
DB_PATH = os.getenv("RESCUEPULSE_DB_PATH", str(PROJECT_ROOT / "backend" / "rescuepulse_demo.db"))

RATE_LIMIT_PER_MIN = int(os.getenv("RATE_LIMIT_PER_MIN", "120"))
MAX_UPLOAD_BYTES = int(os.getenv("MAX_UPLOAD_BYTES", str(5 * 1024 * 1024)))
DAILY_SPONSOR_CAP_MYR = float(os.getenv("DAILY_SPONSOR_CAP_MYR", "10000.0"))
CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173,http://127.0.0.1:8000").split(",") if o.strip()]
