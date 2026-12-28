import { Routes } from "@angular/router";
import { authGuard } from "./core/auth.guard";
export const routes: Routes = [
  {
    path: "login",
    loadComponent: () => import("./features/auth/login").then((m) => m.Login),
  },
  {
    path: "register",
    loadComponent: () =>
      import("./features/auth/register").then((m) => m.Register),
  },
  {
    path: "tasks",
    canActivate: [authGuard],
    loadComponent: () =>
      import("./features/tasks/workspace").then((m) => m.Workspace),
  },
  { path: "**", redirectTo: "tasks" },
];
