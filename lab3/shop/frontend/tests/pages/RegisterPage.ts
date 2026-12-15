import { Page } from "@playwright/test";

export class RegisterPage {
  constructor(private readonly page: Page) {}


async open() {
  await this.page.goto("/");
  await this.page
    .getByRole("navigation")
    .getByRole("link", { name: "Login" })
    .click();

  await this.page.getByText("Sign Up", { exact: true }).click();
}

  async register(name: string, email: string, password: string) {
    await this.page.getByPlaceholder("Name").fill(name);
    await this.page.getByPlaceholder("Email").fill(email);
    await this.page.getByPlaceholder("Password").fill(password);
    await this.page.getByRole("button", { name: "Sign Up" }).click();
  }
}
