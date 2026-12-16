-- RescuePulse AI Migration 001: Core Relational Schema (SQLite / PostgreSQL-compatible types)
-- Real payments strictly disabled in schema via CHECK (is_simulated = 1) until authorized production release.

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
