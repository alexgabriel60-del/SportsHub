export interface User {
  id: string;
  email: string;
  full_name: string;
  phone?: string;
  avatar_url?: string;
  skill_level?: number;
  lat?: number;
  lng?: number;
  is_active: boolean;
  roles: string[];
  created_at: string;
}

export interface UpdateUserRequest {
  full_name?: string;
  phone?: string;
  skill_level?: number;
  lat?: number;
  lng?: number;
}

export interface ChangePasswordRequest {
  current_password: string;
  new_password: string;
}
