import { Component, inject, OnInit, signal } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatListModule } from '@angular/material/list';
import { MatDividerModule } from '@angular/material/divider';
import { TeamService } from '../../../core/services/team.service';
import { AuthService } from '../../../core/services/auth.service';
import { Team, TeamMember, JoinRequest } from '../../../core/models/team.models';

@Component({
  selector: 'app-team-detail',
  imports: [MatCardModule, MatButtonModule, MatListModule, MatDividerModule],
  templateUrl: './team-detail.component.html',
})
export class TeamDetailComponent implements OnInit {
  private teamService = inject(TeamService);
  private route = inject(ActivatedRoute);
  auth = inject(AuthService);

  team = signal<(Team & { members: TeamMember[] }) | null>(null);
  joinRequests = signal<JoinRequest[]>([]);
  joinError = signal('');
  isCaptain = signal(false);

  ngOnInit(): void {
    const id = this.route.snapshot.paramMap.get('id')!;
    this.teamService.get(id).subscribe(t => {
      this.team.set(t);
      this.isCaptain.set(t.captain_id === this.auth.currentUser()?.id);
      if (this.isCaptain()) {
        this.teamService.listJoinRequests(id).subscribe(r => this.joinRequests.set(r.items));
      }
    });
  }

  requestJoin(): void {
    const id = this.team()!.id;
    this.teamService.requestJoin(id).subscribe({
      next: () => this.joinError.set('Request sent!'),
      error: err => this.joinError.set(err.error?.error?.message ?? 'Failed'),
    });
  }

  approve(reqId: string): void {
    this.teamService.approveRequest(this.team()!.id, reqId).subscribe(() => {
      this.joinRequests.update(reqs => reqs.filter(r => r.id !== reqId));
    });
  }

  reject(reqId: string): void {
    this.teamService.rejectRequest(this.team()!.id, reqId).subscribe(() => {
      this.joinRequests.update(reqs => reqs.filter(r => r.id !== reqId));
    });
  }
}
