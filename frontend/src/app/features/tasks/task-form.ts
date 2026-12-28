import { Component, inject } from "@angular/core";
import {
  MAT_DIALOG_DATA,
  MatDialogModule,
  MatDialogRef,
} from "@angular/material/dialog";
import { MatInputModule } from "@angular/material/input";
import { MatSelectModule } from "@angular/material/select";
import { MatButtonModule } from "@angular/material/button";
import {
  ReactiveFormsModule,
  FormBuilder,
  AbstractControl,
} from "@angular/forms";
import { Task, Priority } from "./task-api";
@Component({
  imports: [
    MatDialogModule,
    MatButtonModule,
    MatInputModule,
    MatSelectModule,
    ReactiveFormsModule,
  ],
  template: ` <h2 mat-dialog-title id="editor">
      {{ task ? "Editar tarea" : "Nueva tarea" }}
    </h2>
    <form [formGroup]="form" (ngSubmit)="save()">
      <mat-dialog-content>
        <mat-form-field appearance="outline"
          ><mat-label>Título</mat-label
          ><input matInput formControlName="title" required /><mat-error
            >Escribe entre 1 y 200 caracteres</mat-error
          ></mat-form-field
        >
        <mat-form-field appearance="outline"
          ><mat-label>Descripción</mat-label
          ><textarea matInput rows="3" formControlName="description"></textarea
          ><mat-error>Máximo 2.000 caracteres</mat-error></mat-form-field
        >
        <mat-form-field appearance="outline"
          ><mat-label>Prioridad</mat-label
          ><mat-select formControlName="priority"
            ><mat-option value="low">Baja</mat-option
            ><mat-option value="medium">Media</mat-option
            ><mat-option value="high">Alta</mat-option></mat-select
          ></mat-form-field
        >
        <mat-form-field appearance="outline"
          ><mat-label>Fecha límite</mat-label
          ><input
            matInput
            type="date"
            min="0001-01-01"
            max="9999-12-31"
            formControlName="due_date"
        /></mat-form-field>
      </mat-dialog-content>
      <mat-dialog-actions
        ><button mat-button type="button" mat-dialog-close>Cancelar</button
        ><button mat-flat-button>Guardar</button></mat-dialog-actions
      >
    </form>`,
})
export class TaskForm {
  dialog = inject(MatDialogRef<TaskForm>);
  form = inject(FormBuilder).nonNullable.group({
    title: [
      "",
      (c: AbstractControl) =>
        c.value.trim() && [...c.value.trim()].length <= 200
          ? null
          : { title: true },
    ],
    description: [
      "",
      (c: AbstractControl) =>
        [...c.value].length <= 2000 ? null : { long: true },
    ],
    priority: ["medium" as Priority],
    due_date: [""],
  });
  task = inject<Task | null>(MAT_DIALOG_DATA);
  constructor() {
    if (this.task)
      this.form.patchValue({
        ...this.task,
        description: this.task.description ?? "",
        due_date: this.task.due_date ?? "",
      });
  }
  save() {
    if (this.form.invalid) return;
    const v = this.form.getRawValue();
    const draft = {
      ...v,
      title: v.title.trim(),
      description: v.description || null,
      due_date: v.due_date || null,
    };
    const changes = this.task
      ? Object.fromEntries(
          Object.entries(draft).filter(
            ([k, x]) => this.task![k as keyof Task] !== x,
          ),
        )
      : draft;
    this.dialog.close(Object.keys(changes).length ? changes : null);
  }
}
