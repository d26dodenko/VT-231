import assert from 'node:assert/strict';
import { after, before, test } from 'node:test';
import { randomUUID } from 'node:crypto';
import { startShop } from '../../scripts/shop.mjs';

let shop;

before(async () => { shop = await startShop(); });
after(async () => { await shop?.close(); });

async function api(path, { method = 'GET', body, token } = {}) {
  const headers = {};
  if (body) headers['Content-Type'] = 'application/json';
  if (token) headers.Authorization = `Bearer ${token}`;
  const response = await fetch(`${shop.baseURL}/api${path}`, {
    method, headers, body: body && JSON.stringify(body),
  });
  return { status: response.status, data: await response.json() };
}

function credentials() {
  return { fullName: 'Lab Buyer', email: `${randomUUID()}@example.test`, password: 'Local-fixture-918' };
}

async function account() {
  const user = credentials();
  assert.equal((await api('/users/register', { method: 'POST', body: user })).status, 200);
  const login = await api('/users/login', { method: 'POST', body: user });
  assert.equal(login.status, 200);
  return login.data;
}

async function firstProduct() {
  const products = await api('/products');
  assert.equal(products.status, 200);
  return products.data[0];
}

async function addItem(user, product) {
  return api('/cart/add', {
    method: 'POST',
    token: user.token,
    body: {
      userId: user.userId, productId: product._id, title: product.title,
      images: product.images, size: 'M', price: product.price, quantity: 1,
    },
  });
}

test('registers a buyer and logs in using the saved account', async () => {
  const user = await account();
  assert.ok(user.userId);
  assert.ok(user.token);
});

test('rejects a second registration with the same email', async () => {
  const body = credentials();
  assert.equal((await api('/users/register', { method: 'POST', body })).status, 200);
  const duplicate = await api('/users/register', { method: 'POST', body });
  assert.equal(duplicate.status, 400);
  assert.equal(duplicate.data.message, 'Email already exists');
});

test('returns the seeded catalogue', async () => {
  const result = await api('/products');
  assert.equal(result.status, 200);
  assert.deepEqual(result.data.map(({ title }) => title).sort(), ['Canvas Backpack', 'Cotton T-Shirt', 'Trail Sneakers']);
});

test('returns persisted product details by ID', async () => {
  const product = await firstProduct();
  const details = await api(`/products/${product._id}`);
  assert.equal(details.status, 200);
  assert.equal(details.data.price, product.price);
  assert.deepEqual(details.data.sizes, ['S', 'M', 'L']);
});

test('adds an item and reads it back through the cart API', async () => {
  const user = await account();
  const product = await firstProduct();
  assert.equal((await addItem(user, product)).status, 201);
  const cart = await api('/cart', { token: user.token });
  assert.equal(cart.status, 200);
  assert.equal(cart.data.length, 1);
  assert.equal(cart.data[0].productId, product._id);
  assert.equal(cart.data[0].size, 'M');
});

test('removes an item from the buyer’s own cart', async () => {
  const user = await account();
  const created = await addItem(user, await firstProduct());
  assert.equal(created.status, 201);
  const item = created.data.cartItem;
  assert.equal((await api(`/cart/remove/${item._id}`, { method: 'DELETE', token: user.token })).status, 200);
  assert.deepEqual((await api('/cart', { token: user.token })).data, []);
});

test('creates an order and reads the saved purchase', async () => {
  const user = await account();
  const product = await firstProduct();
  const added = await addItem(user, product);
  assert.equal(added.status, 201);
  const { images, title, productId, quantity, price } = added.data.cartItem;
  const created = await api('/orders/create', { method: 'POST', token: user.token,
    body: { products: [{ images, title, productId, quantity, price }], totalPrice: price, shippingAddress: '3 Lab Street, Belgorod, 308000' },
  });
  assert.equal(created.status, 201);
  const orders = await api('/orders/get', { token: user.token });
  assert.equal(orders.status, 200);
  assert.equal(orders.data[0]._id, created.data.order._id);
  assert.equal(orders.data[0].totalPrice, price);
});

test('rejects an empty order for a signed-in buyer', async () => {
  const user = await account();
  const result = await api('/orders/create', { method: 'POST', token: user.token, body: { products: [] } });
  assert.equal(result.status, 400);
});
