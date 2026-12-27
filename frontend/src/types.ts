// Short profile shown in the results list (GET /profiles)
export interface ProfileSummary {
  id: number;
  source: string;
  profile_type: string;
  name: string;
  industry: string | null;
  region: string | null;
  skills: string[];
  snippet: string | null;
  anonymous: boolean;
}

// One page of results (GET /profiles)
export interface ProfilePage {
  items: ProfileSummary[];
  total: number;
  page: number;
  page_size: number;
}

// Full profile (GET /profiles/{id})
export interface ProfileDetail {
  id: number;
  source: string;
  profile_type: string;
  name: string;
  industry: string | null;
  region: string | null;
  skills: string[];
  services: string[];
  needs: string[];
  description: string | null;
  source_url: string | null;
  profile_url: string | null;
  updated_at: string | null;
  synced_at: string;
  anonymous: boolean;
  cluster_id: number | null;
  cluster_label: string | null;
}

// Values for the filter dropdowns (GET /filters)
export interface Filters {
  profile_types: string[];
  sources: string[];
  industries: string[];
}

// Human-readable names for the profile types
export const TYPE_LABELS: Record<string, string> = {
  sme: "SME",
  young_entrepreneur: "Young entrepreneur",
  freelancer: "Freelancer",
};