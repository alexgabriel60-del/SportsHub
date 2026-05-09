export interface Venue {
  id: string;
  name: string;
  address: string;
  lat?: number;
  lng?: number;
  description?: string;
  owner_id: string;
  created_at: string;
}

export interface Field {
  id: string;
  venue_id: string;
  sport_id: number;
  name: string;
  capacity: number;
  price_per_hour: number;
  surface_type?: string;
}

export interface CreateVenueRequest {
  name: string;
  address: string;
  lat?: number;
  lng?: number;
  description?: string;
}
