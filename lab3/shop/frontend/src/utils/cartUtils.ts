export interface CartItemPrice {
  price: number;
  quantity: number;
}

export function calculateTotal(items: CartItemPrice[]): number {
  return items.reduce(
    (total, item) => total + item.price * item.quantity,
    0
  );
}
