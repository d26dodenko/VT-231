import { describe, it, expect } from "vitest";
import { calculateTotal } from "./cartUtils";

describe("Расчёт стоимости корзины", () => {
  it("Возвращает ноль для пустой корзины", () => {
    expect(calculateTotal([])).toBe(0);
  }); 
  
  it("Рассчитывает стоимость одного товара", () => {
    expect(calculateTotal([{ price: 20, quantity: 1 }])).toBe(20);
  });


  it("Учитывает количество товара", () => {
    expect(calculateTotal([{ price: 20, quantity: 3 }])).toBe(60);
  });

  it("Суммирует стоимость нескольких товаров", () => {
    const items = [
      { price: 20, quantity: 2 },
      { price: 50, quantity: 1 },
    ];

    expect(calculateTotal(items)).toBe(90);
  });

  it("Правильно рассчитывает дробную стоимость", () => {
    expect(calculateTotal([{ price: 19.99, quantity: 2 }])).toBeCloseTo(39.98);
  });

  it("Учитывает товар с нулевым количеством", () => {
    expect(calculateTotal([{ price: 100, quantity: 0 }])).toBe(0);
  });
});
