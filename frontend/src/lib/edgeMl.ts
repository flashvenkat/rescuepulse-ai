import type { ClientPhotoQuality } from './edgeCv';

// Canonical Browser-50 pure-JS LightGBM Tree JSON Schema (0 KB WASM!)
export interface LgbmTreeJsonModel {
  model_name: string;
  objective: string;
  num_features: number;
  feature_names: string[];
  average_output: boolean;
  // Each node: [featureIdx (-1 if leaf), thresholdOrLeafVal, leftIdx, rightIdx, defaultLeftBool]
  trees: Array<Array<[number, number, number, number, number]>>;
  isotonic_x: number[];
  isotonic_y: number[];
  validation?: Record<string, any>;
}

interface Lr50FallbackModel {
  model_name: string;
  scaler_mean: number[];
  scaler_scale: number[];
  weights: number[];
  intercept: number;
}

export interface Browser50Input {
  name?: string;
  species: number;
  age_months: number;
  breed1: number;
  breed2?: number;
  gender: number;
  color1?: number;
  color2?: number;
  color3?: number;
  maturity_size: number;
  fur_length: number;
  vaccinated: number;
  dewormed: number;
  sterilized: number;
  health: number;
  quantity: number;
  fee: number;
  state_id: number;
  video_amt?: number;
  photo_amt: number;
  description: string;
  photo_quality?: Partial<ClientPhotoQuality> | null;
}

export interface EdgeInferenceResult {
  runtime: 'Pure JS LightGBM Browser-50 + Isotonic' | 'Browser JS Linear Fallback (LR-50)';
  prolonged_stay_prob: number;
  raw_score: number;
  cold_start_ms: number;
  warm_inference_ms: number;
  model_size_note: string;
  error_fallback_used: boolean;
}

let cachedLgbmModel: LgbmTreeJsonModel | null = null;
let cachedLrModel: Lr50FallbackModel | null = null;

// Exact regex parity with ml/features.py
const INJURY_CARE_RE = /\b(?:injur|wound|broken|fractur|amput|blind|limp|parvo|fip|mange|fungus|ulcer|bleed|tumor|cancer|infection|surgery|operated|hospital|paralys|sick|illness|diarrhea|fever|abscess)\w*/i;
const ADOPTION_RE = /\b(?:adopt|home|foster|rescue|abandoned|stray|shelter|loving|friendly|playful|manja|toilet|litter|trained|indoor)\w*/i;
const URGENCY_RE = /\b(?:urgent|asap|immediately|emergency|help|please|deadline|euthan|kicked out|relocat)\w*/i;
const MALAY_RE = /\b(?:kucing|anjing|anak|comel|manja|vaksin|mandul|tolong|saya|boleh|umur|betina|jantan|untuk|cari|tuan)\b/i;

function simpleFlesch(text: string): number {
  const words = text.match(/[A-Za-z]+/g) || [];
  if (words.length < 5) return -1.0;
  const sents = Math.max(1, (text.match(/[.!?]+/g) || []).length);
  let syllables = 0;
  for (const w of words) {
    syllables += Math.max(1, (w.match(/[aeiouyAEIOUY]+/g) || []).length);
  }
  return 206.835 - 1.015 * (words.length / sents) - 84.6 * (syllables / words.length);
}

/**
 * Bit-identical 50-feature extractor matching ml/features.py:extract_browser50_vector().
 */
