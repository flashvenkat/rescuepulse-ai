# RescuePulse AI — Ethical Usability Pilot Instructions (10–20 Volunteers)

**Status:** Unexecuted Pilot Protocol (`0` external participants recruited to date). Ready for manual IRB-exempt shelter & volunteer UX evaluation.  
**Estimated Duration per Participant:** 12–15 minutes.  
**Incentive & Ethics Notice:** Participation is completely voluntary and anonymous (`participant_id` assigned sequentially `P01..P20`). **All payment flows operate strictly in local demonstration simulation mode; NO real money is charged, collected, or transferred.** Do NOT enter your real personal phone number, address, bank account, or IC number during testing (use the provided synthetic placeholder strings to test `PrivacyShield`).

---

## Consent Agreement Summary
Before beginning, participants confirm orally or via checkbox:
1. I am age 18+ and voluntarily testing the RescuePulse AI local prototype.
2. I understand all Virtual Foster pledges (`RM15`/`RM25`/`RM50`) are non-binding simulations and do not constitute donations.
3. No real names, phone numbers, or payment credentials will be collected; anonymized task timings and Likert responses may inform research summaries.

---

## Task T1 — Rescuer Campaign Creation & Privacy Check (`Target: < 4 minutes`)
1. Open `http://127.0.0.1:8000/demo` and click **Sign In as Rescuer**.
2. Open **RescueRisk AI** (`/risk-ai`), enter traits for a hypothetical street rescue dog (or select any sample animal scenario provided by the facilitator), optionally upload a sample pet JPEG, and click **Evaluate Prolonged-Stay Risk**.
   - *Observation check:* Can you explain in one sentence what the `%` risk score means (and what it does NOT mean)?
3. Navigate to **Campaign Builder** (`/builder`). Keep or enter the test note containing the synthetic phone number `012-345 6789` and synthetic email `rescue@mail.com`.
4. Upload a provided sample photo to observe **PawStudio Canvas QA** sharpness/brightness output.
5. Click **Generate Structured Draft**, verify `[REDACTED_PHONE_MY]` and `[REDACTED_EMAIL]`, check the **Human Review Confirmation** checkbox, and click **Publish Verified Campaign**.

---

## Task T2 — Supporter / Donor Decision & Simulated Virtual Foster (`Target: < 3 minutes`)
1. Open `http://127.0.0.1:8000/demo` and click **Sign In as Supporter**.
2. Go to **Discover Pets** (`/discover`), filter for **High Priority** pets, and open one pet's profile (`/pets/:id`).
3. Click **Adopt or Sponsor** (`/adopt-or-sponsor/:id`).
   - *Scenario prompt:* Assume your landlord prohibits pets so you cannot adopt today. Choose **2. Become a Virtual Foster (Simulated)** and select the **RM25/mo** tier (`ToyyibPay FPX`).
4. On **Virtual Foster Checkout Simulation**, inspect **Net Welfare Allocation (`RM24.00`)** vs **Modeled Gateway Fee (`RM1.00`)**, then click **Complete Simulated Sponsorship**.
5. Optional safeguard test: click **Test Duplicate Replay Rejection (Same Key)** to verify `HTTP 409` double-charge protection.
6. Visit **Impact Ledger** (`/ledger`) and locate your simulated receipt (`RP-SIM-...`) separately from `Rescuer-Reported Expenses`.

---

## Facilitator Measurement Recording
Facilitator times `T1` (`sec`) and `T2` (`sec`) silently without helping unless a participant is blocked > 90s (in which case record `completed = 0` or `assisted = 1`), then invites the participant to fill the anonymous questionnaire ([PILOT_QUESTIONNAIRE.md](PILOT_QUESTIONNAIRE.md)) using `pilot_responses_template.csv`.
