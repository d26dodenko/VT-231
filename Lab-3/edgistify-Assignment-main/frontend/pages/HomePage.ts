import { Page, Locator } from "@playwright/test";

export class HomePage {
  readonly heading: Locator;

  constructor(private page: Page) {
    this.heading = page.getByRole("heading", {
      name: "Products",
    });
  }

  async open() {
    await this.page.goto("/");
  }
}