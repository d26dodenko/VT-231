import { expect } from '@playwright/test';

export class AccountPage {
  constructor(page) { this.page = page; }

  async register({ name, email, password }) {
    await this.page.goto('/signup');
    await this.page.getByPlaceholder('Name', { exact: true }).fill(name);
    await this.page.getByPlaceholder('Email', { exact: true }).fill(email);
    await this.page.getByPlaceholder('Password', { exact: true }).fill(password);
    await this.page.getByRole('button', { name: 'Sign Up', exact: true }).click();
  }

  async signIn({ email, password }) {
    await this.page.goto('/login');
    await this.page.locator('form input[type=email]').fill(email);
    await this.page.locator('form input[type=password]').fill(password);
    await this.page.getByRole('button', { name: 'Login', exact: true }).click();
    await expect(this.page.getByRole('heading', { name: 'Products', exact: true })).toBeVisible();
  }

  async signOut() {
    await this.page.getByRole('button', { name: 'Logout', exact: true }).click();
  }
}

export class CataloguePage {
  constructor(page) { this.page = page; }

  product(name) { return this.page.getByRole('heading', { name, exact: true }); }

  async search(query) {
    await this.page.goto('/products');
    await this.page.getByRole('searchbox', { name: 'Search products' }).fill(query);
  }

  async add(name) {
    const response = this.page.waitForResponse((response) =>
      new URL(response.url()).pathname === '/api/cart/add' && response.request().method() === 'POST');
    await this.product(name).locator('..').getByRole('button', { name: 'Add Cart' }).click();
    expect((await response).status()).toBe(201);
  }

  async openCart() {
    await this.page.getByRole('navigation').getByRole('link', { name: 'Cart', exact: true }).click();
  }
}

export class CheckoutPage {
  constructor(page) { this.page = page; }

  async order({ email }) {
    await this.page.getByRole('button', { name: /Proceed to Checkout/i }).click();
    await this.page.getByLabel(/First Name/i).fill('Nikita');
    await this.page.getByLabel(/Last Name/i).fill('Lab');
    await this.page.getByLabel(/Email/i).fill(email);
    await this.page.getByLabel(/Address/i).fill('3 Lab Street');
    await this.page.getByLabel(/City/i).fill('Belgorod');
    await this.page.getByLabel(/Pin Code/i).fill('308000');
    const response = this.page.waitForResponse((response) =>
      new URL(response.url()).pathname === '/api/orders/create' && response.request().method() === 'POST');
    await this.page.getByRole('button', { name: 'Place Order' }).click();
    expect((await response).status()).toBe(201);
  }
}
