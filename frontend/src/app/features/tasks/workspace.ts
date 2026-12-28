import { DeleteDialog } from "./delete-dialog";
import { Filters } from "./task-filters";
import { Component, inject, OnInit } from "@angular/core";
import { MatDialog } from "@angular/material/dialog";
import { MatButtonModule } from "@angular/material/button";
import {
  MatPaginatorModule,
  MatPaginatorIntl,
} from "@angular/material/paginator";
import { DatePipe } from "@angular/common";
import { TaskStore } from "./task-store";
import { TaskForm } from "./task-form";
import { labels, Task } from "./task-api";
import { RequestState } from "../../core/errors";
function spanish() {
  const p = new MatPaginatorIntl();
  p.nextPageLabel = "Siguiente página";
  p.previousPageLabel = "Página anterior";
  p.itemsPerPageLabel = "Tareas por página";
  p.getRangeLabel = (i, n, l) =>
    l ? i * n + 1 + " – " + Math.min(l, (i + 1) * n) + " de " + l : "0 de 0";
  return p;
}
@Component({
  imports: [Filters, MatButtonModule, MatPaginatorModule, DatePipe],
  providers: [
    TaskStore,
    RequestState,
    { provide: MatPaginatorIntl, useFactory: spanish },
  ],
  template: ` @if (store.session.token()) {
    <header>
      <div class="wrap">
        <div class="logo"><i>✓</i> Claro</div>
        <button mat-button (click)="store.session.end(true)">
          Cerrar sesión
        </button>
      </div>
    </header>
    <main class="wrap">
      <div class="headline">
        <div>
          <p class="eyebrow">ESPACIO PERSONAL</p>
          <h1>Mis tareas</h1>
        </div>
        <button mat-flat-button (click)="edit()" [disabled]="busy()">
          ＋ Nueva tarea
        </button>
      </div>
      <task-filters
        [attr.inert]="store.writing() ? true : null"
        #controls
        (changed)="filter($event)"
      />
      @if (store.state.error(); as e) {
        <div class="error" role="alert">
          {{ e.message }}
          <button mat-button (click)="store.load()">Volver a consultar</button>
        </div>
      }
      @if (busy()) {
        <p role="status" class="loading">Cargando…</p>
      }
      <section class="panel">
        @for (task of store.rows(); track task.id) {
          <article [class.done]="task.status === 'completed'">
            <input
              type="checkbox"
              [attr.aria-label]="'Completar ' + task.title"
              [checked]="task.status === 'completed'"
              [disabled]="busy()"
              (click)="$event.preventDefault(); toggle(task)"
            />
            <div class="copy">
              <strong>{{ task.title }}</strong>
              @if (task.description) {
                <p>{{ task.description }}</p>
              }
              @if (task.due_date) {
                <small>Vence el {{ task.due_date | date: "d MMM y" }}</small>
              }
            </div>
            <span class="badge" [attr.data-level]="task.priority">{{
              labels[task.priority]
            }}</span>
            <button mat-button [disabled]="busy()" (click)="edit(task)">
              Editar</button
            ><button
              class="delete"
              [disabled]="busy()"
              (click)="remove(task)"
              [attr.aria-label]="'Eliminar ' + task.title"
            >
              <svg
                width="19"
                height="19"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="1.8"
                aria-hidden="true"
              >
                <path d="M3 6h18M9 6V3h6v3M6 6l1 15h10l1-15M10 10v7m4-7v7" />
              </svg>
            </button>
          </article>
        } @empty {
          @if (!busy() && !store.state.error()) {
            <div class="empty">
              <i>✓</i>
              @if (controls.status || controls.priority) {
                <h2>No hay coincidencias</h2>
                <button mat-button (click)="controls.clear()">
                  Quitar filtros
                </button>
              } @else {
                <h2>Todavía no tienes tareas</h2>
                <p>Crea tu primera tarea para empezar.</p>
              }
            </div>
          }
        }
        @if (store.total() > 20) {
          <mat-paginator
            [disabled]="busy()"
            [length]="store.total()"
            [pageSize]="20"
            [pageIndex]="store.page() - 1"
            [hidePageSize]="true"
            (page)="store.load($event.pageIndex + 1)"
          />
        }
      </section>
    </main>
  }`,
})
export class Workspace implements OnInit {
  store = inject(TaskStore);
  dialog = inject(MatDialog);
  labels = labels;
  busy = this.store.state.loading;
  remove(task: Task) {
    this.dialog
      .open(DeleteDialog, {
        data: task.title,
        width: "420px",
        autoFocus: "first-tabbable",
      })
      .afterClosed()
      .subscribe((yes) => {
        if (yes === true) this.store.write(this.store.api.remove(task.id));
      });
  }
  ngOnInit() {
    this.store.load();
  }
  filter(filters: Record<string, string>) {
    this.store.filters = filters;
    this.store.load(1);
  }
  toggle(t: Task) {
    this.store.write(
      this.store.api.patch(t.id, {
        status: t.status === "pending" ? "completed" : "pending",
      }),
    );
  }
  edit(task?: Task) {
    this.dialog
      .open(TaskForm, { data: task, width: "500px", ariaLabelledBy: "editor" })
      .afterClosed()
      .subscribe((v) => {
        if (v)
          this.store.write(
            task ? this.store.api.patch(task.id, v) : this.store.api.create(v),
            task ? this.store.page() : 1,
          );
      });
  }
}
