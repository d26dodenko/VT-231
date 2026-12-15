import { Page } from "@playwright/test";

export class CartPage {
  constructor(private readonly page: Page) {}

  async openProducts() {
    await this.page.goto("/");
  }

  async addProduct(name: string) {
    await this.page
      .locator("div.group")
      .filter({ has: this.page.getByRole("heading", { name, exact: true }) })
      .getByRole("button", { name: "Add Cart" })
      .click();
  }

  async openCart() {
    await this.page
      .getByRole("navigation")
      .getByRole("link", { name: "Cart" })
      .click();
  }

  getCartProduct(name: string) {
  return this.page.getByRole("heading", { name, exact: true }).first();
}
}
