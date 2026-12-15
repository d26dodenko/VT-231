import { Page } from "@playwright/test";

export class CheckoutPage {
  constructor(private readonly page: Page) {}

  async openCheckout() {
    await this.page
      .getByRole("navigation")
      .getByRole("link", { name: "Cart" })
      .click();

    await this.page.getByRole("button", { name: "Proceed to Checkout" }).click();
  }

  async fillShippingAddress() {
    await this.page.locator('input[name="firstName"]').fill("Yaroslav");
    await this.page.locator('input[name="lastName"]').fill("Test");
    await this.page.locator('input[name="email"]').fill("yaroslav.test001@example.com");
    await this.page.locator('input[name="address"]').fill("Test Street 10");
    await this.page.locator('input[name="city"]').fill("Belgorod");
    await this.page.locator('input[name="pinCode"]').fill("308000");
  }

  async placeOrder() {
    await this.page.getByRole("button", { name: "Place Order" }).click();
  }
}
