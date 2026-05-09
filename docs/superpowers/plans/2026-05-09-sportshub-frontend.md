# SportsHub Angular Frontend Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build an Angular 20 SPA that consumes the SportsHub REST API — covering auth, teams, venues, matches, bookings, and profile.

**Architecture:** Standalone components throughout (no NgModules). Angular Signals for reactive state. Feature folders under `src/app/features/`; shared infrastructure in `src/app/core/`. Angular Material for all UI components.

**Tech Stack:** Angular 20, Angular Material 20, Angular Signals, TypeScript 5, RxJS 7, Angular Router v20 with functional guards.

---

## File Map

```
sportshub-frontend/
├── src/
│   ├── app/
│   │   ├── core/
│   │   │   ├── models/
│   │   │   │   ├── auth.models.ts
│   │   │   │   ├── user.models.ts
│   │   │   │   ├── team.models.ts
│   │   │   │   ├── venue.models.ts
│   │   │   │   ├── match.models.ts
│   │   │   │   ├── booking.models.ts
│   │   │   │   └── page.models.ts
│   │   │   ├── services/
│   │   │   │   ├── auth.service.ts
│   │   │   │   ├── user.service.ts
│   │   │   │   ├── team.service.ts
│   │   │   │   ├── venue.service.ts
│   │   │   │   ├── match.service.ts
│   │   │   │   └── booking.service.ts
│   │   │   ├── interceptors/
│   │   │   │   └── auth.interceptor.ts
│   │   │   └── guards/
│   │   │       ├── auth.guard.ts
│   │   │       └── role.guard.ts
│   │   ├── features/
│   │   │   ├── auth/
│   │   │   │   ├── login/login.component.ts + .html
│   │   │   │   └── register/register.component.ts + .html
│   │   │   ├── dashboard/dashboard.component.ts + .html
│   │   │   ├── teams/
│   │   │   │   ├── team-list/team-list.component.ts + .html
│   │   │   │   ├── team-detail/team-detail.component.ts + .html
│   │   │   │   └── team-create/team-create.component.ts + .html
│   │   │   ├── venues/
│   │   │   │   ├── venue-list/venue-list.component.ts + .html
│   │   │   │   └── venue-detail/venue-detail.component.ts + .html
│   │   │   ├── matches/
│   │   │   │   ├── match-list/match-list.component.ts + .html
│   │   │   │   ├── match-detail/match-detail.component.ts + .html
│   │   │   │   └── matchmaking/matchmaking.component.ts + .html
│   │   │   ├── bookings/
│   │   │   │   └── my-bookings/my-bookings.component.ts + .html
│   │   │   └── profile/profile.component.ts + .html
│   │   ├── shared/
│   │   │   ├── navbar/navbar.component.ts + .html
│   │   │   └── server-error/server-error.component.ts
│   │   ├── app.component.ts + .html
│   │   ├── app.config.ts
│   │   └── app.routes.ts
│   ├── environments/
│   │   ├── environment.ts
│   │   └── environment.prod.ts
│   └── styles.scss
├── angular.json
├── package.json
└── tsconfig.json
```

---

### Task 1: Scaffold the Angular 19 Project

**Files:**
- Create: `sportshub-frontend/` (entire scaffold)
- Create: `sportshub-frontend/src/environments/environment.ts`
- Create: `sportshub-frontend/src/environments/environment.prod.ts`
- Create: `sportshub-frontend/src/styles.scss`

- [ ] **Step 1: Generate the project**

Run from `C:\Users\LENOVO\Desktop\Stuff\StanMalita`:
```bash
npx @angular/cli@19 new sportshub-frontend \
  --standalone \
  --routing \
  --style=scss \
  --skip-git \
  --skip-tests
```
Expected: folder `sportshub-frontend/` created, `npm install` completes.

- [ ] **Step 2: Add Angular Material**

```bash
cd sportshub-frontend
npx ng add @angular/material --theme=indigo-pink --typography=true --animations=enabled
```
Expected: `angular.json` updated with Material theme, `styles.scss` imports added.

- [ ] **Step 3: Write environment files**

`src/environments/environment.ts`:
```typescript
export const environment = {
  production: false,
  apiUrl: 'http://localhost:5000/api/v1',
};
```

`src/environments/environment.prod.ts`:
```typescript
export const environment = {
  production: true,
  apiUrl: '/api/v1',
};
```

- [ ] **Step 4: Replace default styles**

`src/styles.scss`:
```scss
@use '@angular/material' as mat;

html, body {
  height: 100%;
  margin: 0;
  font-family: Roboto, "Helvetica Neue", sans-serif;
}

.spacer { flex: 1 1 auto; }

.page-container {
  max-width: 1200px;
  margin: 24px auto;
  padding: 0 16px;
}

.mat-error-msg {
  color: #f44336;
  font-size: 12px;
  margin-top: 4px;
}
```

- [ ] **Step 5: Verify dev server starts**

```bash
npx ng serve
```
Expected: `http://localhost:4200` loads Angular default page. Stop with Ctrl+C.

- [ ] **Step 6: Commit**

```bash
cd ..
git add sportshub-frontend/
git commit -m "feat(frontend): scaffold Angular 19 project with Material"
```

---

### Task 2: Core Models (TypeScript Interfaces)

**Files:**
- Create: `sportshub-frontend/src/app/core/models/auth.models.ts`
- Create: `sportshub-frontend/src/app/core/models/user.models.ts`
- Create: `sportshub-frontend/src/app/core/models/team.models.ts`
- Create: `sportshub-frontend/src/app/core/models/venue.models.ts`
- Create: `sportshub-frontend/src/app/core/models/match.models.ts`
- Create: `sportshub-frontend/src/app/core/models/booking.models.ts`
- Create: `sportshub-frontend/src/app/core/models/page.models.ts`

- [ ] **Step 1: Create models directory**

```bash
mkdir -p sportshub-frontend/src/app/core/models
```

- [ ] **Step 2: Write page/pagination model**

`src/app/core/models/page.models.ts`:
```typescript
export interface PageResponse<T> {
  items: T[];
  page: number;
  per_page: number;
  total: number;
  pages: number;
}

export interface ApiError {
  error: {
    code: string;
    message: string;
    details?: Record<string, string[]>;
  };
}
```

- [ ] **Step 3: Write auth models**

`src/app/core/models/auth.models.ts`:
```typescript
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
```

- [ ] **Step 4: Write user models**

`src/app/core/models/user.models.ts`:
```typescript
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
```

- [ ] **Step 5: Write team models**

`src/app/core/models/team.models.ts`:
```typescript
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
```

- [ ] **Step 6: Write venue and match models**

`src/app/core/models/venue.models.ts`:
```typescript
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
```

`src/app/core/models/match.models.ts`:
```typescript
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
```

- [ ] **Step 7: Write booking models**

`src/app/core/models/booking.models.ts`:
```typescript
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
```

- [ ] **Step 8: Commit**

```bash
cd sportshub-frontend
git add src/app/core/models/
git commit -m "feat(frontend): add core TypeScript models"
```

---

### Task 3: Auth Service + Token Management

**Files:**
- Create: `sportshub-frontend/src/app/core/services/auth.service.ts`

- [ ] **Step 1: Create services directory**

```bash
mkdir -p sportshub-frontend/src/app/core/services
```

- [ ] **Step 2: Write AuthService**

`src/app/core/services/auth.service.ts`:
```typescript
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
    // Restore from sessionStorage on app start (memory-first, sessionStorage fallback)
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
```

- [ ] **Step 3: Commit**

```bash
git add src/app/core/services/auth.service.ts
git commit -m "feat(frontend): add AuthService with Signal-based state"
```

---

### Task 4: HTTP Interceptor + Guards

**Files:**
- Create: `sportshub-frontend/src/app/core/interceptors/auth.interceptor.ts`
- Create: `sportshub-frontend/src/app/core/guards/auth.guard.ts`
- Create: `sportshub-frontend/src/app/core/guards/role.guard.ts`

- [ ] **Step 1: Create directories**

```bash
mkdir -p sportshub-frontend/src/app/core/interceptors
mkdir -p sportshub-frontend/src/app/core/guards
```

- [ ] **Step 2: Write auth interceptor**

