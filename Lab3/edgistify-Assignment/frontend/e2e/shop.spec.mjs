import { randomUUID } from 'node:crypto';
import { expect, test } from '@playwright/test';
import { ShopPage } from './shop.page.mjs';

const API = process.env.VITE_API_URL ?? 'http://127.0.0.1:5000/api';
const ITEM = 'CI Backpack';
const OTHER_ITEM = 'CI Mug';

function newUser() {
    return {
        name: 'Lab Test User',
        email: `e2e-${randomUUID()}@example.com`,
        password: 'LabTest_1234!',
    };
}

async function registerViaApi(request) {
    const user = newUser();
    // Если контроллер ожидает fullName, поменяйте здесь name → fullName.
    const response = await request.post(`${API}/users/register`, { data: user });
    await expect(response, 'Подготовка учётной записи через API').toBeOK();
    return user;
}

async function signIn(shop, request) {
    await shop.open();
    await shop.login(await registerViaApi(request));
    await expect(shop.byId('nav-logout')).toBeVisible();
}

test('регистрация: новая учётная запись позволяет войти', async ({ page }) => {
    const shop = new ShopPage(page);
    const user = newUser();
    await shop.open();

    const registration = page.waitForResponse((response) =>
        response.request().method() === 'POST' &&
        new URL(response.url()).pathname === '/api/users/register'
    );

    await shop.signUp(user);
    expect((await registration).ok()).toBe(true);
    await expect(shop.byId('login-email')).toBeVisible();

    await shop.byId('login-email').fill(user.email);
    await shop.byId('login-password').fill(user.password);
    await shop.byId('login-submit').click();
    await expect(shop.byId('nav-logout')).toBeVisible();
});

test('вход: пользователь авторизован после перезагрузки', async ({
                                                                     page, request,
                                                                 }) => {
    const shop = new ShopPage(page);
    await signIn(shop, request);
    await page.reload();
    await expect(shop.byId('nav-logout')).toBeVisible();
});

test('поиск: совпадение остаётся, другой товар скрывается', async ({ page }) => {
    const shop = new ShopPage(page);
    await shop.open();
    await expect(shop.productCard(ITEM)).toBeVisible();
    await expect(shop.productCard(OTHER_ITEM)).toBeVisible();

    await shop.search('backpack');
    await expect(shop.productCard(ITEM)).toBeVisible();
    await expect(shop.productCard(OTHER_ITEM)).toHaveCount(0);

    await shop.search('');
    await expect(shop.productCard(OTHER_ITEM)).toBeVisible();
});

test('корзина: новый товар добавляется в количестве 1', async ({
                                                                   page, request,
                                                               }) => {
    const shop = new ShopPage(page);
    await signIn(shop, request);
    await shop.addProduct(ITEM);
    await shop.openCart();

    const row = shop.cartItem(ITEM);
    await expect(row).toBeVisible();
    // Для <input> используйте toHaveValue('1') вместо toHaveText.
    await expect(row.getByTestId('cart-quantity')).toHaveText('1');
});

test('заказ: появляется подтверждение, корзина очищается', async ({
                                                                      page, request,
                                                                  }) => {
    const shop = new ShopPage(page);
    await signIn(shop, request);
    await shop.addProduct(ITEM);
    await shop.openCart();
    await expect(shop.cartItem(ITEM)).toBeVisible();

    await shop.checkout('10 Test Street, Test City');
    await expect(shop.byId('order-success')).toBeVisible();
    await shop.openCart();
    await expect(shop.byId('cart-empty')).toBeVisible();
    await expect(shop.byId('cart-item')).toHaveCount(0);
});

test('выход: гостю недоступна корзина даже после прямого перехода', async ({
                                                                               page, request,
                                                                           }) => {
    const shop = new ShopPage(page);
    await signIn(shop, request);
    await shop.logout();
    await expect(shop.byId('nav-login')).toBeVisible();

    await page.goto('/cart');
    await expect(shop.byId('login-email')).toBeVisible();
    await expect(shop.byId('nav-logout')).toHaveCount(0);
});