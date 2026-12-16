import React, { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { Home, HeartHandshake, CheckCircle2 } from 'lucide-react';
import { apiFetch } from '../lib/api';
import type { PetCampaignItem } from '../types';

export const AdoptOrSponsorPage: React.FC = () => {
  const { id } = useParams();
  const nav = useNavigate();
  const [pet, setPet] = useState<PetCampaignItem | null>(null);
  const [choice, setChoice] = useState<'adopt' | 'sponsor'>('sponsor');
  const [inquirerName, setInquirerName] = useState('');
  const [householdNote, setHouseholdNote] = useState('');
  const [inqDone, setInqDone] = useState<string | null>(null);
  const [err, setErr] = useState('');

  useEffect(() => {
    if (id) apiFetch<PetCampaignItem>(`/pets/${id}`).then(setPet).catch((e) => setErr(e.message));
  }, [id]);

  const submitInquiry = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!pet) return;
    setErr('');
    try {
      const res = await apiFetch<{ inquiry_id: string; notice: string }>('/inquiries', {
        method: 'POST',
        body: JSON.stringify({ pet_id: pet.id, inquirer_name: inquirerName, household_note: householdNote }),
      });
      setInqDone(`${res.inquiry_id}: ${res.notice}`);
    } catch (e: any) {
      setErr(e.message);
    }
  };

  if (!pet) return <div className="p-6 bg-white rounded-xl border border-[#DCE5DF] text-sm">{err || 'Loading decision flow...'}</div>;

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div className="bg-white p-6 rounded-2xl border border-[#DCE5DF] flex flex-col sm:flex-row gap-5 items-center">
        <img src={pet.photo_url} alt={pet.name} className="w-28 h-28 rounded-xl object-cover border border-[#DCE5DF]" />
        <div>
          <span className="text-xs font-bold uppercase text-[#2A7B76]">Adopt or Sponsor Decision Flow</span>
          <h1 className="text-2xl font-bold text-[#184D37]">How would you like to help {pet.name}?</h1>
          <p className="text-sm text-[#4B5D56] mt-1">
            Many caring visitors cannot adopt immediately due to rental rules, travel, or existing pets. Virtual Fostering lets you fund real care milestones in the meantime.
          </p>
        </div>
      </div>

      <div className="grid sm:grid-cols-2 gap-4">
        <button
          type="button"
          onClick={() => setChoice('adopt')}
          className={`p-5 rounded-2xl border text-left cursor-pointer transition-all ${choice === 'adopt' ? 'bg-[#EDF3EF] border-[#184D37] ring-2 ring-[#184D37]' : 'bg-white border-[#DCE5DF]'}`}
        >
          <Home className="w-6 h-6 text-[#184D37] mb-2" />
          <div className="font-bold text-[#143D2B]">1. Express Adoption Interest</div>
          <p className="text-xs text-[#4B5D56] mt-1">Submit a non-binding demonstration adoption inquiry to meet {pet.name}.</p>
        </button>

        <button
          type="button"
          onClick={() => setChoice('sponsor')}
          className={`p-5 rounded-2xl border text-left cursor-pointer transition-all ${choice === 'sponsor' ? 'bg-[#EDF3EF] border-[#184D37] ring-2 ring-[#184D37]' : 'bg-white border-[#DCE5DF]'}`}
        >
          <HeartHandshake className="w-6 h-6 text-[#2A7B76] mb-2" />
          <div className="font-bold text-[#143D2B]">2. Become a Virtual Foster (Simulated)</div>
          <p className="text-xs text-[#4B5D56] mt-1">Pledge RM15, RM25, RM50, or custom support toward vaccination, spay, or food milestones.</p>
        </button>
      </div>

      {choice === 'adopt' ? (
        <form onSubmit={submitInquiry} className="bg-white p-6 rounded-2xl border border-[#DCE5DF] space-y-4">
          <h2 className="font-bold text-lg text-[#184D37]">Demonstration Adoption Inquiry</h2>
          {inqDone && (
            <div className="p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-900 text-sm flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4" /> {inqDone}
            </div>
          )}
          {err && <div className="p-3 rounded-lg bg-red-50 text-red-800 text-sm">{err}</div>}
          <div>
            <label className="block text-xs font-semibold mb-1">Your Name</label>
            <input required minLength={2} value={inquirerName} onChange={(e) => setInquirerName(e.target.value)} className="w-full px-3 py-2 border border-[#D4DFD9] rounded-lg text-sm bg-[#FAF8F4]" placeholder="e.g. Nadia Lim" />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1">Household &amp; Care Notes (PII automatically checked)</label>
            <textarea required minLength={5} rows={3} value={householdNote} onChange={(e) => setHouseholdNote(e.target.value)} className="w-full px-3 py-2 border border-[#D4DFD9] rounded-lg text-sm bg-[#FAF8F4]" placeholder="Apartment/landed home, experience with pets, preferred visit weekend..." />
          </div>
          <button type="submit" className="px-5 py-2.5 rounded-xl bg-[#184D37] text-white text-sm font-semibold cursor-pointer">
            Submit Demo Adoption Enquiry
          </button>
        </form>
      ) : (
        <div className="bg-white p-6 rounded-2xl border border-[#DCE5DF] space-y-4">
          <h2 className="font-bold text-lg text-[#184D37]">Choose Virtual Foster Tier for {pet.name}</h2>
          <div className="grid sm:grid-cols-3 gap-3">
            {[
              { amt: 15, label: 'RM15 / mo', desc: 'Covers weekly kibble & litter share' },
              { amt: 25, label: 'RM25 / mo', desc: 'Supports deworming & regular checkups' },
              { amt: 50, label: 'RM50 / mo', desc: 'Accelerates vaccine & spay/neuter readiness' },
            ].map((t) => (
              <button
                key={t.amt}
                type="button"
                onClick={() => nav(`/sponsor/checkout/${pet.campaign_id}?amount=${t.amt}`)}
                className="p-4 rounded-xl border border-[#C6DCD0] hover:border-[#184D37] hover:bg-[#EDF3EF] text-left cursor-pointer"
              >
                <div className="font-bold text-lg text-[#184D37]">{t.label}</div>
                <div className="text-xs text-[#4B5D56] mt-1">{t.desc}</div>
              </button>
            ))}
          </div>
          <div className="pt-2 flex items-center justify-between">
            <span className="text-xs text-[#5B6B65]">Simulated checkout — supports custom RM amounts &amp; one-time gifts.</span>
            <Link to={`/sponsor/checkout/${pet.campaign_id}?amount=35`} className="px-4 py-2 rounded-lg bg-[#2A7B76] text-white text-xs font-semibold">
              Proceed with Custom Amount
            </Link>
          </div>
        </div>
      )}
    </div>
  );
};
