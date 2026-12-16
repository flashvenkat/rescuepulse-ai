# PHASE 3 — DATABASE SCHEMA (`RescuePulse AI`)

**Local Engine:** SQLite 3 (`PRAGMA foreign_keys = ON`, WAL mode)  
**Production Target:** PostgreSQL 15+ (Supabase Free/Pro compatible; standard SQL types)

---

## Core Tables & Constraints

### 1. `users`
- `id` `TEXT PRIMARY KEY` (UUID)
- `email` `TEXT UNIQUE NOT NULL`
- `password_hash` `TEXT NOT NULL` (PBKDF2-HMAC-SHA256 + per-user random salt)
- `full_name` `TEXT NOT NULL`
- `role` `TEXT NOT NULL CHECK (role IN ('supporter', 'rescuer', 'sponsor', 'admin'))`
- `state_name` `TEXT`
- `created_at` `TEXT NOT NULL`

### 2. `pets`
- `id` `TEXT PRIMARY KEY`
- `rescuer_id` `TEXT NOT NULL REFERENCES users(id)`
- `name` `TEXT NOT NULL`
- `species` `INTEGER NOT NULL CHECK (species IN (1, 2))` (`1=Dog, 2=Cat`)
- `age_months` `INTEGER NOT NULL CHECK (age_months >= 0 AND age_months <= 300)`
- `breed_primary` `TEXT NOT NULL`
- `is_mixed_breed` `INTEGER NOT NULL DEFAULT 1`
- `gender` `INTEGER NOT NULL CHECK (gender IN (1, 2, 3))`
- `maturity_size` `INTEGER NOT NULL CHECK (maturity_size IN (0, 1, 2, 3, 4))`
- `fur_length` `INTEGER NOT NULL CHECK (fur_length IN (0, 1, 2, 3))`
- `vaccinated` `INTEGER NOT NULL CHECK (vaccinated IN (1, 2, 3))`
- `dewormed` `INTEGER NOT NULL CHECK (dewormed IN (1, 2, 3))`
- `sterilized` `INTEGER NOT NULL CHECK (sterilized IN (1, 2, 3))`
- `health_status` `INTEGER NOT NULL CHECK (health_status IN (0, 1, 2, 3))`
- `quantity` `INTEGER NOT NULL DEFAULT 1 CHECK (quantity >= 1 AND quantity <= 30)`
- `adoption_fee_myr` `REAL NOT NULL DEFAULT 0 CHECK (adoption_fee_myr >= 0)`
- `state_id` `INTEGER NOT NULL`
- `state_name` `TEXT NOT NULL`
- `description_raw_redacted` `TEXT NOT NULL` (only PII-reviewed/redacted text stored for public display)
- `privacy_redacted_count` `INTEGER NOT NULL DEFAULT 0`
- `photo_url` `TEXT`
- `photo_sha256` `TEXT`
- `photo_dhash` `TEXT`
- `photo_quality_json` `TEXT`
- `risk_score` `REAL` (`0.0..1.0` calibrated probability of prolonged stay `AdoptionSpeed==4`)
- `risk_band` `TEXT` (`Low`, `Moderate`, `Elevated`, `High Priority`)
- `risk_explanation_json` `TEXT`
- `status` `TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'adopted', 'flagged_review', 'paused'))`
- `created_at` `TEXT NOT NULL`

### 3. `campaigns`
- `id` `TEXT PRIMARY KEY`
- `pet_id` `TEXT NOT NULL REFERENCES pets(id)`
- `rescuer_id` `TEXT NOT NULL REFERENCES users(id)`
- `title` `TEXT NOT NULL`
- `story_structured` `TEXT NOT NULL`
- `care_milestones_json` `TEXT NOT NULL` (itemized RM goals: Vaccine, Deworm, Spay/Neuter, Food/Foster)
- `target_myr` `REAL NOT NULL CHECK (target_myr > 0 AND target_myr <= 50000)`
- `raised_simulated_myr` `REAL NOT NULL DEFAULT 0`
- `sponsor_matched_myr` `REAL NOT NULL DEFAULT 0`
- `human_reviewed` `INTEGER NOT NULL DEFAULT 1`
- `status` `TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('draft', 'active', 'completed', 'under_review'))`
- `created_at` `TEXT NOT NULL`

