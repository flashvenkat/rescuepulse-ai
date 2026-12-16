# Security Policy — RescuePulse AI

## Demonstration vs Production Boundary
- **Current Build:** Runs strictly locally with `DEMO_MODE=true` and `ALLOW_REAL_PAYMENTS=false`. Built-in accounts (`*.demo`) exist solely for local judge evaluation and should never be seeded in a live production database.
- **No Raw PII Exposure:** Historical PetFinder descriptions remain excluded from the app database; live text inputs pass through `PrivacyShield` regex sanitization + human review confirmation prior to persistence.

## Implemented Controls
1. **Authentication & RBAC:** PBKDF2-HMAC-SHA256 password hashing (`200,000` iterations) with HMAC-SHA256 signed JWTs enforcing `alg=HS256` (rejecting `alg:none` and tampered payloads) and server-side role decorators (`supporter`, `rescuer`, `sponsor`, `admin`).
2. **SQL Injection Defense:** 100% parameterized SQLite `execute(..., (?))` queries; zero raw string interpolation.
3. **Upload & Header Security:** JPEG/PNG magic-byte signature validation (`FF D8 FF` / `89 50 4E 47`), 5 MB payload cap, `12,000px` dimension limit, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, CSP, and sliding-window HTTP `429` rate limiting.
4. **Payment & Budget Integrity:** Mandatory `Idempotency-Key` rejecting duplicates with `409 Conflict`, server-side fee calculation, and daily/per-campaign CSR sponsor budget caps.

## Reporting Vulnerabilities
For local competition evaluation or future open-source maintainers, document issues privately in your fork/organization security advisory rather than posting exploit payloads against third-party deployments.
