import { inject, Injectable, signal, DestroyRef } from "@angular/core";
import { TaskApi, Task } from "./task-api";
import { Session } from "../../core/session";
import { RequestState } from "../../core/errors";
import { Subscription, Observable } from "rxjs";
import { takeUntilDestroyed } from "@angular/core/rxjs-interop";
@Injectable()
export class TaskStore {
  api = inject(TaskApi);
  session = inject(Session);
  state = inject(RequestState);
  destroy = inject(DestroyRef);
  rows = signal<Task[]>([]);
  total = signal(0);
  page = signal(1);
  filters: Record<string, string> = {};
  writing = signal(false);
  private read?: Subscription;
  load(page = this.page()) {
    if (this.writing() || !this.session.valid()) return;
    this.read?.unsubscribe();
    this.state.begin();
    this.read = this.api
      .list({ ...this.filters, page })
      .pipe(takeUntilDestroyed(this.destroy))
      .subscribe({
        next: ({ data }) => {
          if (!this.session.valid()) return;
          const last = Math.max(1, Math.ceil(data.total / 20));
          if (page > last) {
            this.load(last);
            return;
          }
          this.page.set(page);
          this.rows.set(data.items);
          this.total.set(data.total);
          this.state.finish();
        },
        error: (e) => {
          if (this.session.token()) this.state.fail(e);
        },
      });
  }
  write(request: Observable<unknown>, page = this.page()) {
    if (this.state.loading() || !this.session.valid()) return;
    this.writing.set(true);
    this.state.begin();
    request.pipe(takeUntilDestroyed(this.destroy)).subscribe({
      next: () => {
        this.writing.set(false);
        this.load(page);
      },
      error: (e) => {
        this.writing.set(false);
        if (this.session.token()) this.state.fail(e, true);
      },
    });
  }
}
