import assert from 'node:assert/strict';
import test from 'node:test';
import { cartTotal } from '../../src/shop-rules.ts';

test('demonstration: deliberately wrong expected total', () => {
  assert.equal(cartTotal([{ price: 79.9, quantity: 1 }]), 1);
});