`src/app/core/interceptors/auth.interceptor.ts`:
```typescript
import { HttpInterceptorFn, HttpRequest, HttpHandlerFn, HttpErrorResponse } from '@angular/common/http';
import { inject } from '@angular/core';
import { throwError, BehaviorSubject, Observable } from 'rxjs';
import { catchError, switchMap, filter, take } from 'rxjs/operators';
import { AuthService } from '../services/auth.service';

let isRefreshing = false;
const refreshSubject = new BehaviorSubject<string | null>(null);

export const authInterceptor: HttpInterceptorFn = (req, next) => {
  const auth = inject(AuthService);
  const token = auth.getAccessToken();

  const authReq = token ? addToken(req, token) : req;

  return next(authReq).pipe(
    catchError((err: HttpErrorResponse) => {
      if (err.status === 401 && !req.url.includes('/auth/')) {
        return handle401(req, next, auth);
      }
      return throwError(() => err);
    })
  );
};

function addToken(req: HttpRequest<unknown>, token: string): HttpRequest<unknown> {
  return req.clone({ setHeaders: { Authorization: `Bearer ${token}` } });
}

function handle401(
  req: HttpRequest<unknown>,
  next: HttpHandlerFn,
  auth: AuthService
): Observable<any> {
  if (isRefreshing) {
    return refreshSubject.pipe(
      filter(t => t !== null),
      take(1),
      switchMap(t => next(addToken(req, t!)))
    );
  }

  isRefreshing = true;
  refreshSubject.next(null);

  return auth.refresh().pipe(
    switchMap(tokens => {
      isRefreshing = false;
      refreshSubject.next(tokens.access_token);
      return next(addToken(req, tokens.access_token));
    }),
    catchError(err => {
      isRefreshing = false;
      auth.logout();
      return throwError(() => err);
    })
  );
}
```

- [ ] **Step 3: Write guards**

`src/app/core/guards/auth.guard.ts`:
```typescript
import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { AuthService } from '../services/auth.service';

export const authGuard: CanActivateFn = () => {
  const auth = inject(AuthService);
  const router = inject(Router);
  if (auth.isLoggedIn() && !auth.isTokenExpired()) {
    return true;
  }
  return router.createUrlTree(['/login']);
};
```

`src/app/core/guards/role.guard.ts`:
```typescript
import { inject } from '@angular/core';
import { CanActivateFn, ActivatedRouteSnapshot, Router } from '@angular/router';
import { AuthService } from '../services/auth.service';

export const roleGuard: CanActivateFn = (route: ActivatedRouteSnapshot) => {
  const auth = inject(AuthService);
  const router = inject(Router);
  const required: string[] = route.data['roles'] ?? [];
  if (required.some(r => auth.hasRole(r))) {
    return true;
  }
  return router.createUrlTree(['/dashboard']);
};
```

- [ ] **Step 4: Commit**

```bash
git add src/app/core/interceptors/ src/app/core/guards/
git commit -m "feat(frontend): add auth interceptor with refresh retry and route guards"
```

---

### Task 5: App Config + Routes + Shell

**Files:**
- Modify: `sportshub-frontend/src/app/app.config.ts`
- Modify: `sportshub-frontend/src/app/app.routes.ts`
- Create: `sportshub-frontend/src/app/app.component.ts`
- Create: `sportshub-frontend/src/app/app.component.html`
- Create: `sportshub-frontend/src/app/shared/navbar/navbar.component.ts`
- Create: `sportshub-frontend/src/app/shared/navbar/navbar.component.html`

- [ ] **Step 1: Write app.config.ts**

`src/app/app.config.ts`:
```typescript
import { ApplicationConfig } from '@angular/core';
import { provideRouter } from '@angular/router';
import { provideAnimationsAsync } from '@angular/platform-browser/animations/async';
import { provideHttpClient, withInterceptors } from '@angular/common/http';
import { routes } from './app.routes';
import { authInterceptor } from './core/interceptors/auth.interceptor';

export const appConfig: ApplicationConfig = {
  providers: [
    provideRouter(routes),
    provideAnimationsAsync(),
    provideHttpClient(withInterceptors([authInterceptor])),
  ],
};
```

- [ ] **Step 2: Write app.routes.ts**

`src/app/app.routes.ts`:
```typescript
import { Routes } from '@angular/router';
import { authGuard } from './core/guards/auth.guard';
import { roleGuard } from './core/guards/role.guard';

export const routes: Routes = [
  { path: '', redirectTo: 'dashboard', pathMatch: 'full' },
  {
    path: 'login',
    loadComponent: () => import('./features/auth/login/login.component').then(m => m.LoginComponent),
  },
  {
    path: 'register',
    loadComponent: () => import('./features/auth/register/register.component').then(m => m.RegisterComponent),
  },
  {
    path: 'dashboard',
    canActivate: [authGuard],
    loadComponent: () => import('./features/dashboard/dashboard.component').then(m => m.DashboardComponent),
  },
  {
    path: 'teams',
    canActivate: [authGuard],
    children: [
      { path: '', loadComponent: () => import('./features/teams/team-list/team-list.component').then(m => m.TeamListComponent) },
      { path: 'create', loadComponent: () => import('./features/teams/team-create/team-create.component').then(m => m.TeamCreateComponent) },
      { path: ':id', loadComponent: () => import('./features/teams/team-detail/team-detail.component').then(m => m.TeamDetailComponent) },
    ],
  },
  {
    path: 'venues',
    children: [
      { path: '', loadComponent: () => import('./features/venues/venue-list/venue-list.component').then(m => m.VenueListComponent) },
      { path: ':id', loadComponent: () => import('./features/venues/venue-detail/venue-detail.component').then(m => m.VenueDetailComponent) },
    ],
  },
  {
    path: 'matches',
    children: [
      { path: '', loadComponent: () => import('./features/matches/match-list/match-list.component').then(m => m.MatchListComponent) },
      { path: 'matchmaking', canActivate: [authGuard], loadComponent: () => import('./features/matches/matchmaking/matchmaking.component').then(m => m.MatchmakingComponent) },
      { path: ':id', loadComponent: () => import('./features/matches/match-detail/match-detail.component').then(m => m.MatchDetailComponent) },
    ],
  },
  {
    path: 'bookings',
    canActivate: [authGuard],
    loadComponent: () => import('./features/bookings/my-bookings/my-bookings.component').then(m => m.MyBookingsComponent),
  },
  {
    path: 'profile',
    canActivate: [authGuard],
    loadComponent: () => import('./features/profile/profile.component').then(m => m.ProfileComponent),
  },
  { path: '**', redirectTo: 'dashboard' },
];
```

- [ ] **Step 3: Write Navbar component**

Create `src/app/shared/navbar/`:
```bash
mkdir -p sportshub-frontend/src/app/shared/navbar
```

`src/app/shared/navbar/navbar.component.ts`:
```typescript
import { Component, inject } from '@angular/core';
import { Router, RouterLink } from '@angular/router';
import { MatToolbarModule } from '@angular/material/toolbar';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatMenuModule } from '@angular/material/menu';
import { AuthService } from '../../core/services/auth.service';

@Component({
  selector: 'app-navbar',
  standalone: true,
  imports: [RouterLink, MatToolbarModule, MatButtonModule, MatIconModule, MatMenuModule],
  templateUrl: './navbar.component.html',
})
export class NavbarComponent {
  auth = inject(AuthService);
  router = inject(Router);

  logout(): void {
    this.auth.logout();
  }
}
```

`src/app/shared/navbar/navbar.component.html`:
```html
<mat-toolbar color="primary">
  <a mat-button routerLink="/dashboard">
    <mat-icon>sports_soccer</mat-icon>
    SportsHub
  </a>
  <span class="spacer"></span>

  @if (auth.isLoggedIn()) {
    <a mat-button routerLink="/teams">Teams</a>
    <a mat-button routerLink="/venues">Venues</a>
    <a mat-button routerLink="/matches">Matches</a>
    <a mat-button routerLink="/bookings">Bookings</a>
    <a mat-button routerLink="/matches/matchmaking">Find Match</a>

    <button mat-icon-button [matMenuTriggerFor]="userMenu">
      <mat-icon>account_circle</mat-icon>
    </button>
    <mat-menu #userMenu>
      <a mat-menu-item routerLink="/profile">Profile</a>
      <button mat-menu-item (click)="logout()">Logout</button>
    </mat-menu>
  } @else {
    <a mat-button routerLink="/login">Login</a>
    <a mat-button routerLink="/register">Register</a>
  }
</mat-toolbar>
```

- [ ] **Step 4: Write App component**

`src/app/app.component.ts`:
```typescript
import { Component, OnInit, inject } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { NavbarComponent } from './shared/navbar/navbar.component';
import { AuthService } from './core/services/auth.service';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [RouterOutlet, NavbarComponent],
  templateUrl: './app.component.html',
})
export class AppComponent implements OnInit {
  private auth = inject(AuthService);

  ngOnInit(): void {
    if (this.auth.isLoggedIn()) {
      this.auth.loadCurrentUser().subscribe();
    }
  }
}
```

