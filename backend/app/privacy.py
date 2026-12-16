import re
from typing import Dict, List, Tuple

PRIVACY_PATTERNS = [
    ("PHONE_MY", re.compile(r"(?<!\d)(?:\+?6?01[0-9][-\s.]?\d{3,4}[-\s.]?\d{4}|\+?6?0[3-9][-\s.]?\d{7,8})(?!\d)")),
    ("EMAIL", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("WHATSAPP_HANDLE", re.compile(r"(?i)\b(?:wa\.me/\S+|whatsapp\s*(?:me|at|no|number|:)?\s*[:\-]?\s*[@+]?[A-Za-z0-9._-]{4,20})")),
    ("SOCIAL_HANDLE", re.compile(r"(?<!\w)@[A-Za-z0-9_]{3,25}\b")),
    ("STREET_ADDRESS", re.compile(r"(?i)\b(?:no\.?\s*\d{1,4}[A-Z]?,\s*(?:jalan|jln|lorong|lrg|taman|tmn|persiaran|blok|apt|kondominium)\s+[A-Za-z0-9\s,.-]{4,45})")),
    ("IC_OR_BANK_ACCT", re.compile(r"(?<!\d)\d{6}-\d{2}-\d{4}(?!\d)")),
]


def scan_and_redact(text: str) -> Dict:
    raw = text or ""
    matches: List[Dict] = []
    for label, pat in PRIVACY_PATTERNS:
        for m in pat.finditer(raw):
            matches.append({"type": label, "start": m.start(), "end": m.end(), "preview": m.group(0)[:4] + "***"})
    matches.sort(key=lambda x: (x["start"], -(x["end"] - x["start"])))
    merged: List[Dict] = []
    last_end = -1
    for f in matches:
        if f["start"] >= last_end:
            merged.append(f)
            last_end = f["end"]

    redacted = raw
    counts: Dict[str, int] = {}
    for f in reversed(merged):
        counts[f["type"]] = counts.get(f["type"], 0) + 1
        redacted = redacted[:f["start"]] + f"[REDACTED_{f['type']}]" + redacted[f["end"]:]

    return {
        "has_pii": len(merged) > 0,
        "total_redactions": len(merged),
        "counts_by_type": counts,
        "findings": merged,
        "redacted_text": redacted,
    }
