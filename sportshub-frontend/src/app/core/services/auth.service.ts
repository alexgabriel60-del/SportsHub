import { Injectable, signal, computed } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Router } from '@angular/router';
import { tap } from 'rxjs/operators';
import { Observable } from 'rxjs';
import { environment } from '../../../environments/environment';
import { LoginRequest, RegisterRequest, TokenPair, JwtPayload } from '../models/auth.models';
import { User } from '../models/user.models';

@Injectable({ providedIn: 'root' })
export class AuthService {
  private readonly api = environment.apiUrl;

  private _accessToken = signal<string | null>(null);
  private _refreshToken = signal<string | null>(null);
  private _currentUser = signal<User | null>(null);

  readonly currentUser = this._currentUser.asReadonly();
  readonly isLoggedIn = computed(() => this._accessToken() !== null);
  readonly roles = computed(() => this._currentUser()?.roles ?? []);

  constructor(private http: HttpClient, private router: Router) {
    const at = sessionStorage.getItem('at');
    const rt = sessionStorage.getItem('rt');
    if (at && rt) {
      this._accessToken.set(at);
      this._refreshToken.set(rt);
    }
  }

  login(body: LoginRequest): Observable<TokenPair> {
    return this.http.post<TokenPair>(`${this.api}/auth/login`, body).pipe(
      tap(tokens => this._storeTokens(tokens))
    );
  }

  register(body: RegisterRequest): Observable<User> {
    return this.http.post<User>(`${this.api}/auth/register`, body);
  }

  refresh(): Observable<TokenPair> {
    return this.http.post<TokenPair>(
      `${this.api}/auth/refresh`,
      {},
      { headers: { Authorization: `Bearer ${this._refreshToken()}` } }
    ).pipe(tap(tokens => this._storeTokens(tokens)));
  }

  logout(): void {
    this.http.post(`${this.api}/auth/logout`, {}).subscribe({
      complete: () => this._clearSession(),
      error: () => this._clearSession(),
    });
  }

  loadCurrentUser(): Observable<User> {
    return this.http.get<User>(`${this.api}/auth/me`).pipe(
      tap(user => this._currentUser.set(user))
    );
  }

  getAccessToken(): string | null {
    return this._accessToken();
  }

  getRefreshToken(): string | null {
    return this._refreshToken();
  }

  hasRole(role: string): boolean {
    return this.roles().includes(role);
  }

  isTokenExpired(): boolean {
    const token = this._accessToken();
    if (!token) return true;
    try {
      const payload: JwtPayload = JSON.parse(atob(token.split('.')[1]));
      return payload.exp * 1000 < Date.now();
    } catch {
      return true;
    }
  }

  private _storeTokens(tokens: TokenPair): void {
    this._accessToken.set(tokens.access_token);
    this._refreshToken.set(tokens.refresh_token);
    sessionStorage.setItem('at', tokens.access_token);
    sessionStorage.setItem('rt', tokens.refresh_token);
  }

  private _clearSession(): void {
    this._accessToken.set(null);
    this._refreshToken.set(null);
    this._currentUser.set(null);
    sessionStorage.clear();
    this.router.navigate(['/login']);
  }
}
