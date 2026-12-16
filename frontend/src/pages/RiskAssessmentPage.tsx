import React, { useState } from 'react';
import { Cpu, AlertTriangle, CheckCircle2, Info } from 'lucide-react';
import { apiFetch } from '../lib/api';
import { analyzeAndEnhanceImageClient, type ClientPhotoQuality } from '../lib/edgeCv';
import { runBrowserEdgeInference, type EdgeInferenceResult } from '../lib/edgeMl';
import { MALAYSIA_STATES } from '../types';
import { RiskBadge } from '../components/RiskBadge';

export const RiskAssessmentPage: React.FC = () => {
  const [name, setName] = useState('Bintang');
  const [species, setSpecies] = useState(1);
  const [ageMonths, setAgeMonths] = useState(36);
  const [breed1, setBreed1] = useState(307);
  const [vaccinated, setVaccinated] = useState(2);
  const [sterilized, setSterilized] = useState(1);
  const [health, setHealth] = useState(1);
  const [stateId, setStateId] = useState(41327);
  const [photoAmt, setPhotoAmt] = useState(2);
  const [desc, setDesc] = useState('Gentle 3-year-old mixed breed rescue waiting in Penang. Calm, vaccinated, needs patient home.');
  const [photoQ, setPhotoQ] = useState<ClientPhotoQuality | null>(null);

  const [serverRes, setServerRes] = useState<any>(null);
  const [edgeRes, setEdgeRes] = useState<EdgeInferenceResult | null>(null);
  const [err, setErr] = useState('');
  const [busy, setBusy] = useState(false);

  const onPhoto = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0];
    if (!f) return;
    const cv = await analyzeAndEnhanceImageClient(f, false);
    setPhotoQ(cv);
    setPhotoAmt(Math.max(1, photoAmt));
  };

  const evaluate = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setErr('');
    try {
      const payload = {
        name, species, age_months: ageMonths, breed1, gender: 1,
        maturity_size: 2, fur_length: 1, vaccinated, dewormed: 1, sterilized,
        health, quantity: 1, fee: 0, state_id: stateId, photo_amt: photoAmt,
        description: desc, photo_quality: photoQ,
      };
      const [srv, brw] = await Promise.all([
        apiFetch<any>('/ml/assess-risk', { method: 'POST', body: JSON.stringify(payload) }),
        runBrowserEdgeInference({ ...payload, breed2: 0 }),
      ]);
      setServerRes(srv);
      setEdgeRes(brw);
    } catch (ex: any) {
      setErr(ex.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-[#184D37] flex items-center gap-2">
          <Cpu className="w-6 h-6 text-[#2A7B76]" /> RescueRisk AI — Fresh-Input Assessment &amp; Edge Parity
        </h1>
        <p className="text-sm text-[#4B5D56] mt-1">
          Runs both <b>Server LightGBM Browser-50 CPU</b> and <b>Browser Pure-JS LightGBM Tree Runtime</b> on the exact same 50 features (zero SVD zeroing, bit-exact parity).
        </p>
      </div>

      <div className="grid lg:grid-cols-12 gap-6">
        <form onSubmit={evaluate} className="lg:col-span-5 bg-white p-5 rounded-2xl border border-[#DCE5DF] space-y-3 text-xs">
          <div className="grid grid-cols-2 gap-3">
            <div><label htmlFor="ra-name" className="font-semibold block mb-1">Pet Name</label><input id="ra-name" value={name} onChange={(e) => setName(e.target.value)} className="w-full px-3 py-2 border rounded-lg bg-[#FAF8F4]" placeholder="Leave blank to test warning" /></div>
            <div><label htmlFor="ra-species" className="font-semibold block mb-1">Species</label><select id="ra-species" value={species} onChange={(e) => { const sp = Number(e.target.value); setSpecies(sp); setBreed1(sp === 1 ? 307 : 266); }} className="w-full px-3 py-2 border rounded-lg bg-[#FAF8F4]"><option value={1}>Dog</option><option value={2}>Cat</option></select></div>
            <div><label htmlFor="ra-age" className="font-semibold block mb-1">Age (Months)</label><input id="ra-age" type="number" min={0} max={240} value={ageMonths} onChange={(e) => setAgeMonths(Number(e.target.value))} className="w-full px-3 py-2 border rounded-lg bg-[#FAF8F4]" /></div>
            <div><label htmlFor="ra-breed" className="font-semibold block mb-1">Breed Type</label><select id="ra-breed" value={breed1} onChange={(e) => setBreed1(Number(e.target.value))} className="w-full px-3 py-2 border rounded-lg bg-[#FAF8F4]"><option value={307}>Mixed Breed Dog (307)</option><option value={266}>Domestic Short Hair Cat (266)</option><option value={179}>Poodle (179)</option><option value={285}>Persian Cat (285)</option></select></div>
            <div><label htmlFor="ra-vacc" className="font-semibold block mb-1">Vaccinated</label><select id="ra-vacc" value={vaccinated} onChange={(e) => setVaccinated(Number(e.target.value))} className="w-full px-3 py-2 border rounded-lg bg-[#FAF8F4]"><option value={1}>Yes</option><option value={2}>No</option><option value={3}>Not Sure</option></select></div>
            <div><label htmlFor="ra-ster" className="font-semibold block mb-1">Sterilized</label><select id="ra-ster" value={sterilized} onChange={(e) => setSterilized(Number(e.target.value))} className="w-full px-3 py-2 border rounded-lg bg-[#FAF8F4]"><option value={1}>Yes</option><option value={2}>No</option><option value={3}>Not Sure</option></select></div>
            <div><label htmlFor="ra-health" className="font-semibold block mb-1">Health</label><select id="ra-health" value={health} onChange={(e) => setHealth(Number(e.target.value))} className="w-full px-3 py-2 border rounded-lg bg-[#FAF8F4]"><option value={1}>Healthy</option><option value={2}>Minor Injury</option><option value={3}>Serious Injury</option></select></div>
            <div><label htmlFor="ra-state" className="font-semibold block mb-1">State</label><select id="ra-state" value={stateId} onChange={(e) => setStateId(Number(e.target.value))} className="w-full px-3 py-2 border rounded-lg bg-[#FAF8F4]">{MALAYSIA_STATES.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}</select></div>
            <div><label htmlFor="ra-photos" className="font-semibold block mb-1">Photo Count</label><input id="ra-photos" type="number" min={0} max={20} value={photoAmt} onChange={(e) => setPhotoAmt(Number(e.target.value))} className="w-full px-3 py-2 border rounded-lg bg-[#FAF8F4]" /></div>
            <div><label htmlFor="ra-file" className="font-semibold block mb-1">Optional Photo File</label><input id="ra-file" type="file" accept="image/jpeg,image/png" onChange={onPhoto} className="w-full text-[11px]" /></div>
          </div>
          <div><label htmlFor="ra-desc" className="font-semibold block mb-1">Profile Description</label><textarea id="ra-desc" rows={3} value={desc} onChange={(e) => setDesc(e.target.value)} className="w-full px-3 py-2 border rounded-lg bg-[#FAF8F4]" /></div>
          <button disabled={busy} type="submit" className="w-full py-2.5 rounded-xl bg-[#184D37] text-white font-semibold text-sm cursor-pointer">
            {busy ? 'Running Inference...' : 'Evaluate Prolonged-Stay Risk'}
          </button>
        </form>

        <div className="lg:col-span-7 space-y-4">
          {err && <div className="p-3 rounded-xl bg-red-50 text-red-800 text-xs">{err}</div>}
          {!serverRes ? (
            <div className="bg-white p-8 rounded-2xl border border-[#DCE5DF] text-center text-sm text-[#5B6B65]">
              Submit any fresh animal profile on the left to inspect calibrated prolonged-stay risk, uncertainty bounds, missing-data warnings, and live ONNX latency.
            </div>
          ) : (
            <div className="bg-white p-6 rounded-2xl border border-[#DCE5DF] space-y-4 text-xs">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <div className="text-[#5B6B65] uppercase font-bold">Calibrated Prolonged-Stay Risk (&gt;100d)</div>
                  <div className="text-3xl font-extrabold text-[#184D37] mt-0.5">{(serverRes.prolonged_stay_prob * 100).toFixed(1)}%</div>
                  <div className="text-[#4B5D56]">Uncertainty Band: {(serverRes.uncertainty_interval[0] * 100).toFixed(1)}% – {(serverRes.uncertainty_interval[1] * 100).toFixed(1)}%</div>
                </div>
                <RiskBadge band={serverRes.risk_band} prob={serverRes.prolonged_stay_prob} />
              </div>

              {/* Server vs Browser Edge Parity Card */}
              <div className="grid sm:grid-cols-2 gap-3 bg-[#FAF8F4] p-3.5 rounded-xl border border-[#DCE5DF]">
                <div>
                  <div className="font-bold text-[#184D37]">Server Runtime</div>
                  <div>LightGBM Browser-50 + Isotonic (CPU)</div>
                  <div>Latency: <b>{serverRes.server_inference_ms} ms</b> | Prob: <b>{serverRes.prolonged_stay_prob}</b></div>
                </div>
                {edgeRes && (
                  <div>
                    <div className="font-bold text-[#2A7B76]">Browser Edge Runtime</div>
                    <div>{edgeRes.runtime}</div>
                    <div>Cold: <b>{edgeRes.cold_start_ms} ms</b> · Warm: <b>{edgeRes.warm_inference_ms} ms</b> · Prob: <b>{edgeRes.prolonged_stay_prob}</b></div>
                    <div className="text-[11px] text-[#4B5D56] mt-0.5">
                      Server/Browser Delta: <b>{Math.abs(serverRes.prolonged_stay_prob - edgeRes.prolonged_stay_prob).toFixed(4)}</b> ({edgeRes.model_size_note})
                    </div>
                  </div>
                )}
              </div>

              {serverRes.missing_data_warnings?.length > 0 && (
                <div className="p-3 rounded-xl bg-amber-50 border border-amber-200 text-amber-950 space-y-1">
                  <div className="font-bold flex items-center gap-1.5"><AlertTriangle className="w-4 h-4" /> Missing-Data &amp; Calibration Warnings</div>
                  <ul className="list-disc pl-5">{serverRes.missing_data_warnings.map((w: string, i: number) => <li key={i}>{w}</li>)}</ul>
                </div>
              )}

              <div className="grid sm:grid-cols-2 gap-4">
                <div>
                  <div className="font-bold text-[#184D37] mb-1.5">Contributing Factors (Local Perturbation)</div>
                  <ul className="space-y-1">
                    {serverRes.top_contributing_factors.map((f: any, i: number) => (
                      <li key={i} className="flex justify-between border-b border-[#EEF2EF] pb-1">
                        <span>{f.factor}</span>
                        <b className={f.impact_on_risk > 0 ? 'text-amber-700' : 'text-emerald-700'}>
                          {f.impact_on_risk > 0 ? `+${(f.impact_on_risk * 100).toFixed(1)}%` : `${(f.impact_on_risk * 100).toFixed(1)}%`}
                        </b>
                      </li>
                    ))}
                  </ul>
                </div>
                <div>
                  <div className="font-bold text-[#2A7B76] mb-1.5">Suggested Profile Improvements</div>
                  <ul className="space-y-1.5">
                    {serverRes.profile_improvement_tips.map((t: string, i: number) => (
                      <li key={i} className="flex items-start gap-1.5"><CheckCircle2 className="w-3.5 h-3.5 text-[#2A7B76] shrink-0 mt-0.5" /> <span>{t}</span></li>
                    ))}
                  </ul>
                </div>
              </div>

              <div className="p-3 rounded-xl bg-[#EDF3EF] text-[#184D37] flex items-start gap-2">
                <Info className="w-4 h-4 shrink-0 mt-0.5" />
                <span>{serverRes.limitation_notice}</span>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
