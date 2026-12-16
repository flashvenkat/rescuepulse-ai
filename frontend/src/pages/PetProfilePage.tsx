import React, { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ArrowLeft, CheckCircle2, MapPin, ShieldCheck, Info } from 'lucide-react';
import { apiFetch } from '../lib/api';
import { RiskBadge } from '../components/RiskBadge';
import type { PetCampaignItem } from '../types';

interface PetDetail extends PetCampaignItem {
  sponsorships: Array<{ id: string; amount_myr: number; net_allocation_myr: number; payment_rail: string; frequency: string; allocation_category: string; status: string; receipt_code: string; created_at: string }>;
  expenses: Array<{ id: string; category: string; description: string; amount_myr: number; verification_tier: string; created_at: string }>;
}

const YES_NO = (v: number) => (v === 1 ? 'Yes' : v === 2 ? 'No' : 'Not Sure');

export const PetProfilePage: React.FC = () => {
  const { id } = useParams();
  const [pet, setPet] = useState<PetDetail | null>(null);
  const [err, setErr] = useState('');

  useEffect(() => {
    if (!id) return;
    apiFetch<PetDetail>(`/pets/${id}`).then(setPet).catch((e) => setErr(e.message));
  }, [id]);

  if (err) return <div className="p-6 bg-red-50 border border-red-200 rounded-xl text-red-800 text-sm">{err}</div>;
  if (!pet) return <div className="p-8 bg-white rounded-xl border border-[#DCE5DF] text-sm">Loading profile...</div>;

  const total = pet.raised_simulated_myr + pet.sponsor_matched_myr;
  const pct = Math.min(100, Math.round((total / Math.max(pet.target_myr, 1)) * 100));

  return (
    <div className="space-y-6">
      <Link to="/discover" className="inline-flex items-center gap-1.5 text-sm font-medium text-[#2A7B76] hover:underline">
        <ArrowLeft className="w-4 h-4" /> Back to Discovery
      </Link>

      <div className="grid lg:grid-cols-12 gap-6">
        <div className="lg:col-span-5 space-y-4">
          <img src={pet.photo_url} alt={pet.name} className="w-full rounded-2xl border border-[#DCE5DF] object-cover max-h-96" />
          <div className="bg-white p-4 rounded-xl border border-[#DCE5DF] space-y-2">
            <div className="text-xs font-bold uppercase text-[#184D37]">Medical &amp; Profile Details</div>
            <div className="grid grid-cols-2 gap-2 text-xs">
              <div><span className="text-[#5B6B65]">Vaccinated:</span> <b>{YES_NO(pet.vaccinated)}</b></div>
              <div><span className="text-[#5B6B65]">Dewormed:</span> <b>{YES_NO(pet.dewormed)}</b></div>
              <div><span className="text-[#5B6B65]">Sterilized:</span> <b>{YES_NO(pet.sterilized)}</b></div>
              <div><span className="text-[#5B6B65]">Health:</span> <b>{pet.health_status === 1 ? 'Healthy' : pet.health_status === 2 ? 'Minor Injury' : 'Serious Injury'}</b></div>
              <div><span className="text-[#5B6B65]">Adoption Fee:</span> <b>{pet.adoption_fee_myr === 0 ? 'Free (RM0)' : `RM${pet.adoption_fee_myr}`}</b></div>
              <div><span className="text-[#5B6B65]">Rescuer:</span> <b>{pet.rescuer_name}</b></div>
            </div>
          </div>
        </div>

        <div className="lg:col-span-7 space-y-5">
          <div className="bg-white p-6 rounded-2xl border border-[#DCE5DF] space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h1 className="text-2xl font-bold text-[#143D2B]">{pet.name}</h1>
              <RiskBadge band={pet.risk_band} prob={pet.risk_score} />
            </div>
            <div className="text-sm text-[#2A7B76] font-medium flex items-center gap-1.5">
              <MapPin className="w-4 h-4" /> {pet.state_name} · {pet.breed_primary} · {pet.age_months} months
            </div>
            <p className="text-sm text-[#2D3B36] leading-relaxed">{pet.description_redacted}</p>

            {pet.privacy_redacted_count > 0 && (
              <div className="p-2.5 rounded-lg bg-[#EDF3EF] text-xs text-[#184D37] flex items-center gap-2">
                <ShieldCheck className="w-4 h-4" /> PrivacyShield automatically redacted {pet.privacy_redacted_count} personal contact detail(s).
              </div>
            )}

            <div className="p-3 rounded-xl bg-[#FAF8F4] border border-[#DCE5DF] text-xs space-y-1.5">
              <div className="font-semibold text-[#184D37] flex items-center gap-1.5">
                <Info className="w-4 h-4 text-[#2A7B76]" /> Why AI Highlighted This Profile (Informational Only)
              </div>
              <ul className="list-disc pl-5 text-[#4B5D56] space-y-0.5">
                {(pet.risk_explanation?.drivers || []).map((d, i) => (
                  <li key={i}>{d.factor}: {d.impact_on_risk > 0 ? `+${(d.impact_on_risk * 100).toFixed(1)}%` : `${(d.impact_on_risk * 100).toFixed(1)}%`} relative stay-risk</li>
                ))}
              </ul>
            </div>

            {/* Campaign Goal & Milestones */}
            <div className="border-t border-[#E6ECE8] pt-4 space-y-3">
              <div className="flex justify-between items-baseline">
                <h2 className="font-bold text-[#184D37]">{pet.campaign_title}</h2>
                <span className="text-xs font-semibold text-[#2A7B76]">RM{total.toFixed(2)} / RM{pet.target_myr.toFixed(2)} ({pct}%)</span>
              </div>
              <div className="w-full h-2.5 bg-[#E8EFEA] rounded-full overflow-hidden">
                <div className="h-full bg-[#184D37]" style={{ width: `${pct}%` }} />
              </div>
              <div className="text-xs text-[#5B6B65]">
                Includes RM{pet.raised_simulated_myr.toFixed(2)} simulated Virtual Foster gifts + RM{pet.sponsor_matched_myr.toFixed(2)} simulated sponsor match.
              </div>
              <div className="grid sm:grid-cols-2 gap-2 pt-1">
                {pet.care_milestones.map((m, idx) => (
                  <div key={idx} className="p-2.5 rounded-lg bg-[#FAF8F4] border border-[#E2E8E4] flex items-center justify-between text-xs">
                    <span className="flex items-center gap-1.5"><CheckCircle2 className="w-3.5 h-3.5 text-[#2A7B76]" /> {m.item}</span>
                    <b>RM{Number(m.target_myr).toFixed(0)}</b>
                  </div>
                ))}
              </div>
            </div>

            <div className="flex flex-wrap gap-3 pt-2">
              <Link to={`/adopt-or-sponsor/${pet.id}`} className="px-5 py-2.5 rounded-xl bg-[#184D37] text-white text-sm font-semibold hover:bg-[#123B2A]">
                Adopt or Virtual Foster
              </Link>
              <Link to="/ledger" className="px-4 py-2.5 rounded-xl border border-[#C6DCD0] text-sm font-semibold text-[#184D37] hover:bg-[#EDF3EF]">
                Inspect Campaign Ledger
              </Link>
            </div>
          </div>

          {/* Transparency Mini-Ledger */}
          <div className="bg-white p-5 rounded-2xl border border-[#DCE5DF] space-y-3">
            <h3 className="font-bold text-sm text-[#184D37]">Recent Simulated Contributions &amp; Reported Expenses</h3>
            <div className="grid sm:grid-cols-2 gap-4 text-xs">
              <div>
                <div className="font-semibold text-[#2A7B76] mb-1">Simulated Contributions ({pet.sponsorships.length})</div>
                {pet.sponsorships.map((s) => (
                  <div key={s.id} className="py-1.5 border-b border-[#EEF2EF] flex justify-between">
                    <span>{s.receipt_code} ({s.frequency === 'monthly_sim' ? 'Monthly Sim' : 'One-Time'})</span>
                    <b>RM{s.net_allocation_myr.toFixed(2)}</b>
                  </div>
                ))}
              </div>
              <div>
                <div className="font-semibold text-[#B45309] mb-1">Rescuer-Reported Expenses ({pet.expenses.length})</div>
                {pet.expenses.length === 0 ? (
                  <p className="text-[#6B7B75]">No expenses logged yet.</p>
                ) : (
                  pet.expenses.map((e) => (
                    <div key={e.id} className="py-1.5 border-b border-[#EEF2EF]">
                      <div className="flex justify-between font-medium"><span>{e.category}</span><b>RM{e.amount_myr.toFixed(2)}</b></div>
                      <div className="text-[11px] text-[#5B6B65]">{e.description} [{e.verification_tier}]</div>
                    </div>
                  ))
                )}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