`src/app/app.component.html`:
```html
<app-navbar />
<main class="page-container">
  <router-outlet />
</main>
```

- [ ] **Step 5: Verify compile**

```bash
cd sportshub-frontend && npx ng build --configuration=development 2>&1 | tail -20
```
Expected: `Build at: ... - Hash: ...` with no errors.

- [ ] **Step 6: Commit**

```bash
git add src/app/app.config.ts src/app/app.routes.ts src/app/app.component.ts src/app/app.component.html src/app/shared/
git commit -m "feat(frontend): app shell, routing, and navbar"
```

---

### Task 6: Feature Services

**Files:**
- Create: `sportshub-frontend/src/app/core/services/user.service.ts`
- Create: `sportshub-frontend/src/app/core/services/team.service.ts`
- Create: `sportshub-frontend/src/app/core/services/venue.service.ts`
- Create: `sportshub-frontend/src/app/core/services/match.service.ts`
- Create: `sportshub-frontend/src/app/core/services/booking.service.ts`

- [ ] **Step 1: Write UserService**

`src/app/core/services/user.service.ts`:
```typescript
import { Injectable, inject } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../../environments/environment';
import { User, UpdateUserRequest, ChangePasswordRequest } from '../models/user.models';
import { PageResponse } from '../models/page.models';

@Injectable({ providedIn: 'root' })
export class UserService {
  private http = inject(HttpClient);
  private api = environment.apiUrl;

  list(page = 1, perPage = 20, search = ''): Observable<PageResponse<User>> {
    let params = new HttpParams().set('page', page).set('per_page', perPage);
    if (search) params = params.set('search', search);
    return this.http.get<PageResponse<User>>(`${this.api}/users`, { params });
  }

  get(id: string): Observable<User> {
    return this.http.get<User>(`${this.api}/users/${id}`);
  }

  update(id: string, body: UpdateUserRequest): Observable<User> {
    return this.http.patch<User>(`${this.api}/users/${id}`, body);
  }

  changePassword(id: string, body: ChangePasswordRequest): Observable<void> {
    return this.http.post<void>(`${this.api}/users/${id}/change-password`, body);
  }

  delete(id: string): Observable<void> {
    return this.http.delete<void>(`${this.api}/users/${id}`);
  }
}
```

- [ ] **Step 2: Write TeamService**

`src/app/core/services/team.service.ts`:
```typescript
import { Injectable, inject } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../../environments/environment';
import { Team, CreateTeamRequest, JoinRequest, TeamMember } from '../models/team.models';
import { PageResponse } from '../models/page.models';

@Injectable({ providedIn: 'root' })
export class TeamService {
  private http = inject(HttpClient);
  private api = environment.apiUrl;

  list(sportId?: number, search = '', page = 1): Observable<PageResponse<Team>> {
    let params = new HttpParams().set('page', page).set('per_page', 20);
    if (sportId) params = params.set('sport_id', sportId);
    if (search) params = params.set('search', search);
    return this.http.get<PageResponse<Team>>(`${this.api}/teams`, { params });
  }

  get(id: string): Observable<Team & { members: TeamMember[] }> {
    return this.http.get<Team & { members: TeamMember[] }>(`${this.api}/teams/${id}`);
  }

  create(body: CreateTeamRequest): Observable<Team> {
    return this.http.post<Team>(`${this.api}/teams`, body);
  }

  update(id: string, body: Partial<CreateTeamRequest>): Observable<Team> {
    return this.http.patch<Team>(`${this.api}/teams/${id}`, body);
  }

  delete(id: string): Observable<void> {
    return this.http.delete<void>(`${this.api}/teams/${id}`);
  }

  requestJoin(teamId: string, message?: string): Observable<JoinRequest> {
    return this.http.post<JoinRequest>(`${this.api}/teams/${teamId}/join-requests`, { message });
  }

  listJoinRequests(teamId: string): Observable<{ items: JoinRequest[] }> {
    return this.http.get<{ items: JoinRequest[] }>(`${this.api}/teams/${teamId}/join-requests`);
  }

  approveRequest(teamId: string, reqId: string): Observable<void> {
    return this.http.post<void>(`${this.api}/teams/${teamId}/join-requests/${reqId}/approve`, {});
  }

  rejectRequest(teamId: string, reqId: string): Observable<void> {
    return this.http.post<void>(`${this.api}/teams/${teamId}/join-requests/${reqId}/reject`, {});
  }

  leaveTeam(teamId: string, userId: string): Observable<void> {
    return this.http.delete<void>(`${this.api}/teams/${teamId}/members/${userId}`);
  }
}
```

- [ ] **Step 3: Write VenueService**

`src/app/core/services/venue.service.ts`:
```typescript
import { Injectable, inject } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../../environments/environment';
import { Venue, Field, CreateVenueRequest } from '../models/venue.models';
import { PageResponse } from '../models/page.models';

@Injectable({ providedIn: 'root' })
export class VenueService {
  private http = inject(HttpClient);
  private api = environment.apiUrl;

  list(params?: { lat?: number; lng?: number; radius_km?: number; sport_id?: number }): Observable<PageResponse<Venue>> {
    let p = new HttpParams();
    if (params?.lat) p = p.set('lat', params.lat);
    if (params?.lng) p = p.set('lng', params.lng);
    if (params?.radius_km) p = p.set('radius_km', params.radius_km);
    if (params?.sport_id) p = p.set('sport_id', params.sport_id);
    return this.http.get<PageResponse<Venue>>(`${this.api}/venues`, { params: p });
  }

  get(id: string): Observable<Venue> {
    return this.http.get<Venue>(`${this.api}/venues/${id}`);
  }

  create(body: CreateVenueRequest): Observable<Venue> {
    return this.http.post<Venue>(`${this.api}/venues`, body);
  }

  getFields(venueId: string): Observable<{ items: Field[] }> {
    return this.http.get<{ items: Field[] }>(`${this.api}/venues/${venueId}/fields`);
  }
}
```

- [ ] **Step 4: Write MatchService + BookingService**

`src/app/core/services/match.service.ts`:
```typescript
import { Injectable, inject } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../../environments/environment';
import { Match, CreateMatchRequest, MatchParticipant } from '../models/match.models';
import { PageResponse } from '../models/page.models';

@Injectable({ providedIn: 'root' })
export class MatchService {
  private http = inject(HttpClient);
  private api = environment.apiUrl;

  list(sportId?: number, status?: string, page = 1): Observable<PageResponse<Match>> {
    let params = new HttpParams().set('page', page).set('per_page', 20);
    if (sportId) params = params.set('sport_id', sportId);
    if (status) params = params.set('status', status);
    return this.http.get<PageResponse<Match>>(`${this.api}/matches`, { params });
  }

  get(id: string): Observable<Match & { participants: MatchParticipant[] }> {
    return this.http.get<Match & { participants: MatchParticipant[] }>(`${this.api}/matches/${id}`);
  }

  create(body: CreateMatchRequest): Observable<Match> {
    return this.http.post<Match>(`${this.api}/matches`, body);
  }

  join(id: string): Observable<void> {
    return this.http.post<void>(`${this.api}/matches/${id}/join`, {});
  }

  leave(id: string): Observable<void> {
    return this.http.post<void>(`${this.api}/matches/${id}/leave`, {});
  }

  matchmaking(params: { sport_id?: number; max_distance_km?: number }): Observable<{ items: Match[] }> {
    let p = new HttpParams();
    if (params.sport_id) p = p.set('sport_id', params.sport_id);
    if (params.max_distance_km) p = p.set('max_distance_km', params.max_distance_km);
    return this.http.get<{ items: Match[] }>(`${this.api}/matches/matchmaking`, { params: p });
  }
}
```

`src/app/core/services/booking.service.ts`:
```typescript
import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../../environments/environment';
import { Booking, CreateBookingRequest } from '../models/booking.models';
import { PageResponse } from '../models/page.models';

@Injectable({ providedIn: 'root' })
export class BookingService {
  private http = inject(HttpClient);
  private api = environment.apiUrl;

  myBookings(): Observable<PageResponse<Booking>> {
    return this.http.get<PageResponse<Booking>>(`${this.api}/bookings/me`);
  }

  create(body: CreateBookingRequest): Observable<Booking> {
    return this.http.post<Booking>(`${this.api}/bookings`, body);
  }

  cancel(id: string): Observable<void> {
    return this.http.post<void>(`${this.api}/bookings/${id}/cancel`, {});
  }
}
```

- [ ] **Step 5: Commit**

