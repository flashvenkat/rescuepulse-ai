import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Heart, Receipt, RefreshCw, XCircle } from 'lucide-react';
import { apiFetch, getAuthSession, setAuthSession, type AuthUser } from '../lib/api';

export const SupporterDashboardPage: React.FC = () => {
  const [data, setData] = useState<{ items: any[]; total_net_simulated_myr: number; active_monthly_simulated_myr: number } | null>(null);
  const [err, setErr] = useState('');
  const session = getAuthSession();

  const load = () => {
    if (!session.token) return;
    apiFetch<any>('/supporter/dashboard').then(setData).catch((e) => setErr(e.message));
  };

  useEffect(() => { load(); }, []);

  const quickLogin = async () => {
    const res = await apiFetch<{ access_token: string; user: AuthUser }>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email: 'supporter@rescuepulse.demo', password: 'DemoSupporter2026!' }),
    });
    setAuthSession(res.access_token, res.user);
    window.location.reload();
  };

  const act = async (id: string, action: 'cancel' | 'refund_sim' | 'update_pref', cat?: string) => {
    await apiFetch(`/sponsorships/${id}/action`, {
      method: 'POST',
      body: JSON.stringify({ action, allocation_category: cat }),
    });
    load();
  };

  if (!session.token) {
    return (
      <div className="bg-white p-8 rounded-2xl border border-[#DCE5DF] text-center space-y-3 max-w-xl mx-auto">
        <h1 className="text-xl font-bold text-[#184D37]">Supporter Dashboard</h1>
        <p className="text-sm text-[#4B5D56]">Sign in as a demo supporter to inspect simulated Virtual Foster subscriptions, receipts, and cancellation controls.</p>
        <button onClick={quickLogin} className="px-5 py-2.5 rounded-xl bg-[#184D37] text-white text-sm font-semibold cursor-pointer">
          1-Click Demo Supporter Sign-In
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-[#184D37]">Supporter Dashboard</h1>
          <p className="text-sm text-[#4B5D56]">Manage your simulated Virtual Foster pledges, preferences, and receipts.</p>
        </div>
        <Link to="/sponsor/checkout" className="px-4 py-2 rounded-xl bg-[#184D37] text-white text-sm font-semibold">
          + New Virtual Foster Pledge
        </Link>
      </div>

      {err && <div className="p-3 bg-red-50 text-red-800 rounded-lg text-sm">{err}</div>}

      {data && (
        <>
          <div className="grid sm:grid-cols-3 gap-4">
            <div className="bg-white p-5 rounded-xl border border-[#DCE5DF]">
              <div className="text-xs font-semibold text-[#5B6B65] uppercase">Total Simulated Net Welfare</div>
              <div className="text-2xl font-bold text-[#184D37] mt-1">RM{data.total_net_simulated_myr.toFixed(2)}</div>
            </div>
            <div className="bg-white p-5 rounded-xl border border-[#DCE5DF]">
              <div className="text-xs font-semibold text-[#5B6B65] uppercase">Active Monthly Virtual Foster (Sim)</div>
              <div className="text-2xl font-bold text-[#2A7B76] mt-1">RM{data.active_monthly_simulated_myr.toFixed(2)} / mo</div>
            </div>
            <div className="bg-white p-5 rounded-xl border border-[#DCE5DF]">
              <div className="text-xs font-semibold text-[#5B6B65] uppercase">Total Demo Receipts</div>
              <div className="text-2xl font-bold text-[#143D2B] mt-1">{data.items.length}</div>
            </div>
          </div>

          <div className="bg-white rounded-2xl border border-[#DCE5DF] overflow-hidden">
            <div className="p-4 border-b border-[#E6ECE8] font-bold text-sm text-[#184D37] flex items-center gap-2">
              <Receipt className="w-4 h-4" /> Simulated Sponsorship History &amp; Controls
            </div>
            <div className="divide-y divide-[#EEF2EF]">
              {data.items.map((item) => (
                <div key={item.id} className="p-4 flex flex-col md:flex-row md:items-center justify-between gap-4 text-xs">
                  <div className="flex items-center gap-3">
                    <img src={item.photo_url} alt={item.pet_name} className="w-12 h-12 rounded-lg object-cover border" />
                    <div>
                      <div className="font-bold text-sm text-[#143D2B]">{item.pet_name} — {item.campaign_title}</div>
                      <div className="text-[#5B6B65]">
                        Receipt <code>{item.receipt_code}</code> · Gross RM{item.amount_myr.toFixed(2)} (Net RM{item.net_allocation_myr.toFixed(2)}) · {item.frequency === 'monthly_sim' ? 'Monthly Sim' : 'One-Time'}
                      </div>
                      <div className="mt-1 flex items-center gap-2">
                        <span className="px-2 py-0.5 rounded bg-[#EDF3EF] text-[#184D37] font-semibold">{item.status}</span>
                        <span className="text-[#2A7B76] font-medium">Allocation: {item.allocation_category}</span>
                      </div>
                    </div>
                  </div>
                  <div className="flex flex-wrap gap-2">
                    <button onClick={() => act(item.id, 'update_pref', item.allocation_category === 'Veterinary Care' ? 'Food & Boarding' : 'Veterinary Care')} className="px-3 py-1.5 rounded-lg border border-[#C6DCD0] text-[#184D37] font-semibold inline-flex items-center gap-1 cursor-pointer hover:bg-[#EDF3EF]">
                      <RefreshCw className="w-3.5 h-3.5" /> Switch Allocation
                    </button>
                    {item.status === 'simulated_succeeded' && (
                      <>
                        <button onClick={() => act(item.id, 'cancel')} className="px-3 py-1.5 rounded-lg border border-amber-300 text-amber-900 font-semibold inline-flex items-center gap-1 cursor-pointer hover:bg-amber-50">
                          <XCircle className="w-3.5 h-3.5" /> Cancel Recurring
                        </button>
                        <button onClick={() => act(item.id, 'refund_sim')} className="px-3 py-1.5 rounded-lg border border-red-200 text-red-800 font-semibold cursor-pointer hover:bg-red-50">
                          Simulate Refund
                        </button>
                      </>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </>
      )}
    </div>
  );
};
