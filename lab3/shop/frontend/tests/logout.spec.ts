import { test, expect } from "@playwright/test";
import { LoginPage } from "./pages/LoginPage";

test("Выход пользователя из системы", async ({ page, request }) => {
  const loginPage = new LoginPage(page);

  const email = `logout-${Date.now()}@example.com`;
  const password = "Test12345!";

  const registerResponse = await request.post(
    "http://localhost:5001/api/users/register",
    {
      data: {
        fullName: "Yaroslav Test",
        email,
        password,
      },
    }
  );

  expect(registerResponse.status()).toBe(200);

  await loginPage.open();
  await loginPage.login(email, password);

  await expect
    .poll(async () => page.evaluate(() => localStorage.getItem("token")))
    .not.toBeNull();

  await page.getByRole("navigation").getByText("Logout").click();

  await expect
    .poll(async () => page.evaluate(() => localStorage.getItem("token")))
    .toBeNull();
});
