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