### 4. `sponsorships` (Simulated Virtual Foster & One-Time Contributions)
- `id` `TEXT PRIMARY KEY`
- `idempotency_key` `TEXT UNIQUE NOT NULL`
- `campaign_id` `TEXT NOT NULL REFERENCES campaigns(id)`
- `supporter_id` `TEXT NOT NULL REFERENCES users(id)`
- `amount_myr` `REAL NOT NULL CHECK (amount_myr >= 5 AND amount_myr <= 10000)`
- `gateway_fee_myr` `REAL NOT NULL`
- `net_allocation_myr` `REAL NOT NULL`
- `payment_rail` `TEXT NOT NULL` (`toyyibpay_fpx_sim`, `billplz_fpx_sim`, `stripe_card_sim`)
- `frequency` `TEXT NOT NULL CHECK (frequency IN ('one_time', 'monthly_sim'))`
- `allocation_category` `TEXT NOT NULL`
- `status` `TEXT NOT NULL CHECK (status IN ('simulated_succeeded', 'simulated_failed', 'simulated_cancelled', 'simulated_refunded'))`
- `is_simulated` `INTEGER NOT NULL DEFAULT 1 CHECK (is_simulated = 1)` (hard DB guard ensuring demo separation)
- `receipt_code` `TEXT UNIQUE NOT NULL`
- `created_at` `TEXT NOT NULL`

### 5. `expenses_ledger` (Rescuer-Reported vs Independently Verified Separation)
- `id` `TEXT PRIMARY KEY`
- `campaign_id` `TEXT NOT NULL REFERENCES campaigns(id)`
- `rescuer_id` `TEXT NOT NULL REFERENCES users(id)`
- `category` `TEXT NOT NULL` (`Veterinary`, `Vaccination`, `Sterilization`, `Food & Litter`, `Foster Care`)
- `description` `TEXT NOT NULL`
- `amount_myr` `REAL NOT NULL CHECK (amount_myr > 0)`
- `verification_tier` `TEXT NOT NULL CHECK (verification_tier IN ('rescuer_reported', 'independently_verified'))`
- `created_at` `TEXT NOT NULL`

### 6. `adoption_inquiries`
- `id` `TEXT PRIMARY KEY`
- `pet_id` `TEXT NOT NULL REFERENCES pets(id)`
- `user_id` `TEXT REFERENCES users(id)`
- `inquirer_name` `TEXT NOT NULL`
- `household_note` `TEXT NOT NULL`
- `status` `TEXT NOT NULL DEFAULT 'demo_inquiry_submitted'`
- `created_at` `TEXT NOT NULL`

### 7. `sponsor_pools` & `sponsor_allocations`
- `sponsor_pools`: `id`, `sponsor_id`, `brand_name`, `target_state`, `budget_cap_myr`, `allocated_myr`, `max_per_campaign_myr`, `trigger_action` (`verified_profile_update`, `virtual_foster_match`), `status`, `created_at`.
- `sponsor_allocations`: `id`, `pool_id`, `campaign_id`, `action_type`, `amount_myr`, `created_at`.

### 8. `manual_review_queue` & `audit_logs`
- `manual_review_queue`: `id`, `entity_type` (`pet`, `rescuer`, `transaction`), `entity_id`, `indicator_reason` (e.g. `duplicate_image_sha256`, `isolation_forest_pattern`, `high_velocity`), `risk_level`, `status` (`pending`, `approved`, `rejected`), `reviewer_note`, `created_at`, `resolved_at`.
- `audit_logs`: `id`, `actor_id`, `actor_role`, `action`, `target_id`, `ip_hash`, `metadata_json`, `created_at`.
