import { Page } from "@playwright/test";

export class ProductsPage {
  constructor(private readonly page: Page) {}

  async open() {
    await this.page.goto("/");
  }

  async searchProduct(name: string) {
    await this.page.getByRole("textbox", { name: "Search products" }).fill(name);
  }

  getProduct(name: string) {
    return this.page.getByRole("heading", { name, exact: true });
  }
}
