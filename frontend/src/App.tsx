import React, { Suspense, lazy } from 'react';
import { BrowserRouter, Route, Routes } from 'react-router-dom';
import { Layout } from './components/Layout';
import { LandingPage } from './pages/LandingPage';

// Route-level code splitting: secondary pages & browser ML runtime never bloat the initial Landing Page download
const DiscoverPage = lazy(() => import('./pages/DiscoverPage').then((m) => ({ default: m.DiscoverPage })));
const PetProfilePage = lazy(() => import('./pages/PetProfilePage').then((m) => ({ default: m.PetProfilePage })));
const AdoptOrSponsorPage = lazy(() => import('./pages/AdoptOrSponsorPage').then((m) => ({ default: m.AdoptOrSponsorPage })));
const CheckoutPage = lazy(() => import('./pages/CheckoutPage').then((m) => ({ default: m.CheckoutPage })));
const SupporterDashboardPage = lazy(() => import('./pages/SupporterDashboardPage').then((m) => ({ default: m.SupporterDashboardPage })));
const RescuerDashboardPage = lazy(() => import('./pages/RescuerDashboardPage').then((m) => ({ default: m.RescuerDashboardPage })));
const CampaignBuilderPage = lazy(() => import('./pages/CampaignBuilderPage').then((m) => ({ default: m.CampaignBuilderPage })));
const RiskAssessmentPage = lazy(() => import('./pages/RiskAssessmentPage').then((m) => ({ default: m.RiskAssessmentPage })));
const ImpactLedgerPage = lazy(() => import('./pages/ImpactLedgerPage').then((m) => ({ default: m.ImpactLedgerPage })));
const SponsorDashboardPage = lazy(() => import('./pages/SponsorDashboardPage').then((m) => ({ default: m.SponsorDashboardPage })));
const ModelTransparencyPage = lazy(() => import('./pages/ModelTransparencyPage').then((m) => ({ default: m.ModelTransparencyPage })));
const CostCalculatorPage = lazy(() => import('./pages/CostCalculatorPage').then((m) => ({ default: m.CostCalculatorPage })));
const PrivacySecurityPage = lazy(() => import('./pages/PrivacySecurityPage').then((m) => ({ default: m.PrivacySecurityPage })));
const DemoGuidePage = lazy(() => import('./pages/DemoGuidePage').then((m) => ({ default: m.DemoGuidePage })));

const RouteFallback: React.FC = () => (
  <div className="p-8 bg-white rounded-2xl border border-[#DCE5DF] text-sm text-[#4B5D56]" role="status" aria-live="polite">
    Loading view...
  </div>
);

export function App() {
  return (
    <BrowserRouter>
      <Layout>
        <Suspense fallback={<RouteFallback />}>
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route path="/discover" element={<DiscoverPage />} />
            <Route path="/pets/:id" element={<PetProfilePage />} />
            <Route path="/adopt-or-sponsor/:id" element={<AdoptOrSponsorPage />} />
            <Route path="/sponsor/checkout" element={<CheckoutPage />} />
            <Route path="/sponsor/checkout/:campaignId" element={<CheckoutPage />} />
            <Route path="/supporter" element={<SupporterDashboardPage />} />
            <Route path="/rescuer" element={<RescuerDashboardPage />} />
            <Route path="/builder" element={<CampaignBuilderPage />} />
            <Route path="/risk-ai" element={<RiskAssessmentPage />} />
            <Route path="/ledger" element={<ImpactLedgerPage />} />
            <Route path="/sponsor-portal" element={<SponsorDashboardPage />} />
            <Route path="/transparency" element={<ModelTransparencyPage />} />
            <Route path="/calculator" element={<CostCalculatorPage />} />
            <Route path="/privacy-security" element={<PrivacySecurityPage />} />
            <Route path="/demo" element={<DemoGuidePage />} />
          </Routes>
        </Suspense>
      </Layout>
    </BrowserRouter>
  );
}

export default App;
