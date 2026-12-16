import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { PlayCircle, KeyRound, CheckCircle2 } from 'lucide-react';
import { apiFetch, setAuthSession, type AuthUser } from '../lib/api';

const DEMO_ACCOUNTS = [
  { role: 'Supporter', email: 'supporter@rescuepulse.demo', pass: 'DemoSupporter2026!', desc: 'Browse, simulate Virtual Foster checkouts, manage receipts & cancellations.' },
  { role: 'Rescuer', email: 'rescuer@rescuepulse.demo', pass: 'DemoRescuer2026!', desc: 'Create campaigns, test PrivacyShield & PawStudio, log rescuer-reported expenses.' },
  { role: 'Sponsor', email: 'sponsor@rescuepulse.demo', pass: 'DemoSponsor2026!', desc: 'Create budget-capped CSR match pools and export impact CSVs.' },
  { role: 'Admin Reviewer', email: 'admin@rescuepulse.demo', pass: 'DemoAdmin2026!', desc: 'Inspect and resolve manual review queue & audit logs.' },
];

export const DemoGuidePage: React.FC = () => {
  const [status, setStatus] = useState('');

  const loginAs = async (email: string, password: string) => {
    const res = await apiFetch<{ access_token: string; user: AuthUser }>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });
    setAuthSession(res.access_token, res.user);
    setStatus(`Signed in as ${res.user.full_name} (${res.user.role}).`);
    window.location.reload();
  };

  return (
    <div className="space-y-6 max-w-4xl mx-auto">
      <div>
        <h1 className="text-2xl font-bold text-[#184D37] flex items-center gap-2"><PlayCircle className="w-6 h-6" /> Judge Demo Guide &amp; Role Switcher</h1>
        <p className="text-sm text-[#4B5D56] mt-1">
          Follow this 3-minute verification sequence on fresh inputs using our non-production local demonstration accounts.
        </p>
      </div>

      {status && <div className="p-3 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-900 text-xs">{status}</div>}

      <div className="bg-white p-6 rounded-2xl border border-[#DCE5DF] space-y-4">
        <h2 className="font-bold text-base text-[#184D37] flex items-center gap-2"><KeyRound className="w-4 h-4" /> 1-Click Local Demo Credentials</h2>
        <div className="grid sm:grid-cols-2 gap-3 text-xs">
          {DEMO_ACCOUNTS.map((a) => (
            <div key={a.email} className="p-4 rounded-xl bg-[#FAF8F4] border border-[#DCE5DF] flex flex-col justify-between gap-2">
              <div>
                <div className="font-bold text-sm text-[#143D2B]">{a.role}</div>
                <div className="font-mono text-[11px] text-[#2A7B76] mt-0.5">{a.email} / {a.pass}</div>
                <p className="text-[#4B5D56] mt-1.5">{a.desc}</p>
              </div>
              <button onClick={() => loginAs(a.email, a.pass)} className="px-3 py-2 rounded-lg bg-[#184D37] text-white font-semibold cursor-pointer self-start">
                Sign In as {a.role}
              </button>
            </div>
          ))}
        </div>
      </div>

      <div className="bg-white p-6 rounded-2xl border border-[#DCE5DF] space-y-3 text-sm">
        <h2 className="font-bold text-base text-[#184D37]">3-Minute Evaluation Walkthrough</h2>
        <ol className="space-y-2 text-xs text-[#32463F]">
          <li className="flex items-start gap-2"><CheckCircle2 className="w-4 h-4 text-[#2A7B76] shrink-0 mt-0.5" /> <span><b>1. Fresh ML &amp; Edge Parity (<Link to="/risk-ai" className="underline font-semibold text-[#184D37]">/risk-ai</Link>):</b> Enter new pet traits + paste text + upload any photo &rarr; compare Server vs Browser Pure-JS LightGBM latency &amp; parity delta cleanly.</span></li>
          <li className="flex items-start gap-2"><CheckCircle2 className="w-4 h-4 text-[#2A7B76] shrink-0 mt-0.5" /> <span><b>2. PrivacyShield &amp; PawStudio (<Link to="/builder" className="underline font-semibold text-[#184D37]">/builder</Link>):</b> Switch to Rescuer, paste a Malaysian phone number, generate bilingual draft, inspect Canvas photo enhancement, and publish.</span></li>
          <li className="flex items-start gap-2"><CheckCircle2 className="w-4 h-4 text-[#2A7B76] shrink-0 mt-0.5" /> <span><b>3. Adopt or Virtual Foster (<Link to="/discover" className="underline font-semibold text-[#184D37]">/discover</Link> &rarr; <Link to="/sponsor/checkout" className="underline font-semibold text-[#184D37]">/sponsor/checkout</Link>):</b> Submit adoption enquiry OR simulate RM25 monthly FPX sponsorship, test duplicate idempotency rejection, and check <Link to="/ledger" className="underline font-semibold text-[#184D37]">/ledger</Link>.</span></li>
          <li className="flex items-start gap-2"><CheckCircle2 className="w-4 h-4 text-[#2A7B76] shrink-0 mt-0.5" /> <span><b>4. Model Audit &amp; Unit Economics (<Link to="/transparency" className="underline font-semibold text-[#184D37]">/transparency</Link> &amp; <Link to="/calculator" className="underline font-semibold text-[#184D37]">/calculator</Link>):</b> Inspect V2 nested leak-free GroupKFold calibration (0.0054 ECE, 0.763 AUC), V1 leakage removal, and $5.50/mo edge economics.</span></li>
        </ol>
      </div>
    </div>
  );
};
