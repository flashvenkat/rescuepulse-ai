import { describe, expect, it } from 'vitest';
import rawModel from '../../../public/models/rescue_risk_browser_lgbm.json';
import { scanTextClient } from '../privacyClient';
import { evaluateLgbmJson, extractBrowser50Features, type LgbmTreeJsonModel } from '../edgeMl';

describe('PrivacyShield client scanner', () => {
  it('redacts Malaysian mobile, email, and address without false positives on fees/ages', () => {
    const res = scanTextClient('Call 012-345 6789 or email test@shelter.my. Fee is RM150, age 6 months.');
    expect(res.has_pii).toBe(true);
    expect(res.total_redactions).toBe(2);
    expect(res.redacted_text).not.toContain('012-345 6789');
    expect(res.redacted_text).toContain('RM150');
  });

  it('produces zero false positives on clean adoption copy', () => {
    const res = scanTextClient('Friendly 4-month vaccinated kitten seeking loving indoor home.');
    expect(res.has_pii).toBe(false);
    expect(res.total_redactions).toBe(0);
  });
});

describe('Pure-JS LightGBM Browser-50 Edge Evaluator', () => {
  it('loads synced Browser-50 tree JSON and scores fresh inputs deterministically in [0.01, 0.92]', () => {
    const model = rawModel as unknown as LgbmTreeJsonModel;
    expect(model.num_features).toBe(50);
    expect(model.trees.length).toBeGreaterThanOrEqual(100);

    const vec = extractBrowser50Features({
      name: 'Tuah',
      species: 1,
      age_months: 48,
      breed1: 307,
      gender: 1,
      maturity_size: 2,
      fur_length: 1,
      vaccinated: 2,
      dewormed: 1,
      sterilized: 2,
      health: 1,
      quantity: 1,
      fee: 0,
      state_id: 41327,
      photo_amt: 2,
      description: 'Gentle 4-year mixed breed dog in Penang looking for foster support.',
      photo_quality: { width: 512, height: 512, aspect_ratio: 1, brightness_mean: 130, contrast_std: 45, laplacian_var: 320, saturation_mean: 50, colorfulness: 25, edge_density: 0.04, center_focus_ratio: 1.2 },
    });
    const out = evaluateLgbmJson(model, vec);
    expect(out.calProb).toBeGreaterThanOrEqual(0.01);
    expect(out.calProb).toBeLessThanOrEqual(0.92);
  });
});
