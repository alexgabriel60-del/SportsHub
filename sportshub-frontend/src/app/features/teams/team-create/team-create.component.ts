import { Component, inject, signal } from '@angular/core';
import { FormBuilder, Validators, ReactiveFormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatButtonModule } from '@angular/material/button';
import { TeamService } from '../../../core/services/team.service';

@Component({
  selector: 'app-team-create',
  imports: [ReactiveFormsModule, MatCardModule, MatFormFieldModule, MatInputModule, MatButtonModule],
  templateUrl: './team-create.component.html',
})
export class TeamCreateComponent {
  private teamService = inject(TeamService);
  private router = inject(Router);
  private fb = inject(FormBuilder);
  error = signal('');

  form = this.fb.group({
    name: ['', [Validators.required, Validators.minLength(2)]],
    sport_id: [1, Validators.required],
    skill_level: [null as number | null],
    description: [''],
  });

  submit(): void {
    if (this.form.invalid) return;
    const body: any = { ...this.form.value };
    if (!body.skill_level) delete body.skill_level;
    if (!body.description) delete body.description;
    this.teamService.create(body).subscribe({
      next: t => this.router.navigate(['/teams', t.id]),
      error: err => this.error.set(err.error?.error?.message ?? 'Failed'),
    });
  }
}