```bash
git add src/app/core/services/
git commit -m "feat(frontend): add feature services (user, team, venue, match, booking)"
```

---

### Task 7: Auth Feature (Login + Register Pages)

**Files:**
- Create: `sportshub-frontend/src/app/features/auth/login/login.component.ts`
- Create: `sportshub-frontend/src/app/features/auth/login/login.component.html`
- Create: `sportshub-frontend/src/app/features/auth/register/register.component.ts`
- Create: `sportshub-frontend/src/app/features/auth/register/register.component.html`

- [ ] **Step 1: Create directory structure**

```bash
mkdir -p sportshub-frontend/src/app/features/auth/login
mkdir -p sportshub-frontend/src/app/features/auth/register
```

- [ ] **Step 2: Write LoginComponent**

`src/app/features/auth/login/login.component.ts`:
```typescript
import { Component, inject } from '@angular/core';
import { FormBuilder, Validators, ReactiveFormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatButtonModule } from '@angular/material/button';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { HttpErrorResponse } from '@angular/common/http';
import { AuthService } from '../../../core/services/auth.service';
import { signal } from '@angular/core';

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [ReactiveFormsModule, RouterLink, MatCardModule, MatFormFieldModule, MatInputModule, MatButtonModule, MatProgressSpinnerModule],
  templateUrl: './login.component.html',
})
export class LoginComponent {
  private auth = inject(AuthService);
  private router = inject(Router);
  private fb = inject(FormBuilder);

  loading = signal(false);
  serverError = signal('');

  form = this.fb.group({
    email: ['', [Validators.required, Validators.email]],
    password: ['', Validators.required],
  });

  submit(): void {
    if (this.form.invalid || this.loading()) return;
    this.loading.set(true);
    this.serverError.set('');

    this.auth.login(this.form.value as any).subscribe({
      next: () => {
        this.auth.loadCurrentUser().subscribe();
        this.router.navigate(['/dashboard']);
      },
      error: (err: HttpErrorResponse) => {
        this.loading.set(false);
        this.serverError.set(err.error?.error?.message ?? 'Login failed');
      },
    });
  }
}
```

`src/app/features/auth/login/login.component.html`:
```html
<div style="display:flex;justify-content:center;margin-top:80px">
  <mat-card style="width:400px">
    <mat-card-header>
      <mat-card-title>Sign In</mat-card-title>
    </mat-card-header>
    <mat-card-content>
      <form [formGroup]="form" (ngSubmit)="submit()" style="display:flex;flex-direction:column;gap:12px;margin-top:16px">
        <mat-form-field>
          <mat-label>Email</mat-label>
          <input matInput formControlName="email" type="email" autocomplete="email">
          @if (form.get('email')?.hasError('email')) {
            <mat-error>Valid email required</mat-error>
          }
        </mat-form-field>

        <mat-form-field>
          <mat-label>Password</mat-label>
          <input matInput formControlName="password" type="password" autocomplete="current-password">
        </mat-form-field>

        @if (serverError()) {
          <p class="mat-error-msg">{{ serverError() }}</p>
        }

        <button mat-raised-button color="primary" type="submit" [disabled]="loading()">
          @if (loading()) { <mat-spinner diameter="20" /> } @else { Sign In }
        </button>
      </form>
    </mat-card-content>
    <mat-card-actions>
      <a mat-button routerLink="/register">No account? Register</a>
    </mat-card-actions>
  </mat-card>
</div>
```

- [ ] **Step 3: Write RegisterComponent**

`src/app/features/auth/register/register.component.ts`:
```typescript
import { Component, inject, signal } from '@angular/core';
import { FormBuilder, Validators, ReactiveFormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatButtonModule } from '@angular/material/button';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { HttpErrorResponse } from '@angular/common/http';
import { AuthService } from '../../../core/services/auth.service';

@Component({
  selector: 'app-register',
  standalone: true,
  imports: [ReactiveFormsModule, RouterLink, MatCardModule, MatFormFieldModule, MatInputModule, MatButtonModule, MatProgressSpinnerModule],
  templateUrl: './register.component.html',
})
export class RegisterComponent {
  private auth = inject(AuthService);
  private router = inject(Router);
  private fb = inject(FormBuilder);

  loading = signal(false);
  serverError = signal('');

  form = this.fb.group({
    full_name: ['', [Validators.required, Validators.minLength(2)]],
    email: ['', [Validators.required, Validators.email]],
    password: ['', [Validators.required, Validators.minLength(8)]],
    phone: [''],
  });

  submit(): void {
    if (this.form.invalid || this.loading()) return;
    this.loading.set(true);
    this.serverError.set('');

    const body: any = { ...this.form.value };
    if (!body.phone) delete body.phone;

    this.auth.register(body).subscribe({
      next: () => this.router.navigate(['/login']),
      error: (err: HttpErrorResponse) => {
        this.loading.set(false);
        const details = err.error?.error?.details ?? {};
        Object.keys(details).forEach(field => {
          this.form.get(field)?.setErrors({ server: details[field][0] });
        });
        this.serverError.set(err.error?.error?.message ?? 'Registration failed');
      },
    });
  }
}
```

`src/app/features/auth/register/register.component.html`:
```html
<div style="display:flex;justify-content:center;margin-top:60px">
  <mat-card style="width:420px">
    <mat-card-header>
      <mat-card-title>Create Account</mat-card-title>
    </mat-card-header>
    <mat-card-content>
      <form [formGroup]="form" (ngSubmit)="submit()" style="display:flex;flex-direction:column;gap:12px;margin-top:16px">
        <mat-form-field>
          <mat-label>Full Name</mat-label>
          <input matInput formControlName="full_name">
          @if (form.get('full_name')?.errors?.['server']) {
            <mat-error>{{ form.get('full_name')?.errors?.['server'] }}</mat-error>
          }
        </mat-form-field>

        <mat-form-field>
          <mat-label>Email</mat-label>
          <input matInput formControlName="email" type="email">
          @if (form.get('email')?.errors?.['server']) {
            <mat-error>{{ form.get('email')?.errors?.['server'] }}</mat-error>
          }
        </mat-form-field>

        <mat-form-field>
          <mat-label>Password (min 8 chars)</mat-label>
          <input matInput formControlName="password" type="password">
        </mat-form-field>

        <mat-form-field>
          <mat-label>Phone (optional)</mat-label>
          <input matInput formControlName="phone">
        </mat-form-field>

        @if (serverError()) {
          <p class="mat-error-msg">{{ serverError() }}</p>
        }

        <button mat-raised-button color="primary" type="submit" [disabled]="loading()">
          @if (loading()) { <mat-spinner diameter="20" /> } @else { Register }
        </button>
      </form>
    </mat-card-content>
    <mat-card-actions>
      <a mat-button routerLink="/login">Already have an account? Sign In</a>
    </mat-card-actions>
  </mat-card>
</div>
```

- [ ] **Step 4: Verify build**

```bash
cd sportshub-frontend && npx ng build --configuration=development 2>&1 | grep -E "Error|error|✔"
```
Expected: `✔ Browser application bundle generation complete.` with no errors.

- [ ] **Step 5: Commit**

```bash
git add src/app/features/auth/
git commit -m "feat(frontend): login and register pages"
```

---

### Task 8: Dashboard Component

**Files:**
- Create: `sportshub-frontend/src/app/features/dashboard/dashboard.component.ts`
- Create: `sportshub-frontend/src/app/features/dashboard/dashboard.component.html`

- [ ] **Step 1: Create directory**

```bash
mkdir -p sportshub-frontend/src/app/features/dashboard
```

- [ ] **Step 2: Write DashboardComponent**

`src/app/features/dashboard/dashboard.component.ts`:
```typescript
import { Component, inject, OnInit, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { DatePipe, TitleCasePipe } from '@angular/common';
import { AuthService } from '../../core/services/auth.service';
import { MatchService } from '../../core/services/match.service';
import { BookingService } from '../../core/services/booking.service';
import { Match } from '../../core/models/match.models';
import { Booking } from '../../core/models/booking.models';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [RouterLink, MatCardModule, MatButtonModule, MatIconModule, DatePipe, TitleCasePipe],
  templateUrl: './dashboard.component.html',
})
export class DashboardComponent implements OnInit {
  auth = inject(AuthService);
  private matchService = inject(MatchService);
  private bookingService = inject(BookingService);

  upcomingMatches = signal<Match[]>([]);
  myBookings = signal<Booking[]>([]);

  ngOnInit(): void {
    this.matchService.list(undefined, 'scheduled').subscribe(r => this.upcomingMatches.set(r.items.slice(0, 5)));
    this.bookingService.myBookings().subscribe(r => this.myBookings.set(r.items.slice(0, 3)));
  }
}
```

