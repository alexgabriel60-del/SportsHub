import { Component, inject, OnInit, signal } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatListModule } from '@angular/material/list';
import { MatDividerModule } from '@angular/material/divider';
import { DatePipe, TitleCasePipe } from '@angular/common';
import { MatchService } from '../../../core/services/match.service';
import { AuthService } from '../../../core/services/auth.service';
import { Match, MatchParticipant } from '../../../core/models/match.models';

@Component({
  selector: 'app-match-detail',
  imports: [MatCardModule, MatButtonModule, MatListModule, MatDividerModule, DatePipe, TitleCasePipe],
  templateUrl: './match-detail.component.html',
})
export class MatchDetailComponent implements OnInit {
  private matchService = inject(MatchService);
  private route = inject(ActivatedRoute);
  auth = inject(AuthService);

  match = signal<(Match & { participants: MatchParticipant[] }) | null>(null);
  isParticipant = signal(false);
  actionError = signal('');

  ngOnInit(): void {
    const id = this.route.snapshot.paramMap.get('id')!;
    this.matchService.get(id).subscribe(m => {
      this.match.set(m);
      this.isParticipant.set(m.participants.some(p => p.user_id === this.auth.currentUser()?.id));
    });
  }

  join(): void {
    this.matchService.join(this.match()!.id).subscribe({
      next: () => { this.isParticipant.set(true); this.actionError.set('Joined!'); },
      error: err => this.actionError.set(err.error?.error?.message ?? 'Failed'),
    });
  }

  leave(): void {
    this.matchService.leave(this.match()!.id).subscribe({
      next: () => { this.isParticipant.set(false); this.actionError.set('Left match.'); },
      error: err => this.actionError.set(err.error?.error?.message ?? 'Failed'),
    });
  }
}
