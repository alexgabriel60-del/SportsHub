export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  password: string;
  full_name: string;
  phone?: string;
}

export interface TokenPair {
  access_token: string;
  refresh_token: string;
}

export interface JwtPayload {
  sub: string;
  roles: string[];
  jti: string;
  exp: number;
}