`src/app/features/dashboard/dashboard.component.html`:
```html
<h1>Welcome, {{ auth.currentUser()?.full_name ?? 'Athlete' }}</h1>

<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:16px;margin-top:24px">

  <mat-card>
    <mat-card-header>
      <mat-icon mat-card-avatar>sports_soccer</mat-icon>
      <mat-card-title>Upcoming Matches</mat-card-title>
    </mat-card-header>
    <mat-card-content>
      @if (upcomingMatches().length === 0) {
        <p>No upcoming matches.</p>
      }
      @for (m of upcomingMatches(); track m.id) {
        <p>
          <a [routerLink]="['/matches', m.id]">{{ m.match_type | titlecase }} · {{ m.scheduled_at | date:'short' }}</a>
        </p>
      }
    </mat-card-content>
    <mat-card-actions>
      <a mat-button routerLink="/matches">All Matches</a>
      <a mat-button color="primary" routerLink="/matches/matchmaking">Find Match</a>
    </mat-card-actions>
  </mat-card>

  <mat-card>
    <mat-card-header>
      <mat-icon mat-card-avatar>event</mat-icon>
      <mat-card-title>My Bookings</mat-card-title>
    </mat-card-header>
    <mat-card-content>
      @if (myBookings().length === 0) {
        <p>No bookings yet.</p>
      }
      @for (b of myBookings(); track b.id) {
        <p>{{ b.start_at | date:'short' }} · {{ b.status | titlecase }}</p>
      }
    </mat-card-content>
    <mat-card-actions>
      <a mat-button routerLink="/bookings">All Bookings</a>
    </mat-card-actions>
  </mat-card>

  <mat-card>
    <mat-card-header>
      <mat-icon mat-card-avatar>group</mat-icon>
      <mat-card-title>Teams</mat-card-title>
    </mat-card-header>
    <mat-card-content>
      <p>Browse teams or create your own.</p>
    </mat-card-content>
    <mat-card-actions>
      <a mat-button routerLink="/teams">Browse Teams</a>
      <a mat-button color="primary" routerLink="/teams/create">Create Team</a>
    </mat-card-actions>
  </mat-card>

  <mat-card>
    <mat-card-header>
      <mat-icon mat-card-avatar>place</mat-icon>
      <mat-card-title>Venues</mat-card-title>
    </mat-card-header>
    <mat-card-content>
      <p>Find venues near you and book a field.</p>
    </mat-card-content>
    <mat-card-actions>
      <a mat-button routerLink="/venues">Browse Venues</a>
    </mat-card-actions>
  </mat-card>

</div>
```

- [ ] **Step 3: Commit**

```bash
git add src/app/features/dashboard/
git commit -m "feat(frontend): dashboard with upcoming matches and bookings"
```

---

### Task 9: Teams Feature

**Files:**
- Create: `sportshub-frontend/src/app/features/teams/team-list/team-list.component.ts + .html`
- Create: `sportshub-frontend/src/app/features/teams/team-create/team-create.component.ts + .html`
- Create: `sportshub-frontend/src/app/features/teams/team-detail/team-detail.component.ts + .html`

- [ ] **Step 1: Create directories**

```bash
mkdir -p sportshub-frontend/src/app/features/teams/team-list
mkdir -p sportshub-frontend/src/app/features/teams/team-create
mkdir -p sportshub-frontend/src/app/features/teams/team-detail
```

- [ ] **Step 2: Write TeamListComponent**

`src/app/features/teams/team-list/team-list.component.ts`:
```typescript
import { Component, inject, OnInit, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatInputModule } from '@angular/material/input';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatPaginatorModule, PageEvent } from '@angular/material/paginator';
import { TeamService } from '../../../core/services/team.service';
import { Team } from '../../../core/models/team.models';
import { AuthService } from '../../../core/services/auth.service';

@Component({
  selector: 'app-team-list',
  standalone: true,
  imports: [RouterLink, FormsModule, MatCardModule, MatButtonModule, MatInputModule, MatFormFieldModule, MatPaginatorModule],
  templateUrl: './team-list.component.html',
})
export class TeamListComponent implements OnInit {
  private teamService = inject(TeamService);
  auth = inject(AuthService);

  teams = signal<Team[]>([]);
  total = signal(0);
  page = signal(1);
  search = '';

  ngOnInit(): void { this.load(); }

  load(): void {
    this.teamService.list(undefined, this.search, this.page()).subscribe(r => {
      this.teams.set(r.items);
      this.total.set(r.total);
    });
  }

  onPage(e: PageEvent): void {
    this.page.set(e.pageIndex + 1);
    this.load();
  }
}
```

`src/app/features/teams/team-list/team-list.component.html`:
```html
<div style="display:flex;align-items:center;gap:16px;margin-bottom:24px">
  <h2 style="margin:0">Teams</h2>
  <span class="spacer"></span>
  <mat-form-field appearance="outline" style="margin-bottom:-1.25em">
    <mat-label>Search</mat-label>
    <input matInput [(ngModel)]="search" (ngModelChange)="load()">
  </mat-form-field>
  @if (auth.isLoggedIn()) {
    <a mat-raised-button color="primary" routerLink="/teams/create">+ Create Team</a>
  }
</div>

<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px">
  @for (t of teams(); track t.id) {
    <mat-card>
      <mat-card-header>
        <mat-card-title>{{ t.name }}</mat-card-title>
        <mat-card-subtitle>Skill: {{ t.skill_level ?? 'Open' }}</mat-card-subtitle>
      </mat-card-header>
      <mat-card-content>
        <p>{{ t.description ?? 'No description.' }}</p>
      </mat-card-content>
      <mat-card-actions>
        <a mat-button [routerLink]="['/teams', t.id]">View</a>
      </mat-card-actions>
    </mat-card>
  }
</div>

<mat-paginator [length]="total()" [pageSize]="20" (page)="onPage($event)" />
```

- [ ] **Step 3: Write TeamCreateComponent**

`src/app/features/teams/team-create/team-create.component.ts`:
```typescript
import { Component, inject, signal } from '@angular/core';
import { FormBuilder, Validators, ReactiveFormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatButtonModule } from '@angular/material/button';
import { TeamService } from '../../../core/services/team.service';

@Component({
  selector: 'app-team-create',
  standalone: true,
  imports: [ReactiveFormsModule, MatCardModule, MatFormFieldModule, MatInputModule, MatButtonModule],
  templateUrl: './team-create.component.html',
})
export class TeamCreateComponent {
  private teamService = inject(TeamService);
  private router = inject(Router);
  private fb = inject(FormBuilder);
  error = signal('');

  form = this.fb.group({
    name: ['', [Validators.required, Validators.minLength(2)]],
    sport_id: [1, Validators.required],
    skill_level: [null as number | null],
    description: [''],
  });

  submit(): void {
    if (this.form.invalid) return;
    const body: any = { ...this.form.value };
    if (!body.skill_level) delete body.skill_level;
    if (!body.description) delete body.description;
    this.teamService.create(body).subscribe({
      next: t => this.router.navigate(['/teams', t.id]),
      error: err => this.error.set(err.error?.error?.message ?? 'Failed'),
    });
  }
}
```

`src/app/features/teams/team-create/team-create.component.html`:
```html
<mat-card style="max-width:500px;margin:0 auto">
  <mat-card-header><mat-card-title>Create Team</mat-card-title></mat-card-header>
  <mat-card-content>
    <form [formGroup]="form" (ngSubmit)="submit()" style="display:flex;flex-direction:column;gap:12px;margin-top:16px">
      <mat-form-field>
        <mat-label>Team Name</mat-label>
        <input matInput formControlName="name">
      </mat-form-field>
      <mat-form-field>
        <mat-label>Sport ID</mat-label>
        <input matInput formControlName="sport_id" type="number">
      </mat-form-field>
      <mat-form-field>
        <mat-label>Skill Level (1-10, optional)</mat-label>
        <input matInput formControlName="skill_level" type="number">
      </mat-form-field>
      <mat-form-field>
        <mat-label>Description</mat-label>
        <textarea matInput formControlName="description" rows="3"></textarea>
      </mat-form-field>
      @if (error()) { <p class="mat-error-msg">{{ error() }}</p> }
      <button mat-raised-button color="primary" type="submit">Create</button>
    </form>
  </mat-card-content>
</mat-card>
```

- [ ] **Step 4: Write TeamDetailComponent**

