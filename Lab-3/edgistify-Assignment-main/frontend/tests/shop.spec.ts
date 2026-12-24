import { test, expect } from "@playwright/test";
import { HomePage } from "../pages/HomePage";

test("Главная страница магазина открывается", async ({ page }) => {
  const homePage = new HomePage(page);

  await homePage.open();

  await expect(homePage.heading).toBeVisible();
});