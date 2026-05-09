import { Routes } from '@angular/router';
import { authGuard } from './core/guards/auth.guard';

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
