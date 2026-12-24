
interface CartItem {
  price: number;
  quantity: number;
}

export const calculateCartTotal = (items: CartItem[]): number => {
  return items.reduce(
    (total, item) => total + item.price * item.quantity,
    0
  );
};
