import { Page, expect } from "playwright/test";
export async function enter(page: Page) {
  const email = "test" + Date.now() + "@example.org";
  await page.goto("/register");
  await page.getByLabel("Nombre").fill("Ana");
  await page.getByLabel("Correo electrónico").fill(email);
  await page.getByLabel("Contraseña").fill("prueba123");
  await page.getByRole("button", { name: "Crear cuenta" }).click();
  await login(page, email);
  return email;
}
export async function login(page: Page, email: string) {
  await expect(page).toHaveURL(/login/);
  await page.getByLabel("Correo electrónico").fill(email);
  await page.getByLabel("Contraseña").fill("prueba123");
  await page.getByRole("button", { name: "Entrar" }).click();
  await expect(page.getByText("Mis tareas")).toBeVisible();
}
export async function add(page: Page, title: string) {
  await page.getByRole("button", { name: /Nueva tarea/ }).click();
  await page.getByLabel("Título").fill(title);
  await page.getByText("Guardar").click();
  await expect(page.getByText(title, { exact: true })).toBeVisible();
}
