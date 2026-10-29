import pytest

from delivery import calculate_delivery_cost


@pytest.mark.parametrize(
    "amount, distance, premium, expected",
    [
        pytest.param(0, 0, False, 200, id="TC01"),
        pytest.param(100, 5, False, 200, id="TC02"),
        pytest.param(100, 5.01, False, 500, id="TC03"),
        pytest.param(100, 20, False, 500, id="TC04"),
        pytest.param(100, 20.01, False, 500.3, id="TC05"),
        pytest.param(1500, 32, False, 860, id="TC06"),
        pytest.param(200, 3, True, 100, id="TC07"),
        pytest.param(3000, 10, True, 250, id="TC08"),
        pytest.param(200, 22.5, True, 287.5, id="TC09"),
        pytest.param(4999.99, 10, False, 500, id="TC10"),
        pytest.param(5000, 50, False, 0, id="TC11"),
        pytest.param(5100, 1, True, 0, id="TC12"),
        pytest.param(-0.01, 3, False, "order_amount", id="TC13"),
        pytest.param(5000, -0.01, True, "distance_km", id="TC14"),
        pytest.param(-1, -1, False, "order_amount", id="TC15"),
    ],
)
def test_delivery(amount, distance, premium, expected):
    if isinstance(expected, str):
        with pytest.raises(ValueError, match=f"^{expected} must be >= 0$"):
            calculate_delivery_cost(amount, distance, premium)
    else:
        assert calculate_delivery_cost(amount, distance, premium) == pytest.approx(
            expected
        )
