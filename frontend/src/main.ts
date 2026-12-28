import { Component } from "@angular/core";
import { bootstrapApplication } from "@angular/platform-browser";
import { RouterOutlet } from "@angular/router";
import { config } from "./app/app.config";
@Component({
  selector: "app-root",
  imports: [RouterOutlet],
  template: "<router-outlet />",
})
class AppComponent {}
bootstrapApplication(AppComponent, config).catch(() =>
  console.error("No se pudo iniciar la aplicación."),
);
