import { test, expect } from "@playwright/test";
import { LoginPage } from "./pages/LoginPage";
import { CartPage } from "./pages/CartPage";
import { CheckoutPage } from "./pages/CheckoutPage";

test("Оформление заказа", async ({ page, request }) => {
  const loginPage = new LoginPage(page);
  const cartPage = new CartPage(page);
  const checkoutPage = new CheckoutPage(page);

  const email = `checkout-${Date.now()}@example.com`;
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
  await checkoutPage.openCheckout();

  await expect(
    page.getByRole("heading", { name: "Checkout" })
  ).toBeVisible();

  await checkoutPage.fillShippingAddress();
  await checkoutPage.placeOrder();

  await expect(page).toHaveURL(/\/placed$/);
});
