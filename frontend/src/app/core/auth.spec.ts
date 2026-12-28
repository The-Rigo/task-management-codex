import { TestBed, fakeAsync, tick } from "@angular/core/testing";
import { provideRouter, Router } from "@angular/router";
import {
  HttpClient,
  provideHttpClient,
  withInterceptors,
} from "@angular/common/http";
import {
  HttpTestingController,
  provideHttpClientTesting,
} from "@angular/common/http/testing";
import { Session } from "./session";
import { authInterceptor } from "./auth.interceptor";
import { authGuard } from "./auth.guard";
import { Login } from "../features/auth/login";
import { Register } from "../features/auth/register";

describe("Authentication", () => {
  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [
        provideRouter([]),
        provideHttpClient(withInterceptors([authInterceptor])),
        provideHttpClientTesting(),
      ],
    });
    spyOn(TestBed.inject(Router), "navigateByUrl").and.resolveTo(true);
  });
  it("protects navigation and expires", fakeAsync(() => {
    const session = TestBed.inject(Session);
    expect(TestBed.runInInjectionContext(() => authGuard())).not.toBe(true);
    session.start("abc", 3600);
    expect(TestBed.runInInjectionContext(() => authGuard())).toBe(true);
    tick(3600000);
    expect(session.token()).toBeNull();
  }));
  it("restricts bearer and distinguishes unauthorized responses", () => {
    const client = TestBed.inject(HttpClient),
      mock = TestBed.inject(HttpTestingController),
      session = TestBed.inject(Session);
    session.start("abc", 3600);
    for (const url of [
      "https://example.org/api/v1/tasks",
      "/api/v1/auth/login",
      "/api/v1/tasks",
    ]) {
      client.get(url).subscribe({ error: () => {} });
      const req = mock.expectOne(url);
      expect(req.request.headers.get("Authorization")).toBe(
        url === "/api/v1/tasks" ? "Bearer abc" : null,
      );
      req.flush({}, { status: 401, statusText: "Unauthorized" });
      expect(!!session.token()).toBe(url !== "/api/v1/tasks");
    }
    mock.verify();
  });
  it("rejects empty forms", () => {
    expect(
      TestBed.createComponent(Login).componentInstance.form.invalid,
    ).toBeTrue();
    expect(
      TestBed.createComponent(Register).componentInstance.form.invalid,
    ).toBeTrue();
  });
  it("clears credentials on peer logout", () => {
    const session = TestBed.inject(Session);
    session.start("abc", 3600);
    window.dispatchEvent(new StorageEvent("storage", { key: "tasks.logout" }));
    expect(session.token()).toBeNull();
  });
});
