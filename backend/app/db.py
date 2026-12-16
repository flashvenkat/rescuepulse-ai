import json
import sqlite3
import threading
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from backend.app.config import ALLOW_PUBLIC_DEMO_SHOWCASE, APP_ENV, DB_PATH, DEMO_MODE
from backend.app.security import hash_password

DB_WRITE_LOCK = threading.Lock()
PROTECTED_SEED_PETS = {
    "pet_demo_tuah",
    "pet_demo_oyens",
    "pet_demo_kopi",
    "pet_demo_boba",
    "pet_demo_melur",
    "pet_demo_milo",
}


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@contextmanager
def get_conn(db_path: Optional[str] = None):
    path = db_path or DB_PATH
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=15.0, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA busy_timeout = 10000;")
    conn.execute("PRAGMA journal_mode = WAL;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS users (
    id TEXT PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    full_name TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('supporter', 'rescuer', 'sponsor', 'admin')),
    state_name TEXT DEFAULT 'Selangor',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS pets (
    id TEXT PRIMARY KEY,
    rescuer_id TEXT NOT NULL REFERENCES users(id),
    name TEXT NOT NULL,
    species INTEGER NOT NULL CHECK (species IN (1, 2)),
    age_months INTEGER NOT NULL CHECK (age_months >= 0 AND age_months <= 300),
    breed_primary TEXT NOT NULL,
    breed1_id INTEGER NOT NULL DEFAULT 307,
    is_mixed_breed INTEGER NOT NULL DEFAULT 1,
    gender INTEGER NOT NULL CHECK (gender IN (1, 2, 3)),
    maturity_size INTEGER NOT NULL CHECK (maturity_size IN (0, 1, 2, 3, 4)),
    fur_length INTEGER NOT NULL CHECK (fur_length IN (0, 1, 2, 3)),
    vaccinated INTEGER NOT NULL CHECK (vaccinated IN (1, 2, 3)),
    dewormed INTEGER NOT NULL CHECK (dewormed IN (1, 2, 3)),
    sterilized INTEGER NOT NULL CHECK (sterilized IN (1, 2, 3)),
    health_status INTEGER NOT NULL CHECK (health_status IN (0, 1, 2, 3)),
    quantity INTEGER NOT NULL DEFAULT 1,
    adoption_fee_myr REAL NOT NULL DEFAULT 0,
    state_id INTEGER NOT NULL DEFAULT 41326,
    state_name TEXT NOT NULL DEFAULT 'Selangor',
    description_redacted TEXT NOT NULL,
    privacy_redacted_count INTEGER NOT NULL DEFAULT 0,
    photo_url TEXT NOT NULL,
    photo_sha256 TEXT,
    photo_dhash TEXT,
    photo_quality_json TEXT,
    risk_score REAL NOT NULL,
    risk_band TEXT NOT NULL,
    risk_explanation_json TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'adopted', 'flagged_review', 'paused')),
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS campaigns (
    id TEXT PRIMARY KEY,
    pet_id TEXT NOT NULL REFERENCES pets(id),
    rescuer_id TEXT NOT NULL REFERENCES users(id),
    title TEXT NOT NULL,
    story_structured TEXT NOT NULL,
    care_milestones_json TEXT NOT NULL,
    target_myr REAL NOT NULL CHECK (target_myr > 0 AND target_myr <= 50000),
    raised_simulated_myr REAL NOT NULL DEFAULT 0,
    sponsor_matched_myr REAL NOT NULL DEFAULT 0,
    human_reviewed INTEGER NOT NULL DEFAULT 1,
    status TEXT NOT NULL DEFAULT 'active',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sponsorships (
    id TEXT PRIMARY KEY,
    idempotency_key TEXT UNIQUE NOT NULL,
    campaign_id TEXT NOT NULL REFERENCES campaigns(id),
    supporter_id TEXT NOT NULL REFERENCES users(id),
    amount_myr REAL NOT NULL CHECK (amount_myr >= 5 AND amount_myr <= 10000),
    gateway_fee_myr REAL NOT NULL,
    net_allocation_myr REAL NOT NULL,
    payment_rail TEXT NOT NULL,
    frequency TEXT NOT NULL CHECK (frequency IN ('one_time', 'monthly_sim')),
    allocation_category TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('simulated_succeeded', 'simulated_failed', 'simulated_cancelled', 'simulated_refunded')),
    is_simulated INTEGER NOT NULL DEFAULT 1 CHECK (is_simulated = 1),
    receipt_code TEXT UNIQUE NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS expenses_ledger (
    id TEXT PRIMARY KEY,
    campaign_id TEXT NOT NULL REFERENCES campaigns(id),
    rescuer_id TEXT NOT NULL REFERENCES users(id),
    category TEXT NOT NULL,
    description TEXT NOT NULL,
    amount_myr REAL NOT NULL CHECK (amount_myr > 0),
    verification_tier TEXT NOT NULL CHECK (verification_tier IN ('rescuer_reported', 'independently_verified')),
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS adoption_inquiries (
    id TEXT PRIMARY KEY,
    pet_id TEXT NOT NULL REFERENCES pets(id),
    user_id TEXT REFERENCES users(id),
    inquirer_name TEXT NOT NULL,
    household_note TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'demo_inquiry_submitted',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sponsor_pools (
    id TEXT PRIMARY KEY,
    sponsor_id TEXT NOT NULL REFERENCES users(id),
    brand_name TEXT NOT NULL,
    target_state TEXT NOT NULL,
    budget_cap_myr REAL NOT NULL CHECK (budget_cap_myr > 0 AND budget_cap_myr <= 25000),
    allocated_myr REAL NOT NULL DEFAULT 0,
    max_per_campaign_myr REAL NOT NULL CHECK (max_per_campaign_myr > 0),
    trigger_action TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'active',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sponsor_allocations (
    id TEXT PRIMARY KEY,
    pool_id TEXT NOT NULL REFERENCES sponsor_pools(id),
    campaign_id TEXT NOT NULL REFERENCES campaigns(id),
    action_type TEXT NOT NULL,
    amount_myr REAL NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS manual_review_queue (
    id TEXT PRIMARY KEY,
    entity_type TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    indicator_reason TEXT NOT NULL,
    risk_level TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'approved', 'rejected')),
    reviewer_note TEXT,
    created_at TEXT NOT NULL,
    resolved_at TEXT
);

CREATE TABLE IF NOT EXISTS audit_logs (
    id TEXT PRIMARY KEY,
    actor_id TEXT,
    actor_role TEXT,
    action TEXT NOT NULL,
    target_id TEXT,
    ip_hash TEXT,
    metadata_json TEXT,
    created_at TEXT NOT NULL
);
"""


def init_and_seed(db_path: Optional[str] = None):
    with get_conn(db_path) as conn:
        conn.executescript(SCHEMA_SQL)
        # Never seed demo accounts with known demo passwords in production unless explicit showcase flag is enabled alongside fail-closed AUTH_SECRET_KEY!
        if not (DEMO_MODE and (APP_ENV in ("development", "test", "ci") or ALLOW_PUBLIC_DEMO_SHOWCASE)):
            return
        cnt = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        if cnt > 0:
            return

        ts = now_iso()
        # Demo users (non-production local credentials documented in /demo)
        users = [
            ("usr_supporter_1", "supporter@rescuepulse.demo", hash_password("DemoSupporter2026!"), "Aisyah Tan (Demo Supporter)", "supporter", "Selangor", ts),
            ("usr_rescuer_1", "rescuer@rescuepulse.demo", hash_password("DemoRescuer2026!"), "Harapan Paws Shelter (Demo Rescuer)", "rescuer", "Selangor", ts),
            ("usr_sponsor_1", "sponsor@rescuepulse.demo", hash_password("DemoSponsor2026!"), "KibblesMY CSR (Demo Sponsor)", "sponsor", "Kuala Lumpur", ts),
            ("usr_admin_1", "admin@rescuepulse.demo", hash_password("DemoAdmin2026!"), "Trust & Safety Reviewer (Demo Admin)", "admin", "Kuala Lumpur", ts),
        ]
        conn.executemany(
            "INSERT INTO users (id, email, password_hash, full_name, role, state_name, created_at) VALUES (?,?,?,?,?,?,?)",
            users,
        )

        # Seed 6 anonymized/synthetic demonstration animals (zero raw historical PII or restricted Kaggle assets!)
        demo_pets = [
            (
                "pet_demo_tuah", "usr_rescuer_1", "Tuah", 1, 30, "Mixed Breed (Telomian Mix)", 307, 1,
                1, 2, 1, 1, 1, 1, 1, 1, 0.0, 41326, "Selangor",
                "Tuah is a calm 2.5-year-old Malaysian mixed-breed street rescue found near a community market in Selangor. He walks politely on leash, is vaccinated and neutered, and has waited several months for an apartment-friendly home.",
                0, "/pet-media/pet_tuah.png", "demo_sha_tuah", "demo_dhash_tuah",
                json.dumps({"width": 512, "height": 512, "brightness_mean": 134.2, "laplacian_var": 480.5, "center_focus_ratio": 1.28, "issues": []}),
                0.562, "High Priority",
                json.dumps({"drivers": [{"factor": "Age (30 months adult)", "impact_on_risk": 0.14}, {"factor": "Mixed Breed", "impact_on_risk": 0.09}], "warnings": [], "note": "Simulated demo profile grounded in historical stagnation patterns."}),
                "active", ts
            ),
            (
                "pet_demo_oyens", "usr_rescuer_1", "Oyen", 2, 14, "Domestic Short Hair", 266, 0,
                1, 2, 1, 2, 1, 2, 1, 1, 0.0, 41401, "Kuala Lumpur",
                "Oyen is a friendly 14-month ginger tabby rescued from a Kuala Lumpur carpark. Dewormed and playful; currently awaiting vaccination booster and neutering support before adoption placement.",
                0, "/pet-media/pet_oyen.png", "demo_sha_oyen", "demo_dhash_oyen",
                json.dumps({"width": 512, "height": 512, "brightness_mean": 141.0, "laplacian_var": 520.0, "center_focus_ratio": 1.32, "issues": []}),
                0.348, "Moderate",
                json.dumps({"drivers": [{"factor": "Young adult cat (14m)", "impact_on_risk": 0.06}, {"factor": "Pending vaccination/spay", "impact_on_risk": 0.04}], "warnings": [], "note": "Simulated demo profile."}),
                "active", ts
            ),
            (
                "pet_demo_kopi", "usr_rescuer_1", "Kopi (Senior)", 1, 72, "Mixed Breed", 307, 1,
                2, 3, 1, 1, 1, 1, 2, 1, 0.0, 41327, "Pulau Pinang",
                "Kopi is a gentle 6-year-old senior girl recovering from a minor paw injury in Penang. Calm around quiet households and loves soft bedding; needs monthly joint supplement and senior checkups while awaiting a patient adopter.",
                0, "/pet-media/pet_kopi.png", "demo_sha_kopi", "demo_dhash_kopi",
                json.dumps({"width": 512, "height": 512, "brightness_mean": 122.4, "laplacian_var": 430.2, "center_focus_ratio": 1.24, "issues": []}),
                0.674, "High Priority",
                json.dumps({"drivers": [{"factor": "Senior age (72m)", "impact_on_risk": 0.19}, {"factor": "Non-Klang Valley region (Penang)", "impact_on_risk": 0.07}], "warnings": ["Regional ECE is slightly higher outside Klang Valley."], "note": "Simulated demo profile."}),
                "active", ts
            ),
            (
                "pet_demo_boba", "usr_rescuer_1", "Boba", 2, 3, "Calico / Domestic Short Hair", 254, 1,
                2, 1, 1, 2, 1, 2, 1, 1, 20.0, 41326, "Selangor",
                "Boba is a curious 3-month-old calico kitten, litter-trained and energetic. Needs first FVRCP vaccine and nutritious kitten wet food prior to rehoming.",
                0, "/pet-media/pet_boba.png", "demo_sha_boba", "demo_dhash_boba",
                json.dumps({"width": 512, "height": 512, "brightness_mean": 145.6, "laplacian_var": 560.8, "center_focus_ratio": 1.35, "issues": []}),
                0.184, "Low",
                json.dumps({"drivers": [{"factor": "Young kitten (3m)", "impact_on_risk": -0.11}], "warnings": [], "note": "Simulated demo profile."}),
                "active", ts
            ),
            (
                "pet_demo_melur", "usr_rescuer_1", "Melur & Siblings (Litter of 3)", 1, 5, "Mixed Breed", 307, 1,
                3, 2, 1, 2, 1, 2, 1, 3, 0.0, 41324, "Melaka",
                "Three 5-month-old siblings rescued from an industrial yard in Melaka. Group listings often take longer to place individually; seeking collective deworming, starter vaccines, and foster kibble.",
                0, "/pet-media/pet_tuah.png", "demo_sha_melur", "demo_dhash_melur",
                json.dumps({"width": 512, "height": 512, "brightness_mean": 128.0, "laplacian_var": 410.0, "center_focus_ratio": 1.18, "issues": []}),
                0.518, "Elevated",
                json.dumps({"drivers": [{"factor": "Multi-pet litter (Quantity=3)", "impact_on_risk": 0.08}, {"factor": "Melaka regional stagnation", "impact_on_risk": 0.11}], "warnings": ["Regional ECE is slightly higher outside Klang Valley."], "note": "Simulated demo profile."}),
                "active", ts
            ),
            (
                "pet_demo_milo", "usr_rescuer_1", "Milo", 2, 42, "Tabby / Domestic Medium Hair", 265, 0,
                1, 2, 2, 1, 1, 1, 1, 1, 0.0, 41342, "Sarawak",
                "Milo is a 3.5-year-old affectionate indoor tabby in Sarawak. Fully sterilized and gentle, yet adult cats outside Klang Valley frequently stay listed beyond 100 days.",
                0, "/pet-media/pet_oyen.png", "demo_sha_milo", "demo_dhash_milo",
                json.dumps({"width": 512, "height": 512, "brightness_mean": 132.5, "laplacian_var": 465.0, "center_focus_ratio": 1.22, "issues": []}),
                0.612, "High Priority",
                json.dumps({"drivers": [{"factor": "Adult cat (42m)", "impact_on_risk": 0.14}, {"factor": "Sarawak regional backlog", "impact_on_risk": 0.12}], "warnings": ["Regional ECE is slightly higher outside Klang Valley."], "note": "Simulated demo profile."}),
                "active", ts
            ),
        ]
        conn.executemany(
            """INSERT INTO pets (
                id, rescuer_id, name, species, age_months, breed_primary, breed1_id, is_mixed_breed,
                gender, maturity_size, fur_length, vaccinated, dewormed, sterilized, health_status,
                quantity, adoption_fee_myr, state_id, state_name, description_redacted, privacy_redacted_count,
                photo_url, photo_sha256, photo_dhash, photo_quality_json, risk_score, risk_band, risk_explanation_json,
                status, created_at
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            demo_pets,
        )

        demo_campaigns = [
            ("cmp_tuah", "pet_demo_tuah", "usr_rescuer_1", "Virtual Foster for Tuah — Monthly Care & Socialization",
             "Tuah has waited months as an adult mixed-breed dog. Virtual Foster pledges cover monthly kibble, tick prevention, and shelter boarding while we find his forever family.",
             json.dumps([{"item": "Monthly Food & Tick Prevention", "target_myr": 120}, {"item": "Annual Booster Checkup", "target_myr": 80}, {"item": "Leash Training Enrichment", "target_myr": 50}]),
             250.0, 73.0, 25.0, 1, "active", ts),
            ("cmp_oyen", "pet_demo_oyens", "usr_rescuer_1", "Oyen's Vaccine & Neuter Readiness Fund",
             "Help Oyen complete core FVRCP vaccination and neutering so he is 100% ready for adoption day.",
             json.dumps([{"item": "Core Vaccination", "target_myr": 45}, {"item": "Neutering Procedure", "target_myr": 95}, {"item": "Recovery Food Pack", "target_myr": 40}]),
             180.0, 49.0, 0.0, 1, "active", ts),
            ("cmp_kopi", "pet_demo_kopi", "usr_rescuer_1", "Kopi Senior Care & Paw Recovery Support",
             "Senior rescues stay longest in shelters. Support Kopi's vet dressing, joint care, and soft bedding in Penang.",
             json.dumps([{"item": "Vet Follow-Up & Paw Dressing", "target_myr": 150}, {"item": "Senior Joint & Diet Support", "target_myr": 150}]),
             300.0, 99.0, 25.0, 1, "active", ts),
            ("cmp_boba", "pet_demo_boba", "usr_rescuer_1", "Boba's First Kitten Wellness Kit",
             "Cover Boba's starter vaccine and kitten milk/wet food pack.",
             json.dumps([{"item": "First Kitten Vaccine", "target_myr": 45}, {"item": "Starter Kitten Food", "target_myr": 55}]),
             100.0, 24.0, 0.0, 1, "active", ts),
            ("cmp_melur", "pet_demo_melur", "usr_rescuer_1", "Melur & Siblings — Group Litter Care Fund",
             "Multi-pet litters face higher vet costs. Support 3 siblings through vaccination and foster care in Melaka.",
             json.dumps([{"item": "3x Deworm + Core Vaccines", "target_myr": 180}, {"item": "Puppy Kibble (20kg)", "target_myr": 140}]),
             320.0, 49.0, 0.0, 1, "active", ts),
            ("cmp_milo", "pet_demo_milo", "usr_rescuer_1", "Milo's Sarawak Virtual Foster Spotlight",
             "Keep adult tabby Milo nourished and comfortable while bridging regional adoption demand in Sarawak.",
             json.dumps([{"item": "Monthly Litter & Nutrition", "target_myr": 110}, {"item": "Dental & Wellness Check", "target_myr": 90}]),
             200.0, 24.0, 0.0, 1, "active", ts),
        ]
        conn.executemany(
            """INSERT INTO campaigns (
                id, pet_id, rescuer_id, title, story_structured, care_milestones_json,
                target_myr, raised_simulated_myr, sponsor_matched_myr, human_reviewed, status, created_at
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
            demo_campaigns,
        )

        # Seed clearly labeled simulated sponsorships (is_simulated = 1)
        demo_spons = [
            ("spn_sim_1", "seed-idem-001", "cmp_tuah", "usr_supporter_1", 50.0, 1.0, 49.0, "toyyibpay_fpx_sim", "monthly_sim", "Food & Boarding", "simulated_succeeded", 1, "RP-SIM-SEED0001", ts),
            ("spn_sim_2", "seed-idem-002", "cmp_tuah", "usr_supporter_1", 25.0, 1.0, 24.0, "toyyibpay_fpx_sim", "one_time", "Veterinary Care", "simulated_succeeded", 1, "RP-SIM-SEED0002", ts),
            ("spn_sim_3", "seed-idem-003", "cmp_oyen", "usr_supporter_1", 50.0, 1.0, 49.0, "toyyibpay_fpx_sim", "one_time", "Vaccination & Spay", "simulated_succeeded", 1, "RP-SIM-SEED0003", ts),
            ("spn_sim_4", "seed-idem-004", "cmp_kopi", "usr_supporter_1", 100.0, 1.0, 99.0, "toyyibpay_fpx_sim", "monthly_sim", "Senior Medical", "simulated_succeeded", 1, "RP-SIM-SEED0004", ts),
            ("spn_sim_5", "seed-idem-005", "cmp_boba", "usr_supporter_1", 25.0, 1.0, 24.0, "toyyibpay_fpx_sim", "one_time", "Starter Food", "simulated_succeeded", 1, "RP-SIM-SEED0005", ts),
            ("spn_sim_6", "seed-idem-006", "cmp_melur", "usr_supporter_1", 50.0, 1.0, 49.0, "toyyibpay_fpx_sim", "one_time", "Litter Vaccines", "simulated_succeeded", 1, "RP-SIM-SEED0006", ts),
            ("spn_sim_7", "seed-idem-007", "cmp_milo", "usr_supporter_1", 25.0, 1.0, 24.0, "toyyibpay_fpx_sim", "monthly_sim", "Nutrition", "simulated_succeeded", 1, "RP-SIM-SEED0007", ts),
        ]
        conn.executemany(
            """INSERT INTO sponsorships (
                id, idempotency_key, campaign_id, supporter_id, amount_myr, gateway_fee_myr, net_allocation_myr,
                payment_rail, frequency, allocation_category, status, is_simulated, receipt_code, created_at
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            demo_spons,
        )

        # Seed rescuer-reported expenses (clearly separated from verified expenses)
        demo_expenses = [
            ("exp_1", "cmp_tuah", "usr_rescuer_1", "Food & Litter", "Monthly adult kibble & tick chewables (Demo Rescuer Log)", 65.0, "rescuer_reported", ts),
            ("exp_2", "cmp_kopi", "usr_rescuer_1", "Veterinary", "Clinic bandage change & anti-inflammatory check (Demo Rescuer Log)", 85.0, "rescuer_reported", ts),
        ]
        conn.executemany(
            "INSERT INTO expenses_ledger (id, campaign_id, rescuer_id, category, description, amount_myr, verification_tier, created_at) VALUES (?,?,?,?,?,?,?,?)",
            demo_expenses,
        )

        # Seed sponsor pool & 2 sample allocations
        conn.execute(
            "INSERT INTO sponsor_pools (id, sponsor_id, brand_name, target_state, budget_cap_myr, allocated_myr, max_per_campaign_myr, trigger_action, status, created_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
            ("pool_kibbles_1", "usr_sponsor_1", "KibblesMY Community CSR (Demo)", "All States (Long-Stay Priority)", 1000.0, 50.0, 100.0, "virtual_foster_match", "active", ts),
        )
        conn.executemany(
            "INSERT INTO sponsor_allocations (id, pool_id, campaign_id, action_type, amount_myr, created_at) VALUES (?,?,?,?,?,?)",
            [
                ("salloc_1", "pool_kibbles_1", "cmp_tuah", "virtual_foster_match", 25.0, ts),
                ("salloc_2", "pool_kibbles_1", "cmp_kopi", "virtual_foster_match", 25.0, ts),
            ],
        )

        # Seed 2 manual review queue items (demonstrating suspicious-pattern indicator governance)
        conn.executemany(
            "INSERT INTO manual_review_queue (id, entity_type, entity_id, indicator_reason, risk_level, status, reviewer_note, created_at) VALUES (?,?,?,?,?,?,?,?)",
            [
                ("rev_demo_1", "pet", "pet_demo_melur", "shared_image_hash_pattern: identical photo hash used across multiple listings (requires routine confirmation of litter/shared shelter gallery, NOT proof of fraud)", "medium", "pending", None, ts),
                ("rev_demo_2", "rescuer", "usr_rescuer_1", "isolation_forest_pattern: simulated high multi-pet listing volume check (statistical indicator only, NOT fraud)", "low", "approved", "Confirmed legitimate shelter group demo.", ts),
            ],
        )

        conn.execute(
            "INSERT INTO audit_logs (id, actor_id, actor_role, action, target_id, ip_hash, metadata_json, created_at) VALUES (?,?,?,?,?,?,?,?)",
            ("aud_seed_1", "usr_admin_1", "admin", "SYSTEM_SEED_INITIALIZED", "rescuepulse_demo", "local", json.dumps({"demo_mode": True}), ts),
        )
