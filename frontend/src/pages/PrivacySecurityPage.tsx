import React, { useState } from 'react';
import { Lock, ShieldCheck } from 'lucide-react';
import { scanTextClient } from '../lib/privacyClient';

export const PrivacySecurityPage: React.FC = () => {
  const [sample, setSample] = useState('Contact Farah at +6012-887 6655, farah@example.org, or No. 12, Jalan Maju, Taman Melawati.');
  const scan = scanTextClient(sample);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-[#184D37] flex items-center gap-2"><Lock className="w-6 h-6" /> Privacy, Security &amp; Abuse Governance</h1>
        <p className="text-sm text-[#4B5D56] mt-1">Aligned with Malaysian PDPA 2010 data minimization, OWASP API controls, and Kaggle data-handling rules.</p>
      </div>

      <div className="grid md:grid-cols-2 gap-5 text-xs">
        <div className="bg-white p-5 rounded-2xl border border-[#DCE5DF] space-y-2.5">
          <h2 className="font-bold text-sm text-[#184D37] flex items-center gap-1.5"><ShieldCheck className="w-4 h-4 text-[#2A7B76]" /> Implemented Controls</h2>
          <ul className="list-disc pl-5 space-y-1.5 text-[#374842]">
            <li><b>PrivacyShield PII Guard:</b> Detects MY phone numbers, emails, WhatsApp links, social handles, street addresses, and NRIC patterns (<code>P=1.00, R=1.00, F1=1.00</code> on 30-case synthetic suite).</li>
            <li><b>Authentication &amp; RBAC:</b> PBKDF2-SHA256 (200k iterations) + HMAC-SHA256 tokens; strict server-side checks for <code>supporter</code>, <code>rescuer</code>, <code>sponsor</code>, and <code>admin</code>.</li>
            <li><b>Payment Simulation Integrity:</b> Mandatory unique <code>Idempotency-Key</code> rejects replay/duplicate gifts (<code>409 Conflict</code>); <code>is_simulated=1</code> database constraint blocks real charges.</li>
            <li><b>Upload &amp; Injection Hardening:</b> JPEG/PNG magic-byte inspection, 5 MB limit, Pillow decode check, parameterized SQLite queries, rate limiter, and strict CSP/security headers.</li>
            <li><b>Abuse Screening:</b> SHA-256 + 64-bit <code>dHash</code> duplicate image check + unsupervised <code>IsolationForest</code> rescuer indicator routed to human review (never automated fraud accusations).</li>
          </ul>
        </div>

        <div className="bg-white p-5 rounded-2xl border border-[#DCE5DF] space-y-3">
          <h2 className="font-bold text-sm text-[#184D37]">Interactive PrivacyShield Sandbox</h2>
          <label htmlFor="privacy-sandbox-input" className="block font-semibold text-[#32463F]">Test text containing contact info (redacted client-side in real time)</label>
          <textarea id="privacy-sandbox-input" rows={3} value={sample} onChange={(e) => setSample(e.target.value)} className="w-full px-3 py-2 border rounded-lg bg-[#FAF8F4]" />
          <div className="p-3 rounded-xl bg-[#EDF3EF] text-[#184D37]">
            <div className="font-bold">Detected {scan.total_redactions} identifier(s): {Object.keys(scan.counts_by_type).join(', ') || 'None'}</div>
            <div className="mt-1 font-mono text-[11px]">{scan.redacted_text}</div>
          </div>
        </div>
      </div>
    </div>
  );
};
