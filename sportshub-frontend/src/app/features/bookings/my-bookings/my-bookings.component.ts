import { Component, inject, OnInit, signal } from '@angular/core';
import { MatTableModule } from '@angular/material/table';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { DatePipe, TitleCasePipe, CurrencyPipe } from '@angular/common';
import { BookingService } from '../../../core/services/booking.service';
import { Booking } from '../../../core/models/booking.models';

@Component({
  selector: 'app-my-bookings',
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
      this.bookings.update(bs => bs.map(b => b.id === id ? { ...b, status: 'cancelled' as const } : b));
    });
  }
}
