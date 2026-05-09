import { Component, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { DatePipe, TitleCasePipe } from '@angular/common';
import { MatchService } from '../../../core/services/match.service';
import { Match } from '../../../core/models/match.models';

@Component({
  selector: 'app-matchmaking',
  imports: [ReactiveFormsModule, RouterLink, MatCardModule, MatButtonModule, MatFormFieldModule, MatInputModule, DatePipe, TitleCasePipe],
  templateUrl: './matchmaking.component.html',
})
export class MatchmakingComponent {
  private matchService = inject(MatchService);
  private fb = inject(FormBuilder);

  results = signal<Match[]>([]);
  searched = signal(false);

  form = this.fb.group({
    sport_id: [null as number | null],
    max_distance_km: [50],
  });

  search(): void {
    const { sport_id, max_distance_km } = this.form.value;
    const params: any = {};
    if (sport_id) params['sport_id'] = sport_id;
    if (max_distance_km) params['max_distance_km'] = max_distance_km;
    this.matchService.matchmaking(params).subscribe(r => {
      this.results.set(r.items);
      this.searched.set(true);
    });
  }
}
