export interface PrivacyFinding {
  type: string;
  start: number;
  end: number;
  preview: string;
}

export interface PrivacyScanResult {
  has_pii: boolean;
  total_redactions: number;
  counts_by_type: Record<string, number>;
  findings: PrivacyFinding[];
  redacted_text: string;
}

const RULES: Array<[string, RegExp]> = [
  ['PHONE_MY', /(?<!\d)(?:\+?6?01[0-9][-\s.]?\d{3,4}[-\s.]?\d{4}|\+?6?0[3-9][-\s.]?\d{7,8})(?!\d)/g],
  ['EMAIL', /\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b/g],
  ['WHATSAPP_HANDLE', /\b(?:wa\.me\/\S+|whatsapp\s*(?:me|at|no|number|:)?\s*[:-]?\s*[@+]?[A-Za-z0-9._-]{4,20})/gi],
  ['SOCIAL_HANDLE', /(?<!\w)@[A-Za-z0-9_]{3,25}\b/g],
  ['STREET_ADDRESS', /\b(?:no\.?\s*\d{1,4}[A-Z]?,\s*(?:jalan|jln|lorong|lrg|taman|tmn|persiaran|blok|apt|kondominium)\s+[A-Za-z0-9\s,.-]{4,45})/gi],
  ['IC_OR_BANK_ACCT', /(?<!\d)\d{6}-\d{2}-\d{4}(?!\d)/g],
];

export function scanTextClient(text: string): PrivacyScanResult {
  const raw = text || '';
  const matches: PrivacyFinding[] = [];
  for (const [label, regex] of RULES) {
    regex.lastIndex = 0;
    let m: RegExpExecArray | null;
    while ((m = regex.exec(raw)) !== null) {
      matches.push({
        type: label,
        start: m.index,
        end: m.index + m[0].length,
        preview: m[0].slice(0, 4) + '***',
      });
    }
  }
  matches.sort((a, b) => a.start - b.start || (b.end - b.start) - (a.end - a.start));
  const merged: PrivacyFinding[] = [];
  let lastEnd = -1;
  for (const f of matches) {
    if (f.start >= lastEnd) {
      merged.push(f);
      lastEnd = f.end;
    }
  }
  let redacted = raw;
  const counts: Record<string, number> = {};
  for (let i = merged.length - 1; i >= 0; i--) {
    const f = merged[i];
    counts[f.type] = (counts[f.type] || 0) + 1;
    redacted = redacted.slice(0, f.start) + `[REDACTED_${f.type}]` + redacted.slice(f.end);
  }
  return {
    has_pii: merged.length > 0,
    total_redactions: merged.length,
    counts_by_type: counts,
    findings: merged,
    redacted_text: redacted,
  };
}
