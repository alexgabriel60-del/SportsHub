import { Component, inject, OnInit, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatInputModule } from '@angular/material/input';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatPaginatorModule, PageEvent } from '@angular/material/paginator';
import { TeamService } from '../../../core/services/team.service';
import { Team } from '../../../core/models/team.models';
import { AuthService } from '../../../core/services/auth.service';

@Component({
  selector: 'app-team-list',
  imports: [RouterLink, FormsModule, MatCardModule, MatButtonModule, MatInputModule, MatFormFieldModule, MatPaginatorModule],
  templateUrl: './team-list.component.html',
})
export class TeamListComponent implements OnInit {
  private teamService = inject(TeamService);
  auth = inject(AuthService);

  teams = signal<Team[]>([]);
  total = signal(0);
  page = signal(1);
  search = '';

  ngOnInit(): void { this.load(); }

  load(): void {
    this.teamService.list(undefined, this.search, this.page()).subscribe(r => {
      this.teams.set(r.items);
      this.total.set(r.total);
    });
  }

  onPage(e: PageEvent): void {
    this.page.set(e.pageIndex + 1);
    this.load();
  }
}
