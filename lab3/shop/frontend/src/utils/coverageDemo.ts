export function calculateDiscount(price: number): number {
  if (price > 100) {
    return price * 0.9;
  }

  return price;
}

export function calculateDelivery(price: number): number {
  if (price >= 50) {
    return 0;
  }

  return 10;
}

export function calculateBonus(price: number): number {
  if (price > 200) {
    return 20;
  }

  return 5;
}
