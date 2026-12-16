export interface ClientPhotoQuality {
  width: number;
  height: number;
  aspect_ratio: number;
  brightness_mean: number;
  contrast_std: number;
  laplacian_var: number;
  saturation_mean: number;
  colorfulness: number;
  edge_density: number;
  center_focus_ratio: number;
  issues: string[];
  passes_basic_clarity: boolean;
  runtime_ms: number;
  enhancedDataUrl?: string;
}

export async function analyzeAndEnhanceImageClient(
  file: File,
  applyExposureFix = false
): Promise<ClientPhotoQuality> {
  const t0 = performance.now();
  const bitmap = await createImageBitmap(file);
  const origW = bitmap.width;
  const origH = bitmap.height;

  // Bounded analysis canvas (max 400px side to match dataset resolution & run in <10ms)
  const scale = Math.min(1, 400 / Math.max(origW, origH));
  const w = Math.max(16, Math.round(origW * scale));
  const h = Math.max(16, Math.round(origH * scale));

  const canvas = document.createElement('canvas');
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('Canvas 2D context unavailable');
  ctx.drawImage(bitmap, 0, 0, w, h);

  const imgData = ctx.getImageData(0, 0, w, h);
  const data = imgData.data;
  const n = w * h;
  const gray = new Float32Array(n);

  let sumGray = 0;
  let sumSat = 0;
  for (let i = 0; i < n; i++) {
    const r = data[i * 4];
    const g = data[i * 4 + 1];
    const b = data[i * 4 + 2];
    const y = 0.299 * r + 0.587 * g + 0.114 * b;
    gray[i] = y;
    sumGray += y;
    const mx = Math.max(r, g, b);
    const mn = Math.min(r, g, b);
    sumSat += mx === 0 ? 0 : ((mx - mn) / mx) * 255;
  }
  const brightnessMean = sumGray / n;
  const saturationMean = sumSat / n;

  let varGray = 0;
  for (let i = 0; i < n; i++) {
    const d = gray[i] - brightnessMean;
    varGray += d * d;
  }
  const contrastStd = Math.sqrt(varGray / n);

  // Discrete 4-neighbor Laplacian variance (sharpness) + center focus ratio
  let lapSum = 0;
  let lapSqSum = 0;
  let lapCount = 0;
  let cLapSum = 0;
  let cLapSqSum = 0;
  let cCount = 0;
  let edgeHits = 0;

  const y0 = Math.floor(h * 0.25);
  const y1 = Math.floor(h * 0.75);
  const x0 = Math.floor(w * 0.25);
  const x1 = Math.floor(w * 0.75);

  for (let y = 1; y < h - 1; y++) {
    for (let x = 1; x < w - 1; x++) {
      const idx = y * w + x;
      const lap = -4 * gray[idx] + gray[idx - 1] + gray[idx + 1] + gray[idx - w] + gray[idx + w];
      lapSum += lap;
      lapSqSum += lap * lap;
      lapCount++;
      if (Math.abs(lap) > 35) edgeHits++;
      if (y >= y0 && y < y1 && x >= x0 && x < x1) {
        cLapSum += lap;
        cLapSqSum += lap * lap;
        cCount++;
      }
    }
  }
  const lapMean = lapSum / Math.max(lapCount, 1);
  const lapVar = lapSqSum / Math.max(lapCount, 1) - lapMean * lapMean;
  const cMean = cLapSum / Math.max(cCount, 1);
  const cVar = cLapSqSum / Math.max(cCount, 1) - cMean * cMean;
  const centerFocusRatio = cVar / (lapVar + 1e-6);
  const edgeDensity = edgeHits / Math.max(lapCount, 1);

  const issues: string[] = [];
  if (origW < 300 || origH < 300) issues.push('Low resolution (<300px on a side)');
  if (lapVar < 100) issues.push('Possible motion blur (Laplacian variance < 100)');
  if (brightnessMean < 60) issues.push('Underexposed / dark image (brightness < 60)');
  if (brightnessMean > 205) issues.push('Overexposed highlights (brightness > 205)');
  if (centerFocusRatio < 0.9) issues.push('Background edges overpower center subject');

  let enhancedDataUrl: string | undefined;
  if (applyExposureFix) {
    // Non-deceptive exposure & contrast normalization + gentle center framing card
    const enhCanvas = document.createElement('canvas');
    enhCanvas.width = 512;
    enhCanvas.height = 512;
    const eCtx = enhCanvas.getContext('2d');
    if (eCtx) {
      const gain = brightnessMean < 95 ? Math.min(1.38, 122 / Math.max(brightnessMean, 40)) : 1.04;
      const contrastBoost = contrastStd < 42 ? 1.15 : 1.04;
      eCtx.filter = `brightness(${gain.toFixed(2)}) contrast(${contrastBoost.toFixed(2)}) saturate(1.06)`;
      // Center-square smart crop
      const side = Math.min(origW, origH);
      const sx = Math.floor((origW - side) / 2);
      const sy = Math.floor((origH - side) / 2);
      eCtx.drawImage(bitmap, sx, sy, side, side, 0, 0, 512, 512);
      eCtx.filter = 'none';
      // Subtle compassionate PawStudio corner badge
      eCtx.fillStyle = 'rgba(24, 77, 55, 0.85)';
      eCtx.fillRect(16, 464, 210, 32);
      eCtx.fillStyle = '#FAF8F4';
      eCtx.font = 'bold 13px sans-serif';
      eCtx.fillText('RescuePulse PawStudio (Auto-Lit)', 26, 485);
      enhancedDataUrl = enhCanvas.toDataURL('image/png');
    }
  }
  bitmap.close();

  return {
    width: origW,
    height: origH,
    aspect_ratio: Number((origW / Math.max(origH, 1)).toFixed(4)),
    brightness_mean: Number(brightnessMean.toFixed(2)),
    contrast_std: Number(contrastStd.toFixed(2)),
    laplacian_var: Number(lapVar.toFixed(2)),
    saturation_mean: Number(saturationMean.toFixed(2)),
    colorfulness: Number((saturationMean * 0.45).toFixed(2)),
    edge_density: Number(edgeDensity.toFixed(5)),
    center_focus_ratio: Number(centerFocusRatio.toFixed(4)),
    issues,
    passes_basic_clarity: issues.length === 0,
    runtime_ms: Number((performance.now() - t0).toFixed(2)),
    enhancedDataUrl,
  };
}
