export interface Match {
  id: string;
  sport_id: number;
  field_id: string;
  scheduled_at: string;
  duration_minutes: number;
  status: 'scheduled' | 'in_progress' | 'completed' | 'cancelled';
  match_type: 'casual' | 'competitive';
  max_players: number;
  participant_count?: number;
  created_at: string;
}

export interface MatchParticipant {
  user_id: string;
  full_name: string;
  team_id?: string;
  joined_at: string;
  attended: boolean;
}

export interface CreateMatchRequest {
  sport_id: number;
  field_id: string;
  scheduled_at: string;
  duration_minutes: number;
  match_type: 'casual' | 'competitive';
  max_players: number;
}
