import { test, expect } from "@playwright/test";
import { ProductsPage } from "./pages/ProductsPage";

test("Поиск товара по названию", async ({ page }) => {
  const productsPage = new ProductsPage(page);

  await productsPage.open();
  await productsPage.searchProduct("hoodie");

  await expect(productsPage.getProduct("Black Hoodie")).toBeVisible();

  await expect(productsPage.getProduct("Basic White T-Shirt")).toHaveCount(0);
  await expect(productsPage.getProduct("Blue Jeans")).toHaveCount(0);
});
