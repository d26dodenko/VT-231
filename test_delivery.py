import pytest
from delivery import calculate_delivery_cost

def test_free_delivery_from_5000():
    assert calculate_delivery_cost(5000, 10, False) == 0.0

def test_paid_delivery_below_5000():
    assert calculate_delivery_cost(4999.99, 10, False) == 500.0

def test_short_distance():
    assert calculate_delivery_cost(1000, 5, False) == 200.0

def test_middle_distance():
    assert calculate_delivery_cost(1000, 20, False) == 500.0

def test_long_distance():
    assert calculate_delivery_cost(1000, 30, False) == 800.0

def test_premium_discount():
    assert calculate_delivery_cost(1000, 10, True) == 250.0

def test_negative_order_amount():
    with pytest.raises(ValueError):
        calculate_delivery_cost(-1, 10, False)

def test_negative_distance():
    with pytest.raises(ValueError):
        calculate_delivery_cost(1000, -1, False)

# Дополнительные граничные случаи
def test_zero_order_and_zero_distance():
    assert calculate_delivery_cost(0, 0, False) == 200.0

def test_premium_free_delivery():
    assert calculate_delivery_cost(5000, 100, True) == 0.0
