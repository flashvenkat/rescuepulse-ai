# RescuePulse AI — Privacy & PII Redaction Audit

> **License:** **CC BY 4.0**  
> **Primary Privacy Principle:** Protect rescuers, adopters, and historical PetFinder.my contributors by ensuring **zero raw historical descriptions or images** are redistributed and enforcing client+server PII detection (**PrivacyShield**) with human review before publication.

---

## 1. Historical Dataset Privacy Verification

- **Raw File Isolation:** All `163,871` raw competition files remain untouched in `C:\Users\mrush\Downloads\petfinder-adoption-prediction`. Zero historical images, CSVs, or raw free-text descriptions are copied into `RescuePulse_AI/`, `frontend/`, `backend/rescuepulse_demo.db`, or `RescuePulse_AI_Final_Review.zip`.
- **Phase 1 Audit Correction on Historical PII:** Prior automated keyword heuristics reported `38.56%` PII prevalence because regexes matched benign words (`call`, `contact`, `pm`). Strict pattern auditing in `scripts/01_independent_audit.py` established:
  - Strict phone/email matches in historical CSV descriptions: **`0.00%`** (`PetFinder.my` had already sanitized historical listings before dataset release).
  - Residual external URLs / social handles: **`0.31%`**.
  - Nonetheless, **live rescuers** frequently paste phone numbers or emails into new campaign drafts—justifying PrivacyShield on live forms.

## 2. PrivacyShield Evaluation (`backend/app/privacy.py` & `frontend/src/lib/privacyClient.ts`)

PrivacyShield detects and redacts:
1. Malaysian mobile & landline formats (`+60`, `01x-xxx xxxx`, `03-xxxx xxxx`) -> `[REDACTED_PHONE_MY]`
2. Email addresses -> `[REDACTED_EMAIL]`
3. Malaysian NRIC 12-digit / formatted identity numbers -> `[REDACTED_NRIC]`
4. WhatsApp / Telegram deep links & external URLs -> `[REDACTED_URL]` / `[REDACTED_CONTACT_HANDLE]`
5. Explicit street addresses (`Jalan`, `Lorong`, `No. XX Taman...`) -> `[REDACTED_ADDRESS]`

### Controlled Synthetic Benchmark (`scripts/01b_privacy_eval_audit.py`)
Evaluated across **30 synthetic edge-case strings** (`18` positives containing PII + `12` clean pet-care descriptions):
- **True Positives (TP):** `18` | **False Positives (FP):** `0`
- **False Negatives (FN):** `0` | **True Negatives (TN):** `12`
- **Precision:** `1.0000` | **Recall:** `1.0000` | **F1-Score:** `1.0000`

### Known PrivacyShield Limitations
- Evaluated solely on **30 synthetic test examples**, not live wild shelter intake feeds.
- Adversarial obfuscation (e.g., `"zero one two - 345..."` spelled out in words or embedded inside uploaded photo JPEGs via OCR) is **not intercepted** automatically; hence `human_reviewed = true` human sign-off remains mandatory prior to campaign publication.

## 3. IP Anonymization & Log Minimization
- `backend/app/security.py` stores ONLY salted truncated SHA-256 hashes (`ip_hash(request)`) inside `audit_logs` and in-memory `SlidingRateLimiter`; raw visitor IP addresses are never persisted to disk.
