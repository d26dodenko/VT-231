
interface SearchableProduct {
  title: string;
  brand: string;
}

export const filterProducts = <T extends SearchableProduct>(
  products: T[],
  query: string
): T[] => {
  const normalizedQuery = query.trim().toLowerCase();

  if (!normalizedQuery) {
    return products;
  }

  return products.filter(
    (product) =>
      product.title.toLowerCase().includes(normalizedQuery) ||
      product.brand.toLowerCase().includes(normalizedQuery)
  );
};
