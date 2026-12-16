import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ShieldCheck, Sparkles, Camera, CheckCircle2, AlertTriangle } from 'lucide-react';
import { apiFetch, getAuthSession, setAuthSession, type AuthUser } from '../lib/api';
import { scanTextClient, type PrivacyScanResult } from '../lib/privacyClient';
import { analyzeAndEnhanceImageClient, type ClientPhotoQuality } from '../lib/edgeCv';
import { MALAYSIA_STATES } from '../types';

export const CampaignBuilderPage: React.FC = () => {
  const nav = useNavigate();
  const session = getAuthSession();

  const [name, setName] = useState('Koko');
  const [species, setSpecies] = useState(1);
  const [ageMonths, setAgeMonths] = useState(24);
  const [breed, setBreed] = useState('Mixed Breed');
  const [stateId, setStateId] = useState(41326);
  const [vaccinated, setVaccinated] = useState(2);
  const [dewormed, setDewormed] = useState(1);
  const [sterilized, setSterilized] = useState(2);
  const [healthStatus, setHealthStatus] = useState(1);
  const [rawStory, setRawStory] = useState('Rescued near Klang market. Gentle and friendly. Please contact 012-345 6789 or rescue@mail.com.');
  const [targetMyr, setTargetMyr] = useState(220);
  const [langPref, setLangPref] = useState<'en' | 'bm' | 'bilingual'>('bilingual');

  const [privacyPreview, setPrivacyPreview] = useState<PrivacyScanResult | null>(null);
  const [photoInfo, setPhotoInfo] = useState<ClientPhotoQuality | null>(null);
  const [serverPhotoHash, setServerPhotoHash] = useState<{ sha256?: string; dhash?: string; dup?: boolean } | null>(null);
  const [draft, setDraft] = useState<any>(null);
  const [humanReviewed, setHumanReviewed] = useState(false);
  const [err, setErr] = useState('');
  const [busy, setBusy] = useState(false);

  const ensureRescuerLogin = async () => {
    const res = await apiFetch<{ access_token: string; user: AuthUser }>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email: 'rescuer@rescuepulse.demo', password: 'DemoRescuer2026!' }),
    });
    setAuthSession(res.access_token, res.user);
    window.location.reload();
  };

  const handlePhotoUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setErr('');
    try {
      const cv = await analyzeAndEnhanceImageClient(file, true);
      setPhotoInfo(cv);
      // Optional server hash duplicate verification
      const fd = new FormData();
      fd.append('file', file);
      const sv = await apiFetch<any>('/ml/analyze-photo', { method: 'POST', body: fd });
      setServerPhotoHash({ sha256: sv.sha256, dhash: sv.dhash, dup: sv.duplicate_match_in_db });
    } catch (ex: any) {
      setErr(ex.message || 'Image inspection failed');
    }
  };

  const runDraft = async () => {
    setErr('');
    setBusy(true);
    try {
      setPrivacyPreview(scanTextClient(rawStory));
      const res = await apiFetch<any>('/campaigns/draft', {
        method: 'POST',
        body: JSON.stringify({
          name, species, age_months: ageMonths, breed_primary: breed, state_id: stateId,
          vaccinated, dewormed, sterilized, health: healthStatus, raw_story: rawStory,
          target_myr: targetMyr, language_pref: langPref,
        }),
      });
      setDraft(res);
    } catch (ex: any) {
      setErr(ex.message);
    } finally {
      setBusy(false);
    }
  };

  const publishCampaign = async () => {
    if (!humanReviewed) {
      setErr('Please confirm human review of redacted text and care milestones before publishing.');
      return;
    }
    setBusy(true);
    setErr('');
    try {
      const res = await apiFetch<any>('/pets', {
        method: 'POST',
        body: JSON.stringify({
          name, species, age_months: ageMonths, breed_primary: breed,
          breed1_id: species === 1 ? 307 : 266, gender: 1, maturity_size: 2, fur_length: 1,
          vaccinated, dewormed, sterilized, health_status: healthStatus, quantity: 1,
          adoption_fee_myr: 0, state_id: stateId,
          description: draft?.privacy_scan?.redacted_text || scanTextClient(rawStory).redacted_text,
          campaign_title: draft?.suggested_title || `Virtual Foster for ${name}`,
          target_myr: targetMyr,
          care_milestones: draft?.care_milestones || [],
          photo_url: species === 1 ? '/pet-media/pet_tuah.png' : '/pet-media/pet_oyen.png',
          photo_sha256: serverPhotoHash?.sha256,
          photo_dhash: serverPhotoHash?.dhash,
          photo_quality: photoInfo ? { ...photoInfo, enhancedDataUrl: undefined } : null,
          human_reviewed: true,
        }),
      });
      nav(`/pets/${res.pet_id}`);
    } catch (ex: any) {
      setErr(ex.message);
    } finally {
      setBusy(false);
    }
  };

  if (session.user?.role !== 'rescuer' && session.user?.role !== 'admin') {
    return (
      <div className="bg-white p-8 rounded-2xl border border-[#DCE5DF] text-center space-y-3 max-w-xl mx-auto">
        <h1 className="text-xl font-bold text-[#184D37]">Smart Campaign Builder + PrivacyShield + PawStudio</h1>
        <p className="text-sm text-[#4B5D56]">Switch to the Demo Rescuer account to draft, redact PII, inspect photos in-browser, and publish a rescue campaign.</p>
        <button onClick={ensureRescuerLogin} className="px-5 py-2.5 rounded-xl bg-[#184D37] text-white text-sm font-semibold cursor-pointer">
          1-Click Demo Rescuer Sign-In
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-[#184D37]">Smart Campaign Builder, PrivacyShield &amp; PawStudio</h1>
        <p className="text-sm text-[#4B5D56] mt-1">
          Generates deterministic, field-locked EN/BM campaign drafts ($0 LLM cost), redacts personal contact PII, and runs browser-side Canvas CV photo quality analysis.
        </p>
      </div>

      {err && <div className="p-3 bg-red-50 border border-red-200 text-red-800 rounded-xl text-xs flex items-center gap-2"><AlertTriangle className="w-4 h-4" /> {err}</div>}

      <div className="grid lg:grid-cols-12 gap-6">
        {/* Left Form */}
        <div className="lg:col-span-6 bg-white p-6 rounded-2xl border border-[#DCE5DF] space-y-4">
          <h2 className="font-bold text-[#184D37]">1. Verified Pet &amp; Care Details</h2>
          <div className="grid sm:grid-cols-2 gap-3 text-xs">
            <div><label className="font-semibold block mb-1">Pet Name</label><input value={name} onChange={(e) => setName(e.target.value)} className="w-full px-3 py-2 border rounded-lg bg-[#FAF8F4]" /></div>
            <div><label className="font-semibold block mb-1">Species</label><select value={species} onChange={(e) => setSpecies(Number(e.target.value))} className="w-full px-3 py-2 border rounded-lg bg-[#FAF8F4]"><option value={1}>Dog</option><option value={2}>Cat</option></select></div>
            <div><label className="font-semibold block mb-1">Age (Months)</label><input type="number" min={0} max={240} value={ageMonths} onChange={(e) => setAgeMonths(Number(e.target.value))} className="w-full px-3 py-2 border rounded-lg bg-[#FAF8F4]" /></div>
            <div><label className="font-semibold block mb-1">Primary Breed</label><input value={breed} onChange={(e) => setBreed(e.target.value)} className="w-full px-3 py-2 border rounded-lg bg-[#FAF8F4]" /></div>
            <div><label className="font-semibold block mb-1">State</label><select value={stateId} onChange={(e) => setStateId(Number(e.target.value))} className="w-full px-3 py-2 border rounded-lg bg-[#FAF8F4]">{MALAYSIA_STATES.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}</select></div>
            <div><label className="font-semibold block mb-1">Funding Goal (MYR)</label><input type="number" min={20} max={50000} value={targetMyr} onChange={(e) => setTargetMyr(Number(e.target.value))} className="w-full px-3 py-2 border rounded-lg bg-[#FAF8F4]" /></div>
            <div><label className="font-semibold block mb-1">Vaccinated</label><select value={vaccinated} onChange={(e) => setVaccinated(Number(e.target.value))} className="w-full px-3 py-2 border rounded-lg bg-[#FAF8F4]"><option value={1}>Yes</option><option value={2}>No</option><option value={3}>Not Sure</option></select></div>
            <div><label className="font-semibold block mb-1">Sterilized</label><select value={sterilized} onChange={(e) => setSterilized(Number(e.target.value))} className="w-full px-3 py-2 border rounded-lg bg-[#FAF8F4]"><option value={1}>Yes</option><option value={2}>No</option><option value={3}>Not Sure</option></select></div>
          </div>

          <div className="text-xs">
            <label className="font-semibold block mb-1">Rescue Story (Try leaving a phone number or email to test PrivacyShield!)</label>
            <textarea rows={4} value={rawStory} onChange={(e) => { setRawStory(e.target.value); setPrivacyPreview(scanTextClient(e.target.value)); }} className="w-full px-3 py-2 border rounded-lg bg-[#FAF8F4]" />
          </div>

          {privacyPreview && privacyPreview.has_pii && (
            <div className="p-3 rounded-xl bg-amber-50 border border-amber-300 text-xs text-amber-950">
              <div className="font-bold flex items-center gap-1.5"><ShieldCheck className="w-4 h-4 text-amber-700" /> PrivacyShield Detected {privacyPreview.total_redactions} Personal Identifier(s)</div>
              <div className="mt-1">Proposed safe text: <code>{privacyPreview.redacted_text}</code></div>
            </div>
          )}

          <div className="flex flex-wrap items-center gap-3 text-xs">
            <select value={langPref} onChange={(e) => setLangPref(e.target.value as any)} className="px-3 py-2 border rounded-lg bg-[#FAF8F4]">
              <option value="bilingual">Bilingual (EN + BM)</option>
              <option value="en">English Only</option>
              <option value="bm">Bahasa Melayu</option>
            </select>
            <button type="button" disabled={busy} onClick={runDraft} className="px-4 py-2 rounded-xl bg-[#2A7B76] text-white font-semibold inline-flex items-center gap-1.5 cursor-pointer">
              <Sparkles className="w-4 h-4" /> Generate Structured Draft
            </button>
          </div>
        </div>

        {/* Right: PawStudio & Preview */}
        <div className="lg:col-span-6 space-y-5">
          <div className="bg-white p-6 rounded-2xl border border-[#DCE5DF] space-y-3">
            <h2 className="font-bold text-[#184D37] flex items-center gap-2"><Camera className="w-4 h-4 text-[#2A7B76]" /> 2. PawStudio Browser Photo QA ($0 Server GPU)</h2>
            <input type="file" accept="image/jpeg,image/png" onChange={handlePhotoUpload} className="text-xs block w-full file:mr-3 file:py-1.5 file:px-3 file:rounded-lg file:border-0 file:bg-[#EDF3EF] file:text-[#184D37] file:font-semibold" />
            {photoInfo && (
              <div className="grid sm:grid-cols-2 gap-3 pt-2 text-xs">
                <div className="space-y-1 bg-[#FAF8F4] p-3 rounded-xl border">
                  <div>Resolution: <b>{photoInfo.width}×{photoInfo.height}px</b></div>
                  <div>Brightness: <b>{photoInfo.brightness_mean}</b> | Contrast: <b>{photoInfo.contrast_std}</b></div>
                  <div>Sharpness (Laplacian): <b>{photoInfo.laplacian_var}</b></div>
                  <div>Center Focus Ratio: <b>{photoInfo.center_focus_ratio}</b></div>
                  <div>Client Canvas Latency: <b>{photoInfo.runtime_ms} ms</b></div>
                  {serverPhotoHash?.dup && <div className="text-amber-800 font-bold">Warning: Duplicate SHA-256 detected in DB (queued for routine check).</div>}
                  <div className="pt-1">
                    {photoInfo.issues.length === 0 ? (
                      <span className="text-emerald-700 font-semibold">Clarity Check Passed</span>
                    ) : (
                      <ul className="list-disc pl-4 text-amber-800">{photoInfo.issues.map((i, idx) => <li key={idx}>{i}</li>)}</ul>
                    )}
                  </div>
                </div>
                {photoInfo.enhancedDataUrl && (
                  <div className="text-center">
                    <img src={photoInfo.enhancedDataUrl} alt="PawStudio enhanced preview" className="w-44 h-44 mx-auto rounded-xl border border-[#C6DCD0] object-cover" />
                    <div className="text-[11px] text-[#5B6B65] mt-1">Non-deceptive auto-lit &amp; center-cropped campaign card</div>
                  </div>
                )}
              </div>
            )}
          </div>

          {draft && (
            <div className="bg-white p-6 rounded-2xl border border-[#DCE5DF] space-y-3 text-xs">
              <h2 className="font-bold text-sm text-[#184D37]">3. Human Review &amp; Publish Preview</h2>
              <div className="font-bold text-base text-[#143D2B]">{draft.suggested_title}</div>
              <p className="whitespace-pre-line text-[#2D3B36] bg-[#FAF8F4] p-3 rounded-lg border">{draft.structured_story}</p>
              <div className="flex flex-wrap gap-2">
                {draft.care_milestones.map((m: any, i: number) => (
                  <span key={i} className="px-2.5 py-1 rounded bg-[#EDF3EF] text-[#184D37] font-semibold">{m.item}: RM{m.target_myr}</span>
                ))}
              </div>
              <label className="flex items-center gap-2 pt-2 cursor-pointer font-semibold text-[#184D37]">
                <input type="checkbox" checked={humanReviewed} onChange={(e) => setHumanReviewed(e.target.checked)} />
                I confirm no unverified medical diagnoses were invented and PII redactions are reviewed.
              </label>
              <button disabled={busy} onClick={publishCampaign} className="w-full py-2.5 rounded-xl bg-[#184D37] text-white font-semibold inline-flex items-center justify-center gap-1.5 cursor-pointer">
                <CheckCircle2 className="w-4 h-4" /> Publish Verified Campaign
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
