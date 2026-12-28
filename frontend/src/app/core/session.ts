import { Injectable, inject, signal, DestroyRef } from "@angular/core";
import { Router } from "@angular/router";
import { MatDialog } from "@angular/material/dialog";
import { RequestState } from "./errors";

@Injectable({ providedIn: "root" })
export class Session {
  private router = inject(Router);
  private dialogs = inject(MatDialog);
  private state = inject(RequestState);
  readonly token = signal<string | null>(null);
  private expires = 0;
  private timer?: number;
  constructor() {
    const check = () => this.valid();
    const onStorage = (e: StorageEvent) => {
      if (e.key === "tasks.logout" && this.token()) this.end();
    };
    window.addEventListener("storage", onStorage);
    document.addEventListener("visibilitychange", check);
    window.addEventListener("pageshow", check);
    inject(DestroyRef).onDestroy(() => {
      window.clearTimeout(this.timer);
      window.removeEventListener("storage", onStorage);
      document.removeEventListener("visibilitychange", check);
      window.removeEventListener("pageshow", check);
    });
  }
  start(token: string, seconds: number) {
    window.clearTimeout(this.timer);
    this.expires = Date.now() + seconds * 1000;
    this.token.set(token);
    this.timer = window.setTimeout(() => this.end(), seconds * 1000);
  }
  valid() {
    if (this.token() && Date.now() >= this.expires) this.end();
    return !!this.token();
  }
  end(broadcast = false) {
    window.clearTimeout(this.timer);
    this.token.set(null);
    this.dialogs.closeAll();
    this.state.error.set(null);
    this.state.finish();
    void this.router.navigateByUrl("/login", { replaceUrl: true });
    if (broadcast) {
      try {
        localStorage.setItem("tasks.logout", String(Date.now()));
      } catch {}
    }
  }
}
