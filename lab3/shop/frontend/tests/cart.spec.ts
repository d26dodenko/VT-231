import { test, expect } from "@playwright/test";
import { LoginPage } from "./pages/LoginPage";
import { CartPage } from "./pages/CartPage";

test("Добавление товара в корзину", async ({ page, request }) => {
  const loginPage = new LoginPage(page);
  const cartPage = new CartPage(page);

  const email = `cart-${Date.now()}@example.com`;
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

  await cartPage.openProducts();
  await cartPage.addProduct("Black Hoodie");
  await cartPage.openCart();

  await expect(cartPage.getCartProduct("Black Hoodie")).toBeVisible();
});