export function extractBrowser50Features(input: Browser50Input): Float32Array {
  const arr = new Float32Array(50);
  const name = (input.name || '').trim();
  const hasName = !name || /no name|unnamed|unknown/i.test(name) ? 0 : 1;
  const age = Math.max(0, Math.min(300, Number(input.age_months ?? 6)));
  const fee = Math.max(0, Number(input.fee ?? 0));
  const breed2 = Number(input.breed2 ?? 0);
  const c1 = Number(input.color1 ?? 1);
  const c2 = Number(input.color2 ?? 0);
  const c3 = Number(input.color3 ?? 0);

  // 25 Tabular (exact indices 0..24)
  arr[0] = input.species;
  arr[1] = age;
  arr[2] = Math.log1p(age);
  arr[3] = input.breed1;
  arr[4] = breed2;
  arr[5] = input.gender;
  arr[6] = c1;
  arr[7] = c2;
  arr[8] = c3;
  arr[9] = (c1 > 0 ? 1 : 0) + (c2 > 0 ? 1 : 0) + (c3 > 0 ? 1 : 0);
  arr[10] = input.maturity_size;
  arr[11] = input.fur_length;
  arr[12] = input.vaccinated;
  arr[13] = input.dewormed;
  arr[14] = input.sterilized;
  arr[15] = input.health;
  arr[16] = Math.max(1, input.quantity);
  arr[17] = fee;
  arr[18] = Math.log1p(fee);
  arr[19] = fee === 0 ? 1 : 0;
  arr[20] = input.state_id;
  arr[21] = Math.max(0, Number(input.video_amt ?? 0));
  arr[22] = Math.max(0, Number(input.photo_amt ?? 0));
  arr[23] = hasName;
  arr[24] = input.breed1 === 307 || breed2 > 0 ? 1 : 0;

  // 14 Direct NLP features (indices 25..38) matching ml/features.py:extract_direct_text_features
  const desc = (input.description || '').trim();
  if (desc.length > 0) {
    const words = desc.split(/\s+/);
    let upper = 0;
    for (let i = 0; i < desc.length; i++) {
      const code = desc.charCodeAt(i);
      if (code >= 65 && code <= 90) upper++;
    }
    arr[25] = 1;
    arr[26] = desc.length;
    arr[27] = words.length;
    arr[28] = (desc.match(/[.!?]+/g) || []).length + 1;
    arr[29] = desc.length / Math.max(words.length, 1);
    arr[30] = (desc.match(/!/g) || []).length;
    arr[31] = upper / Math.max(desc.length, 1);
    arr[32] = simpleFlesch(desc);
    arr[33] = INJURY_CARE_RE.test(desc) ? 1 : 0;
    arr[34] = ADOPTION_RE.test(desc) ? 1 : 0;
    arr[35] = URGENCY_RE.test(desc) ? 1 : 0;
    arr[36] = MALAY_RE.test(desc) ? 1 : 0;
    arr[37] = /[^\x00-\x7F]/.test(desc) ? 1 : 0;
    arr[38] = /[\u4e00-\u9fff]/.test(desc) ? 1 : 0;
  } else {
    arr[32] = -1;
  }

  // 11 CV features (indices 39..49)
  const pq = input.photo_quality;
  const hasPhoto = input.photo_amt > 0 || (pq != null && Object.keys(pq).length > 0);
  if (hasPhoto && pq) {
    arr[39] = 1;
    arr[40] = pq.width ?? -1;
    arr[41] = pq.height ?? -1;
    arr[42] = pq.aspect_ratio ?? -1;
    arr[43] = pq.brightness_mean ?? -1;
    arr[44] = pq.contrast_std ?? -1;
    arr[45] = pq.laplacian_var ?? -1;
    arr[46] = pq.saturation_mean ?? -1;
    arr[47] = pq.colorfulness ?? -1;
    arr[48] = pq.edge_density ?? -1;
    arr[49] = pq.center_focus_ratio ?? -1;
  } else {
    arr[39] = hasPhoto ? 1 : 0;
    for (let i = 40; i < 50; i++) arr[i] = -1;
  }
  return arr;
}

