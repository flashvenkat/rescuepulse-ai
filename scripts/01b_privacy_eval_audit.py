import json
import re
from pathlib import Path

PROJECT_ROOT = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI")
AUDIT_DIR = PROJECT_ROOT / "research_audit"
AUDIT_DIR.mkdir(parents=True, exist_ok=True)

# PrivacyShield patterns (deterministic, zero external LLM cost)
PATTERNS = [
    ("PHONE_MY", re.compile(r"(?<!\d)(?:\+?6?01[0-9][-\s.]?\d{3,4}[-\s.]?\d{4}|\+?6?0[3-9][-\s.]?\d{7,8})(?!\d)")),
    ("EMAIL", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("WHATSAPP_HANDLE", re.compile(r"(?i)\b(?:wa\.me/\S+|whatsapp\s*(?:me|at|no|number|:)?\s*[:\-]?\s*[@+]?[A-Za-z0-9._-]{4,20})")),
    ("SOCIAL_HANDLE", re.compile(r"(?<!\w)@[A-Za-z0-9_]{3,25}\b")),
    ("STREET_ADDRESS", re.compile(r"(?i)\b(?:no\.?\s*\d{1,4}[A-Z]?,\s*(?:jalan|jln|lorong|lrg|taman|tmn|persiaran|blok|apt|kondominium)\s+[A-Za-z0-9\s,.-]{4,45})")),
    ("IC_OR_BANK_ACCT", re.compile(r"(?<!\d)\d{6}-\d{2}-\d{4}(?!\d)")),
]


def scan_text(text: str):
    findings = []
    for label, pat in PATTERNS:
        for m in pat.finditer(text):
            findings.append({"type": label, "start": m.start(), "end": m.end(), "match": m.group(0)})
    # Deduplicate overlapping spans (keep earliest/longest)
    findings.sort(key=lambda x: (x["start"], -(x["end"] - x["start"])))
    merged = []
    last_end = -1
    for f in findings:
        if f["start"] >= last_end:
            merged.append(f)
            last_end = f["end"]
    redacted = text
    for f in reversed(merged):
        redacted = redacted[:f["start"]] + f"[REDACTED_{f['type']}]" + redacted[f["end"]:]
    return merged, redacted


# Synthetic reproducible evaluation corpus (30 test cases: 18 containing PII, 12 clean non-PII edge cases)
SYNTHETIC_EVAL_CASES = [
    ("Friendly 4-month kitten, please call 012-345 6789 to visit.", True, ["PHONE_MY"]),
    ("Contact Sarah at +6019-8877665 or sarah.rescue@example.org for foster info.", True, ["PHONE_MY", "EMAIL"]),
    ("WhatsApp 01112345678 if you can help sponsor his surgery.", True, ["PHONE_MY"]),
    ("Check wa.me/60162233445 for updates on Bella.", True, ["WHATSAPP_HANDLE"]),
    ("DM @kl_stray_feeder on IG or call 03-77889900.", True, ["SOCIAL_HANDLE", "PHONE_MY"]),
    ("Located at No. 14, Jalan Bahagia 2, Taman Megah, Petaling Jaya.", True, ["STREET_ADDRESS"]),
    ("Rescued near clinic; donor IC 900101-14-5566 must not be posted.", True, ["IC_OR_BANK_ACCT"]),
    ("Email rescue.team+my@shelter.my for veterinary receipt.", True, ["EMAIL"]),
    ("Please whatsapp: +6017-4455667 anytime after 6pm.", True, ["PHONE_MY"]),
    ("Find me at No 88A, Lorong Damai 5, Subang Jaya.", True, ["STREET_ADDRESS"]),
    ("Call 013.998.1122 for Milo.", True, ["PHONE_MY"]),
    ("Telegram @paws_helper or mail help@rescue.org", True, ["SOCIAL_HANDLE", "EMAIL"]),
    ("WhatsApp me at @rescue_ali today.", True, ["WHATSAPP_HANDLE"]),
    ("No. 5, Taman Sri Rampai, Kuala Lumpur.", True, ["STREET_ADDRESS"]),
    ("Office landline 04-2261234 for Penang shelter inquiries.", True, ["PHONE_MY"]),
    ("Contact 60123456789 for puppy pickup.", True, ["PHONE_MY"]),
    ("PM my personal account: jane_doe@mail.com", True, ["EMAIL"]),
    ("House number No. 23, Persiaran Perdana, Shah Alam.", True, ["STREET_ADDRESS"]),
    # Clean non-PII edge cases (should NOT trigger false positives)
    ("Milo is a 6-month-old vaccinated Domestic Short Hair cat in Selangor.", False, []),
    ("Adoption fee is RM150 to cover sterilization and deworming.", False, []),
    ("Estimated weight 12 kg, born in 2025, 100% healthy and toilet trained.", False, []),
    ("Needs RM350 for clinic X-ray and tick fever medication.", False, []),
    ("Found near a park in Kuala Lumpur with 3 siblings.", False, []),
    ("Please contact our official verified shelter portal button below to adopt.", False, []),
    ("Vaccinated: Yes. Dewormed: Yes. Sterilized: No (too young at 3 months).", False, []),
    ("Ref code #41326, microchip check negative, calm around children.", False, []),
    ("Kucing comel berumur 4 bulan, sudah divaksin dan sangat manja.", False, []),
    ("Open daily 10:00am - 5:00pm except public holidays.", False, []),
    ("Goal is RM1,200 for 2026 shelter food drive (batch 10045).", False, []),
    ("Apply via official adoption inquiry form rather than WhatsApp.", False, []),
]


def main():
    tp = fp = fn = tn = 0
    details = []
    for idx, (txt, has_pii, expected_types) in enumerate(SYNTHETIC_EVAL_CASES):
        found, redacted = scan_text(txt)
        pred_has = len(found) > 0
        if has_pii and pred_has:
            tp += 1
        elif not has_pii and pred_has:
            fp += 1
        elif has_pii and not pred_has:
            fn += 1
        else:
            tn += 1
        details.append({
            "case_id": idx + 1,
            "expected_pii": has_pii,
            "predicted_pii": pred_has,
            "expected_types": expected_types,
            "detected_types": [f["type"] for f in found],
            "correct": has_pii == pred_has,
        })

    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
    summary = {
        "evaluation_type": "Synthetic controlled PII benchmark (30 test cases: 18 positive PII, 12 clean non-PII)",
        "tp": tp, "fp": fp, "fn": fn, "tn": tn,
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1": round(f1, 4),
        "cases": details,
    }
    (AUDIT_DIR / "privacy_shield_synthetic_eval.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"PrivacyShield synthetic eval: TP={tp}, FP={fp}, FN={fn}, TN={tn} | P={prec:.4f}, R={rec:.4f}, F1={f1:.4f}")


if __name__ == "__main__":
    main()
