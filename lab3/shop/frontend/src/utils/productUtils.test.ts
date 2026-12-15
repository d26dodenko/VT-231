import { describe, it, expect } from "vitest";
import { filterProducts } from "./productUtils";

const products = [
  { title: "Basic White T-Shirt" },
  { title: "Black Hoodie" },
  { title: "Blue Jeans" },
];

describe("Поиск товаров", () => {
  it("Возвращает все товары при пустом запросе", () => {
    expect(filterProducts(products, "")).toEqual(products);
  });

  it("Находит товар по полному названию", () => {
    expect(filterProducts(products, "Black Hoodie")).toEqual([
      { title: "Black Hoodie" },
    ]);
  });

  it("Находит товар по части названия", () => {
    expect(filterProducts(products, "hood")).toEqual([
      { title: "Black Hoodie" },
    ]);
  });

  it("Не учитывает регистр букв", () => {
    expect(filterProducts(products, "HOODIE")).toEqual([
      { title: "Black Hoodie" },
    ]);
  });

  it("Возвращает пустой массив, если товар не найден", () => {
    expect(filterProducts(products, "Laptop")).toEqual([]);
  });

  it("Возвращает пустой массив для пустого каталога", () => {
    expect(filterProducts([], "hoodie")).toEqual([]);
  });
});
