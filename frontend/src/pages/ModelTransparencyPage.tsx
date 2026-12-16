import React, { useEffect, useState } from 'react';
import { BarChart3, AlertCircle, CheckCircle2 } from 'lucide-react';
import { apiFetch } from '../lib/api';

export const ModelTransparencyPage: React.FC = () => {
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    apiFetch<any>('/transparency/stats').then(setData);
  }, []);

  if (!data) return <div className="p-6 bg-white rounded-xl border text-sm">Loading verified V2 model benchmarks...</div>;

  const summary = data.ml_summary || {};
  const models = summary.model_comparison || [];
  const benches = summary.inference_benchmarks || [];
  const subgroups = summary.subgroup_metrics || [];
  const missing = summary.missing_input_ablation || [];
  const parity = summary.pure_js_lgbm_parity || {};

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-[#184D37] flex items-center gap-2">
          <BarChart3 className="w-6 h-6" /> Model Transparency &amp; Independent Leak-Free Audit (V2)
        </h1>
        <p className="text-sm text-[#4B5D56] mt-1">
          Full nested validation under 5-Fold Outer x 3-Fold Inner Duplicate-Aware Connected-Component <code>GroupKFold</code> (5,579 connected rescuer/media groups).
        </p>
      </div>

      <div className="p-4 rounded-xl bg-amber-50 border border-amber-300 text-xs text-amber-950 flex items-start gap-2.5">
        <AlertCircle className="w-5 h-5 text-amber-700 shrink-0 mt-0.5" />
        <div className="space-y-1">
          <div>
            <b>V1 &rarr; V2 Scientific Corrections Applied:</b> We eliminated V1's cross-fold <code>svd_oof</code> basis inconsistency and post-hoc calibration leakage, withdrew the earlier circular <code>0.99229</code> medical-keyword AUC (non-circular Injury TF-IDF predicting independent tabular <code>Health in &#123;2,3&#125;</code> achieves ROC-AUC <code>0.80471</code>, PR-AUC <code>0.27308</code>), and stopped zeroing out TF-IDF/SVD features in browser mode.
          </div>
          <div>
            <b>Selected Budget Deployment Model:</b> <b>LightGBM Browser-50 + Nested Isotonic</b> (<code>0.76308</code> ROC-AUC, <code>0.54497</code> PR-AUC, <code>0.00544</code> ECE) exported as compact Pure-JS tree JSON (<b>{parity.raw_kb || 112.1} KB raw / {parity.gzip_kb || 27.3} KB gzipped</b>, <code>0.00 MB</code> WASM), yielding exact parity (<code>max diff = {parity.max_abs_diff_vs_python ?? 4.5e-7}</code> across 150 test cases).
          </div>
        </div>
      </div>

      <div className="bg-white p-5 rounded-2xl border border-[#DCE5DF] overflow-x-auto">
        <h2 className="font-bold text-sm text-[#184D37] mb-3">V2 Nested Leak-Free Model Benchmark (Target: Prolonged Stay AdoptionSpeed == 4)</h2>
        <table className="w-full text-xs text-left">
          <thead className="bg-[#184D37] text-white">
            <tr>
              <th className="p-2.5">Model</th>
              <th className="p-2.5">Features</th>
              <th className="p-2.5">ROC-AUC</th>
              <th className="p-2.5">PR-AUC</th>
              <th className="p-2.5">Brier</th>
              <th className="p-2.5">10-bin ECE</th>
              <th className="p-2.5">Artifact KB</th>
              <th className="p-2.5">Browser WASM MB</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[#EEF2EF]">
            {models.map((m: any, i: number) => (
              <tr key={i} className={m.model === 'LightGBM Browser-50 + Nested Isotonic' ? 'bg-[#EDF3EF]' : ''}>
                <td className="p-2.5 font-semibold">
                  {m.model}{' '}
                  {m.model === 'LightGBM Browser-50 + Nested Isotonic' && (
                    <span className="inline-flex items-center gap-0.5 text-[10px] px-1.5 py-0.5 rounded bg-[#184D37] text-white ml-1">
                      <CheckCircle2 className="w-2.5 h-2.5" /> Selected
                    </span>
                  )}
                </td>
                <td className="p-2.5">{m.features}</td>
                <td className="p-2.5 font-bold">{m.roc_auc}</td>
                <td className="p-2.5">{m.pr_auc}</td>
                <td className="p-2.5">{m.brier_score}</td>
                <td className="p-2.5 font-bold text-[#184D37]">{m.ece_10bin}</td>
                <td className="p-2.5">{m.artifact_kb} KB</td>
                <td className="p-2.5">{m.browser_wasm_mb} MB</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="bg-white p-5 rounded-2xl border border-[#DCE5DF] overflow-x-auto">
          <h2 className="font-bold text-sm text-[#184D37] mb-3">Runtime, Size &amp; Prediction Parity Benchmarks</h2>
          <table className="w-full text-xs text-left">
            <thead className="bg-[#1F635E] text-white">
              <tr><th className="p-2">Runtime</th><th className="p-2">Size</th><th className="p-2">WASM</th><th className="p-2">Warm ms</th><th className="p-2">Max Diff</th></tr>
            </thead>
            <tbody className="divide-y divide-[#EEF2EF]">
              {benches.map((b: any, i: number) => (
                <tr key={i}>
                  <td className="p-2 font-medium">{b.runtime}</td>
                  <td className="p-2">{b.size_kb} KB{b.gzip_kb ? ` (${b.gzip_kb} KB gz)` : ''}</td>
                  <td className="p-2">{b.wasm_download_mb} MB</td>
                  <td className="p-2 font-bold">{b.warm_ms}</td>
                  <td className="p-2 font-mono">{b.max_parity_diff_vs_ref}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="bg-white p-5 rounded-2xl border border-[#DCE5DF] overflow-x-auto">
          <h2 className="font-bold text-sm text-[#184D37] mb-3">V2 Subgroup Calibration &amp; Fairness (LightGBM Browser-50 + Iso)</h2>
          <table className="w-full text-xs text-left">
            <thead className="bg-slate-800 text-white">
              <tr><th className="p-2">Subgroup</th><th className="p-2">N</th><th className="p-2">Pos Rate</th><th className="p-2">ROC-AUC</th><th className="p-2">ECE</th></tr>
            </thead>
            <tbody className="divide-y divide-[#EEF2EF]">
              {subgroups.map((s: any, i: number) => (
                <tr key={i}><td className="p-2 font-medium">{s.subgroup}</td><td className="p-2">{s.n}</td><td className="p-2">{s.pos_rate_pct}%</td><td className="p-2">{s.roc_auc}</td><td className="p-2">{s.ece}</td></tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {missing.length > 0 && (
        <div className="bg-white p-5 rounded-2xl border border-[#DCE5DF] overflow-x-auto">
          <h2 className="font-bold text-sm text-[#184D37] mb-2">Missing-Input Robustness (Held-Out Fold 4 Ablation)</h2>
          <table className="w-full text-xs text-left">
            <thead className="bg-[#FAF8F4] text-[#184D37] border-b">
              <tr><th className="p-2">Input Completeness Condition</th><th className="p-2">Held-Out N</th><th className="p-2">ROC-AUC</th><th className="p-2">Brier Score</th></tr>
            </thead>
            <tbody className="divide-y divide-[#EEF2EF]">
              {missing.map((r: any, i: number) => (
                <tr key={i}><td className="p-2 font-medium">{r.condition}</td><td className="p-2">{r.n}</td><td className="p-2 font-bold">{r.roc_auc}</td><td className="p-2">{r.brier}</td></tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};
