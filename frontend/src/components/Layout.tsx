import React, { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Menu, X, ShieldCheck, HeartHandshake, Sparkles, BarChart3, Calculator, Lock, BookOpen, LogOut, UserCircle } from 'lucide-react';
import { clearAuthSession, getAuthSession } from '../lib/api';

const NAV_ITEMS = [
  { to: '/', label: 'Home' },
  { to: '/discover', label: 'Discover Pets' },
  { to: '/risk-ai', label: 'RescueRisk AI' },
  { to: '/builder', label: 'Campaign Builder' },
  { to: '/ledger', label: 'Impact Ledger' },
  { to: '/supporter', label: 'Supporter' },
  { to: '/rescuer', label: 'Rescuer & Review' },
  { to: '/sponsor-portal', label: 'Sponsor CSR' },
  { to: '/transparency', label: 'Model Transparency' },
  { to: '/calculator', label: 'Cost Calculator' },
  { to: '/privacy-security', label: 'Privacy & Security' },
  { to: '/demo', label: 'Demo Guide' },
];

export const Layout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [open, setOpen] = useState(false);
  const loc = useLocation();
  const { user } = getAuthSession();

  return (
    <div className="min-h-screen flex flex-col bg-[#FAF8F4] text-[#1A2421]">
      {/* Persistent Competition Demo Disclosure Banner */}
      <div className="bg-[#184D37] text-[#FAF8F4] text-xs py-1.5 px-4 flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2 font-medium">
          <ShieldCheck className="w-4 h-4 text-[#86EFAC] shrink-0" />
          <span>
            DEMO MODE ACTIVE — All contributions, receipts &amp; sponsor pools shown are SIMULATED. No real payments are processed.
          </span>
        </div>
        <div className="flex items-center gap-3">
          {user ? (
            <span className="flex items-center gap-1.5">
              <UserCircle className="w-3.5 h-3.5" />
              {user.full_name} ({user.role})
              <button
                onClick={() => {
                  clearAuthSession();
                  window.location.reload();
                }}
                className="underline ml-2 hover:text-[#86EFAC] inline-flex items-center gap-1 cursor-pointer"
                aria-label="Sign out"
              >
                <LogOut className="w-3 h-3" /> Sign out
              </button>
            </span>
          ) : (
            <Link to="/demo" className="underline font-semibold hover:text-[#86EFAC]">
              Switch Demo Role / Login
            </Link>
          )}
        </div>
      </div>

      {/* Main Header */}
      <header className="bg-white border-b border-[#E2E8E4] sticky top-0 z-30 shadow-xs">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
          <Link to="/" className="flex items-center gap-2.5 shrink-0">
            <div className="w-9 h-9 rounded-xl bg-[#184D37] flex items-center justify-center text-white font-bold shadow-xs shrink-0">
              <HeartHandshake className="w-5 h-5 text-[#86EFAC]" />
            </div>
            <div className="whitespace-nowrap">
              <div className="font-bold text-lg leading-tight text-[#184D37]">RescuePulse AI</div>
              <div className="text-[11px] text-[#2A7B76] font-medium tracking-wide">Adopt. Sponsor. Save Lives.</div>
            </div>
          </Link>

          <nav aria-label="Primary navigation" className="hidden xl:flex items-center gap-1">
            {NAV_ITEMS.map((item) => {
              const active = loc.pathname === item.to;
              return (
                <Link
                  key={item.to}
                  to={item.to}
                  className={`px-2.5 py-1.5 rounded-lg text-xs font-medium transition-colors ${
                    active ? 'bg-[#184D37] text-white' : 'text-[#2D3B36] hover:bg-[#EDF3EF]'
                  }`}
                >
                  {item.label}
                </Link>
              );
            })}
          </nav>

          <button
            className="xl:hidden p-2 rounded-lg border border-[#D4DFD9] text-[#184D37]"
            onClick={() => setOpen(!open)}
            aria-label={open ? 'Close menu' : 'Open menu'}
            aria-expanded={open}
          >
            {open ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </button>
        </div>

        {/* Mobile Drawer */}
        {open && (
          <nav aria-label="Mobile navigation" className="xl:hidden bg-white border-t border-[#E2E8E4] px-4 py-3 grid grid-cols-2 sm:grid-cols-3 gap-2">
            {NAV_ITEMS.map((item) => {
              const active = loc.pathname === item.to;
              return (
                <Link
                  key={item.to}
                  to={item.to}
                  onClick={() => setOpen(false)}
                  className={`px-3 py-2 rounded-lg text-sm font-medium ${
                    active ? 'bg-[#184D37] text-white' : 'bg-[#FAF8F4] text-[#1A2421] hover:bg-[#EDF3EF]'
                  }`}
                >
                  {item.label}
                </Link>
              );
            })}
          </nav>
        )}
      </header>

      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 py-7">{children}</main>

      <footer className="bg-[#123828] text-[#D7E6DF] text-xs py-6 px-4 mt-10">
        <div className="max-w-7xl mx-auto flex flex-col md:flex-row justify-between gap-4">
          <div>
            <div className="font-semibold text-white">RescuePulse AI — Kaggle PetFinder.my AI Fur Good Prototype</div>
            <p className="mt-1 text-[#A9C4B8]">
              MIT Open-Source Code | CC BY 4.0 Documentation | Zero raw historical PII | Zero live PetFinder.my requests.
            </p>
          </div>
          <div className="flex flex-wrap gap-4 items-center">
            <Link to="/transparency" className="hover:text-white inline-flex items-center gap-1"><BarChart3 className="w-3.5 h-3.5" /> Model Card</Link>
            <Link to="/calculator" className="hover:text-white inline-flex items-center gap-1"><Calculator className="w-3.5 h-3.5" /> Unit Economics</Link>
            <Link to="/privacy-security" className="hover:text-white inline-flex items-center gap-1"><Lock className="w-3.5 h-3.5" /> Privacy &amp; Security</Link>
            <Link to="/demo" className="hover:text-white inline-flex items-center gap-1"><BookOpen className="w-3.5 h-3.5" /> Judge Walkthrough</Link>
          </div>
        </div>
      </footer>
    </div>
  );
};
