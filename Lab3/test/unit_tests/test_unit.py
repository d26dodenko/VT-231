import pytest
from shop import (
    build_unique_email,
    calculate_cart_total,
    is_valid_email,
    normalize_base_url,
    validate_product_size,
    validate_shipping_data,
)


def test_01_normalize_base_url_strips_trailing_slash():
    assert normalize_base_url("  http://localhost:5173/  ") == "http://localhost:5173"


def test_02_normalize_base_url_empty_raises():
    with pytest.raises(ValueError, match="Base URL cannot be empty"):
        normalize_base_url("   ")


def test_03_build_unique_email_formats_correctly():
    assert build_unique_email("User", 1700000000) == "user_1700000000@example.com"


def test_04_build_unique_email_empty_prefix_raises():
    with pytest.raises(ValueError, match="Email prefix cannot be empty"):
        build_unique_email("  ", 1700000000)


@pytest.mark.parametrize(
    ("email", "expected"),
    [
        ("ivan@example.com", True),
        ("user_123@shop.org", True),
        ("invalid-email", False),
        ("user@", False),
    ],
)
def test_05_is_valid_email(email: str, expected: bool):
    assert is_valid_email(email) is expected


def test_06_validate_product_size_normalizes_case():
    assert validate_product_size(" xl ") == "XL"

