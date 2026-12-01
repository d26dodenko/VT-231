
import pytest
from delivery import calculate_delivery_cost


def test_free_delivery():
    assert calculate_delivery_cost(5000, 10, False) == 0


def test_delivery_up_to_5_km():
    assert calculate_delivery_cost(1000, 5, False) == 200


def test_delivery_up_to_20_km():
    assert calculate_delivery_cost(1000, 10, False) == 500


def test_delivery_over_20_km():
    assert calculate_delivery_cost(1000, 30, False) == 800


def test_premium_discount():
    assert calculate_delivery_cost(1000, 10, True) == 250


def test_premium_free_delivery():
    assert calculate_delivery_cost(5000, 10, True) == 0


def test_zero_order_amount():
    assert calculate_delivery_cost(0, 3, False) == 200


def test_zero_distance():
    assert calculate_delivery_cost(1000, 0, False) == 200


def test_negative_order_amount():
    with pytest.raises(ValueError):
        calculate_delivery_cost(-100, 10, False)


def test_negative_distance():
    with pytest.raises(ValueError):
        calculate_delivery_cost(1000, -5, False)


def test_distance_exactly_20_km():
    assert calculate_delivery_cost(1000, 20, False) == 500


def test_distance_over_20_by_one_km():
    assert calculate_delivery_cost(1000, 21, False) == 530
