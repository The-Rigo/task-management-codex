import { test, expect } from "playwright/test";
import { enter, login, add } from "./helpers";
test("diez ciclos completos", async ({ page }) => {
  const email = await enter(page);
  for (let i = 0; i < 10; i++) {
    await add(page, "Original");
    await page.getByText("Editar").click();
    await page.getByLabel("Título").fill("Actualizada");
    await page.getByText("Guardar").click();
    await expect(page.getByText("Actualizada", { exact: true })).toBeVisible();
    await page.getByText("Pendientes", { exact: true }).click();
    await page.getByRole("checkbox").click();
    await expect(page.locator("article")).toHaveCount(0);
    await page.getByText("Completadas", { exact: true }).click();
    await page.getByRole("checkbox").click();
    await expect(page.locator("article")).toHaveCount(0);
    await page.getByText("Todas", { exact: true }).first().click();
    await page.locator("article button").last().click();
    await page.getByText("Cancelar").click();
    await page.reload();
    await login(page, email);
    await expect(page.getByText("Actualizada", { exact: true })).toBeVisible();
    await page.locator("article button").last().click();
    await page
      .getByRole("dialog")
      .getByText("Eliminar", { exact: true })
      .click();
    await expect(page.getByText("Todavía no tienes tareas")).toBeVisible();
  }
  await page.getByText("Cerrar sesión").click();
  await expect(page).toHaveURL(/login/);
  await page.goBack();
  await expect(page.locator("article")).toHaveCount(0);
});
test("filtros, paginación y edición obsoleta", async ({ page }) => {
  await enter(page);
  for (let i = 1; i <= 21; i++) await add(page, "Nota " + i);
  await page.getByLabel("Siguiente página").click();
  await expect(page.locator("article")).toHaveCount(1);
  await page.getByLabel("Filtrar por prioridad").selectOption("high");
  await expect(page.getByText("No hay coincidencias")).toBeVisible();
  await page.getByText("Quitar filtros").click();
  await expect(page.locator("article")).toHaveCount(20);
  await page.locator("article").first().getByText("Editar").click();
  await page.route("**/tasks/*", async (route) => {
    const req = route.request();
    await page.request.delete(req.url(), {
      headers: { Authorization: req.headers()["authorization"] },
    });
    await route.continue();
  });
  await page.getByLabel("Título").fill("Tarde");
  await page.getByText("Guardar").click();
  await expect(page.getByRole("alert")).toContainText("Tarea no encontrada");
});
