
import { test, expect } from "@playwright/test";

test("Пользователь добавляет товар в корзину", async ({ page }) => {
  await page.addInitScript(() => {
    localStorage.setItem("token", "test-token-123");
    localStorage.setItem("userId", "test-user-123");
  });

  await page.route("**/api/products", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify([
        {
          _id: "product-123",
          title: "Test T-Shirt",
          price: 25,
          images: ["https://example.com/image.jpg"],
          sizes: ["M", "L"],
          brand: "Test Brand",
          discount: "0",
          rating: 5,
          reviews: "10",
        },
      ]),
    });
  });

  await page.route("**/api/cart/add", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        message: "Product added to cart",
      }),
    });
  });

  // Подменяем получение содержимого корзины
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

  // Открываем магазин
  await page.goto("/");

  await expect(page.getByText("Test T-Shirt")).toBeVisible();

  // Добавляем товар
  await page.getByRole("button", { name: /Add Cart/ }).click();

  // Переходим в корзину
  await page.goto("/cart");

  // Проверяем содержимое корзины
  await expect(
    page.getByRole("heading", { name: "Your Cart" })
  ).toBeVisible();

  await expect(page.getByText("Test T-Shirt")).toBeVisible();
  await expect(page.getByText("Qty: 1")).toBeVisible();
});
