import { test, expect } from "@playwright/test";
import { SignupPage } from "../pages/SignupPage";

test("Пользователь успешно регистрируется", async ({ page }) => {
  await page.route("**/api/users/register", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        message: "Registration successful",
      }),
    });
  });

  const signupPage = new SignupPage(page);

  await signupPage.open();

  await signupPage.register(
    "Test User",
    "test@example.com",
    "TestPassword123"
  );

  await expect(page).toHaveURL(/\/login$/, {
    timeout: 7000,
  });
});