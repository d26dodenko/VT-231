import sys, os, pytest
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "Laba_1"))
from delivery import calculate_delivery_cost


@pytest.mark.unit
def test_negative_order_amount():
    with pytest.raises(ValueError):
        calculate_delivery_cost(-1, 5, False)


@pytest.mark.unit
def test_negative_distance():
    with pytest.raises(ValueError):
        calculate_delivery_cost(1000, -1, False)


@pytest.mark.unit
def test_free_delivery_over_5000():
    assert calculate_delivery_cost(5000, 10, False) == 0.0


@pytest.mark.unit
def test_short_distance():
    assert calculate_delivery_cost(1000, 5, False) == 200.0


@pytest.mark.unit
def test_medium_distance():
    assert calculate_delivery_cost(1000, 20, False) == 500.0


@pytest.mark.unit
def test_long_distance():
    assert calculate_delivery_cost(1000, 30, False) == 500.0 + (30 - 20) * 30.0


@pytest.mark.unit
def test_premium_discount():
    assert calculate_delivery_cost(1000, 5, True) == 100.0


@pytest.mark.unit
def test_premium_on_free_delivery():
    assert calculate_delivery_cost(5000, 10, True) == 0.0


@pytest.mark.unit
def test_return_type_is_float():
    assert isinstance(calculate_delivery_cost(1000, 5, False), float)