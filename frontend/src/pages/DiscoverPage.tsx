import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Search, MapPin, Filter, AlertCircle } from 'lucide-react';
import { apiFetch } from '../lib/api';
import { MALAYSIA_STATES, type PetCampaignItem } from '../types';
import { RiskBadge } from '../components/RiskBadge';

export const DiscoverPage: React.FC = () => {
  const [items, setItems] = useState<PetCampaignItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [species, setSpecies] = useState<string>('');
  const [stateName, setStateName] = useState<string>('All');
  const [riskBand, setRiskBand] = useState<string>('All');
  const [search, setSearch] = useState<string>('');

  const load = async () => {
    setLoading(true);
    setError('');
    try {
      const qs = new URLSearchParams();
      if (species) qs.set('species', species);
      if (stateName !== 'All') qs.set('state_name', stateName);
      if (riskBand !== 'All') qs.set('risk_band', riskBand);
      if (search.trim()) qs.set('search', search.trim());
      const res = await apiFetch<{ items: PetCampaignItem[] }>(`/pets?${qs.toString()}`);
      setItems(res.items);
    } catch (e: any) {
      setError(e.message || 'Failed to load animals');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, [species, stateName, riskBand]);

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-[#184D37]">Discover Rescue Animals</h1>
          <p className="text-sm text-[#4B5D56] mt-1">
            Browse anonymized demonstration rescue profiles. Cannot adopt right now? Support any pet via simulated Virtual Fostering.
          </p>
        </div>
        <Link to="/builder" className="px-4 py-2 rounded-xl bg-[#2A7B76] text-white text-sm font-semibold hover:bg-[#21615D]">
          + New Rescue Campaign
        </Link>
      </div>

      {/* Filters */}
      <div className="bg-white p-4 rounded-xl border border-[#DCE5DF] grid sm:grid-cols-2 lg:grid-cols-5 gap-3 items-end">
        <div className="lg:col-span-2">
          <label className="block text-xs font-semibold text-[#32463F] mb-1">Search Name / Breed / Story</label>
          <div className="relative">
            <Search className="w-4 h-4 text-[#6B7B75] absolute left-3 top-2.5" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && load()}
              placeholder="e.g. Mixed, Senior, Penang..."
              className="w-full pl-9 pr-3 py-2 text-sm border border-[#D4DFD9] rounded-lg bg-[#FAF8F4]"
            />
          </div>
        </div>
        <div>
          <label htmlFor="disc-species" className="block text-xs font-semibold text-[#32463F] mb-1">Species</label>
          <select id="disc-species" value={species} onChange={(e) => setSpecies(e.target.value)} className="w-full px-3 py-2 text-sm border border-[#D4DFD9] rounded-lg bg-[#FAF8F4]">
            <option value="">All Species</option>
            <option value="1">Dogs</option>
            <option value="2">Cats</option>
          </select>
        </div>
        <div>
          <label htmlFor="disc-state" className="block text-xs font-semibold text-[#32463F] mb-1">State</label>
          <select id="disc-state" value={stateName} onChange={(e) => setStateName(e.target.value)} className="w-full px-3 py-2 text-sm border border-[#D4DFD9] rounded-lg bg-[#FAF8F4]">
            <option value="All">All States</option>
            {MALAYSIA_STATES.map((s) => (
              <option key={s.id} value={s.name}>{s.name}</option>
            ))}
          </select>
        </div>
        <div className="flex gap-2">
          <div className="flex-1">
            <label htmlFor="disc-risk" className="block text-xs font-semibold text-[#32463F] mb-1">Stay-Risk Band</label>
            <select id="disc-risk" value={riskBand} onChange={(e) => setRiskBand(e.target.value)} className="w-full px-3 py-2 text-sm border border-[#D4DFD9] rounded-lg bg-[#FAF8F4]">
              <option value="All">All Bands</option>
              <option value="High Priority">High Priority</option>
              <option value="Elevated">Elevated</option>
              <option value="Moderate">Moderate</option>
              <option value="Low">Low</option>
            </select>
          </div>
          <button onClick={load} className="self-end px-3 py-2 rounded-lg bg-[#184D37] text-white text-sm font-semibold flex items-center gap-1 cursor-pointer">
            <Filter className="w-4 h-4" /> Go
          </button>
        </div>
      </div>

      {error && (
        <div className="p-4 rounded-xl bg-red-50 border border-red-200 text-red-800 text-sm flex items-center gap-2">
          <AlertCircle className="w-4 h-4" /> {error}
        </div>
      )}

      {loading ? (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {[1, 2, 3].map((i) => (
            <div key={i} className="bg-white rounded-xl border border-[#DCE5DF] h-96 animate-pulse p-4" />
          ))}
        </div>
      ) : items.length === 0 ? (
        <div className="bg-white rounded-xl border border-[#DCE5DF] p-10 text-center text-sm text-[#5B6B65]">
          No animals match your current filter. Try clearing the search or selecting All States.
        </div>
      ) : (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {items.map((pet) => {
            const totalRaised = pet.raised_simulated_myr + pet.sponsor_matched_myr;
            const pct = Math.min(100, Math.round((totalRaised / Math.max(pet.target_myr, 1)) * 100));
            return (
              <article key={pet.id} className="bg-white rounded-2xl border border-[#DCE5DF] overflow-hidden shadow-xs flex flex-col">
                <div className="relative h-56 bg-[#EDF3EF]">
                  <img src={pet.photo_url} alt={`${pet.name} portrait`} className="w-full h-full object-cover" />
                  <div className="absolute top-3 left-3">
                    <RiskBadge band={pet.risk_band} prob={pet.risk_score} />
                  </div>
                </div>
                <div className="p-5 flex-1 flex flex-col justify-between space-y-4">
                  <div>
                    <div className="flex items-start justify-between gap-2">
                      <h2 className="text-lg font-bold text-[#143D2B]">{pet.name}</h2>
                      <span className="text-xs px-2 py-0.5 rounded bg-[#FAF8F4] border border-[#DCE5DF] text-[#374842]">
                        {pet.species === 1 ? 'Dog' : 'Cat'} · {pet.age_months}m
                      </span>
                    </div>
                    <div className="text-xs text-[#2A7B76] font-medium flex items-center gap-1 mt-1">
                      <MapPin className="w-3.5 h-3.5" /> {pet.state_name} · {pet.breed_primary}
                    </div>
                    <p className="text-xs text-[#4B5D56] mt-2.5 line-clamp-3">{pet.description_redacted}</p>
                  </div>

                  <div className="space-y-3">
                    <div>
                      <div className="flex justify-between text-xs font-medium mb-1">
                        <span className="text-[#184D37]">RM{totalRaised.toFixed(0)} simulated raised</span>
                        <span className="text-[#5B6B65]">Goal RM{pet.target_myr.toFixed(0)} ({pct}%)</span>
                      </div>
                      <div className="w-full h-2 bg-[#E8EFEA] rounded-full overflow-hidden">
                        <div className="h-full bg-[#2A7B76]" style={{ width: `${pct}%` }} />
                      </div>
                    </div>

                    <div className="grid grid-cols-2 gap-2 pt-1">
                      <Link
                        to={`/pets/${pet.id}`}
                        className="text-center py-2 px-3 rounded-lg border border-[#C6DCD0] text-xs font-semibold text-[#184D37] hover:bg-[#EDF3EF]"
                      >
                        View Profile
                      </Link>
                      <Link
                        to={`/adopt-or-sponsor/${pet.id}`}
                        className="text-center py-2 px-3 rounded-lg bg-[#184D37] text-white text-xs font-semibold hover:bg-[#123B2A]"
                      >
                        Adopt or Sponsor
                      </Link>
                    </div>
                  </div>
                </div>
              </article>
            );
          })}
        </div>
      )}
    </div>
  );
};
