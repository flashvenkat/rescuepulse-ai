import React from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, Heart, ShieldAlert, Cpu, Coins, CheckCircle2 } from 'lucide-react';

export const LandingPage: React.FC = () => {
  return (
    <div className="space-y-10">
      {/* Hero */}
      <section className="bg-white rounded-2xl border border-[#DCE5DF] p-6 sm:p-10 shadow-xs grid lg:grid-cols-12 gap-8 items-center">
        <div className="lg:col-span-7 space-y-5">
          <span className="inline-block px-3 py-1 rounded-full bg-[#EDF3EF] text-[#184D37] text-xs font-semibold border border-[#C6DCD0]">
            Built for Kaggle PetFinder.my — AI Fur Good
          </span>
          <h1 className="text-3xl sm:text-4xl font-extrabold text-[#143D2B] tracking-tight leading-tight">
            Turn Adoption Browsing into Sustainable <span className="text-[#2A7B76]">Virtual Foster</span> Funding.
          </h1>
          <p className="text-base text-[#374842] leading-relaxed">
            In historical Malaysian shelter data, <strong>27.99% of pets</strong> stay listed over 100 days and{' '}
            <strong>67.61% of rescuers</strong> list only a single rescue. RescuePulse AI uses calibrated edge machine
            learning to surface overlooked pets, safeguard rescuer privacy, and convert non-adopting visitors into
            transparent monthly virtual sponsors.
          </p>
          <div className="flex flex-wrap gap-3 pt-1">
            <Link
              to="/discover"
              className="px-5 py-3 rounded-xl bg-[#184D37] text-white font-semibold text-sm hover:bg-[#123B2A] inline-flex items-center gap-2 shadow-xs"
            >
              Browse &amp; Sponsor Pets <ArrowRight className="w-4 h-4" />
            </Link>
            <Link
              to="/risk-ai"
              className="px-5 py-3 rounded-xl bg-[#EDF3EF] text-[#184D37] font-semibold text-sm hover:bg-[#DFECE4] border border-[#C5DAD0]"
            >
              Test RescueRisk AI Live
            </Link>
            <Link
              to="/builder"
              className="px-5 py-3 rounded-xl bg-white text-[#2A7B76] font-semibold text-sm hover:bg-[#F3F8F7] border border-[#BFD9D7]"
            >
              Create Rescue Campaign
            </Link>
          </div>
          <p className="text-xs text-[#5B6B65]">
            Simulation Disclosure: All payment checkouts, donation totals, and sponsor matches operate strictly in local
            demonstration mode. Adoption risk estimates never hide pets or imply medical worth.
          </p>
        </div>
        <div className="lg:col-span-5 grid grid-cols-2 gap-3">
          <img src="/pet-media/pet_tuah.png" alt="Tuah mixed-breed rescue dog" className="rounded-xl object-cover w-full h-44 border border-[#DCE5DF]" />
          <img src="/pet-media/pet_oyen.png" alt="Oyen ginger tabby rescue cat" className="rounded-xl object-cover w-full h-44 border border-[#DCE5DF]" />
          <img src="/pet-media/pet_kopi.png" alt="Kopi senior mixed-breed dog" className="rounded-xl object-cover w-full h-44 border border-[#DCE5DF]" />
          <img src="/pet-media/pet_boba.png" alt="Boba calico rescue kitten" className="rounded-xl object-cover w-full h-44 border border-[#DCE5DF]" />
        </div>
      </section>

      {/* Core Empirical Pillars */}
      <section className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white p-5 rounded-xl border border-[#DCE5DF]">
          <Heart className="w-6 h-6 text-[#184D37] mb-2" />
          <div className="text-2xl font-bold text-[#184D37]">27.99%</div>
          <div className="text-xs font-semibold text-[#2A7B76] uppercase mt-0.5">Prolonged Stays (&gt;100d)</div>
          <p className="text-xs text-[#4B5D56] mt-2">4,197 of 14,993 historical train listings stayed unadopted after 100 days — our target for Virtual Fosters.</p>
        </div>
        <div className="bg-white p-5 rounded-xl border border-[#DCE5DF]">
          <Cpu className="w-6 h-6 text-[#2A7B76] mb-2" />
          <div className="text-2xl font-bold text-[#184D37]">0.0054 ECE</div>
          <div className="text-xs font-semibold text-[#2A7B76] uppercase mt-0.5">Pure-JS LightGBM Edge</div>
          <p className="text-xs text-[#4B5D56] mt-2">Browser-50 model (0.763 AUC) validated on 5-fold nested leak-free GroupKFold (27.3 KB gzipped, $0 WASM).</p>
        </div>
        <div className="bg-white p-5 rounded-xl border border-[#DCE5DF]">
          <Coins className="w-6 h-6 text-[#B45309] mb-2" />
          <div className="text-2xl font-bold text-[#184D37]">$5.50 / mo</div>
          <div className="text-xs font-semibold text-[#2A7B76] uppercase mt-0.5">Base Infra / 1k MAUs</div>
          <p className="text-xs text-[#4B5D56] mt-2">Browser CV &amp; Pure-JS LightGBM cut GPU bills to $0; ToyyibPay FPX flat RM1.00 preserves micro-donation margins.</p>
        </div>
        <div className="bg-white p-5 rounded-xl border border-[#DCE5DF]">
          <ShieldAlert className="w-6 h-6 text-[#184D37] mb-2" />
          <div className="text-2xl font-bold text-[#184D37]">PrivacyShield</div>
          <div className="text-xs font-semibold text-[#2A7B76] uppercase mt-0.5">PII + Abuse Safeguards</div>
          <p className="text-xs text-[#4B5D56] mt-2">Redacts phone/email/IC/addresses (F1=1.00 synthetic suite), checks <code>dHash</code> duplicates, and enforces idempotency.</p>
        </div>
      </section>

      {/* Judge Quick Links */}
      <section className="bg-[#EDF3EF] rounded-2xl p-6 border border-[#C6DCD0] flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div>
          <h2 className="text-lg font-bold text-[#184D37] flex items-center gap-2">
            <CheckCircle2 className="w-5 h-5 text-[#2A7B76]" /> Ready for Technical &amp; Financial Inspection
          </h2>
          <p className="text-sm text-[#32463F] mt-1">
            Inspect our Phase 1 audit corrections, calibration curve, interactive cost calculator, or 1-click demo guide.
          </p>
        </div>
        <div className="flex flex-wrap gap-2.5">
          <Link to="/demo" className="px-4 py-2 rounded-lg bg-[#184D37] text-white text-xs font-semibold">Open Judge Demo Guide</Link>
          <Link to="/transparency" className="px-4 py-2 rounded-lg bg-white text-[#184D37] border border-[#BFD4C8] text-xs font-semibold">View Model Audit</Link>
          <Link to="/calculator" className="px-4 py-2 rounded-lg bg-white text-[#184D37] border border-[#BFD4C8] text-xs font-semibold">Open Cost Calculator</Link>
        </div>
      </section>
    </div>
  );
};
