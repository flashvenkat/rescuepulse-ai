export interface CareMilestone {
  item: string;
  target_myr: number;
}

export interface PetCampaignItem {
  id: string;
  rescuer_id: string;
  rescuer_name: string;
  name: string;
  species: number;
  age_months: number;
  breed_primary: string;
  breed1_id: number;
  is_mixed_breed: number;
  gender: number;
  maturity_size: number;
  fur_length: number;
  vaccinated: number;
  dewormed: number;
  sterilized: number;
  health_status: number;
  quantity: number;
  adoption_fee_myr: number;
  state_id: number;
  state_name: string;
  description_redacted: string;
  privacy_redacted_count: number;
  photo_url: string;
  photo_quality?: Record<string, any> | null;
  risk_score: number;
  risk_band: string;
  risk_explanation?: { drivers?: Array<{ factor: string; impact_on_risk: number }>; warnings?: string[]; note?: string };
  status: string;
  campaign_id: string;
  campaign_title: string;
  story_structured: string;
  care_milestones: CareMilestone[];
  target_myr: number;
  raised_simulated_myr: number;
  sponsor_matched_myr: number;
  created_at: string;
}

export const MALAYSIA_STATES: Array<{ id: number; name: string }> = [
  { id: 41326, name: 'Selangor' },
  { id: 41401, name: 'Kuala Lumpur' },
  { id: 41327, name: 'Pulau Pinang' },
  { id: 41336, name: 'Johor' },
  { id: 41330, name: 'Perak' },
  { id: 41332, name: 'Negeri Sembilan' },
  { id: 41324, name: 'Melaka' },
  { id: 41325, name: 'Kedah' },
  { id: 41335, name: 'Pahang' },
  { id: 41361, name: 'Terengganu' },
  { id: 41345, name: 'Sabah' },
  { id: 41342, name: 'Sarawak' },
  { id: 41367, name: 'Kelantan' },
  { id: 41415, name: 'Labuan' },
  { id: 41380, name: 'Perlis' },
];