`src/app/features/teams/team-detail/team-detail.component.ts`:
```typescript
import { Component, inject, OnInit, signal } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatListModule } from '@angular/material/list';
import { MatDividerModule } from '@angular/material/divider';
import { TeamService } from '../../../core/services/team.service';
import { AuthService } from '../../../core/services/auth.service';
import { Team, TeamMember, JoinRequest } from '../../../core/models/team.models';
import { DatePipe } from '@angular/common';

@Component({
  selector: 'app-team-detail',
  standalone: true,
  imports: [MatCardModule, MatButtonModule, MatListModule, MatDividerModule, DatePipe],
  templateUrl: './team-detail.component.html',
})
export class TeamDetailComponent implements OnInit {
  private teamService = inject(TeamService);
  private route = inject(ActivatedRoute);
  auth = inject(AuthService);

  team = signal<(Team & { members: TeamMember[] }) | null>(null);
  joinRequests = signal<JoinRequest[]>([]);
  joinError = signal('');
  isCaptain = signal(false);

  ngOnInit(): void {
    const id = this.route.snapshot.paramMap.get('id')!;
    this.teamService.get(id).subscribe(t => {
      this.team.set(t);
      this.isCaptain.set(t.captain_id === this.auth.currentUser()?.id);
      if (this.isCaptain()) {
        this.teamService.listJoinRequests(id).subscribe(r => this.joinRequests.set(r.items));
      }
    });
  }

  requestJoin(): void {
    const id = this.team()!.id;
    this.teamService.requestJoin(id).subscribe({
      next: () => this.joinError.set('Request sent!'),
      error: err => this.joinError.set(err.error?.error?.message ?? 'Failed'),
    });
  }

  approve(reqId: string): void {
    this.teamService.approveRequest(this.team()!.id, reqId).subscribe(() => {
      this.joinRequests.update(reqs => reqs.filter(r => r.id !== reqId));
    });
  }

  reject(reqId: string): void {
    this.teamService.rejectRequest(this.team()!.id, reqId).subscribe(() => {
      this.joinRequests.update(reqs => reqs.filter(r => r.id !== reqId));
    });
  }
}
```

`src/app/features/teams/team-detail/team-detail.component.html`:
```html
@if (team()) {
  <mat-card>
    <mat-card-header>
      <mat-card-title>{{ team()!.name }}</mat-card-title>
      <mat-card-subtitle>Skill: {{ team()!.skill_level ?? 'Open' }}</mat-card-subtitle>
    </mat-card-header>
    <mat-card-content>
      <p>{{ team()!.description }}</p>
      <mat-divider />
      <h3>Members</h3>
      <mat-list>
        @for (m of team()!.members; track m.user_id) {
          <mat-list-item>{{ m.full_name }} — {{ m.role_in_team }}</mat-list-item>
        }
      </mat-list>
    </mat-card-content>
    <mat-card-actions>
      @if (auth.isLoggedIn() && !isCaptain()) {
        <button mat-raised-button color="primary" (click)="requestJoin()">Request to Join</button>
      }
      @if (joinError()) { <span style="margin-left:8px">{{ joinError() }}</span> }
    </mat-card-actions>
  </mat-card>

  @if (isCaptain() && joinRequests().length > 0) {
    <mat-card style="margin-top:16px">
      <mat-card-header><mat-card-title>Join Requests</mat-card-title></mat-card-header>
      <mat-card-content>
        <mat-list>
          @for (r of joinRequests(); track r.id) {
            <mat-list-item>
              {{ r.user_id }}
              <button mat-button color="primary" (click)="approve(r.id)">Approve</button>
              <button mat-button color="warn" (click)="reject(r.id)">Reject</button>
            </mat-list-item>
          }
        </mat-list>
      </mat-card-content>
    </mat-card>
  }
}
```

- [ ] **Step 5: Commit**

```bash
git add src/app/features/teams/
git commit -m "feat(frontend): teams list, create, and detail pages"
```

---

### Task 10: Venues Feature

**Files:**
- Create: `sportshub-frontend/src/app/features/venues/venue-list/venue-list.component.ts + .html`
- Create: `sportshub-frontend/src/app/features/venues/venue-detail/venue-detail.component.ts + .html`

- [ ] **Step 1: Create directories**

```bash
mkdir -p sportshub-frontend/src/app/features/venues/venue-list
mkdir -p sportshub-frontend/src/app/features/venues/venue-detail
```

- [ ] **Step 2: Write VenueListComponent**

`src/app/features/venues/venue-list/venue-list.component.ts`:
```typescript
import { Component, inject, OnInit, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatPaginatorModule, PageEvent } from '@angular/material/paginator';
import { VenueService } from '../../../core/services/venue.service';
import { Venue } from '../../../core/models/venue.models';

@Component({
  selector: 'app-venue-list',
  standalone: true,
  imports: [RouterLink, MatCardModule, MatButtonModule, MatPaginatorModule],
  templateUrl: './venue-list.component.html',
})
export class VenueListComponent implements OnInit {
  private venueService = inject(VenueService);
  venues = signal<Venue[]>([]);
  total = signal(0);

  ngOnInit(): void {
    this.venueService.list().subscribe(r => {
      this.venues.set(r.items);
      this.total.set(r.total);
    });
  }
}
```

`src/app/features/venues/venue-list/venue-list.component.html`:
```html
<h2>Venues</h2>
<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:16px">
  @for (v of venues(); track v.id) {
    <mat-card>
      <mat-card-header>
        <mat-card-title>{{ v.name }}</mat-card-title>
        <mat-card-subtitle>{{ v.address }}</mat-card-subtitle>
      </mat-card-header>
      <mat-card-content>
        <p>{{ v.description ?? 'No description.' }}</p>
      </mat-card-content>
      <mat-card-actions>
        <a mat-button [routerLink]="['/venues', v.id]">View Fields</a>
      </mat-card-actions>
    </mat-card>
  }
</div>
```

- [ ] **Step 3: Write VenueDetailComponent**

`src/app/features/venues/venue-detail/venue-detail.component.ts`:
```typescript
import { Component, inject, OnInit, signal } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatListModule } from '@angular/material/list';
import { MatButtonModule } from '@angular/material/button';
import { MatDividerModule } from '@angular/material/divider';
import { VenueService } from '../../../core/services/venue.service';
import { Venue, Field } from '../../../core/models/venue.models';

@Component({
  selector: 'app-venue-detail',
  standalone: true,
  imports: [MatCardModule, MatListModule, MatButtonModule, MatDividerModule],
  templateUrl: './venue-detail.component.html',
})
export class VenueDetailComponent implements OnInit {
  private venueService = inject(VenueService);
  private route = inject(ActivatedRoute);

  venue = signal<Venue | null>(null);
  fields = signal<Field[]>([]);

  ngOnInit(): void {
    const id = this.route.snapshot.paramMap.get('id')!;
    this.venueService.get(id).subscribe(v => this.venue.set(v));
    this.venueService.getFields(id).subscribe(r => this.fields.set(r.items));
  }
}
```

`src/app/features/venues/venue-detail/venue-detail.component.html`:
```html
@if (venue()) {
  <mat-card>
    <mat-card-header>
      <mat-card-title>{{ venue()!.name }}</mat-card-title>
      <mat-card-subtitle>{{ venue()!.address }}</mat-card-subtitle>
    </mat-card-header>
    <mat-card-content>
      <p>{{ venue()!.description }}</p>
      <mat-divider />
      <h3>Fields</h3>
      <mat-list>
        @for (f of fields(); track f.id) {
          <mat-list-item>
            <span matListItemTitle>{{ f.name }}</span>
            <span matListItemLine>Capacity: {{ f.capacity }} · €{{ f.price_per_hour }}/hr · {{ f.surface_type ?? 'N/A' }}</span>
          </mat-list-item>
        }
      </mat-list>
    </mat-card-content>
  </mat-card>
}
```

- [ ] **Step 4: Commit**

```bash
git add src/app/features/venues/
git commit -m "feat(frontend): venues list and detail with fields"
```

---

### Task 11: Matches Feature

**Files:**
- Create: `sportshub-frontend/src/app/features/matches/match-list/match-list.component.ts + .html`
- Create: `sportshub-frontend/src/app/features/matches/match-detail/match-detail.component.ts + .html`
- Create: `sportshub-frontend/src/app/features/matches/matchmaking/matchmaking.component.ts + .html`

- [ ] **Step 1: Create directories**

```bash
mkdir -p sportshub-frontend/src/app/features/matches/match-list
mkdir -p sportshub-frontend/src/app/features/matches/match-detail
mkdir -p sportshub-frontend/src/app/features/matches/matchmaking
```

