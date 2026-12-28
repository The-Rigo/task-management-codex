import { HttpErrorResponse } from "@angular/common/http";
import { Injectable, signal } from "@angular/core";

export interface RequestError {
  message: string;
  fields: Record<string, string>;
  canReload: boolean;
}

@Injectable({ providedIn: "root" })
export class RequestState {
  readonly loading = signal(false);
  readonly error = signal<RequestError | null>(null);

  begin(): void {
    this.error.set(null);
    this.loading.set(true);
  }

  finish(): void {
    this.loading.set(false);
  }

  fail(cause: unknown, writing = false): void {
    this.finish();
    const response = cause instanceof HttpErrorResponse ? cause : null;
    const uncertain = !response || !response.status || response.status >= 500;
    const detail = response?.error?.error;
    const fallback =
      writing && uncertain
        ? "No se pudo confirmar el cambio. Vuelve a consultar la lista."
        : "No se pudo completar la solicitud. Inténtalo de nuevo.";
    this.error.set({
      message:
        !uncertain && typeof detail?.message === "string"
          ? detail.message
          : fallback,
      fields: uncertain ? {} : (detail?.fields ?? {}),
      canReload: uncertain,
    });
  }
}
