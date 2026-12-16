import io
import os
import uuid
import pytest
from PIL import Image, ImageFilter

@pytest.fixture()
def client(tmp_path, monkeypatch):
    test_db = tmp_path / "test_rescuepulse.db"
    monkeypatch.setenv("RESCUEPULSE_DB_PATH", str(test_db))
    import backend.app.config as cfg
    import backend.app.db as db_mod
    monkeypatch.setattr(cfg, "DB_PATH", str(test_db))
    monkeypatch.setattr(db_mod, "DB_PATH", str(test_db))
    db_mod.init_and_seed(str(test_db))

    from backend.app.security import rate_limiter
    rate_limiter.reset()

    from fastapi.testclient import TestClient
    from backend.app.main import app
    return TestClient(app)


def login_token(client, email: str, password: str) -> str:
    r = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200, r.text
    return r.json()["access_token"]


def test_health_and_demo_guardrails(client):
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    body = r.json()
    assert body["demo_mode"] is True
    assert body["allow_real_payments"] is False
    assert body["ml_loaded"] is True
    assert r.headers.get("X-Content-Type-Options") == "nosniff"
    assert r.headers.get("X-Frame-Options") == "DENY"


def test_ml_assess_risk_fresh_and_missing_inputs(client):
    # Complete fresh input
    r1 = client.post("/api/v1/ml/assess-risk", json={
        "name": "Buddy", "species": 1, "age_months": 60, "breed1": 307,
        "vaccinated": 1, "sterilized": 1, "health": 1, "state_id": 41327,
        "photo_amt": 3, "description": "Gentle senior rescue dog waiting patiently for an indoor family.",
        "photo_quality": {"width": 500, "height": 500, "aspect_ratio": 1.0, "brightness_mean": 130, "contrast_std": 55, "laplacian_var": 400, "saturation_mean": 60, "colorfulness": 30, "edge_density": 0.05, "center_focus_ratio": 1.2}
    })
    assert r1.status_code == 200
    b1 = r1.json()
    assert 0.01 <= b1["prolonged_stay_prob"] <= 0.92
    assert len(b1["uncertainty_interval"]) == 2
    assert b1["server_inference_ms"] < 200

    # Sparse / missing inputs should trigger missing-data warnings and wider CI
    r2 = client.post("/api/v1/ml/assess-risk", json={
        "name": "", "species": 2, "age_months": 2, "vaccinated": 3, "sterilized": 3, "photo_amt": 0, "description": ""
    })
    assert r2.status_code == 200
    b2 = r2.json()
    assert len(b2["missing_data_warnings"]) >= 3
    w1 = b1["uncertainty_interval"][1] - b1["uncertainty_interval"][0]
    w2 = b2["uncertainty_interval"][1] - b2["uncertainty_interval"][0]
    assert w2 >= w1


def test_privacy_shield_redaction_and_campaign_creation(client):
    scan = client.post("/api/v1/privacy/scan", json={
        "text": "Call Ali at 012-345 6789 or ali.rescue@mail.my, No. 12, Jalan Damai, Taman Jaya."
    })
    assert scan.status_code == 200
    sb = scan.json()
    assert sb["has_pii"] is True
    assert sb["total_redactions"] == 3
    assert "012-345 6789" not in sb["redacted_text"]
    assert "ali.rescue@mail.my" not in sb["redacted_text"]

    # Unauthorized rescuer creation rejected
    unauth = client.post("/api/v1/pets", json={"name": "Test"})
    assert unauth.status_code == 401

    supporter_tok = login_token(client, "supporter@rescuepulse.demo", "DemoSupporter2026!")
    forbid = client.post("/api/v1/pets", headers={"Authorization": f"Bearer {supporter_tok}"}, json={
        "name": "Test", "species": 1, "age_months": 4, "description": "Valid test description", "campaign_title": "Test Title", "target_myr": 100
    })
    assert forbid.status_code == 403

    rescuer_tok = login_token(client, "rescuer@rescuepulse.demo", "DemoRescuer2026!")
    created = client.post("/api/v1/pets", headers={"Authorization": f"Bearer {rescuer_tok}"}, json={
        "name": "Suri", "species": 2, "age_months": 18, "breed_primary": "Domestic Short Hair",
        "breed1_id": 266, "gender": 2, "maturity_size": 2, "fur_length": 1,
        "vaccinated": 2, "dewormed": 1, "sterilized": 2, "health_status": 1,
        "quantity": 1, "adoption_fee_myr": 0, "state_id": 41326,
        "description": "Suri was rescued near Subang. Please call 017-9988776 or email suri@example.org.",
        "campaign_title": "Suri Spay & Care Support",
        "target_myr": 150.0,
        "care_milestones": [{"item": "Spay & Vaccine", "target_myr": 150.0}],
        "human_reviewed": True,
    })
    assert created.status_code == 200, created.text
    cb = created.json()
    assert cb["privacy_scan"]["total_redactions"] == 2
    pet_get = client.get(f"/api/v1/pets/{cb['pet_id']}").json()
    assert "017-9988776" not in pet_get["description_redacted"]
    assert "suri@example.org" not in pet_get["description_redacted"]


