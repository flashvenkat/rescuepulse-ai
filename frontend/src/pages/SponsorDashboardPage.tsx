import React, { useEffect, useState } from 'react';
import { Award, Download, AlertTriangle } from 'lucide-react';
import { apiFetch, getAuthSession, setAuthSession, type AuthUser } from '../lib/api';
import type { PetCampaignItem } from '../types';

export const SponsorDashboardPage: React.FC = () => {
  const [pools, setPools] = useState<any[]>([]);
  const [allocs, setAllocs] = useState<any[]>([]);
  const [pets, setPets] = useState<PetCampaignItem[]>([]);
  const [brand, setBrand] = useState('Paws & Whiskers CSR (Demo)');
  const [cap, setCap] = useState(500);
  const [maxPerCmp, setMaxPerCmp] = useState(50);
  const [selectedPool, setSelectedPool] = useState('');
  const [selectedCamp, setSelectedCamp] = useState('cmp_tuah');
  const [allocAmt, setAllocAmt] = useState(25);
  const [err, setErr] = useState('');
  const [msg, setMsg] = useState('');
  const session = getAuthSession();

  const load = async () => {
    const pRes = await apiFetch<{ items: PetCampaignItem[] }>('/pets');
    setPets(pRes.items);
    if (session.user?.role === 'sponsor' || session.user?.role === 'admin') {
      const sRes = await apiFetch<{ pools: any[]; allocations: any[] }>('/sponsor/pools');
      setPools(sRes.pools);
      setAllocs(sRes.allocations);
      if (sRes.pools.length && !selectedPool) setSelectedPool(sRes.pools[0].id);
    }
  };

  useEffect(() => { load(); }, []);

  const quickLogin = async () => {
    const res = await apiFetch<{ access_token: string; user: AuthUser }>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email: 'sponsor@rescuepulse.demo', password: 'DemoSponsor2026!' }),
    });
    setAuthSession(res.access_token, res.user);
    window.location.reload();
  };

  const createPool = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr('');
    setMsg('');
    try {
      const res = await apiFetch<any>('/sponsor/pools', {
        method: 'POST',
        body: JSON.stringify({ brand_name: brand, budget_cap_myr: cap, max_per_campaign_myr: maxPerCmp }),
      });
      setMsg(`Created simulated sponsor pool ${res.pool_id} with hard spending cap RM${cap}.`);
      load();
    } catch (ex: any) {
      setErr(ex.message);
    }
  };

  const allocate = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr('');
    setMsg('');
    try {
      const res = await apiFetch<any>('/sponsor/allocate', {
        method: 'POST',
        body: JSON.stringify({ pool_id: selectedPool, campaign_id: selectedCamp, amount_myr: allocAmt }),
      });
      setMsg(`Matched RM${res.amount_myr} simulated CSR funds (allocation ${res.allocation_id}).`);
      load();
    } catch (ex: any) {
      setErr(ex.message);
    }
  };

  const exportCsv = () => {
    const header = 'allocation_id,pool_id,campaign_title,action_type,amount_myr,created_at\n';
    const body = allocs.map((a) => `${a.id},${a.pool_id},"${a.campaign_title}",${a.action_type},${a.amount_myr},${a.created_at}`).join('\n');
    const blob = new Blob([header + body], { type: 'text/csv;charset=utf-8' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'rescuepulse_simulated_sponsor_report.csv';
    a.click();
  };

  if (session.user?.role !== 'sponsor' && session.user?.role !== 'admin') {
    return (
      <div className="bg-white p-8 rounded-2xl border border-[#DCE5DF] text-center space-y-3 max-w-xl mx-auto">
        <h1 className="text-xl font-bold text-[#184D37]">Sponsor CSR Dashboard (Simulated)</h1>
        <p className="text-sm text-[#4B5D56]">Switch to the Demo Sponsor role to test matched campaign pools, spending cap enforcement, and exportable reports.</p>
        <button onClick={quickLogin} className="px-5 py-2.5 rounded-xl bg-[#184D37] text-white text-sm font-semibold cursor-pointer">
          1-Click Demo Sponsor Sign-In (KibblesMY CSR)
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-[#184D37] flex items-center gap-2"><Award className="w-6 h-6 text-[#2A7B76]" /> Corporate Sponsor Dashboard (Simulated)</h1>
          <p className="text-sm text-[#4B5D56]">Demonstrates budget-capped CSR micro-grants triggered by verified Virtual Foster or profile actions. No real sponsor agreements implied.</p>
        </div>
        <button onClick={exportCsv} className="px-4 py-2 rounded-xl bg-[#2A7B76] text-white text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer">
          <Download className="w-4 h-4" /> Export CSV Report
        </button>
      </div>

      {err && <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-red-800 text-xs flex items-center gap-2"><AlertTriangle className="w-4 h-4" /> {err}</div>}
      {msg && <div className="p-3 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-900 text-xs">{msg}</div>}

      <div className="grid lg:grid-cols-2 gap-6">
        <form onSubmit={createPool} className="bg-white p-5 rounded-2xl border border-[#DCE5DF] space-y-3 text-xs">
          <h2 className="font-bold text-sm text-[#184D37]">Create Simulated Sponsor Match Pool</h2>
          <div><label className="font-semibold block mb-1">Brand / Sponsor Name</label><input value={brand} onChange={(e) => setBrand(e.target.value)} className="w-full px-3 py-2 border rounded-lg bg-[#FAF8F4]" /></div>
          <div className="grid grid-cols-2 gap-3">
            <div><label className="font-semibold block mb-1">Budget Cap (MYR, max 10,000)</label><input type="number" min={50} max={10000} value={cap} onChange={(e) => setCap(Number(e.target.value))} className="w-full px-3 py-2 border rounded-lg bg-[#FAF8F4]" /></div>
            <div><label className="font-semibold block mb-1">Max Per Campaign (MYR)</label><input type="number" min={10} max={5000} value={maxPerCmp} onChange={(e) => setMaxPerCmp(Number(e.target.value))} className="w-full px-3 py-2 border rounded-lg bg-[#FAF8F4]" /></div>
          </div>
          <button type="submit" className="px-4 py-2 rounded-lg bg-[#184D37] text-white font-semibold cursor-pointer">Create Budget-Capped Pool</button>
        </form>

        <form onSubmit={allocate} className="bg-white p-5 rounded-2xl border border-[#DCE5DF] space-y-3 text-xs">
          <h2 className="font-bold text-sm text-[#184D37]">Allocate Match Grant (Enforces Spending Caps)</h2>
          <div>
            <label className="font-semibold block mb-1">Source Sponsor Pool</label>
            <select value={selectedPool} onChange={(e) => setSelectedPool(e.target.value)} className="w-full px-3 py-2 border rounded-lg bg-[#FAF8F4]">
              {pools.map((p) => <option key={p.id} value={p.id}>{p.brand_name} (Remaining: RM{(p.budget_cap_myr - p.allocated_myr).toFixed(0)} / Cap RM{p.budget_cap_myr})</option>)}
            </select>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="font-semibold block mb-1">Target Campaign</label>
              <select value={selectedCamp} onChange={(e) => setSelectedCamp(e.target.value)} className="w-full px-3 py-2 border rounded-lg bg-[#FAF8F4]">
                {pets.map((p) => <option key={p.campaign_id} value={p.campaign_id}>{p.name} ({p.risk_band})</option>)}
              </select>
            </div>
            <div>
              <label className="font-semibold block mb-1">Match Amount (MYR)</label>
              <input type="number" min={5} max={5000} value={allocAmt} onChange={(e) => setAllocAmt(Number(e.target.value))} className="w-full px-3 py-2 border rounded-lg bg-[#FAF8F4]" />
            </div>
          </div>
          <button type="submit" className="px-4 py-2 rounded-lg bg-[#2A7B76] text-white font-semibold cursor-pointer">Trigger Simulated Action Match</button>
        </form>
      </div>

      <div className="bg-white p-5 rounded-2xl border border-[#DCE5DF] text-xs space-y-2">
        <h3 className="font-bold text-sm text-[#184D37]">Active Sponsor Pools</h3>
        {pools.map((p) => (
          <div key={p.id} className="p-3 rounded-xl bg-[#FAF8F4] border flex flex-wrap justify-between gap-2">
            <div><b>{p.brand_name}</b> · Target: {p.target_state} · Max/campaign: RM{p.max_per_campaign_myr}</div>
            <div>Allocated: <b>RM{p.allocated_myr.toFixed(2)}</b> / Cap: <b>RM{p.budget_cap_myr.toFixed(2)}</b></div>
          </div>
        ))}
      </div>
    </div>
  );
};
