
import pytest
from delivery import calculate_delivery_cost


# ---------- Позитивные: бесплатная доставка ----------

def test_free_delivery_from_5000():
    assert calculate_delivery_cost(5000, 10, False) == 0.0


def test_free_delivery_above_5000():
    assert calculate_delivery_cost(10000, 30, False) == 0.0


def test_paid_delivery_below_5000():
    assert calculate_delivery_cost(4999.99, 10, False) == 500.0


# ---------- Позитивные: тарифы по расстоянию ----------

def test_short_distance():
    assert calculate_delivery_cost(1000, 5, False) == 200.0


def test_zero_distance():
    assert calculate_delivery_cost(1000, 0, False) == 200.0


def test_middle_distance_lower_boundary():
    assert calculate_delivery_cost(1000, 5.01, False) == 500.0


def test_middle_distance():
    assert calculate_delivery_cost(1000, 20, False) == 500.0


def test_long_distance():
    assert calculate_delivery_cost(1000, 30, False) == 800.0


def test_long_distance_boundary():
    assert calculate_delivery_cost(1000, 20.01, False) == pytest.approx(500.3)


# ---------- Позитивные: premium-скидка ----------

def test_premium_discount():
    assert calculate_delivery_cost(1000, 10, True) == 250.0


def test_premium_discount_long_distance():
    assert calculate_delivery_cost(1000, 30, True) == 400.0


def test_premium_free_delivery_still_zero():
    assert calculate_delivery_cost(5000, 10, True) == 0.0


# ---------- Негативные ----------

def test_negative_order_amount():
    with pytest.raises(ValueError):
        calculate_delivery_cost(-1, 10, False)


def test_negative_distance():
    with pytest.raises(ValueError):
        calculate_delivery_cost(1000, -1, False)


def test_both_negative():
    with pytest.raises(ValueError):
        calculate_delivery_cost(-1, -1, False)
