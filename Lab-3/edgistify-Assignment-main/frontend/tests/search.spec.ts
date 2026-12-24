
import { test, expect } from "@playwright/test";
import { ProductsPage } from "./pages/ProductsPage";

test("Пользователь успешно находит товар", async ({ page }) => {
  await page.route("**/api/products", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify([
        {
          _id: "product-1",
          title: "Test T-Shirt",
          price: 25,
          images: ["https://example.com/shirt.jpg"],
          sizes: ["M", "L"],
          brand: "Test Brand",
          discount: "0",
          rating: 5,
          reviews: "10",
        },
        {
          _id: "product-2",
          title: "Winter Jacket",
          price: 80,
          images: ["https://example.com/jacket.jpg"],
          sizes: ["M", "L"],
          brand: "Winter Brand",
          discount: "0",
          rating: 4,
          reviews: "5",
        },
      ]),
    });
  });

  const productsPage = new ProductsPage(page);

  await productsPage.open();

  await expect(productsPage.product("Test T-Shirt")).toBeVisible();
  await expect(productsPage.product("Winter Jacket")).toBeVisible();

  await productsPage.search("t-shirt");

  await expect(productsPage.product("Test T-Shirt")).toBeVisible();
  await expect(productsPage.product("Winter Jacket")).toHaveCount(0);

  await productsPage.search("Winter Brand");

  await expect(productsPage.product("Winter Jacket")).toBeVisible();
  await expect(productsPage.product("Test T-Shirt")).toHaveCount(0);

  await productsPage.search("nonexistent product");

  await expect(productsPage.emptyMessage).toBeVisible();

  await productsPage.search("");

  await expect(productsPage.product("Test T-Shirt")).toBeVisible();
  await expect(productsPage.product("Winter Jacket")).toBeVisible();
});