def test_adoption_inquiry_and_checkout_idempotency_and_failures(client):
    # Adoption inquiry
    inq = client.post("/api/v1/inquiries", json={
        "pet_id": "pet_demo_tuah",
        "inquirer_name": "Farah",
        "household_note": "Quiet landed house with fenced yard. Reach me at 012-1112233."
    })
    assert inq.status_code == 200
    assert inq.json()["status"] == "demo_inquiry_submitted"

    tok = login_token(client, "supporter@rescuepulse.demo", "DemoSupporter2026!")
    hdrs = {"Authorization": f"Bearer {tok}", "Idempotency-Key": f"idem-{uuid.uuid4()}"}

    # Simulated payment succeeds
    ok = client.post("/api/v1/sponsorships/checkout", headers=hdrs, json={
        "campaign_id": "cmp_tuah", "amount_myr": 25.0, "payment_rail": "toyyibpay_fpx_sim",
        "frequency": "monthly_sim", "allocation_category": "Veterinary Care", "simulate_outcome": "success"
    })
    assert ok.status_code == 200
    ob = ok.json()
    assert ob["is_simulated"] is True
    assert ob["status"] == "simulated_succeeded"
    assert ob["gateway_fee_myr"] == 1.0
    assert ob["net_allocation_myr"] == 24.0

    # Duplicate / replay with same Idempotency-Key MUST be rejected (409)
    dup = client.post("/api/v1/sponsorships/checkout", headers=hdrs, json={
        "campaign_id": "cmp_tuah", "amount_myr": 25.0, "payment_rail": "toyyibpay_fpx_sim",
        "frequency": "monthly_sim", "allocation_category": "Veterinary Care", "simulate_outcome": "success"
    })
    assert dup.status_code == 409

    # Simulated payment failure
    fail = client.post("/api/v1/sponsorships/checkout", headers={"Authorization": f"Bearer {tok}", "Idempotency-Key": f"idem-{uuid.uuid4()}"}, json={
        "campaign_id": "cmp_tuah", "amount_myr": 25.0, "payment_rail": "stripe_card_sim",
        "frequency": "one_time", "allocation_category": "Food", "simulate_outcome": "failed"
    })
    assert fail.status_code == 200
    assert fail.json()["status"] == "simulated_failed"
    assert fail.json()["net_allocation_myr"] == 0.0

    # Ledger reflects update cleanly
    led = client.get("/api/v1/ledger?campaign_id=cmp_tuah").json()
    assert any(x["receipt_code"] == ob["receipt_code"] for x in led["simulated_contributions"])


def test_sponsor_budget_caps_and_admin_rbac_and_upload_validation(client):
    sup_tok = login_token(client, "supporter@rescuepulse.demo", "DemoSupporter2026!")
    spn_tok = login_token(client, "sponsor@rescuepulse.demo", "DemoSponsor2026!")
    adm_tok = login_token(client, "admin@rescuepulse.demo", "DemoAdmin2026!")

    # Non-admin blocked from admin queue
    assert client.get("/api/v1/admin/review-queue", headers={"Authorization": f"Bearer {sup_tok}"}).status_code == 403
    assert client.get("/api/v1/admin/review-queue", headers={"Authorization": f"Bearer {spn_tok}"}).status_code == 403
    adm_q = client.get("/api/v1/admin/review-queue", headers={"Authorization": f"Bearer {adm_tok}"})
    assert adm_q.status_code == 200
    assert len(adm_q.json()["review_queue"]) >= 2

    # Sponsor budget cap enforcement
    pool = client.post("/api/v1/sponsor/pools", headers={"Authorization": f"Bearer {spn_tok}"}, json={
        "brand_name": "PetCare Test CSR", "target_state": "Selangor", "budget_cap_myr": 60.0, "max_per_campaign_myr": 40.0
    })
    assert pool.status_code == 200
    pid = pool.json()["pool_id"]

    # Exceeding per-campaign limit fails
    over_cmp = client.post("/api/v1/sponsor/allocate", headers={"Authorization": f"Bearer {spn_tok}"}, json={
        "pool_id": pid, "campaign_id": "cmp_tuah", "amount_myr": 45.0
    })
    assert over_cmp.status_code == 400

    # Valid allocation succeeds
    ok_alloc = client.post("/api/v1/sponsor/allocate", headers={"Authorization": f"Bearer {spn_tok}"}, json={
        "pool_id": pid, "campaign_id": "cmp_tuah", "amount_myr": 40.0
    })
    assert ok_alloc.status_code == 200

    # Exceeding remaining pool budget fails
    over_pool = client.post("/api/v1/sponsor/allocate", headers={"Authorization": f"Bearer {spn_tok}"}, json={
        "pool_id": pid, "campaign_id": "cmp_oyen", "amount_myr": 30.0
    })
    assert over_pool.status_code == 400

    # File upload security: fake SVG/script disguised as .jpg must be rejected
    bad_up = client.post("/api/v1/ml/analyze-photo", files={"file": ("evil.jpg", b"<svg onload=alert(1)>", "image/jpeg")})
    assert bad_up.status_code == 400

    # Valid JPEG upload succeeds and measures quality
    buf = io.BytesIO()
    img = Image.new("RGB", (400, 320), color=(110, 140, 100)).filter(ImageFilter.GaussianBlur(0.5))
    img.save(buf, format="JPEG")
    good_up = client.post("/api/v1/ml/analyze-photo", files={"file": ("pet.jpg", buf.getvalue(), "image/jpeg")})
    assert good_up.status_code == 200
    gb = good_up.json()
    assert gb["width"] == 400 and gb["height"] == 320
    assert "laplacian_var" in gb and "dhash" in gb
