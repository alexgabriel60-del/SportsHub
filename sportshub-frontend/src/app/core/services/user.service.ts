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
