import { Component, inject, OnInit, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule } from '@angular/forms';
import { MatCardModule } from '@angular/material/card';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatButtonModule } from '@angular/material/button';
import { AuthService } from '../../core/services/auth.service';
import { UserService } from '../../core/services/user.service';

@Component({
  selector: 'app-profile',
  imports: [ReactiveFormsModule, MatCardModule, MatFormFieldModule, MatInputModule, MatButtonModule],
  templateUrl: './profile.component.html',
})
export class ProfileComponent implements OnInit {
  auth = inject(AuthService);
  private userService = inject(UserService);
  private fb = inject(FormBuilder);

  saved = signal('');
  error = signal('');

  form = this.fb.group({
    full_name: [''],
    phone: [''],
    skill_level: [null as number | null],
  });

  ngOnInit(): void {
    const user = this.auth.currentUser();
    if (user) {
      this.form.patchValue({ full_name: user.full_name, phone: user.phone, skill_level: user.skill_level });
    }
  }

  save(): void {
    const user = this.auth.currentUser();
    if (!user) return;
    const body: any = { ...this.form.value };
    if (!body.phone) delete body.phone;
    if (!body.skill_level) delete body.skill_level;
    this.userService.update(user.id, body).subscribe({
      next: () => { this.saved.set('Saved!'); this.auth.loadCurrentUser().subscribe(); },
      error: err => this.error.set(err.error?.error?.message ?? 'Failed'),
    });
  }
}
