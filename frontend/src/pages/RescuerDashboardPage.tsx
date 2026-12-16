import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ShieldAlert, PlusCircle, ClipboardList, Check, X } from 'lucide-react';
import { apiFetch, getAuthSession, setAuthSession, type AuthUser } from '../lib/api';
import type { PetCampaignItem } from '../types';

export const RescuerDashboardPage: React.FC = () => {
  const [pets, setPets] = useState<PetCampaignItem[]>([]);
  const [reviewQueue, setReviewQueue] = useState<any[]>([]);
  const [expCamp, setExpCamp] = useState('cmp_tuah');
  const [expCat, setExpCat] = useState('Veterinary');
  const [expDesc, setExpDesc] = useState('');
  const [expAmt, setExpAmt] = useState(45);
  const [msg, setMsg] = useState('');
  const [err, setErr] = useState('');
  const session = getAuthSession();

  const loadAll = async () => {
    const pRes = await apiFetch<{ items: PetCampaignItem[] }>('/pets');
    setPets(pRes.items);
    if (session.user?.role === 'admin') {
      const rq = await apiFetch<{ review_queue: any[] }>('/admin/review-queue');
      setReviewQueue(rq.review_queue);
    }
  };

  useEffect(() => { loadAll(); }, []);

  const quickLogin = async (email: string, password: string) => {
    const res = await apiFetch<{ access_token: string; user: AuthUser }>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });
    setAuthSession(res.access_token, res.user);
    window.location.reload();
  };

  const logExpense = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr('');
    setMsg('');
    try {
      const res = await apiFetch<any>('/expenses', {
        method: 'POST',
        body: JSON.stringify({ campaign_id: expCamp, category: expCat, description: expDesc, amount_myr: expAmt }),
      });
      setMsg(`Expense ${res.expense_id} logged cleanly as [rescuer_reported].`);
      setExpDesc('');
    } catch (e: any) {
      setErr(e.message);
    }
  };

  const resolveItem = async (id: string, status: 'approved' | 'rejected') => {
    await apiFetch(`/admin/review-queue/${id}/resolve`, {
      method: 'POST',
      body: JSON.stringify({ status, reviewer_note: `Reviewed in local admin UI (${status})` }),
    });
    loadAll();
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-[#184D37]">Rescuer &amp; Moderation Console</h1>
          <p className="text-sm text-[#4B5D56]">Manage rescue listings, log rescuer-reported expenses, and review suspicious-pattern alerts.</p>
        </div>
        <div className="flex flex-wrap gap-2">
          {session.user?.role !== 'rescuer' && (
            <button onClick={() => quickLogin('rescuer@rescuepulse.demo', 'DemoRescuer2026!')} className="px-3.5 py-2 rounded-lg bg-[#EDF3EF] text-[#184D37] text-xs font-semibold border border-[#C6DCD0] cursor-pointer">
              Switch to Demo Rescuer
            </button>
          )}
          {session.user?.role !== 'admin' && (
            <button onClick={() => quickLogin('admin@rescuepulse.demo', 'DemoAdmin2026!')} className="px-3.5 py-2 rounded-lg bg-slate-100 text-slate-800 text-xs font-semibold border border-slate-300 cursor-pointer">
              Switch to Reviewer (Admin)
            </button>
          )}
          <Link to="/builder" className="px-4 py-2 rounded-lg bg-[#184D37] text-white text-xs font-semibold inline-flex items-center gap-1.5">
            <PlusCircle className="w-4 h-4" /> New Campaign
          </Link>
        </div>
      </div>

      {/* Rescuer Expense Form */}
      <form onSubmit={logExpense} className="bg-white p-5 rounded-2xl border border-[#DCE5DF] space-y-3">
        <h2 className="font-bold text-base text-[#184D37] flex items-center gap-2"><ClipboardList className="w-4 h-4" /> Log Rescuer-Reported Expense</h2>
        <p className="text-xs text-[#5B6B65]">Expenses logged here appear publicly on the Impact Ledger labeled <code>rescuer_reported</code> (never misrepresented as independently audited).</p>
        {msg && <div className="p-2.5 rounded-lg bg-emerald-50 text-emerald-900 text-xs">{msg}</div>}
        {err && <div className="p-2.5 rounded-lg bg-red-50 text-red-800 text-xs">{err}</div>}
        <div className="grid sm:grid-cols-4 gap-3">
          <select aria-label="Target campaign" value={expCamp} onChange={(e) => setExpCamp(e.target.value)} className="px-3 py-2 border border-[#D4DFD9] rounded-lg text-xs bg-[#FAF8F4]">
            {pets.map((p) => <option key={p.campaign_id} value={p.campaign_id}>{p.name} ({p.campaign_id})</option>)}
          </select>
          <select aria-label="Expense category" value={expCat} onChange={(e) => setExpCat(e.target.value)} className="px-3 py-2 border border-[#D4DFD9] rounded-lg text-xs bg-[#FAF8F4]">
            <option>Veterinary</option><option>Vaccination</option><option>Sterilization</option><option>Food &amp; Litter</option><option>Foster Care</option>
          </select>
          <input aria-label="Itemized receipt description" required minLength={5} value={expDesc} onChange={(e) => setExpDesc(e.target.value)} placeholder="Itemized receipt description" className="px-3 py-2 border border-[#D4DFD9] rounded-lg text-xs bg-[#FAF8F4]" />
          <div className="flex gap-2">
            <input aria-label="Amount in MYR" type="number" min={1} max={10000} value={expAmt} onChange={(e) => setExpAmt(Number(e.target.value))} className="w-24 px-3 py-2 border border-[#D4DFD9] rounded-lg text-xs bg-[#FAF8F4]" />
            <button type="submit" className="flex-1 px-3 py-2 rounded-lg bg-[#1F635E] text-white text-xs font-semibold cursor-pointer">Log MYR</button>
          </div>
        </div>
      </form>

      {/* Admin Manual Review Queue (Strict RBAC) */}
      <div className="bg-white p-5 rounded-2xl border border-[#DCE5DF] space-y-3">
        <h2 className="font-bold text-base text-[#184D37] flex items-center gap-2">
          <ShieldAlert className="w-4 h-4 text-[#B45309]" /> Abuse Prevention &amp; Manual Review Queue
        </h2>
        <p className="text-xs text-[#5B6B65]">
          Powered by SHA-256/<code>dHash</code> duplicate screening and unsupervised <code>IsolationForest</code>. Flagged items are <b>statistical pattern indicators only</b> — never automated fraud determinations.
        </p>
        {session.user?.role !== 'admin' ? (
          <div className="p-4 rounded-xl bg-[#FAF8F4] border border-[#DCE5DF] text-xs text-[#4B5D56]">
            Admin RBAC active: switch to the <b>Reviewer (Admin)</b> demo role above to inspect and resolve pending review flags.
          </div>
        ) : (
          <div className="divide-y divide-[#EEF2EF]">
            {reviewQueue.map((item) => (
              <div key={item.id} className="py-3 flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs">
                <div>
                  <div className="font-bold text-[#143D2B]">{item.entity_type.toUpperCase()} · {item.entity_id} <span className="ml-2 px-2 py-0.5 rounded bg-amber-100 text-amber-900">{item.status}</span></div>
                  <div className="text-[#4B5D56] mt-0.5">{item.indicator_reason}</div>
                </div>
                {item.status === 'pending' && (
                  <div className="flex gap-2">
                    <button onClick={() => resolveItem(item.id, 'approved')} className="px-3 py-1.5 rounded-lg bg-emerald-700 text-white font-semibold inline-flex items-center gap-1 cursor-pointer">
                      <Check className="w-3.5 h-3.5" /> Approve
                    </button>
                    <button onClick={() => resolveItem(item.id, 'rejected')} className="px-3 py-1.5 rounded-lg bg-red-700 text-white font-semibold inline-flex items-center gap-1 cursor-pointer">
                      <X className="w-3.5 h-3.5" /> Pause
                    </button>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
