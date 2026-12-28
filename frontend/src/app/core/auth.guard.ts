import { inject } from "@angular/core";
import { Router } from "@angular/router";
import { Session } from "./session";
export const authGuard = () =>
  inject(Session).valid() || inject(Router).parseUrl("/login");
