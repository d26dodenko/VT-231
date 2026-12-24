
import { Page, Locator } from "@playwright/test";

export class CheckoutPage {
  readonly firstNameInput: Locator;
  readonly lastNameInput: Locator;
  readonly emailInput: Locator;
  readonly addressInput: Locator;
  readonly cityInput: Locator;
  readonly pinCodeInput: Locator;
  readonly submitButton: Locator;

  constructor(private page: Page) {
    this.firstNameInput = page.locator('input[name="firstName"]');
    this.lastNameInput = page.locator('input[name="lastName"]');
    this.emailInput = page.locator('input[name="email"]');
    this.addressInput = page.locator('input[name="address"]');
    this.cityInput = page.locator('input[name="city"]');
    this.pinCodeInput = page.locator('input[name="pinCode"]');
    this.submitButton = page.getByRole("button", {
      name: "Place Order",
    });
  }

  async open() {
    await this.page.goto("/checkout");
  }

  async fillShippingForm() {
    await this.firstNameInput.fill("Test");
    await this.lastNameInput.fill("User");
    await this.emailInput.fill("test@example.com");
    await this.addressInput.fill("Test Street 10");
    await this.cityInput.fill("Belgorod");
    await this.pinCodeInput.fill("308000");
  }

  async placeOrder() {
    await this.submitButton.click();
  }
}
