export interface Team {
  id: string;
  name: string;
  sport_id: number;
  sport_name?: string;
  captain_id: string;
  skill_level?: number;
  description?: string;
  member_count?: number;
  created_at: string;
}

export interface TeamMember {
  user_id: string;
  full_name: string;
  role_in_team: string;
  joined_at: string;
}

export interface CreateTeamRequest {
  name: string;
  sport_id: number;
  skill_level?: number;
  description?: string;
}

export interface JoinRequest {
  id: string;
  team_id: string;
  user_id: string;
  status: 'pending' | 'accepted' | 'rejected';
  message?: string;
  created_at: string;
}
