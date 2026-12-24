
import { describe, it, expect } from "vitest";
import { filterProducts } from "./search";

const products = [
  { title: "Test T-Shirt", brand: "Nike" },
  { title: "Winter Jacket", brand: "Adidas" },
  { title: "Running Shoes", brand: "Nike" },
];

describe("filterProducts", () => {
  it("находит товар по названию", () => {
    expect(filterProducts(products, "T-Shirt")).toEqual([
      products[0],
    ]);
  });

  it("находит товары по бренду", () => {
    expect(filterProducts(products, "Nike")).toEqual([
      products[0],
      products[2],
    ]);
  });

  it("не учитывает регистр букв", () => {
    expect(filterProducts(products, "WINTER JACKET")).toEqual([
      products[1],
    ]);
  });

  it("игнорирует пробелы по краям запроса", () => {
    expect(filterProducts(products, "  Adidas  ")).toEqual([
      products[1],
    ]);
  });

  it("поддерживает частичное совпадение", () => {
    expect(filterProducts(products, "Sho")).toEqual([
      products[2],
    ]);
  });

  it("возвращает все товары при пустом запросе", () => {
    expect(filterProducts(products, "")).toEqual(products);
  });

  it("возвращает все товары при запросе из пробелов", () => {
    expect(filterProducts(products, "   ")).toEqual(products);
  });

  it("возвращает пустой массив при отсутствии совпадений", () => {
    expect(filterProducts(products, "nonexistent")).toEqual([]);
  });

  it("корректно обрабатывает пустой каталог", () => {
    expect(filterProducts([], "Nike")).toEqual([]);
  });
});
