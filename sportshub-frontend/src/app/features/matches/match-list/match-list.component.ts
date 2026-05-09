import { Component, inject, OnInit, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatChipsModule } from '@angular/material/chips';
import { MatPaginatorModule, PageEvent } from '@angular/material/paginator';
import { DatePipe, TitleCasePipe } from '@angular/common';
import { MatchService } from '../../../core/services/match.service';
import { Match } from '../../../core/models/match.models';
import { AuthService } from '../../../core/services/auth.service';

@Component({
  selector: 'app-match-list',
  imports: [RouterLink, MatCardModule, MatButtonModule, MatChipsModule, MatPaginatorModule, DatePipe, TitleCasePipe],
  templateUrl: './match-list.component.html',
})
export class MatchListComponent implements OnInit {
  private matchService = inject(MatchService);
  auth = inject(AuthService);
  matches = signal<Match[]>([]);
  total = signal(0);

  ngOnInit(): void {
    this.matchService.list(undefined, 'scheduled').subscribe(r => {
      this.matches.set(r.items);
      this.total.set(r.total);
    });
  }
}
