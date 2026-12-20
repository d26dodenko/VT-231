import pytest
from delivery import calculate_delivery_cost
#позитивные тесты
def test_calc_delivery_short():
#TC - 01
    assert calculate_delivery_cost(4500, 4, False) == 200.0
def test_calc_delivery_middle():
#TC - 02
    assert calculate_delivery_cost(4500, 10, False) == 500.0
def test_calc_delivery_long():
#TC - 03
    assert calculate_delivery_cost(4000, 30, False) == 800.0
#проверка бесплатной доставки
def test_free_delivery_from_5k():
#TC - 04
    assert calculate_delivery_cost(5000, 10, False) == 0.0
def test_free_delivery_more_5k():
#TC - 05
    assert calculate_delivery_cost(5001, 30, True) == 0.0
#граничные тесты
def test_calc_delivery_5km():
#TC - 06
    assert calculate_delivery_cost(4999, 5, False) == 200.0
def test_calc_delivery_more_5km():
#TC - 07
    assert calculate_delivery_cost(4999, 5.01, False) == 500.0
def test_calc_delivery_20km():
#TC - 08
    assert calculate_delivery_cost(4999, 20, False) == 500.0
def test_calc_delivery_more_20km():
#TC - 09
    assert calculate_delivery_cost(4999, 20.01, False) == pytest.approx(500.3)
#проверка скидки премиум
def test_premium_short_dist():
#TC - 10
    assert calculate_delivery_cost(4500, 4, True) == 100.0
def test_premium_middle_dist():
#TC - 11
    assert calculate_delivery_cost(4500, 10, True) == 250.0
def test_premium_long_dist():
#TC - 12
    assert calculate_delivery_cost(4500, 30, True) == 400.0
def test_premium_free_delivery():
#TC - 13
    assert calculate_delivery_cost(5000, 5, True) == 0.0
#негативные тесты
def test_error_cost():
#TC - 14
    with pytest.raises(ValueError):
        calculate_delivery_cost(-1, 10, True)
def test_error_dist():
#ТС - 15
    with pytest.raises(ValueError):
        calculate_delivery_cost(5000, -1, True)