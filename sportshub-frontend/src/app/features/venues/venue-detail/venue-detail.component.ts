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
