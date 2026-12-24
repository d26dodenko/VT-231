
import { test, expect } from "@playwright/test";

test("Пользователь успешно выходит из системы", async ({ page }) => {
  await page.setViewportSize({
    width: 1280,
    height: 720,
  });

  await page.goto("/");

  await page.evaluate(() => {
    localStorage.setItem("token", "test-token-123");
    localStorage.setItem("userId", "test-user-123");
  });

  await page.reload();

  const logoutButton = page.getByRole("button", {
    name: "Logout",
    exact: true,
  });

  await expect(logoutButton).toBeVisible();

  await logoutButton.click();

  await expect(page).toHaveURL(/\/login$/);

  const session = await page.evaluate(() => ({
    token: localStorage.getItem("token"),
    userId: localStorage.getItem("userId"),
  }));

  expect(session.token).toBeNull();
  expect(session.userId).toBeNull();
});
