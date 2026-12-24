import { test, expect } from "@playwright/test";
import { LoginPage } from "../pages/LoginPage";

test("Пользователь успешно входит в систему", async ({ page }) => {
  await page.route("**/api/users/login", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        token: "test-token-123",
        userId: "test-user-123",
        message: "Login successful",
      }),
    });
  });

  const loginPage = new LoginPage(page);

  await loginPage.open();

  await loginPage.login("test@example.com", "TestPassword123");

  await expect(page).toHaveURL("/", {
    timeout: 7000,
  });

  await expect
    .poll(() => page.evaluate(() => localStorage.getItem("token")))
    .toBe("test-token-123");

  await expect
    .poll(() => page.evaluate(() => localStorage.getItem("userId")))
    .toBe("test-user-123");
});