
def calculate_delivery_cost(order_amount, distance_km, is_premium):
    """
    Рассчитывает стоимость доставки заказа.

    order_amount — стоимость заказа в рублях.
    distance_km — расстояние доставки в километрах.
    is_premium — премиум-статус клиента.
    """

    if order_amount < 0 or distance_km < 0:
        raise ValueError("Стоимость заказа и расстояние не могут быть отрицательными")

    if order_amount >= 5000:
        return 0

    if distance_km <= 5:
        delivery_cost = 200
    elif distance_km <= 20:
        delivery_cost = 500
    else:
        delivery_cost = 500 + (distance_km - 20) * 30

    if is_premium:
        delivery_cost *= 0.5

    return delivery_cost
