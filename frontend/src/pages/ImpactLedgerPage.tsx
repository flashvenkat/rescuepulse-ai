import React, { useEffect, useState } from 'react';
import { BookOpenCheck, ShieldCheck } from 'lucide-react';
import { apiFetch } from '../lib/api';

export const ImpactLedgerPage: React.FC = () => {
  const [data, setData] = useState<any>(null);
  const [tab, setTab] = useState<'inflows' | 'expenses' | 'sponsors'>('inflows');

  useEffect(() => {
    apiFetch<any>('/ledger').then(setData);
  }, []);

  if (!data) return <div className="p-6 bg-white rounded-xl border border-[#DCE5DF] text-sm">Loading transparent ledger...</div>;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-[#184D37] flex items-center gap-2"><BookOpenCheck className="w-6 h-6" /> Campaign Impact Ledger</h1>
        <p className="text-sm text-[#4B5D56] mt-1">{data.disclaimer}</p>
      </div>

      <div className="p-4 rounded-xl bg-[#EDF3EF] border border-[#C6DCD0] text-xs text-[#184D37] flex flex-wrap gap-4 items-center justify-between">
        <div className="flex items-center gap-2 font-semibold"><ShieldCheck className="w-4 h-4" /> Strict Epistemic Verification Labels (Zero Blockchain Hype)</div>
        <div className="flex flex-wrap gap-2">
          <span className="px-2 py-0.5 rounded bg-amber-100 text-amber-900 font-semibold">[SIMULATED CONTRIBUTION]</span>
          <span className="px-2 py-0.5 rounded bg-teal-100 text-teal-900 font-semibold">[RESCUER-REPORTED EXPENSE]</span>
          <span className="px-2 py-0.5 rounded bg-slate-200 text-slate-800 font-semibold">[INDEPENDENTLY VERIFIED: 0 IN DEMO]</span>
        </div>
      </div>

      <div className="flex gap-2">
        <button onClick={() => setTab('inflows')} className={`px-4 py-2 rounded-lg text-xs font-semibold cursor-pointer ${tab === 'inflows' ? 'bg-[#184D37] text-white' : 'bg-white border border-[#DCE5DF]'}`}>
          Simulated Contributions ({data.simulated_contributions.length})
        </button>
        <button onClick={() => setTab('expenses')} className={`px-4 py-2 rounded-lg text-xs font-semibold cursor-pointer ${tab === 'expenses' ? 'bg-[#184D37] text-white' : 'bg-white border border-[#DCE5DF]'}`}>
          Rescuer-Reported Expenses ({data.rescuer_reported_expenses.length})
        </button>
        <button onClick={() => setTab('sponsors')} className={`px-4 py-2 rounded-lg text-xs font-semibold cursor-pointer ${tab === 'sponsors' ? 'bg-[#184D37] text-white' : 'bg-white border border-[#DCE5DF]'}`}>
          Sponsor Matches ({data.sponsor_match_allocations.length})
        </button>
      </div>

      <div className="bg-white rounded-2xl border border-[#DCE5DF] overflow-x-auto">
        {tab === 'inflows' && (
          <table className="w-full text-xs text-left">
            <thead className="bg-[#184D37] text-white">
              <tr><th className="p-3">Receipt</th><th className="p-3">Pet / Campaign</th><th className="p-3">Rail</th><th className="p-3">Gross</th><th className="p-3">Fee</th><th className="p-3">Net Alloc</th><th className="p-3">Status</th></tr>
            </thead>
            <tbody className="divide-y divide-[#EEF2EF]">
              {data.simulated_contributions.map((r: any) => (
                <tr key={r.id}>
                  <td className="p-3 font-mono">{r.receipt_code}</td>
                  <td className="p-3"><b>{r.pet_name}</b> · {r.campaign_title}</td>
                  <td className="p-3">{r.payment_rail}</td>
                  <td className="p-3">RM{r.amount_myr.toFixed(2)}</td>
                  <td className="p-3">RM{r.gateway_fee_myr.toFixed(2)}</td>
                  <td className="p-3 font-bold text-[#184D37]">RM{r.net_allocation_myr.toFixed(2)}</td>
                  <td className="p-3"><span className="px-2 py-0.5 rounded bg-amber-100 text-amber-900 font-semibold">{r.status}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        )}

        {tab === 'expenses' && (
          <table className="w-full text-xs text-left">
            <thead className="bg-[#2A7B76] text-white">
              <tr><th className="p-3">Pet / Campaign</th><th className="p-3">Category</th><th className="p-3">Description</th><th className="p-3">Amount</th><th className="p-3">Verification Tier</th></tr>
            </thead>
            <tbody className="divide-y divide-[#EEF2EF]">
              {data.rescuer_reported_expenses.map((e: any) => (
                <tr key={e.id}>
                  <td className="p-3"><b>{e.pet_name}</b> · {e.campaign_title}</td>
                  <td className="p-3">{e.category}</td>
                  <td className="p-3">{e.description}</td>
                  <td className="p-3 font-bold">RM{e.amount_myr.toFixed(2)}</td>
                  <td className="p-3"><span className="px-2 py-0.5 rounded bg-teal-100 text-teal-900 font-semibold">{e.verification_tier}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        )}

        {tab === 'sponsors' && (
          <table className="w-full text-xs text-left">
            <thead className="bg-slate-800 text-white">
              <tr><th className="p-3">Brand Sponsor Pool</th><th className="p-3">Campaign</th><th className="p-3">Trigger Action</th><th className="p-3">Simulated Match</th></tr>
            </thead>
            <tbody className="divide-y divide-[#EEF2EF]">
              {data.sponsor_match_allocations.map((a: any) => (
                <tr key={a.id}>
                  <td className="p-3 font-bold">{a.brand_name}</td>
                  <td className="p-3">{a.campaign_title}</td>
                  <td className="p-3">{a.action_type}</td>
                  <td className="p-3 font-bold text-[#184D37]">RM{a.amount_myr.toFixed(2)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
};
