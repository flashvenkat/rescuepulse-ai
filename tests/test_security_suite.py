import base64
import concurrent.futures
import json
import uuid

import pytest
from fastapi.testclient import TestClient

import backend.app.config as cfg
import backend.app.db as db_mod
from backend.app.config import validate_auth_secret
from backend.app.main import app
from backend.app.security import create_token, rate_limiter


@pytest.fixture()
def client(tmp_path, monkeypatch):
    test_db = str(tmp_path / "test_sec.db")
    monkeypatch.setenv("RESCUEPULSE_DB_PATH", test_db)
    monkeypatch.setattr(cfg, "DB_PATH", test_db)
    monkeypatch.setattr(db_mod, "DB_PATH", test_db)
    db_mod.init_and_seed(test_db)
    rate_limiter.reset()
    yield TestClient(app)
    rate_limiter.reset()


def login_as(client: TestClient, email: str, password: str) -> str:
    r = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200
    return r.json()["access_token"]


def test_fail_closed_production_secret_and_no_prod_demo_seeding(tmp_path):
    for bad in ("", "short", "a" * 40, "rescuepulse_local_dev_only_secret_key_change_in_prod", "CHANGE_ME_LOCAL_DEV_ONLY_RANDOM_HEX_SECRET"):
        with pytest.raises(RuntimeError):
            validate_auth_secret("production", False, bad)
        with pytest.raises(RuntimeError):
            validate_auth_secret("development", False, bad)

    strong = "K9!mP2#xL8$vR4@qZ7^nW1&bT5*cY0+jH"
    assert validate_auth_secret("production", False, strong) == strong

    s1 = validate_auth_secret("development", True, None)
    s2 = validate_auth_secret("development", True, None)
    assert len(s1) >= 64 and s1 != s2

    prod_db = str(tmp_path / "prod_empty.db")
    orig_env, orig_demo, orig_show = db_mod.APP_ENV, db_mod.DEMO_MODE, db_mod.ALLOW_PUBLIC_DEMO_SHOWCASE
    db_mod.APP_ENV, db_mod.DEMO_MODE, db_mod.ALLOW_PUBLIC_DEMO_SHOWCASE = "production", True, False
    try:
        db_mod.init_and_seed(prod_db)
        with db_mod.get_conn(prod_db) as conn:
            cnt = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
            assert cnt == 0
    finally:
        db_mod.APP_ENV, db_mod.DEMO_MODE, db_mod.ALLOW_PUBLIC_DEMO_SHOWCASE = orig_env, orig_demo, orig_show


def test_concurrent_sponsor_budget_and_double_refund_atomicity(client):
    spn_tok = login_as(client, "sponsor@rescuepulse.demo", "DemoSponsor2026!")
    sup_tok = login_as(client, "supporter@rescuepulse.demo", "DemoSupporter2026!")

    pool_res = client.post(
        "/api/v1/sponsor/pools",
        headers={"Authorization": f"Bearer {spn_tok}"},
        json={"brand_name": "RaceCheck CSR", "target_state": "Selangor", "budget_cap_myr": 50.0, "max_per_campaign_myr": 50.0},
    )
    assert pool_res.status_code == 200
    pid = pool_res.json()["pool_id"]

    def try_alloc(_):
        return client.post(
            "/api/v1/sponsor/allocate",
            headers={"Authorization": f"Bearer {spn_tok}"},
            json={"pool_id": pid, "campaign_id": "cmp_oyen", "amount_myr": 25.0},
        ).status_code

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        codes = list(ex.map(try_alloc, range(6)))
    assert codes.count(200) == 2
    assert codes.count(400) == 4

    chk = client.post(
        "/api/v1/sponsorships/checkout",
        headers={"Authorization": f"Bearer {sup_tok}", "Idempotency-Key": f"conc-refund-{uuid.uuid4()}"},
        json={"campaign_id": "cmp_boba", "amount_myr": 30.0},
    )
    assert chk.status_code == 200
    spn_id = chk.json()["sponsorship_id"]

    def try_refund(_):
        return client.post(
            f"/api/v1/sponsorships/{spn_id}/action",
            headers={"Authorization": f"Bearer {sup_tok}"},
            json={"action": "refund_sim"},
        ).status_code

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        rcodes = list(ex.map(try_refund, range(4)))
    assert rcodes.count(200) == 1
    assert rcodes.count(409) == 3


def test_seed_isolation_and_path_traversal_blocked(client):
    adm_tok = login_as(client, "admin@rescuepulse.demo", "DemoAdmin2026!")
    r_rev = client.post(
        "/api/v1/admin/review-queue/rev_demo_1/resolve",
        headers={"Authorization": f"Bearer {adm_tok}"},
        json={"status": "rejected", "reviewer_note": "Demo resilience test"},
    )
    assert r_rev.status_code == 200
    pet_check = client.get("/api/v1/pets/pet_demo_melur")
    assert pet_check.status_code == 200 and pet_check.json()["status"] == "active"

    trav = client.get("/../../backend/app/config.py")
    assert "AUTH_SECRET_KEY" not in trav.text


