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
