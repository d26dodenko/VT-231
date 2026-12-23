type Searchable = { title: string; brand: string };
type Priced = { price: number; quantity: number };

export function searchProducts<T extends Searchable>(products: T[], query: string): T[] {
  const words = query.toLowerCase().trim().split(/\s+/).filter(Boolean);
  if (words.length === 0) return products;

  return products.filter(({ title, brand }) => {
    const text = `${title} ${brand}`.toLowerCase();
    return words.every((word) => text.includes(word));
  });
}

export function cartTotal(items: Priced[]): number {
  return items.reduce((total, { price, quantity }) => total + Math.round(price * 100) * quantity, 0) / 100;
}

export function shippingAddress(address: string, city: string, pinCode: string): string {
  return [address, city, pinCode].map((part) => part.trim()).filter(Boolean).join(', ');
}
