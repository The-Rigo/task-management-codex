import { withInterceptors } from "@angular/common/http";
import { authInterceptor } from "./core/auth.interceptor";
import { ApplicationConfig, LOCALE_ID } from "@angular/core";
import { provideHttpClient } from "@angular/common/http";
import { provideRouter } from "@angular/router";
import { provideAnimationsAsync } from "@angular/platform-browser/animations/async";
import { registerLocaleData } from "@angular/common";
import es from "@angular/common/locales/es";
import { routes } from "./app.routes";
registerLocaleData(es);
export const config: ApplicationConfig = {
  providers: [
    provideRouter(routes),
    provideHttpClient(withInterceptors([authInterceptor])),
    provideAnimationsAsync(),
    { provide: LOCALE_ID, useValue: "es" },
  ],
};
