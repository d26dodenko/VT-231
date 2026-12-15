export interface SearchableProduct {
  title: string;
}

export function filterProducts<T extends SearchableProduct>(
  products: T[],
  searchQuery: string
): T[] {
  return products.filter((product) =>
    product.title.toLowerCase().includes(searchQuery.toLowerCase())
  );
}
