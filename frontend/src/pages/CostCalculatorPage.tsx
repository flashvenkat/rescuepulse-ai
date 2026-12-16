import React, { useState } from 'react';
import { Calculator } from 'lucide-react';

const FX = 4.45; // Reference assumption 1 USD = 4.45 MYR

export const CostCalculatorPage: React.FC = () => {
  const [maus, setMaus] = useState(1000);
  const [cvrPct, setCvrPct] = useState(3.0);
  const [avgGift, setAvgGift] = useState(35);
  const [sponsorMyr, setSponsorMyr] = useState(300);
  const [rail, setRail] = useState<'toyyibpay' | 'billplz' | 'stripe'>('toyyibpay');
  const [arch, setArch] = useState<'edge' | 'paid_edge' | 'llm'>('edge');

  const tx = maus * (cvrPct / 100) * 1.15;
  const grossDonations = tx * avgGift;
  const grossTotal = grossDonations + sponsorMyr;

  const gwFee =
    rail === 'toyyibpay'
      ? tx * 1.0
      : rail === 'billplz'
      ? tx * 1.25
      : grossDonations * 0.03 + tx * 1.0;

  const infraUsd =
    arch === 'edge'
      ? maus <= 1000
        ? 5.5
        : 5.5 + ((maus - 1000) / 1000) * 4.8
      : arch === 'paid_edge'
      ? 31.0 + ((maus - 1000) / 1000) * 4.8
      : 63.0 + ((maus - 1000) / 1000) * 35.0;

  const modMaintUsd = 50.0 * (maus / 1000);
  const totalOpUsd = infraUsd + modMaintUsd;
  const totalOpMyr = totalOpUsd * FX;
  const netWelfareMyr = grossTotal - gwFee - totalOpMyr;
  const netPerTx = rail === 'stripe' ? avgGift * 0.97 - 1.0 : avgGift - (rail === 'toyyibpay' ? 1.0 : 1.25);
  const breakevenTx = netPerTx > 0 ? totalOpMyr / netPerTx : 9999;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-[#184D37] flex items-center gap-2"><Calculator className="w-6 h-6" /> Interactive Operating Cost &amp; Impact Calculator</h1>
        <p className="text-sm text-[#4B5D56] mt-1">
          Test unit economics per 1,000+ MAUs combining <b>[PUBLICLY DOCUMENTED]</b> Cloudflare/ToyyibPay/Stripe pricing with adjustable <b>[HYPOTHESIZED]</b> conversion assumptions. Reference FX: 1 USD = 4.45 MYR.
        </p>
      </div>

      <div className="grid lg:grid-cols-12 gap-6">
        <div className="lg:col-span-5 bg-white p-6 rounded-2xl border border-[#DCE5DF] space-y-4 text-xs">
          <div>
            <div className="flex justify-between font-semibold mb-1"><label htmlFor="calc-maus">Monthly Active Users (MAUs)</label><b>{maus.toLocaleString()}</b></div>
            <input id="calc-maus" type="range" min={500} max={20000} step={500} value={maus} onChange={(e) => setMaus(Number(e.target.value))} className="w-full accent-[#184D37]" />
          </div>
          <div>
            <div className="flex justify-between font-semibold mb-1"><label htmlFor="calc-cvr">Donor Conversion Rate (Unverified Hypothesis)</label><b>{cvrPct.toFixed(1)}%</b></div>
            <input id="calc-cvr" type="range" min={0} max={8} step={0.2} value={cvrPct} onChange={(e) => setCvrPct(Number(e.target.value))} className="w-full accent-[#184D37]" />
          </div>
          <div>
            <div className="flex justify-between font-semibold mb-1"><label htmlFor="calc-gift">Average Gift (MYR)</label><b>RM{avgGift}</b></div>
            <input id="calc-gift" type="range" min={10} max={100} step={5} value={avgGift} onChange={(e) => setAvgGift(Number(e.target.value))} className="w-full accent-[#184D37]" />
          </div>
          <div>
            <div className="flex justify-between font-semibold mb-1"><label htmlFor="calc-sponsor">Simulated Sponsor Match Pool (MYR/mo)</label><b>RM{sponsorMyr}</b></div>
            <input id="calc-sponsor" type="range" min={0} max={3000} step={100} value={sponsorMyr} onChange={(e) => setSponsorMyr(Number(e.target.value))} className="w-full accent-[#184D37]" />
          </div>
          <div className="grid grid-cols-2 gap-3 pt-1">
            <div>
              <label htmlFor="calc-rail" className="font-semibold block mb-1">Payment Rail</label>
              <select id="calc-rail" value={rail} onChange={(e) => setRail(e.target.value as any)} className="w-full px-2.5 py-2 border rounded-lg bg-[#FAF8F4]">
                <option value="toyyibpay">ToyyibPay FPX (RM1.00)</option>
                <option value="billplz">Billplz Basic (RM1.25)</option>
                <option value="stripe">Stripe Card (3% + RM1.00)</option>
              </select>
            </div>
            <div>
              <label htmlFor="calc-arch" className="font-semibold block mb-1">AI Architecture</label>
              <select id="calc-arch" value={arch} onChange={(e) => setArch(e.target.value as any)} className="w-full px-2.5 py-2 border rounded-lg bg-[#FAF8F4]">
                <option value="edge">RescuePulse Edge ($5.50 base)</option>
                <option value="paid_edge">Zero-Free-Tier Paid ($31 base)</option>
                <option value="llm">Hosted LLM API ($63 base)</option>
              </select>
            </div>
          </div>
        </div>

        <div className="lg:col-span-7 grid sm:grid-cols-2 gap-4">
          <div className="bg-white p-5 rounded-2xl border border-[#DCE5DF]">
            <div className="text-xs font-semibold text-[#5B6B65] uppercase">Modeled Gross Inflow</div>
            <div className="text-2xl font-bold text-[#184D37] mt-1">RM{grossTotal.toFixed(2)}</div>
            <div className="text-xs text-[#4B5D56] mt-1">{tx.toFixed(1)} simulated tx/mo</div>
          </div>
          <div className="bg-white p-5 rounded-2xl border border-[#DCE5DF]">
            <div className="text-xs font-semibold text-[#5B6B65] uppercase">Payment Gateway Fees</div>
            <div className="text-2xl font-bold text-[#B45309] mt-1">RM{gwFee.toFixed(2)}</div>
            <div className="text-xs text-[#4B5D56] mt-1">{grossDonations > 0 ? `${((gwFee / grossDonations) * 100).toFixed(2)}% of donations` : '0%'}</div>
          </div>
          <div className="bg-white p-5 rounded-2xl border border-[#DCE5DF]">
            <div className="text-xs font-semibold text-[#5B6B65] uppercase">Infra + Moderation + Maint</div>
            <div className="text-2xl font-bold text-[#143D2B] mt-1">${totalOpUsd.toFixed(2)} <span className="text-sm font-normal">(RM{totalOpMyr.toFixed(0)})</span></div>
            <div className="text-xs text-[#2A7B76] mt-1">Infra only: ${infraUsd.toFixed(2)}/mo (${(infraUsd / (maus / 1000)).toFixed(2)} per 1k MAUs)</div>
          </div>
          <div className={`p-5 rounded-2xl border ${netWelfareMyr >= 0 ? 'bg-[#EDF3EF] border-[#C6DCD0]' : 'bg-red-50 border-red-200'}`}>
            <div className="text-xs font-semibold text-[#184D37] uppercase">Net Available for Welfare</div>
            <div className="text-2xl font-extrabold text-[#184D37] mt-1">RM{netWelfareMyr.toFixed(2)}</div>
            <div className="text-xs text-[#32463F] mt-1">Break-even donors (excl. sponsor): <b>{breakevenTx.toFixed(1)} tx/mo</b></div>
          </div>
        </div>
      </div>
    </div>
  );
};
