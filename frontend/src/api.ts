import type {
  Filters,
  ProfileDetail,
  ProfilePage,
  SimilarProfile,
  Stats,
} from "./types";

// Base URL of the FastAPI server (can be changed with VITE_API_URL in a .env file)
const API_URL = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000";

// Parameters accepted by GET /profiles; empty values are not sent
export interface ProfileQuery {
  q?: string;
  profile_type?: string;
  source?: string;
  industry?: string;
  region?: string;
  skill?: string;
  sort?: string;
  page?: number;
  page_size?: number;
}

// Calls GET /profiles with the non-empty parameters
export async function listProfiles(query: ProfileQuery): Promise<ProfilePage> {
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(query)) {
    if (value !== undefined && value !== "") {
      params.set(key, String(value));
    }
  }
  const response = await fetch(`${API_URL}/profiles?${params.toString()}`);
  if (!response.ok) {
    throw new Error(`API error ${response.status}`);
  }
  return response.json();
}

// Calls GET /profiles/{id}
export async function getProfile(id: number): Promise<ProfileDetail> {
  const response = await fetch(`${API_URL}/profiles/${id}`);
  if (response.status === 404) {
    throw new Error("Profile not found");
  }
  if (!response.ok) {
    throw new Error(`API error ${response.status}`);
  }
  return response.json();
}

// Calls GET /profiles/{id}/similar and returns the list of similar profiles
export async function getSimilar(id: number): Promise<SimilarProfile[]> {
  const response = await fetch(`${API_URL}/profiles/${id}/similar`);
  if (!response.ok) {
    throw new Error(`API error ${response.status}`);
  }
  const data = await response.json();
  return data.items;
}

// Calls GET /filters (values for the filter dropdowns)
export async function getFilters(): Promise<Filters> {
  const response = await fetch(`${API_URL}/filters`);
  if (!response.ok) {
    throw new Error(`API error ${response.status}`);
  }
  return response.json();
}

// Calls GET /stats (numbers for the Analytics page)
export async function getStats(): Promise<Stats> {
  const response = await fetch(`${API_URL}/stats`);
  if (!response.ok) {
    throw new Error(`API error ${response.status}`);
  }
  return response.json();
}