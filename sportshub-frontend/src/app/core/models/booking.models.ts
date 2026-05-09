export interface Booking {
  id: string;
  field_id: string;
  field_name?: string;
  venue_name?: string;
  user_id: string;
  start_at: string;
  end_at: string;
  status: 'pending' | 'confirmed' | 'cancelled';
  price_total: number;
  match_id?: string;
  created_at: string;
}

export interface CreateBookingRequest {
  field_id: string;
  start_at: string;
  end_at: string;
}
