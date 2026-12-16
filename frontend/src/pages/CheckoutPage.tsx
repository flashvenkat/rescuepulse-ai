import React, { useEffect, useState } from 'react';
import { Link, useParams, useSearchParams } from 'react-router-dom';
import { ShieldCheck, CheckCircle2, AlertTriangle, CreditCard } from 'lucide-react';
import { apiFetch, getAuthSession, setAuthSession, type AuthUser } from '../lib/api';
import type { PetCampaignItem } from '../types';

export const CheckoutPage: React.FC = () => {
  const { campaignId } = useParams();
  const [sp] = useSearchParams();
  const [pets, setPets] = useState<PetCampaignItem[]>([]);
  const [selectedCampaign, setSelectedCampaign] = useState(campaignId || 'cmp_tuah');
  const [amount, setAmount] = useState<number>(Number(sp.get('amount') || 25));
  const [frequency, setFrequency] = useState<'monthly_sim' | 'one_time'>('monthly_sim');
  const [rail, setRail] = useState<'toyyibpay_fpx_sim' | 'billplz_fpx_sim' | 'stripe_card_sim'>('toyyibpay_fpx_sim');
  const [category, setCategory] = useState('Veterinary Care');
  const [simOutcome, setSimOutcome] = useState<'success' | 'failed'>('success');
  const [idemKey, setIdemKey] = useState(() => `idem-${crypto.randomUUID()}`);
  const [receipt, setReceipt] = useState<any>(null);
  const [err, setErr] = useState('');
  const [busy, setBusy] = useState(false);

  const session = getAuthSession();

  useEffect(() => {
    apiFetch<{ items: PetCampaignItem[] }>('/pets').then((r) => {
      setPets(r.items);
      if (!campaignId && r.items.length) setSelectedCampaign(r.items[0].campaign_id);
    });
  }, [campaignId]);

  const quickLoginSupporter = async () => {
    const res = await apiFetch<{ access_token: string; user: AuthUser }>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email: 'supporter@rescuepulse.demo', password: 'DemoSupporter2026!' }),
    });
    setAuthSession(res.access_token, res.user);
    window.location.reload();
  };

  const feeEstimate = rail === 'toyyibpay_fpx_sim' ? 1.0 : rail === 'billplz_fpx_sim' ? 1.25 : Number((amount * 0.03 + 1.0).toFixed(2));
  const netEstimate = Math.max(0, Number((amount - feeEstimate).toFixed(2)));

  const handleCheckout = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setErr('');
    try {
      const res = await apiFetch<any>('/sponsorships/checkout', {
        method: 'POST',
        headers: { 'Idempotency-Key': idemKey },
        body: JSON.stringify({
          campaign_id: selectedCampaign,
          amount_myr: amount,
          payment_rail: rail,
          frequency,
          allocation_category: category,
          simulate_outcome: simOutcome,
        }),
      });
      setReceipt(res);
    } catch (e: any) {
      setErr(e.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <div className="p-4 rounded-xl bg-amber-50 border border-amber-300 text-amber-950 text-xs flex items-start gap-2.5">
        <ShieldCheck className="w-5 h-5 text-amber-700 shrink-0 mt-0.5" />
        <div>
          <b>SIMULATED CHECKOUT ADAPTER (NO REAL PAYMENTS):</b> Demonstrates Malaysian FPX (ToyyibPay RM1.00 flat / Billplz RM1.25) vs Card (Stripe 3% + RM1.00) fee retention and strict idempotency protection. In production, funds settle via verified shelter/vet clinic accounts.
        </div>
      </div>

      {!session.token ? (
        <div className="bg-white p-6 rounded-2xl border border-[#DCE5DF] text-center space-y-3">
          <h1 className="text-xl font-bold text-[#184D37]">Sign In to Run Simulated Checkout</h1>
          <p className="text-sm text-[#4B5D56]">Server-side authentication and idempotency require a supporter/demo session.</p>
          <button onClick={quickLoginSupporter} className="px-5 py-2.5 rounded-xl bg-[#184D37] text-white text-sm font-semibold cursor-pointer">
            1-Click Demo Supporter Sign-In (Aisyah Tan)
          </button>
        </div>
      ) : (
        <form onSubmit={handleCheckout} className="bg-white p-6 rounded-2xl border border-[#DCE5DF] space-y-5">
          <div className="flex items-center justify-between">
            <h1 className="text-xl font-bold text-[#184D37] flex items-center gap-2"><CreditCard className="w-5 h-5" /> Virtual Foster Checkout Simulation</h1>
            <span className="text-xs px-2.5 py-1 rounded-full bg-[#EDF3EF] text-[#184D37] font-semibold">Demo User: {session.user?.full_name}</span>
          </div>

          <div className="grid sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold mb-1">Beneficiary Campaign</label>
              <select value={selectedCampaign} onChange={(e) => setSelectedCampaign(e.target.value)} className="w-full px-3 py-2 border border-[#D4DFD9] rounded-lg text-sm bg-[#FAF8F4]">
                {pets.map((p) => (
                  <option key={p.campaign_id} value={p.campaign_id}>{p.name} — {p.campaign_title}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1">Contribution Frequency</label>
              <select value={frequency} onChange={(e) => setFrequency(e.target.value as any)} className="w-full px-3 py-2 border border-[#D4DFD9] rounded-lg text-sm bg-[#FAF8F4]">
                <option value="monthly_sim">Monthly Virtual Foster (Simulated Recurring)</option>
                <option value="one_time">One-Time Contribution (Simulated)</option>
              </select>
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold mb-1.5">Amount (MYR)</label>
            <div className="flex flex-wrap gap-2 mb-2">
              {[15, 25, 50, 100].map((v) => (
                <button key={v} type="button" onClick={() => setAmount(v)} className={`px-3.5 py-1.5 rounded-lg text-xs font-semibold border cursor-pointer ${amount === v ? 'bg-[#184D37] text-white border-[#184D37]' : 'bg-[#FAF8F4] border-[#D4DFD9]'}`}>
                  RM{v}
                </button>
              ))}
            </div>
            <input type="number" min={5} max={10000} step={1} value={amount} onChange={(e) => setAmount(Number(e.target.value))} className="w-40 px-3 py-2 border border-[#D4DFD9] rounded-lg text-sm bg-[#FAF8F4]" />
          </div>

          <div className="grid sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold mb-1">Simulated Payment Rail</label>
              <select value={rail} onChange={(e) => setRail(e.target.value as any)} className="w-full px-3 py-2 border border-[#D4DFD9] rounded-lg text-sm bg-[#FAF8F4]">
                <option value="toyyibpay_fpx_sim">ToyyibPay FPX (RM1.00 flat)</option>
                <option value="billplz_fpx_sim">Billplz Basic FPX (RM1.25 flat)</option>
                <option value="stripe_card_sim">Stripe Malaysia Card (3% + RM1.00)</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1">Allocation Preference</label>
              <select value={category} onChange={(e) => setCategory(e.target.value)} className="w-full px-3 py-2 border border-[#D4DFD9] rounded-lg text-sm bg-[#FAF8F4]">
                <option>Veterinary Care</option>
                <option>Vaccination &amp; Spay</option>
                <option>Food &amp; Boarding</option>
                <option>General Care &amp; Nutrition</option>
              </select>
            </div>
          </div>

          <div className="grid sm:grid-cols-2 gap-4 items-center bg-[#FAF8F4] p-4 rounded-xl border border-[#DCE5DF] text-xs">
            <div>
              <div>Gross Simulated Gift: <b>RM{amount.toFixed(2)}</b></div>
              <div>Modeled Gateway Fee: <b>RM{feeEstimate.toFixed(2)}</b></div>
              <div className="text-[#184D37] font-bold text-sm mt-1">Net Welfare Allocation: RM{netEstimate.toFixed(2)}</div>
            </div>
            <div className="space-y-1.5">
              <label className="block font-semibold">QA Simulation Outcome &amp; Idempotency Key</label>
              <select value={simOutcome} onChange={(e) => setSimOutcome(e.target.value as any)} className="w-full px-2 py-1.5 border border-[#D4DFD9] rounded bg-white text-xs">
                <option value="success">Simulate Gateway Success</option>
                <option value="failed">Simulate Gateway Decline (QA Test)</option>
              </select>
              <div className="flex gap-1.5 items-center">
                <code className="text-[10px] truncate flex-1 bg-white px-2 py-1 rounded border">{idemKey}</code>
                <button type="button" onClick={() => setIdemKey(`idem-${crypto.randomUUID()}`)} className="px-2 py-1 bg-[#EDF3EF] rounded text-[11px] font-semibold cursor-pointer">New Key</button>
              </div>
            </div>
          </div>

          {err && (
            <div className="p-3 rounded-lg bg-red-50 border border-red-200 text-red-800 text-xs flex items-center gap-2">
              <AlertTriangle className="w-4 h-4 shrink-0" /> {err}
            </div>
          )}

          <div className="flex flex-wrap gap-3">
            <button disabled={busy} type="submit" className="px-5 py-2.5 rounded-xl bg-[#184D37] text-white text-sm font-semibold hover:bg-[#123B2A] cursor-pointer">
              {busy ? 'Simulating...' : 'Complete Simulated Sponsorship'}
            </button>
            {receipt && (
              <button type="button" onClick={handleCheckout as any} className="px-4 py-2.5 rounded-xl border border-amber-400 text-amber-900 text-xs font-semibold hover:bg-amber-50 cursor-pointer">
                Test Duplicate Replay Rejection (Same Key)
              </button>
            )}
          </div>

          {receipt && (
            <div className={`p-4 rounded-xl border text-xs space-y-1 ${receipt.status === 'simulated_succeeded' ? 'bg-emerald-50 border-emerald-200 text-emerald-950' : 'bg-red-50 border-red-200 text-red-900'}`}>
              <div className="font-bold flex items-center gap-1.5">
                <CheckCircle2 className="w-4 h-4" /> Receipt {receipt.receipt_code} — {receipt.status}
              </div>
              <div>{receipt.message}</div>
              <div>Rail: {receipt.rail_label} | Net Allocation: <b>RM{Number(receipt.net_allocation_myr).toFixed(2)}</b></div>
              <div className="pt-1 flex gap-3">
                <Link to="/supporter" className="underline font-semibold">View Supporter Dashboard</Link>
                <Link to="/ledger" className="underline font-semibold">View Impact Ledger</Link>
              </div>
            </div>
          )}
        </form>
      )}
    </div>
  );
};
