import json
import uuid
from typing import Any, Dict, List, Optional

from fastapi import Depends, FastAPI, File, Header, HTTPException, Query, Request, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from backend.app.config import ALLOW_REAL_PAYMENTS, CORS_ORIGINS, DAILY_SPONSOR_CAP_MYR, DEMO_MODE, FRONTEND_DIST_DIR, PROJECT_ROOT
from backend.app.db import DB_WRITE_LOCK, PROTECTED_SEED_PETS, get_conn, init_and_seed, now_iso
from backend.app.ml_service import STATE_NAMES, RescueMLService
from backend.app.payments import simulate_checkout
from backend.app.privacy import scan_and_redact
from backend.app.security import (
    create_token,
    get_current_user,
    ip_hash,
    rate_limiter,
    require_roles,
    validate_image_upload,
    verify_password,
)

init_and_seed()
ml_service = RescueMLService()

app = FastAPI(
    title="RescuePulse AI API",
    description="Affordable ML-backed digital fundraising demonstration API (Simulation Mode Only).",
    version="1.0.0",
)

app.add_middleware(GZipMiddleware, minimum_size=500)
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Idempotency-Key"],
)


@app.middleware("http")
async def security_headers_and_rate_limit(request: Request, call_next):
    if request.url.path.startswith("/api/"):
        try:
            rate_limiter.check(f"{ip_hash(request)}:{request.url.path}")
        except HTTPException as exc:
            return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})
    response = await call_next(request)
    if request.url.path.startswith("/assets/"):
        response.headers.setdefault("Cache-Control", "public, max-age=31536000, immutable")
    elif request.url.path.startswith("/models/") or request.url.path.startswith("/pet-media/"):
        response.headers.setdefault("Cache-Control", "public, max-age=86400")
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; script-src 'self'; "
        "style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; connect-src 'self' http://127.0.0.1:* http://localhost:*;"
    )
    return response


# --- Request Schemas ---
class LoginRequest(BaseModel):
    email: str = Field(..., min_length=3, max_length=120)
    password: str = Field(..., min_length=4, max_length=120)


class RiskAssessmentRequest(BaseModel):
    name: Optional[str] = Field(default="", max_length=100)
    species: int = Field(default=1, ge=1, le=2)
    age_months: int = Field(default=12, ge=0, le=300)
    breed1: int = Field(default=307, ge=0, le=400)
    breed2: int = Field(default=0, ge=0, le=400)
    gender: int = Field(default=1, ge=1, le=3)
    color1: int = Field(default=1, ge=1, le=7)
    color2: int = Field(default=0, ge=0, le=7)
    color3: int = Field(default=0, ge=0, le=7)
    maturity_size: int = Field(default=2, ge=0, le=4)
    fur_length: int = Field(default=1, ge=0, le=3)
    vaccinated: int = Field(default=2, ge=1, le=3)
    dewormed: int = Field(default=1, ge=1, le=3)
    sterilized: int = Field(default=2, ge=1, le=3)
    health: int = Field(default=1, ge=0, le=3)
    quantity: int = Field(default=1, ge=1, le=30)
    fee: float = Field(default=0.0, ge=0.0, le=5000.0)
    state_id: int = Field(default=41326, ge=41000, le=42000)
    video_amt: int = Field(default=0, ge=0, le=20)
    photo_amt: int = Field(default=1, ge=0, le=30)
    description: str = Field(default="", max_length=5000)
    photo_quality: Optional[Dict[str, Any]] = None


class PrivacyScanRequest(BaseModel):
    text: str = Field(default="", max_length=8000)


class CampaignDraftRequest(BaseModel):
    name: str = Field(default="Rescue Companion", min_length=1, max_length=80)
    species: int = Field(default=1, ge=1, le=2)
    age_months: int = Field(default=12, ge=0, le=300)
    breed_primary: str = Field(default="Mixed Breed", max_length=80)
    state_id: int = Field(default=41326)
    vaccinated: int = Field(default=2, ge=1, le=3)
    dewormed: int = Field(default=1, ge=1, le=3)
    sterilized: int = Field(default=2, ge=1, le=3)
    health: int = Field(default=1, ge=0, le=3)
    raw_story: str = Field(default="", max_length=5000)
    target_myr: float = Field(default=200.0, ge=20.0, le=50000.0)
    language_pref: str = Field(default="en", pattern="^(en|bm|bilingual)$")


class CreatePetCampaignRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=80)
    species: int = Field(..., ge=1, le=2)
    age_months: int = Field(..., ge=0, le=300)
    breed_primary: str = Field(default="Mixed Breed", max_length=80)
    breed1_id: int = Field(default=307, ge=0, le=400)
    gender: int = Field(default=1, ge=1, le=3)
    maturity_size: int = Field(default=2, ge=0, le=4)
    fur_length: int = Field(default=1, ge=0, le=3)
    vaccinated: int = Field(default=2, ge=1, le=3)
    dewormed: int = Field(default=1, ge=1, le=3)
    sterilized: int = Field(default=2, ge=1, le=3)
    health_status: int = Field(default=1, ge=0, le=3)
    quantity: int = Field(default=1, ge=1, le=30)
    adoption_fee_myr: float = Field(default=0.0, ge=0.0, le=5000.0)
    state_id: int = Field(default=41326)
    description: str = Field(..., min_length=10, max_length=5000)
    campaign_title: str = Field(..., min_length=5, max_length=160)
    target_myr: float = Field(..., ge=20.0, le=50000.0)
    care_milestones: List[Dict[str, Any]] = Field(default_factory=list)
    photo_url: str = Field(default="/pet-media/pet_tuah.png", max_length=200)
    photo_sha256: Optional[str] = Field(default=None, max_length=128)
    photo_dhash: Optional[str] = Field(default=None, max_length=64)
    photo_quality: Optional[Dict[str, Any]] = None
    human_reviewed: bool = Field(default=True)


class InquiryRequest(BaseModel):
    pet_id: str = Field(..., min_length=3, max_length=64)
    inquirer_name: str = Field(..., min_length=2, max_length=100)
    household_note: str = Field(..., min_length=5, max_length=1500)


class CheckoutRequest(BaseModel):
    campaign_id: str = Field(..., min_length=3, max_length=64)
    amount_myr: float = Field(..., ge=5.0, le=10000.0)
    payment_rail: str = Field(default="toyyibpay_fpx_sim", pattern="^(toyyibpay_fpx_sim|billplz_fpx_sim|stripe_card_sim)$")
    frequency: str = Field(default="one_time", pattern="^(one_time|monthly_sim)$")
    allocation_category: str = Field(default="General Care & Nutrition", max_length=80)
    simulate_outcome: str = Field(default="success", pattern="^(success|failed)$")


class SponsorshipActionRequest(BaseModel):
    action: str = Field(..., pattern="^(cancel|refund_sim|update_pref)$")
    allocation_category: Optional[str] = Field(default=None, max_length=80)


class ExpenseRequest(BaseModel):
    campaign_id: str = Field(..., min_length=3, max_length=64)
    category: str = Field(..., min_length=2, max_length=60)
    description: str = Field(..., min_length=5, max_length=300)
    amount_myr: float = Field(..., gt=0.0, le=20000.0)


class SponsorPoolRequest(BaseModel):
    brand_name: str = Field(..., min_length=2, max_length=100)
    target_state: str = Field(default="All States (Long-Stay Priority)", max_length=80)
    budget_cap_myr: float = Field(..., ge=50.0, le=25000.0)
    max_per_campaign_myr: float = Field(..., ge=10.0, le=5000.0)
    trigger_action: str = Field(default="virtual_foster_match", max_length=60)


class SponsorAllocateRequest(BaseModel):
    pool_id: str = Field(..., min_length=3, max_length=64)
    campaign_id: str = Field(..., min_length=3, max_length=64)
    amount_myr: float = Field(..., ge=5.0, le=5000.0)


class ReviewResolveRequest(BaseModel):
    status: str = Field(..., pattern="^(approved|rejected)$")
    reviewer_note: str = Field(default="Reviewed locally", max_length=500)


def log_audit(conn, actor_id: Optional[str], actor_role: Optional[str], action: str, target_id: str, iph: str, meta: Dict):
    conn.execute(
        "INSERT INTO audit_logs (id, actor_id, actor_role, action, target_id, ip_hash, metadata_json, created_at) VALUES (?,?,?,?,?,?,?,?)",
        (f"aud_{uuid.uuid4().hex[:12]}", actor_id, actor_role, action, target_id, iph, json.dumps(meta), now_iso()),
    )


# --- Routes ---
@app.get("/api/v1/health")
def health():
    return {
        "status": "ok",
        "app": "RescuePulse AI",
        "demo_mode": DEMO_MODE,
        "allow_real_payments": ALLOW_REAL_PAYMENTS,
        "ml_loaded": ml_service.loaded,
    }


@app.post("/api/v1/auth/login")
def login(req: LoginRequest, request: Request):
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM users WHERE email = ?", (req.email.strip().lower(),)).fetchone()
        if not row or not verify_password(req.password, row["password_hash"]):
            log_audit(conn, None, None, "LOGIN_FAILED", req.email, ip_hash(request), {})
            raise HTTPException(status_code=401, detail="Invalid email or password.")
        token = create_token(row["id"], row["email"], row["role"], row["full_name"])
        log_audit(conn, row["id"], row["role"], "LOGIN_SUCCEEDED", row["id"], ip_hash(request), {})
        return {
            "access_token": token,
            "token_type": "bearer",
            "user": {"id": row["id"], "email": row["email"], "full_name": row["full_name"], "role": row["role"], "state_name": row["state_name"]},
        }