def test_jwt_tampering_alg_none_and_expired_rejected(client):
    sup_tok = login_as(client, "supporter@rescuepulse.demo", "DemoSupporter2026!")
    parts = sup_tok.split(".")

    hdr_none = base64.urlsafe_b64encode(json.dumps({"alg": "none", "typ": "JWT"}).encode()).rstrip(b"=").decode()
    pay_admin = base64.urlsafe_b64encode(json.dumps({"sub": "usr_admin_1", "role": "admin", "exp": 9999999999}).encode()).rstrip(b"=").decode()
    forged_none = f"{hdr_none}.{pay_admin}."
    assert client.get("/api/v1/admin/review-queue", headers={"Authorization": f"Bearer {forged_none}"}).status_code == 401

    forged_tamper = f"{parts[0]}.{pay_admin}.{parts[2]}"
    assert client.get("/api/v1/admin/review-queue", headers={"Authorization": f"Bearer {forged_tamper}"}).status_code == 401

    expired_tok = create_token("usr_admin_1", "admin@rescuepulse.demo", "admin", "Admin", ttl_sec=-30)
    assert client.get("/api/v1/admin/review-queue", headers={"Authorization": f"Bearer {expired_tok}"}).status_code == 401


def test_rbac_privilege_boundaries(client):
    sup_tok = login_as(client, "supporter@rescuepulse.demo", "DemoSupporter2026!")
    resc_tok = login_as(client, "rescuer@rescuepulse.demo", "DemoRescuer2026!")

    assert client.get("/api/v1/admin/review-queue", headers={"Authorization": f"Bearer {sup_tok}"}).status_code == 403
    assert client.post("/api/v1/sponsor/pools", headers={"Authorization": f"Bearer {sup_tok}"}, json={"brand_name": "X", "budget_cap_myr": 50, "max_per_campaign_myr": 10}).status_code == 403
    assert client.post("/api/v1/pets", headers={"Authorization": f"Bearer {sup_tok}"}, json={"name": "X", "species": 1, "age_months": 12, "description": "Valid test rescue notes.", "campaign_title": "Test Title", "target_myr": 100}).status_code == 403

    spn_tok = login_as(client, "sponsor@rescuepulse.demo", "DemoSponsor2026!")
    assert client.post("/api/v1/expenses", headers={"Authorization": f"Bearer {spn_tok}"}, json={"campaign_id": "cmp_tuah", "category": "Food", "description": "Test", "amount_myr": 10}).status_code == 403
    assert client.get("/api/v1/admin/review-queue", headers={"Authorization": f"Bearer {resc_tok}"}).status_code == 403


def test_sqli_parameterization_and_csp_headers(client):
    r_search = client.get("/api/v1/pets", params={"search": "' OR 1=1 --; DROP TABLE pets; --"})
    assert r_search.status_code == 200
    assert len(r_search.json()["items"]) == 0
    assert r_search.headers.get("X-Content-Type-Options") == "nosniff"
    assert r_search.headers.get("X-Frame-Options") == "DENY"
    assert "script-src 'self'" in (r_search.headers.get("Content-Security-Policy") or "")

    assert client.get("/api/v1/pets/pet_demo_tuah' UNION SELECT 1,2,3--").status_code == 404
    assert client.get("/api/v1/pets/pet_demo_tuah").status_code == 200


def test_file_upload_spoofing_and_rate_limiting(client):
    bad_file = client.post("/api/v1/ml/analyze-photo", files={"file": ("evil.jpg", b"<html><script>alert(1)</script></html>", "image/jpeg")})
    assert bad_file.status_code == 400
    empty_file = client.post("/api/v1/ml/analyze-photo", files={"file": ("empty.png", b"", "image/png")})
    assert empty_file.status_code == 400

    orig_max = rate_limiter.max_per_min
    rate_limiter.max_per_min = 10
    try:
        statuses = [client.get("/api/v1/health").status_code for _ in range(15)]
    finally:
        rate_limiter.max_per_min = orig_max
    assert 200 in statuses
    assert 429 in statuses


def test_payment_integrity_and_zero_secrets_exposed(client):
    sup_tok = login_as(client, "supporter@rescuepulse.demo", "DemoSupporter2026!")
    spn_tok = login_as(client, "sponsor@rescuepulse.demo", "DemoSponsor2026!")

    h = client.get("/api/v1/health").json()
    assert h["allow_real_payments"] is False
    assert h["demo_mode"] is True

    assert client.post("/api/v1/sponsorships/checkout", headers={"Authorization": f"Bearer {sup_tok}"}, json={"campaign_id": "cmp_tuah", "amount_myr": 25}).status_code == 400
    assert client.post("/api/v1/sponsorships/checkout", headers={"Authorization": f"Bearer {sup_tok}", "Idempotency-Key": "neg-test-key"}, json={"campaign_id": "cmp_tuah", "amount_myr": -50}).status_code == 422

    r_ok = client.post("/api/v1/sponsorships/checkout", headers={"Authorization": f"Bearer {sup_tok}", "Idempotency-Key": f"sec-idem-{uuid.uuid4()}"}, json={"campaign_id": "cmp_tuah", "amount_myr": 25})
    assert r_ok.status_code == 200
    spn_id = r_ok.json()["sponsorship_id"]

    r_cross = client.post(f"/api/v1/sponsorships/{spn_id}/action", headers={"Authorization": f"Bearer {spn_tok}"}, json={"action": "refund_sim"})
    assert r_cross.status_code == 403
