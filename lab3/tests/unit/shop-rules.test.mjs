import test from 'node:test';
import assert from 'node:assert/strict';
import { cartTotal, searchProducts, shippingAddress } from '../../src/shop-rules.ts';

const products = [
  { title: 'Trail Sneakers', brand: 'Northwind' },
  { title: 'Canvas Backpack', brand: 'Atlas' },
  { title: 'Cotton T-Shirt', brand: 'Northwind' },
];

for (const [query, expected] of [
  ['', [0, 1, 2]],
  ['  ', [0, 1, 2]],
  ['TRAIL', [0]],
  ['  CANVAS  ', [1]],
  ['northwind', [0, 2]],
  ['atlas backpack', [1]],
  ['Sneakers  Northwind', [0]],
  ['cotton\tnorthwind', [2]],
  ['Sneakers Atlas', []],
  ['sandals', []],
  ['t-shirt', [2]],
  ['ackp', [1]],
]) {
  test(`search: ${JSON.stringify(query)}`, () => {
    assert.deepEqual(searchProducts(products, query), expected.map((index) => products[index]));
  });
}

for (const [rows, expected] of [
  [[], 0],
  [[[79.9, 1]], 79.9],
  [[[49.5, 2]], 99],
  [[[79.9, 1], [49.5, 2]], 178.9],
  [[[0.1, 1], [0.2, 1]], 0.3],
  [[[12.34, 3]], 37.02],
  [[[0, 1], [20, 1]], 20],
  [[[0.01, 100]], 1],
]) {
  test(`total: ${JSON.stringify(rows)}`, () => {
    const items = rows.map(([price, quantity]) => ({ price, quantity }));
    assert.equal(cartTotal(items), expected);
  });
}

for (const [fields, expected] of [
  [['3 Lab Street', 'Belgorod', '308000'], '3 Lab Street, Belgorod, 308000'],
  [['  3 Lab Street  ', ' Belgorod ', ' 308000 '], '3 Lab Street, Belgorod, 308000'],
  [['', 'Belgorod', '308000'], 'Belgorod, 308000'],
  [['3 Lab Street', ' ', ''], '3 Lab Street'],
  [['', '', ''], ''],
  [['Main St.', 'Dover', '01234'], 'Main St., Dover, 01234'],
]) {
  test(`address: ${JSON.stringify(fields)}`, () => assert.equal(shippingAddress(...fields), expected));
}
