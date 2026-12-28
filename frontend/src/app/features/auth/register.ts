import { Component, inject, signal } from "@angular/core";
import { FormBuilder, Validators, ReactiveFormsModule } from "@angular/forms";
import { Router, RouterLink } from "@angular/router";
import { HttpClient } from "@angular/common/http";
import { MatButtonModule } from "@angular/material/button";
import { MatInputModule } from "@angular/material/input";
import { Session } from "../../core/session";
import { RequestState } from "../../core/errors";
import { takeUntilDestroyed } from "@angular/core/rxjs-interop";
import { DestroyRef } from "@angular/core";

@Component({
  imports: [ReactiveFormsModule, RouterLink, MatButtonModule, MatInputModule],
  providers: [RequestState],
  template: ` <main class="access">
    <aside>
      <div class="logo"><i>✓</i> Claro</div>
      <div>
        <p class="eyebrow">TU ESPACIO PERSONAL</p>
        <h1>Un día,<br />una tarea<br /><em>a la vez.</em></h1>
      </div>
      <div class="art" aria-hidden="true">
        <span>✓</span><span>✓</span><span></span>
      </div>
    </aside>
    <section>
      <form (ngSubmit)="submit()" [formGroup]="form">
        <h2>Crea tu cuenta</h2>
        <p>Organiza tus tareas en un espacio privado.</p>
        <mat-form-field appearance="outline"
          ><mat-label>Nombre</mat-label
          ><input
            matInput
            autocomplete="name"
            formControlName="name"
          /><mat-error>Escribe tu nombre</mat-error></mat-form-field
        >
        <mat-form-field appearance="outline"
          ><mat-label>Correo electrónico</mat-label
          ><input
            matInput
            type="email"
            autocomplete="email"
            formControlName="email"
          /><mat-error>Ingresa un correo válido</mat-error></mat-form-field
        >
        <mat-form-field appearance="outline"
          ><mat-label>Contraseña</mat-label
          ><input
            matInput
            type="password"
            autocomplete="new-password"
            formControlName="password"
          /><mat-error>Mínimo 8 caracteres</mat-error></mat-form-field
        >
        @if (state.error(); as e) {
          <p class="error" role="alert">{{ e.message }}</p>
        }
        <button mat-flat-button [disabled]="state.loading()">
          {{ state.loading() ? "Espera…" : "Crear cuenta" }}
        </button>
        <p>¿Ya tienes cuenta? <a routerLink="/login">Inicia sesión</a></p>
      </form>
    </section>
  </main>`,
})
export class Register {
  private fb = inject(FormBuilder).nonNullable;
  private http = inject(HttpClient);
  private router = inject(Router);
  private session = inject(Session);
  private destroy = inject(DestroyRef);
  state = inject(RequestState);
  form = this.fb.group({
    name: ["", [Validators.required, Validators.pattern(/\S/)]],
    email: [
      "",
      [
        Validators.required,
        (c: import("@angular/forms").AbstractControl) =>
          /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(c.value.trim())
            ? null
            : { email: true },
      ],
    ],
    password: [
      "",
      [
        Validators.required,
        (c: import("@angular/forms").AbstractControl) =>
          Array.from(c.value).length < 8 ? { short: true } : null,
      ],
    ],
  });
  submit() {
    if (this.form.invalid || this.state.loading()) return;
    const body = this.form.getRawValue();
    body.email = body.email.trim();
    this.state.begin();
    this.http
      .post<{ data: { access_token: string; expires_in: number } }>(
        "/api/v1/auth/register",
        body,
      )
      .pipe(takeUntilDestroyed(this.destroy))
      .subscribe({
        next: ({ data }) => {
          this.state.finish();
          void this.router.navigateByUrl("/login", { replaceUrl: true });
        },
        error: (e) => this.state.fail(e),
      });
  }
}
