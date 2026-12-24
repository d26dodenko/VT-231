
import { describe, it, expect } from "vitest";
import { calculateCartTotal } from "./cart";

describe("calculateCartTotal", () => {
  it("рассчитывает стоимость одного товара", () => {
    const items = [
      { price: 25, quantity: 2 },
    ];

    expect(calculateCartTotal(items)).toBe(50);
  });

  it("рассчитывает стоимость нескольких товаров", () => {
    const items = [
      { price: 25, quantity: 2 },
      { price: 60, quantity: 1 },
      { price: 10, quantity: 3 },
    ];

    expect(calculateCartTotal(items)).toBe(140);
  });

  it("возвращает ноль для пустой корзины", () => {
    expect(calculateCartTotal([])).toBe(0);
  });
});
