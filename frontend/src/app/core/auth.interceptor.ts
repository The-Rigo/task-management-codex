import { HttpInterceptorFn } from "@angular/common/http";
import { inject } from "@angular/core";
import { tap } from "rxjs";
import { Session } from "./session";
export const authInterceptor: HttpInterceptorFn = (req, next) => {
  const url = new URL(req.url, location.href);
  if (
    url.origin !== location.origin ||
    !/^\/api\/v1\/tasks(?:\/|$)/.test(url.pathname)
  )
    return next(req);
  const session = inject(Session);
  const token = session.valid() ? session.token() : null;
  return next(
    token
      ? req.clone({ setHeaders: { Authorization: "Bearer " + token } })
      : req,
  ).pipe(
    tap({
      error: (e) => {
        if (e.status === 401 && session.token() === token) session.end();
      },
    }),
  );
};
