import { Component, inject, OnInit, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatPaginatorModule, PageEvent } from '@angular/material/paginator';
import { VenueService } from '../../../core/services/venue.service';
import { Venue } from '../../../core/models/venue.models';

@Component({
  selector: 'app-venue-list',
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