- [ ] **Step 2: Write MatchListComponent**

`src/app/features/matches/match-list/match-list.component.ts`:
```typescript
import { Component, inject, OnInit, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatChipsModule } from '@angular/material/chips';
import { MatPaginatorModule, PageEvent } from '@angular/material/paginator';
import { DatePipe, TitleCasePipe } from '@angular/common';
import { MatchService } from '../../../core/services/match.service';
import { Match } from '../../../core/models/match.models';
import { AuthService } from '../../../core/services/auth.service';

@Component({
  selector: 'app-match-list',
  standalone: true,
  imports: [RouterLink, MatCardModule, MatButtonModule, MatChipsModule, MatPaginatorModule, DatePipe, TitleCasePipe],
  templateUrl: './match-list.component.html',
})
export class MatchListComponent implements OnInit {
  private matchService = inject(MatchService);
  auth = inject(AuthService);
  matches = signal<Match[]>([]);
  total = signal(0);

  ngOnInit(): void {
    this.matchService.list(undefined, 'scheduled').subscribe(r => {
      this.matches.set(r.items);
      this.total.set(r.total);
    });
  }
}
```

`src/app/features/matches/match-list/match-list.component.html`:
```html
<div style="display:flex;align-items:center;margin-bottom:24px">
  <h2 style="margin:0">Matches</h2>
  <span class="spacer"></span>
  @if (auth.isLoggedIn()) {
    <a mat-raised-button color="primary" routerLink="/matches/matchmaking">Find My Match</a>
  }
</div>

<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px">
  @for (m of matches(); track m.id) {
    <mat-card>
      <mat-card-header>
        <mat-card-title>{{ m.match_type | titlecase }} Match</mat-card-title>
        <mat-card-subtitle>{{ m.scheduled_at | date:'medium' }}</mat-card-subtitle>
      </mat-card-header>
      <mat-card-content>
        <p>Players: {{ m.participant_count ?? 0 }} / {{ m.max_players }}</p>
        <p>Duration: {{ m.duration_minutes }} min</p>
      </mat-card-content>
      <mat-card-actions>
        <a mat-button [routerLink]="['/matches', m.id]">View</a>
      </mat-card-actions>
    </mat-card>
  }
</div>
```

- [ ] **Step 3: Write MatchDetailComponent**

`src/app/features/matches/match-detail/match-detail.component.ts`:
```typescript
import { Component, inject, OnInit, signal } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatListModule } from '@angular/material/list';
import { MatDividerModule } from '@angular/material/divider';
import { DatePipe, TitleCasePipe } from '@angular/common';
import { MatchService } from '../../../core/services/match.service';
import { AuthService } from '../../../core/services/auth.service';
import { Match, MatchParticipant } from '../../../core/models/match.models';

@Component({
  selector: 'app-match-detail',
  standalone: true,
  imports: [MatCardModule, MatButtonModule, MatListModule, MatDividerModule, DatePipe, TitleCasePipe],
  templateUrl: './match-detail.component.html',
})
export class MatchDetailComponent implements OnInit {
  private matchService = inject(MatchService);
  private route = inject(ActivatedRoute);
  auth = inject(AuthService);

  match = signal<(Match & { participants: MatchParticipant[] }) | null>(null);
  isParticipant = signal(false);
  actionError = signal('');

  ngOnInit(): void {
    const id = this.route.snapshot.paramMap.get('id')!;
    this.matchService.get(id).subscribe(m => {
      this.match.set(m);
      this.isParticipant.set(m.participants.some(p => p.user_id === this.auth.currentUser()?.id));
    });
  }

  join(): void {
    this.matchService.join(this.match()!.id).subscribe({
      next: () => { this.isParticipant.set(true); this.actionError.set('Joined!'); },
      error: err => this.actionError.set(err.error?.error?.message ?? 'Failed'),
    });
  }

  leave(): void {
    this.matchService.leave(this.match()!.id).subscribe({
      next: () => { this.isParticipant.set(false); this.actionError.set('Left match.'); },
      error: err => this.actionError.set(err.error?.error?.message ?? 'Failed'),
    });
  }
}
```

`src/app/features/matches/match-detail/match-detail.component.html`:
```html
@if (match()) {
  <mat-card>
    <mat-card-header>
      <mat-card-title>{{ match()!.match_type | titlecase }} Match</mat-card-title>
      <mat-card-subtitle>{{ match()!.scheduled_at | date:'full' }}</mat-card-subtitle>
    </mat-card-header>
    <mat-card-content>
      <p>Status: {{ match()!.status | titlecase }}</p>
      <p>Duration: {{ match()!.duration_minutes }} min</p>
      <p>Players: {{ match()!.participants.length }} / {{ match()!.max_players }}</p>
      <mat-divider />
      <h3>Participants</h3>
      <mat-list>
        @for (p of match()!.participants; track p.user_id) {
          <mat-list-item>{{ p.full_name }}</mat-list-item>
        }
      </mat-list>
    </mat-card-content>
    <mat-card-actions>
      @if (auth.isLoggedIn() && match()!.status === 'scheduled') {
        @if (!isParticipant()) {
          <button mat-raised-button color="primary" (click)="join()">Join</button>
        } @else {
          <button mat-raised-button color="warn" (click)="leave()">Leave</button>
        }
      }
      @if (actionError()) { <span style="margin-left:8px">{{ actionError() }}</span> }
    </mat-card-actions>
  </mat-card>
}
```

- [ ] **Step 4: Write MatchmakingComponent**

`src/app/features/matches/matchmaking/matchmaking.component.ts`:
```typescript
import { Component, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { DatePipe, TitleCasePipe } from '@angular/common';
import { MatchService } from '../../../core/services/match.service';
import { Match } from '../../../core/models/match.models';

@Component({
  selector: 'app-matchmaking',
  standalone: true,
  imports: [ReactiveFormsModule, RouterLink, MatCardModule, MatButtonModule, MatFormFieldModule, MatInputModule, DatePipe, TitleCasePipe],
  templateUrl: './matchmaking.component.html',
})
export class MatchmakingComponent {
  private matchService = inject(MatchService);
  private fb = inject(FormBuilder);

  results = signal<Match[]>([]);
  searched = signal(false);

  form = this.fb.group({
    sport_id: [null as number | null],
    max_distance_km: [50],
  });

  search(): void {
    const { sport_id, max_distance_km } = this.form.value;
    const params: any = {};
    if (sport_id) params['sport_id'] = sport_id;
    if (max_distance_km) params['max_distance_km'] = max_distance_km;
    this.matchService.matchmaking(params).subscribe(r => {
      this.results.set(r.items);
      this.searched.set(true);
    });
  }
}
```

`src/app/features/matches/matchmaking/matchmaking.component.html`:
```html
<h2>Find Your Match</h2>
<mat-card style="max-width:400px;margin-bottom:24px">
  <mat-card-content>
    <form [formGroup]="form" (ngSubmit)="search()" style="display:flex;flex-direction:column;gap:12px;margin-top:16px">
      <mat-form-field>
        <mat-label>Sport ID (optional)</mat-label>
        <input matInput formControlName="sport_id" type="number">
      </mat-form-field>
      <mat-form-field>
        <mat-label>Max Distance (km)</mat-label>
        <input matInput formControlName="max_distance_km" type="number">
      </mat-form-field>
      <button mat-raised-button color="primary" type="submit">Search</button>
    </form>
  </mat-card-content>
</mat-card>

@if (searched()) {
  @if (results().length === 0) {
    <p>No matches found. Try widening your search.</p>
  } @else {
    <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:16px">
      @for (m of results(); track m.id) {
        <mat-card>
          <mat-card-header>
            <mat-card-title>{{ m.match_type | titlecase }} Match</mat-card-title>
            <mat-card-subtitle>{{ m.scheduled_at | date:'medium' }}</mat-card-subtitle>
          </mat-card-header>
          <mat-card-content>
            <p>Players: {{ m.participant_count ?? 0 }} / {{ m.max_players }}</p>
          </mat-card-content>
          <mat-card-actions>
            <a mat-button [routerLink]="['/matches', m.id]">View & Join</a>
          </mat-card-actions>
        </mat-card>
      }
    </div>
  }
}
```

- [ ] **Step 5: Commit**

```bash
git add src/app/features/matches/
git commit -m "feat(frontend): matches list, detail, and matchmaking pages"
```

---

### Task 12: Bookings + Profile

**Files:**
- Create: `sportshub-frontend/src/app/features/bookings/my-bookings/my-bookings.component.ts + .html`
- Create: `sportshub-frontend/src/app/features/profile/profile.component.ts + .html`

