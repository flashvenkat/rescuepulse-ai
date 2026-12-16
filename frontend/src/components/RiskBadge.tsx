import React from 'react';

export const RiskBadge: React.FC<{ band: string; prob: number }> = ({ band, prob }) => {
  const pct = Math.round(prob * 100);
  const styleMap: Record<string, string> = {
    'High Priority': 'bg-amber-100 text-amber-900 border-amber-300',
    Elevated: 'bg-teal-100 text-teal-900 border-teal-300',
    Moderate: 'bg-emerald-50 text-emerald-900 border-emerald-200',
    Low: 'bg-slate-100 text-slate-800 border-slate-300',
  };
  return (
    <span
      className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-xs font-semibold border ${styleMap[band] || styleMap.Moderate}`}
      title="Estimated prolonged stay risk (>100 days). Highlights overlooked pets for support; never penalizes visibility."
    >
      <span className="w-1.5 h-1.5 rounded-full bg-current" />
      {band} ({pct}% stay-risk)
    </span>
  );
};
