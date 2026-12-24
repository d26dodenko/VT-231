
import { type Page, type Locator } from "@playwright/test";

export class ProductsPage {
  readonly page: Page;
  readonly searchInput: Locator;
  readonly emptyMessage: Locator;

  constructor(page: Page) {
    this.page = page;
    this.searchInput = page.getByRole("searchbox", {
      name: "Search products",
    });
    this.emptyMessage = page.getByText("No products found", {
      exact: true,
    });
  }

  async open() {
    await this.page.goto("/");
  }

  async search(query: string) {
    await this.searchInput.fill(query);
  }

  product(title: string): Locator {
    return this.page.getByRole("heading", {
      name: title,
      exact: true,
    });
  }
}
