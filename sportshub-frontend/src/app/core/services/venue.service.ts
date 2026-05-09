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
