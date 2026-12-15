
import { test, expect } from "@playwright/test";
import { RegisterPage } from "./pages/RegisterPage";

test("Регистрация нового пользователя", async ({ page }) => {
  const registerPage = new RegisterPage(page);

  const email = `test${Date.now()}@example.com`;
  const password = "Test12345!";

  await registerPage.open();
  await registerPage.register("Yaroslav Test", email, password);

  await expect(page.getByText("Signup successful")).toBeVisible();
});