@app.get("/api/v1/pets")
def list_pets(
    species: Optional[int] = Query(default=None),
    state_name: Optional[str] = Query(default=None),
    risk_band: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
):
    with get_conn() as conn:
        rows = conn.execute(
            """SELECT p.*, c.id AS campaign_id, c.title AS campaign_title, c.story_structured,
                      c.care_milestones_json, c.target_myr, c.raised_simulated_myr, c.sponsor_matched_myr,
                      u.full_name AS rescuer_name
               FROM pets p
               JOIN campaigns c ON c.pet_id = p.id
               JOIN users u ON u.id = p.rescuer_id
               WHERE p.status != 'paused'
               ORDER BY p.risk_score DESC, p.created_at DESC"""
        ).fetchall()
    out = []
    for r in rows:
        d = dict(r)
        if species and d["species"] != species:
            continue
        if state_name and state_name != "All" and d["state_name"] != state_name:
            continue
        if risk_band and risk_band != "All" and d["risk_band"] != risk_band:
            continue
        if search:
            q = search.lower().strip()
            if q not in d["name"].lower() and q not in d["breed_primary"].lower() and q not in d["description_redacted"].lower():
                continue
        d["care_milestones"] = json.loads(d.pop("care_milestones_json"))
        d["photo_quality"] = json.loads(d.pop("photo_quality_json")) if d["photo_quality_json"] else None
        d["risk_explanation"] = json.loads(d.pop("risk_explanation_json"))
        out.append(d)
    return {"items": out, "count": len(out), "demo_mode": DEMO_MODE}


@app.get("/api/v1/pets/{pet_id}")
def get_pet(pet_id: str):
    with get_conn() as conn:
        r = conn.execute(
            """SELECT p.*, c.id AS campaign_id, c.title AS campaign_title, c.story_structured,
                      c.care_milestones_json, c.target_myr, c.raised_simulated_myr, c.sponsor_matched_myr,
                      u.full_name AS rescuer_name
               FROM pets p
               JOIN campaigns c ON c.pet_id = p.id
               JOIN users u ON u.id = p.rescuer_id
               WHERE p.id = ?""",
            (pet_id,),
        ).fetchone()
        if not r:
            raise HTTPException(status_code=404, detail="Pet profile not found.")
        spons = [dict(x) for x in conn.execute("SELECT id, amount_myr, net_allocation_myr, payment_rail, frequency, allocation_category, status, is_simulated, receipt_code, created_at FROM sponsorships WHERE campaign_id = ? ORDER BY created_at DESC", (r["campaign_id"],)).fetchall()]
        exps = [dict(x) for x in conn.execute("SELECT * FROM expenses_ledger WHERE campaign_id = ? ORDER BY created_at DESC", (r["campaign_id"],)).fetchall()]
    d = dict(r)
    d["care_milestones"] = json.loads(d.pop("care_milestones_json"))
    d["photo_quality"] = json.loads(d.pop("photo_quality_json")) if d["photo_quality_json"] else None
    d["risk_explanation"] = json.loads(d.pop("risk_explanation_json"))
    d["sponsorships"] = spons
    d["expenses"] = exps
    return d


@app.post("/api/v1/ml/assess-risk")
def assess_risk(req: RiskAssessmentRequest):
    return ml_service.assess_risk(req.model_dump())


@app.post("/api/v1/ml/analyze-photo")
async def analyze_photo(file: UploadFile = File(...)):
    raw = await file.read()
    fmt, w, h = validate_image_upload(raw)
    metrics = ml_service.analyze_photo_bytes(raw)
    with get_conn() as conn:
        dup_cnt = conn.execute("SELECT COUNT(*) FROM pets WHERE photo_sha256 = ?", (metrics["sha256"],)).fetchone()[0]
    metrics["format"] = fmt
    metrics["duplicate_match_in_db"] = dup_cnt > 0
    return metrics


@app.post("/api/v1/privacy/scan")
def privacy_scan(req: PrivacyScanRequest):
    return scan_and_redact(req.text)


