from validators import validate_price, calculate_total

def test_cart_flow():
    items = [100, 200]
    assert all(validate_price(p) for p in items)
    total = calculate_total(items, 0.0)
    assert total == 300.0

def test_cart_with_discount():
    items = [50, 150]
    assert calculate_total(items, 0.2) == 160.0
