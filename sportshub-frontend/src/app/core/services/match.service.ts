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