@app.post("/api/v1/campaigns/draft")
def draft_campaign(req: CampaignDraftRequest, user: Dict = Depends(require_roles("rescuer", "admin"))):
    priv = scan_and_redact(req.raw_story)
    species_en = "Dog" if req.species == 1 else "Cat"
    species_bm = "Anjing" if req.species == 1 else "Kucing"
    state_name = STATE_NAMES.get(req.state_id, "Malaysia")

    # Deterministic field-locked bilingual story generation (ZERO hallucinated medical claims!)
    med_facts = []
    if req.vaccinated == 1:
        med_facts.append("vaccinated")
    elif req.vaccinated == 2:
        med_facts.append("awaiting vaccination")
    else:
        med_facts.append("vaccination status pending vet check")
    if req.sterilized == 1:
        med_facts.append("spayed/neutered")
    elif req.sterilized == 2:
        med_facts.append("not yet spayed/neutered")
    if req.health in (2, 3):
        med_facts.append("reported injury/medical attention needed")

    milestones = []
    if req.vaccinated != 1:
        milestones.append({"item": "Core Vaccination Support", "target_myr": round(min(req.target_myr * 0.25, 45.0), 2)})
    if req.sterilized != 1 and req.age_months >= 5:
        milestones.append({"item": "Spay / Neuter Clinic Support", "target_myr": round(min(req.target_myr * 0.45, 95.0), 2)})
    rem = round(max(20.0, req.target_myr - sum(m["target_myr"] for m in milestones)), 2)
    milestones.append({"item": "Monthly Food, Litter & Care", "target_myr": rem})

    title = f"Virtual Foster for {req.name} — {req.breed_primary} Care in {state_name}"
    story_en = (
        f"{req.name} is a {req.age_months}-month-old {req.breed_primary} {species_en.lower()} in {state_name} "
        f"({', '.join(med_facts)}). Rescuer note: {priv['redacted_text'] or 'Seeking caring adoptive home or temporary virtual foster support.'}"
    )
    story_bm = (
        f"{req.name} ialah seekor {species_bm.lower()} ({req.breed_primary}, umur {req.age_months} bulan) di {state_name}. "
        f"Sokongan Penjaga Maya membantu kos makanan dan penjagaan sementara menunggu keluarga angkat."
    )
    if req.language_pref == "bm":
        structured = story_bm
    elif req.language_pref == "bilingual":
        structured = f"{story_en}\n\n[Bahasa Melayu] {story_bm}"
    else:
        structured = story_en

    accessibility = {
        "has_alt_summary": True,
        "reading_time_sec": max(10, len(structured.split()) // 3),
        "has_human_review_reminder": True,
        "medical_claims_field_locked": True,
    }
    return {
        "suggested_title": title,
        "structured_story": structured,
        "care_milestones": milestones,
        "privacy_scan": priv,
        "accessibility": accessibility,
        "requires_human_review_before_publish": True,
    }


@app.post("/api/v1/pets")
def create_pet_campaign(req: CreatePetCampaignRequest, request: Request, user: Dict = Depends(require_roles("rescuer", "admin"))):
    if not req.human_reviewed:
        raise HTTPException(status_code=400, detail="Human review confirmation is required prior to publishing.")
    priv = scan_and_redact(req.description)
    state_name = STATE_NAMES.get(req.state_id, "Selangor")

    # Assess risk via real ML service
    risk_res = ml_service.assess_risk({
        "name": req.name,
        "species": req.species,
        "age_months": req.age_months,
        "breed1": req.breed1_id,
        "gender": req.gender,
        "maturity_size": req.maturity_size,
        "fur_length": req.fur_length,
        "vaccinated": req.vaccinated,
        "dewormed": req.dewormed,
        "sterilized": req.sterilized,
        "health": req.health_status,
        "quantity": req.quantity,
        "fee": req.adoption_fee_myr,
        "state_id": req.state_id,
        "photo_amt": 1 if req.photo_quality else 0,
        "description": priv["redacted_text"],
        "photo_quality": req.photo_quality,
    })

    pet_id = f"pet_{uuid.uuid4().hex[:10]}"
    cmp_id = f"cmp_{uuid.uuid4().hex[:10]}"
    ts = now_iso()

    with get_conn() as conn:
        dup_hash = 0
        if req.photo_sha256:
            dup_hash = conn.execute("SELECT COUNT(*) FROM pets WHERE photo_sha256 = ?", (req.photo_sha256,)).fetchone()[0]

        resc_cnt = conn.execute("SELECT COUNT(*) FROM pets WHERE rescuer_id = ?", (user["sub"],)).fetchone()[0] + 1
        pat = ml_service.score_rescuer_pattern(resc_cnt, req.adoption_fee_myr, 1.0, len(priv["redacted_text"]), 1.0 if req.adoption_fee_myr == 0 else 0.0, 1.0 if req.breed1_id == 307 else 0.0)
        pet_status = "flagged_review" if dup_hash > 0 else "active"

        conn.execute(
            """INSERT INTO pets (
                id, rescuer_id, name, species, age_months, breed_primary, breed1_id, is_mixed_breed,
                gender, maturity_size, fur_length, vaccinated, dewormed, sterilized, health_status,
                quantity, adoption_fee_myr, state_id, state_name, description_redacted, privacy_redacted_count,
                photo_url, photo_sha256, photo_dhash, photo_quality_json, risk_score, risk_band, risk_explanation_json,
                status, created_at
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                pet_id, user["sub"], req.name.strip(), req.species, req.age_months, req.breed_primary.strip(),
                req.breed1_id, 1 if req.breed1_id == 307 else 0, req.gender, req.maturity_size, req.fur_length,
                req.vaccinated, req.dewormed, req.sterilized, req.health_status, req.quantity, req.adoption_fee_myr,
                req.state_id, state_name, priv["redacted_text"], priv["total_redactions"], req.photo_url,
                req.photo_sha256, req.photo_dhash, json.dumps(req.photo_quality) if req.photo_quality else None,
                risk_res["prolonged_stay_prob"], risk_res["risk_band"],
                json.dumps({"drivers": risk_res["top_contributing_factors"], "warnings": risk_res["missing_data_warnings"]}),
                pet_status, ts,
            ),
        )
        milestones = req.care_milestones or [{"item": "Care & Nutrition Goal", "target_myr": req.target_myr}]
        conn.execute(
            """INSERT INTO campaigns (
                id, pet_id, rescuer_id, title, story_structured, care_milestones_json,
                target_myr, raised_simulated_myr, sponsor_matched_myr, human_reviewed, status, created_at
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
            (cmp_id, pet_id, user["sub"], req.campaign_title.strip(), priv["redacted_text"], json.dumps(milestones), req.target_myr, 0.0, 0.0, 1, "active", ts),
        )
        if dup_hash > 0:
            conn.execute(
                "INSERT INTO manual_review_queue (id, entity_type, entity_id, indicator_reason, risk_level, status, created_at) VALUES (?,?,?,?,?,?,?)",
                (f"rev_{uuid.uuid4().hex[:10]}", "pet", pet_id, "duplicate_image_sha256_indicator: uploaded image hash matches existing profile (pending verification)", "high", "pending", ts),
            )
        if pat["suspicious_pattern_indicator"]:
            conn.execute(
                "INSERT INTO manual_review_queue (id, entity_type, entity_id, indicator_reason, risk_level, status, created_at) VALUES (?,?,?,?,?,?,?)",
                (f"rev_{uuid.uuid4().hex[:10]}", "rescuer", user["sub"], "isolation_forest_pattern: statistical listing pattern indicator (NOT proof of fraud)", "medium", "pending", ts),
            )
        log_audit(conn, user["sub"], user["role"], "CAMPAIGN_CREATED", cmp_id, ip_hash(request), {"privacy_redactions": priv["total_redactions"], "dup_hash": dup_hash > 0})

    return {"pet_id": pet_id, "campaign_id": cmp_id, "status": pet_status, "privacy_scan": priv, "risk_assessment": risk_res}


@app.post("/api/v1/inquiries")
def submit_inquiry(req: InquiryRequest, request: Request):
    note_clean = scan_and_redact(req.household_note)["redacted_text"]
    inq_id = f"inq_{uuid.uuid4().hex[:10]}"
    with get_conn() as conn:
        pet = conn.execute("SELECT id, name FROM pets WHERE id = ?", (req.pet_id,)).fetchone()
        if not pet:
            raise HTTPException(status_code=404, detail="Pet not found.")
        conn.execute(
            "INSERT INTO adoption_inquiries (id, pet_id, user_id, inquirer_name, household_note, status, created_at) VALUES (?,?,?,?,?,?,?)",
            (inq_id, req.pet_id, None, req.inquirer_name.strip(), note_clean, "demo_inquiry_submitted", now_iso()),
        )
        log_audit(conn, None, "public", "ADOPTION_INQUIRY_DEMO", inq_id, ip_hash(request), {"pet_id": req.pet_id})
    return {"inquiry_id": inq_id, "pet_name": pet["name"], "status": "demo_inquiry_submitted", "notice": "Demonstration adoption enquiry logged locally (not sent to external PetFinder.my)."}


@app.post("/api/v1/sponsorships/checkout")
def checkout_sponsorship(
    req: CheckoutRequest,
    request: Request,
    idempotency_key: Optional[str] = Header(default=None, alias="Idempotency-Key"),
    user: Dict = Depends(get_current_user),
):
    if not idempotency_key or len(idempotency_key.strip()) < 6:
        raise HTTPException(status_code=400, detail="Valid Idempotency-Key header (>=6 chars) is required to prevent duplicate transactions.")
    idem = idempotency_key.strip()

    with DB_WRITE_LOCK:
        with get_conn() as conn:
            existing = conn.execute("SELECT id, receipt_code, status FROM sponsorships WHERE idempotency_key = ?", (idem,)).fetchone()
            if existing:
                log_audit(conn, user["sub"], user["role"], "DUPLICATE_PAYMENT_REJECTED", idem, ip_hash(request), {"existing_id": existing["id"]})
                raise HTTPException(status_code=409, detail=f"Duplicate transaction rejected (idempotency key already used for {existing['receipt_code']}).")

            cmp_row = conn.execute("SELECT id, target_myr, raised_simulated_myr FROM campaigns WHERE id = ?", (req.campaign_id,)).fetchone()
            if not cmp_row:
                raise HTTPException(status_code=404, detail="Campaign not found.")

            sim = simulate_checkout(req.amount_myr, req.payment_rail, req.simulate_outcome)
            spn_id = f"spn_{uuid.uuid4().hex[:10]}"
            ts = now_iso()
            conn.execute(
                """INSERT INTO sponsorships (
                    id, idempotency_key, campaign_id, supporter_id, amount_myr, gateway_fee_myr, net_allocation_myr,
                    payment_rail, frequency, allocation_category, status, is_simulated, receipt_code, created_at
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    spn_id, idem, req.campaign_id, user["sub"], sim["gross_myr"], sim["gateway_fee_myr"],
                    sim["net_allocation_myr"], req.payment_rail, req.frequency, req.allocation_category,
                    sim["status"], 1, sim["receipt_code"], ts,
                ),
            )
            if sim["status"] == "simulated_succeeded":
                conn.execute(
                    "UPDATE campaigns SET raised_simulated_myr = ROUND(raised_simulated_myr + ?, 2) WHERE id = ?",
                    (sim["net_allocation_myr"], req.campaign_id),
                )
            log_audit(conn, user["sub"], user["role"], "CHECKOUT_SIMULATED", spn_id, ip_hash(request), {"status": sim["status"], "amount": sim["gross_myr"]})

    return {"sponsorship_id": spn_id, **sim}


@app.post("/api/v1/sponsorships/{spn_id}/action")
def update_sponsorship(spn_id: str, req: SponsorshipActionRequest, request: Request, user: Dict = Depends(get_current_user)):
    with DB_WRITE_LOCK:
        with get_conn() as conn:
            row = conn.execute("SELECT * FROM sponsorships WHERE id = ?", (spn_id,)).fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="Sponsorship not found.")
            if row["supporter_id"] != user["sub"] and user["role"] != "admin":
                raise HTTPException(status_code=403, detail="Forbidden: cannot modify another supporter's sponsorship.")

            new_status = row["status"]
            new_cat = req.allocation_category or row["allocation_category"]
            if req.action == "cancel":
                cur = conn.execute(
                    "UPDATE sponsorships SET status = 'simulated_cancelled', allocation_category = ? WHERE id = ? AND status IN ('simulated_succeeded', 'simulated_cancelled')",
                    (new_cat, spn_id),
                )
                if cur.rowcount == 0 and row["status"] == "simulated_refunded":
                    raise HTTPException(status_code=409, detail="Already refunded sponsorship cannot be cancelled.")
                new_status = "simulated_cancelled"
            elif req.action == "refund_sim":
                # Atomic conditional status transition prevents concurrent double-refund campaign balance deduction
                cur = conn.execute(
                    "UPDATE sponsorships SET status = 'simulated_refunded', allocation_category = ? WHERE id = ? AND status = 'simulated_succeeded'",
                    (new_cat, spn_id),
                )
                if cur.rowcount == 0:
                    raise HTTPException(status_code=409, detail="Sponsorship is not eligible for refund or was already refunded.")
                conn.execute(
                    "UPDATE campaigns SET raised_simulated_myr = MAX(0.0, ROUND(raised_simulated_myr - ?, 2)) WHERE id = ?",
                    (row["net_allocation_myr"], row["campaign_id"]),
                )
                new_status = "simulated_refunded"
            else:
                conn.execute("UPDATE sponsorships SET allocation_category = ? WHERE id = ?", (new_cat, spn_id))

            log_audit(conn, user["sub"], user["role"], f"SPONSORSHIP_{req.action.upper()}", spn_id, ip_hash(request), {})
    return {"sponsorship_id": spn_id, "status": new_status, "allocation_category": new_cat}


@app.get("/api/v1/supporter/dashboard")
def supporter_dashboard(user: Dict = Depends(get_current_user)):
    with get_conn() as conn:
        rows = conn.execute(
            """SELECT s.*, c.title AS campaign_title, p.name AS pet_name, p.id AS pet_id, p.photo_url
               FROM sponsorships s
               JOIN campaigns c ON c.id = s.campaign_id
               JOIN pets p ON p.id = c.pet_id
               WHERE s.supporter_id = ?
               ORDER BY s.created_at DESC""",
            (user["sub"],),
        ).fetchall()
    items = [dict(r) for r in rows]
    total_net = round(sum(r["net_allocation_myr"] for r in items if r["status"] == "simulated_succeeded"), 2)
    monthly_sim = round(sum(r["amount_myr"] for r in items if r["status"] == "simulated_succeeded" and r["frequency"] == "monthly_sim"), 2)
    return {"items": items, "total_net_simulated_myr": total_net, "active_monthly_simulated_myr": monthly_sim}


@app.get("/api/v1/ledger")
def get_ledger(campaign_id: Optional[str] = Query(default=None)):
    with get_conn() as conn:
        s_sql = """SELECT s.id, s.campaign_id, c.title AS campaign_title, p.name AS pet_name,
                          s.amount_myr, s.gateway_fee_myr, s.net_allocation_myr, s.payment_rail,
                          s.frequency, s.allocation_category, s.status, s.receipt_code, s.created_at
                   FROM sponsorships s
                   JOIN campaigns c ON c.id = s.campaign_id
                   JOIN pets p ON p.id = c.pet_id"""
        e_sql = """SELECT e.*, c.title AS campaign_title, p.name AS pet_name
                   FROM expenses_ledger e
                   JOIN campaigns c ON c.id = e.campaign_id
                   JOIN pets p ON p.id = c.pet_id"""
        a_sql = """SELECT a.*, sp.brand_name, c.title AS campaign_title
                   FROM sponsor_allocations a
                   JOIN sponsor_pools sp ON sp.id = a.pool_id
                   JOIN campaigns c ON c.id = a.campaign_id"""
        if campaign_id:
            spons = [dict(r) for r in conn.execute(s_sql + " WHERE s.campaign_id = ? ORDER BY s.created_at DESC", (campaign_id,)).fetchall()]
            exps = [dict(r) for r in conn.execute(e_sql + " WHERE e.campaign_id = ? ORDER BY e.created_at DESC", (campaign_id,)).fetchall()]
            salloc = [dict(r) for r in conn.execute(a_sql + " WHERE a.campaign_id = ? ORDER BY a.created_at DESC", (campaign_id,)).fetchall()]
        else:
            spons = [dict(r) for r in conn.execute(s_sql + " ORDER BY s.created_at DESC").fetchall()]
            exps = [dict(r) for r in conn.execute(e_sql + " ORDER BY e.created_at DESC").fetchall()]
            salloc = [dict(r) for r in conn.execute(a_sql + " ORDER BY a.created_at DESC").fetchall()]

    return {
        "simulated_contributions": spons,
        "rescuer_reported_expenses": [e for e in exps if e["verification_tier"] == "rescuer_reported"],
        "independently_verified_expenses": [e for e in exps if e["verification_tier"] == "independently_verified"],
        "sponsor_match_allocations": salloc,
        "disclaimer": "All contributions shown are SIMULATED demonstration transactions (is_simulated=1). Rescuer expenses are self-reported unless marked independently verified.",
    }


@app.post("/api/v1/expenses")
def add_expense(req: ExpenseRequest, request: Request, user: Dict = Depends(require_roles("rescuer", "admin"))):
    clean_desc = scan_and_redact(req.description)["redacted_text"]
    with get_conn() as conn:
        cmp_row = conn.execute("SELECT id, rescuer_id FROM campaigns WHERE id = ?", (req.campaign_id,)).fetchone()
        if not cmp_row:
            raise HTTPException(status_code=404, detail="Campaign not found.")
        if cmp_row["rescuer_id"] != user["sub"] and user["role"] != "admin":
            raise HTTPException(status_code=403, detail="Forbidden: cannot log expense for another rescuer's campaign.")
        exp_id = f"exp_{uuid.uuid4().hex[:10]}"
        conn.execute(
            "INSERT INTO expenses_ledger (id, campaign_id, rescuer_id, category, description, amount_myr, verification_tier, created_at) VALUES (?,?,?,?,?,?,?,?)",
            (exp_id, req.campaign_id, user["sub"], req.category, clean_desc, req.amount_myr, "rescuer_reported", now_iso()),
        )
        log_audit(conn, user["sub"], user["role"], "EXPENSE_REPORTED", exp_id, ip_hash(request), {"amount": req.amount_myr})
    return {"expense_id": exp_id, "verification_tier": "rescuer_reported", "amount_myr": req.amount_myr}


@app.get("/api/v1/sponsor/pools")
def list_sponsor_pools(user: Dict = Depends(require_roles("sponsor", "admin"))):
    with get_conn() as conn:
        pools = [dict(r) for r in conn.execute("SELECT * FROM sponsor_pools ORDER BY created_at DESC").fetchall()]
        allocs = [dict(r) for r in conn.execute("SELECT a.*, c.title AS campaign_title FROM sponsor_allocations a JOIN campaigns c ON c.id = a.campaign_id ORDER BY a.created_at DESC").fetchall()]
    return {"pools": pools, "allocations": allocs, "daily_cap_myr": DAILY_SPONSOR_CAP_MYR}


@app.post("/api/v1/sponsor/pools")
def create_sponsor_pool(req: SponsorPoolRequest, request: Request, user: Dict = Depends(require_roles("sponsor", "admin"))):
    if req.budget_cap_myr > DAILY_SPONSOR_CAP_MYR:
        raise HTTPException(status_code=400, detail=f"Budget cap exceeds safety ceiling of RM{DAILY_SPONSOR_CAP_MYR:.0f}.")
    pool_id = f"pool_{uuid.uuid4().hex[:10]}"
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO sponsor_pools (id, sponsor_id, brand_name, target_state, budget_cap_myr, allocated_myr, max_per_campaign_myr, trigger_action, status, created_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
            (pool_id, user["sub"], req.brand_name.strip(), req.target_state, req.budget_cap_myr, 0.0, req.max_per_campaign_myr, req.trigger_action, "active", now_iso()),
        )
        log_audit(conn, user["sub"], user["role"], "SPONSOR_POOL_CREATED", pool_id, ip_hash(request), {"cap": req.budget_cap_myr})
    return {"pool_id": pool_id, "status": "active", "simulated_agreement_notice": "Simulated demonstration sponsor pool only — not a binding commercial contract."}


@app.post("/api/v1/sponsor/allocate")
def allocate_sponsor_funds(req: SponsorAllocateRequest, request: Request, user: Dict = Depends(require_roles("sponsor", "admin"))):
    with DB_WRITE_LOCK:
        with get_conn() as conn:
            pool = conn.execute("SELECT * FROM sponsor_pools WHERE id = ?", (req.pool_id,)).fetchone()
            if not pool:
                raise HTTPException(status_code=404, detail="Sponsor pool not found.")
            if pool["sponsor_id"] != user["sub"] and user["role"] != "admin":
                raise HTTPException(status_code=403, detail="Forbidden: cannot allocate from another sponsor's pool.")
            if req.amount_myr > pool["max_per_campaign_myr"]:
                raise HTTPException(status_code=400, detail=f"Exceeds per-campaign limit of RM{pool['max_per_campaign_myr']:.2f}.")
            cmp_row = conn.execute("SELECT id FROM campaigns WHERE id = ?", (req.campaign_id,)).fetchone()
            if not cmp_row:
                raise HTTPException(status_code=404, detail="Campaign not found.")

            # Atomic conditional update prevents concurrent budget cap TOCTOU races
            cur = conn.execute(
                "UPDATE sponsor_pools SET allocated_myr = ROUND(allocated_myr + ?, 2) WHERE id = ? AND ROUND(allocated_myr + ?, 2) <= budget_cap_myr",
                (req.amount_myr, req.pool_id, req.amount_myr),
            )
            if cur.rowcount == 0:
                rem = round(pool["budget_cap_myr"] - pool["allocated_myr"], 2)
                raise HTTPException(status_code=400, detail=f"Exceeds sponsor pool remaining budget cap (RM{rem:.2f} left).")

            alloc_id = f"salloc_{uuid.uuid4().hex[:10]}"
            conn.execute(
                "INSERT INTO sponsor_allocations (id, pool_id, campaign_id, action_type, amount_myr, created_at) VALUES (?,?,?,?,?,?)",
                (alloc_id, req.pool_id, req.campaign_id, pool["trigger_action"], req.amount_myr, now_iso()),
            )
            conn.execute("UPDATE campaigns SET sponsor_matched_myr = ROUND(sponsor_matched_myr + ?, 2) WHERE id = ?", (req.amount_myr, req.campaign_id))
            log_audit(conn, user["sub"], user["role"], "SPONSOR_FUNDS_MATCHED", alloc_id, ip_hash(request), {"amount": req.amount_myr})
    return {"allocation_id": alloc_id, "amount_myr": req.amount_myr}


@app.get("/api/v1/admin/review-queue")
def get_review_queue(user: Dict = Depends(require_roles("admin"))):
    with get_conn() as conn:
        items = [dict(r) for r in conn.execute("SELECT * FROM manual_review_queue ORDER BY created_at DESC").fetchall()]
        audits = [dict(r) for r in conn.execute("SELECT * FROM audit_logs ORDER BY created_at DESC LIMIT 40").fetchall()]
    return {"review_queue": items, "recent_audit_logs": audits}


@app.post("/api/v1/admin/review-queue/{item_id}/resolve")
def resolve_review_item(item_id: str, req: ReviewResolveRequest, request: Request, user: Dict = Depends(require_roles("admin"))):
    with DB_WRITE_LOCK:
        with get_conn() as conn:
            row = conn.execute("SELECT * FROM manual_review_queue WHERE id = ?", (item_id,)).fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="Review item not found.")
            conn.execute(
                "UPDATE manual_review_queue SET status = ?, reviewer_note = ?, resolved_at = ? WHERE id = ?",
                (req.status, req.reviewer_note, now_iso(), item_id),
            )
            # Protect shared seed showcase pets from accidental pausing by public demo admin sessions
            if row["entity_type"] == "pet" and not (DEMO_MODE and row["entity_id"] in PROTECTED_SEED_PETS and req.status == "rejected"):
                new_pet_status = "active" if req.status == "approved" else "paused"
                conn.execute("UPDATE pets SET status = ? WHERE id = ?", (new_pet_status, row["entity_id"]))
            log_audit(conn, user["sub"], user["role"], f"REVIEW_{req.status.upper()}", item_id, ip_hash(request), {})
    return {"item_id": item_id, "status": req.status}


@app.get("/api/v1/transparency/stats")
def transparency_stats():
    audit_path = PROJECT_ROOT / "research_audit" / "independent_audit_results.json"
    audit = json.loads(audit_path.read_text(encoding="utf-8")) if audit_path.exists() else {}
    return {
        "ml_summary": ml_service.training_summary,
        "audit_summary": audit,
        "privacy_note": "PrivacyShield evaluated on 30 synthetic edge cases (P=1.00, R=1.00, F1=1.00). Zero raw historical PII shipped.",
    }


# Serve built frontend SPA when available (gives single unified local URL http://127.0.0.1:8000)
if FRONTEND_DIST_DIR.exists():
    assets_dir = FRONTEND_DIST_DIR / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")
    models_dir = FRONTEND_DIST_DIR / "models"
    if models_dir.exists():
        app.mount("/models", StaticFiles(directory=str(models_dir)), name="models")
    pet_media_dir = FRONTEND_DIST_DIR / "pet-media"
    if pet_media_dir.exists():
        app.mount("/pet-media", StaticFiles(directory=str(pet_media_dir)), name="pet-media")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str):
        if full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="API route not found")
        root_resolved = FRONTEND_DIST_DIR.resolve()
        candidate = (root_resolved / full_path).resolve()
        if full_path and candidate.is_relative_to(root_resolved) and candidate.exists() and candidate.is_file():
            return FileResponse(str(candidate))
        return FileResponse(str(root_resolved / "index.html"))