export function applyIsotonic(raw: number, xs: number[], ys: number[]): number {
  if (!xs.length) return Math.max(0.01, Math.min(0.92, raw));
  if (raw <= xs[0]) return Math.max(0.01, Math.min(0.92, ys[0]));
  if (raw >= xs[xs.length - 1]) return Math.max(0.01, Math.min(0.92, ys[xs.length - 1]));
  for (let i = 1; i < xs.length; i++) {
    if (raw <= xs[i]) {
      const t = (raw - xs[i - 1]) / Math.max(xs[i] - xs[i - 1], 1e-12);
      return Math.max(0.01, Math.min(0.92, ys[i - 1] + t * (ys[i] - ys[i - 1])));
    }
  }
  return Math.max(0.01, Math.min(0.92, ys[ys.length - 1]));
}

export function evaluateLgbmJson(model: LgbmTreeJsonModel, vec: Float32Array): { rawProb: number; calProb: number } {
  let margin = 0.0;
  for (let tIdx = 0; tIdx < model.trees.length; tIdx++) {
    const nodes = model.trees[tIdx];
    let idx = 0;
    while (true) {
      const node = nodes[idx];
      const feat = node[0];
      if (feat < 0) {
        margin += node[1];
        break;
      }
      const xval = vec[feat];
      if (Number.isNaN(xval)) {
        idx = node[4] ? node[2] : node[3];
      } else {
        idx = xval <= node[1] ? node[2] : node[3];
      }
    }
  }
  if (model.average_output && model.trees.length > 0) {
    margin /= model.trees.length;
  }
  const clippedMargin = Math.max(-40.0, Math.min(40.0, margin));
  const rawProb = 1.0 / (1.0 + Math.exp(-clippedMargin));
  const calProb = applyIsotonic(rawProb, model.isotonic_x, model.isotonic_y);
  return { rawProb, calProb };
}

export async function runBrowserEdgeInference(input: Browser50Input): Promise<EdgeInferenceResult> {
  const vec = extractBrowser50Features(input);
  try {
    let coldMs = 0;
    const t0 = performance.now();
    if (!cachedLgbmModel) {
      const resp = await fetch('/models/rescue_risk_browser_lgbm.json', { cache: 'force-cache' });
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      cachedLgbmModel = (await resp.json()) as LgbmTreeJsonModel;
      coldMs = performance.now() - t0;
    }
    const tRun = performance.now();
    const { rawProb, calProb } = evaluateLgbmJson(cachedLgbmModel, vec);
    const warmMs = performance.now() - tRun;

    return {
      runtime: 'Pure JS LightGBM Browser-50 + Isotonic',
      prolonged_stay_prob: Number(calProb.toFixed(4)),
      raw_score: Number(rawProb.toFixed(4)),
      cold_start_ms: Number((coldMs || warmMs).toFixed(2)),
      warm_inference_ms: Number(warmMs.toFixed(2)),
      model_size_note: '112.1 KB JSON (~27.3 KB gzip), 0.00 MB WASM, lazy-loaded only on /risk-ai',
      error_fallback_used: false,
    };
  } catch {
    const t0 = performance.now();
    if (!cachedLrModel) {
      const resp = await fetch('/models/rescue_risk_lr50_fallback.json', { cache: 'force-cache' });
      cachedLrModel = (await resp.json()) as Lr50FallbackModel;
    }
    let z = cachedLrModel.intercept;
    for (let i = 0; i < 50; i++) {
      z += ((vec[i] - cachedLrModel.scaler_mean[i]) / cachedLrModel.scaler_scale[i]) * cachedLrModel.weights[i];
    }
    const prob = Math.max(0.01, Math.min(0.92, 1 / (1 + Math.exp(-z))));
    const warmMs = performance.now() - t0;
    return {
      runtime: 'Browser JS Linear Fallback (LR-50)',
      prolonged_stay_prob: Number(prob.toFixed(4)),
      raw_score: Number(prob.toFixed(4)),
      cold_start_ms: Number(warmMs.toFixed(2)),
      warm_inference_ms: Number(warmMs.toFixed(2)),
      model_size_note: '1.5 KB pure JSON fallback (0.8 KB gzip)',
      error_fallback_used: true,
    };
  }
}
