
import { test, expect } from "@playwright/test";
import { CheckoutPage } from "../pages/CheckoutPage";

test("Пользователь успешно оформляет заказ", async ({ page }) => {
  await page.addInitScript(() => {
    localStorage.setItem("token", "test-token-123");
    localStorage.setItem("userId", "test-user-123");
  });

  await page.route("**/api/cart", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify([
        {
          _id: "cart-item-123",
          title: "Test T-Shirt",
          price: 25,
          quantity: 1,
          img1: "https://example.com/image.jpg",
        },
      ]),
    });
  });

  await page.route("**/api/orders/create", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        message: "Order placed successfully!",
      }),
    });
  });

  const checkoutPage = new CheckoutPage(page);

  await checkoutPage.open();

  await checkoutPage.fillShippingForm();

  await checkoutPage.placeOrder();

  await expect(page).toHaveURL(/\/placed$/);
});