- [ ] **Step 1: Create directories**

```bash
mkdir -p sportshub-frontend/src/app/features/bookings/my-bookings
mkdir -p sportshub-frontend/src/app/features/profile
```

- [ ] **Step 2: Write MyBookingsComponent**

`src/app/features/bookings/my-bookings/my-bookings.component.ts`:
```typescript
import { Component, inject, OnInit, signal } from '@angular/core';
import { MatTableModule } from '@angular/material/table';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { DatePipe, TitleCasePipe, CurrencyPipe } from '@angular/common';
import { BookingService } from '../../../core/services/booking.service';
import { Booking } from '../../../core/models/booking.models';

@Component({
  selector: 'app-my-bookings',
  standalone: true,
  imports: [MatTableModule, MatButtonModule, MatCardModule, DatePipe, TitleCasePipe, CurrencyPipe],
  templateUrl: './my-bookings.component.html',
})
export class MyBookingsComponent implements OnInit {
  private bookingService = inject(BookingService);
  bookings = signal<Booking[]>([]);
  displayedColumns = ['start_at', 'end_at', 'status', 'price_total', 'actions'];

  ngOnInit(): void {
    this.bookingService.myBookings().subscribe(r => this.bookings.set(r.items));
  }

  cancel(id: string): void {
    this.bookingService.cancel(id).subscribe(() => {
      this.bookings.update(bs => bs.map(b => b.id === id ? { ...b, status: 'cancelled' } : b));
    });
  }
}
```

`src/app/features/bookings/my-bookings/my-bookings.component.html`:
```html
<h2>My Bookings</h2>
<mat-card>
  <table mat-table [dataSource]="bookings()" style="width:100%">
    <ng-container matColumnDef="start_at">
      <th mat-header-cell *matHeaderCellDef>Start</th>
      <td mat-cell *matCellDef="let b">{{ b.start_at | date:'short' }}</td>
    </ng-container>
    <ng-container matColumnDef="end_at">
      <th mat-header-cell *matHeaderCellDef>End</th>
      <td mat-cell *matCellDef="let b">{{ b.end_at | date:'short' }}</td>
    </ng-container>
    <ng-container matColumnDef="status">
      <th mat-header-cell *matHeaderCellDef>Status</th>
      <td mat-cell *matCellDef="let b">{{ b.status | titlecase }}</td>
    </ng-container>
    <ng-container matColumnDef="price_total">
      <th mat-header-cell *matHeaderCellDef>Total</th>
      <td mat-cell *matCellDef="let b">{{ b.price_total | currency }}</td>
    </ng-container>
    <ng-container matColumnDef="actions">
      <th mat-header-cell *matHeaderCellDef></th>
      <td mat-cell *matCellDef="let b">
        @if (b.status !== 'cancelled') {
          <button mat-button color="warn" (click)="cancel(b.id)">Cancel</button>
        }
      </td>
    </ng-container>
    <tr mat-header-row *matHeaderRowDef="displayedColumns"></tr>
    <tr mat-row *matRowDef="let row; columns: displayedColumns;"></tr>
  </table>
</mat-card>
```

- [ ] **Step 3: Write ProfileComponent**

`src/app/features/profile/profile.component.ts`:
```typescript
import { Component, inject, OnInit, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule } from '@angular/forms';
import { MatCardModule } from '@angular/material/card';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatButtonModule } from '@angular/material/button';
import { AuthService } from '../../core/services/auth.service';
import { UserService } from '../../core/services/user.service';

@Component({
  selector: 'app-profile',
  standalone: true,
  imports: [ReactiveFormsModule, MatCardModule, MatFormFieldModule, MatInputModule, MatButtonModule],
  templateUrl: './profile.component.html',
})
export class ProfileComponent implements OnInit {
  private auth = inject(AuthService);
  private userService = inject(UserService);
  private fb = inject(FormBuilder);

  saved = signal('');
  error = signal('');

  form = this.fb.group({
    full_name: [''],
    phone: [''],
    skill_level: [null as number | null],
  });

  ngOnInit(): void {
    const user = this.auth.currentUser();
    if (user) {
      this.form.patchValue({ full_name: user.full_name, phone: user.phone, skill_level: user.skill_level });
    }
  }

  save(): void {
    const user = this.auth.currentUser();
    if (!user) return;
    const body: any = { ...this.form.value };
    if (!body.phone) delete body.phone;
    if (!body.skill_level) delete body.skill_level;
    this.userService.update(user.id, body).subscribe({
      next: () => { this.saved.set('Saved!'); this.auth.loadCurrentUser().subscribe(); },
      error: err => this.error.set(err.error?.error?.message ?? 'Failed'),
    });
  }
}
```

`src/app/features/profile/profile.component.html`:
```html
<mat-card style="max-width:500px">
  <mat-card-header>
    <mat-card-title>My Profile</mat-card-title>
    <mat-card-subtitle>{{ auth.currentUser()?.email }}</mat-card-subtitle>
  </mat-card-header>
  <mat-card-content>
    <form [formGroup]="form" (ngSubmit)="save()" style="display:flex;flex-direction:column;gap:12px;margin-top:16px">
      <mat-form-field>
        <mat-label>Full Name</mat-label>
        <input matInput formControlName="full_name">
      </mat-form-field>
      <mat-form-field>
        <mat-label>Phone</mat-label>
        <input matInput formControlName="phone">
      </mat-form-field>
      <mat-form-field>
        <mat-label>Skill Level (1-10)</mat-label>
        <input matInput formControlName="skill_level" type="number">
      </mat-form-field>
      @if (saved()) { <p style="color:green">{{ saved() }}</p> }
      @if (error()) { <p class="mat-error-msg">{{ error() }}</p> }
      <button mat-raised-button color="primary" type="submit">Save Changes</button>
    </form>
  </mat-card-content>
</mat-card>
```

- [ ] **Step 4: Final build verification**

```bash
cd sportshub-frontend && npx ng build --configuration=development 2>&1 | tail -10
```
Expected: No errors. `Browser application bundle generation complete.`

- [ ] **Step 5: Commit**

```bash
git add src/app/features/bookings/ src/app/features/profile/
git commit -m "feat(frontend): bookings table and profile edit page"
```

---

### Task 13: Wire CORS + Proxy for Development

**Files:**
- Create: `sportshub-frontend/proxy.conf.json`
- Modify: `sportshub-frontend/angular.json` (add proxyConfig)

- [ ] **Step 1: Create proxy config**

`proxy.conf.json`:
```json
{
  "/api": {
    "target": "http://localhost:5000",
    "secure": false,
    "changeOrigin": true
  }
}
```

- [ ] **Step 2: Add proxyConfig to angular.json**

In `angular.json`, find `"serve"` > `"options"` and add:
```json
"proxyConfig": "proxy.conf.json"
```

The full `serve.options` block should look like:
```json
"options": {
  "buildTarget": "sportshub-frontend:build",
  "proxyConfig": "proxy.conf.json"
}
```

- [ ] **Step 3: Update environment to use relative API path in dev**

Change `src/environments/environment.ts`:
```typescript
export const environment = {
  production: false,
  apiUrl: '/api/v1',
};
```

This way, with the proxy, `http://localhost:4200/api/v1/...` forwards to `http://localhost:5000/api/v1/...`, and no CORS headers are needed during development.

- [ ] **Step 4: Commit**

```bash
git add proxy.conf.json angular.json src/environments/environment.ts
git commit -m "feat(frontend): dev proxy to backend, no CORS issues in development"
```

---

### Task 14: Final Smoke Test

- [ ] **Step 1: Start backend**

In one terminal (from `StanMalita/`):
```bash
docker compose up
```
Or if running locally:
```bash
flask --app wsgi run
```

- [ ] **Step 2: Start frontend**

In a second terminal (from `StanMalita/sportshub-frontend/`):
```bash
npx ng serve
```

- [ ] **Step 3: Verify each route**

Open `http://localhost:4200` and check:
- `/login` — form renders, login with `admin@sportshub.local` / `Admin1234!` succeeds
- `/dashboard` — shows upcoming matches and bookings cards
- `/teams` — shows team cards from DB
- `/venues` — shows venue cards
- `/matches` — shows scheduled matches
- `/matches/matchmaking` — search returns results
- `/bookings` — shows bookings table
- `/profile` — shows current user info, edit saves successfully
- Navbar shows/hides Login vs. user menu based on auth state
- Logout redirects to `/login`

- [ ] **Step 4: Final commit**

```bash
git add .
git commit -m "feat(frontend): complete SportsHub Angular 19 frontend"
```
