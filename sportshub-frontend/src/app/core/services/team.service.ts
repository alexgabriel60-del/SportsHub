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
