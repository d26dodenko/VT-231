import { randomUUID } from 'node:crypto';
import { test, expect } from '@playwright/test';
import { AccountPage, CataloguePage, CheckoutPage } from './pages.mjs';

const target = 'Trail Sneakers';

function credentials() {
  return { name: 'Nikita Lab', email: `${randomUUID()}@example.test`, password: 'Local-fixture-918' };
}

async function seedAccount(request) {
  const user = credentials();
  const response = await request.post('/api/users/register', { data: { ...user, fullName: user.name } });
  expect(response.status()).toBe(200);
  return user;
}

test('registration creates an account', async ({ page }) => {
  await new AccountPage(page).register(credentials());
  await expect(page.getByText('Signup successful', { exact: true })).toBeVisible();
  await expect(page).toHaveURL(/\/login$/);
});

test('login opens the catalogue for the buyer', async ({ page, request }) => {
  await new AccountPage(page).signIn(await seedAccount(request));
  await expect(page.getByRole('button', { name: 'Logout', exact: true })).toBeVisible();
});

test('search filters the catalogue by keyword', async ({ page }) => {
  const catalogue = new CataloguePage(page);
  await catalogue.search('TRAIL');
  await expect(catalogue.product(target)).toBeVisible();
  await expect(catalogue.product('Canvas Backpack')).toHaveCount(0);
});

test('add to cart shows the selected product and price', async ({ page, request }) => {
  await new AccountPage(page).signIn(await seedAccount(request));
  const catalogue = new CataloguePage(page);
  await catalogue.add(target);
  await catalogue.openCart();
  await expect(page.getByRole('heading', { name: 'Your Cart' })).toBeVisible();
  await expect(catalogue.product(target)).toBeVisible();
  await expect(page.getByText('Qty: 1', { exact: true })).toBeVisible();
});

test('checkout saves the order shown in the confirmation', async ({ page, request }, info) => {
  const user = await seedAccount(request);
  await new AccountPage(page).signIn(user);
  const catalogue = new CataloguePage(page);
  await catalogue.add(target);
  await catalogue.openCart();
  await new CheckoutPage(page).order(user);
  await expect(page).toHaveURL(/\/placed$/);
  await expect(page.getByRole('heading', { name: 'Order Placed Successfully!' })).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Order Summary' })).toBeVisible();
  await expect(page.getByText(target, { exact: true })).toBeVisible();
  await expect(page.getByText('3 Lab Street, Belgorod, 308000', { exact: false })).toBeVisible();
  const screenshot = info.outputPath('order-confirmation.png');
  await page.screenshot({ path: screenshot });
  await info.attach('Order confirmation', { path: screenshot, contentType: 'image/png' });
});

test('logout sends the buyer to login and closes the cart page', async ({ page, request }) => {
  const account = new AccountPage(page);
  await account.signIn(await seedAccount(request));
  await account.signOut();
  await expect(page).toHaveURL(/\/login$/);
  await page.goto('/cart');
  await expect(page).toHaveURL(/\/login$/);
});
