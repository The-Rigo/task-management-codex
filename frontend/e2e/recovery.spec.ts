import { test, expect } from "playwright/test";
import { enter, add } from "./helpers";
test("respuesta perdida y vencimiento", async ({ page }) => {
  await page.clock.install();
  await enter(page);
  await add(page, "Original");
  let attempts = 0;
  await page.route("**/tasks/*", async (route) => {
    attempts++;
    await route.fetch();
    await route.abort();
  });
  await page.getByRole("button", { name: "Editar" }).click();
  await page.getByLabel("Título").fill("Cambio");
  await page.getByText("Guardar").click();
  await expect(page.getByRole("alert")).toContainText("confirmar");
  await page.getByText("Volver a consultar").click();
  await expect(page.getByText("Cambio", { exact: true })).toBeVisible();
  await page.getByRole("button", { name: "Editar" }).click();
  await page.clock.fastForward(3600001);
  await expect(page).toHaveURL(/login/);
  expect(attempts).toBe(1);
});
