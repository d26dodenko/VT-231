import pytest

from shop import (
    build_unique_email,
    calculate_cart_total,
    is_valid_email,
    normalize_base_url,
    validate_product_size,
    validate_shipping_data,
)


def test_generated_unique_email_passes_validation():
    email = build_unique_email("  Buyer_Test ", 1700000000, "shop.local")
    assert email == "buyer_test_1700000000@shop.local"
    assert is_valid_email(email) is True


def test_checkout_flow_combines_shipping_size_and_cart_total():
    shipping = validate_shipping_data(
        first_name=" Алексей ",
        last_name=" Смирнов ",
        email=" alexey@example.com ",
        address=" ул. Ленина, д. 10 ",
        city=" Москва ",
        pin_code=" 101000 ",
    )
    size = validate_product_size(" m ")
    cart_items = [
        {"price": 1500.0, "quantity": 2},
        {"price": 500.5, "quantity": 1},
    ]
    total_with_discount = calculate_cart_total(cart_items, discount_percent=10.0)

    assert shipping["pin_code"] == "101000"
    assert size == "M"
    # (3000 + 500.5) * 0.9 = 3150.45
    assert total_with_discount == 3150.45


def test_invalid_shipping_aborts_order_calculation():
    with pytest.raises(ValueError, match="Invalid pin code"):
        validate_shipping_data(
            first_name="Алексей",
            last_name="Смирнов",
            email="alexey@example.com",
            address="ул. Ленина, 10",
            city="Москва",
            pin_code="12AB",
        )


def test_base_url_normalization_for_e2e_target():
    assert normalize_base_url("  https://example.org/app///  ") == "https://example.org/app"
    with pytest.raises(ValueError, match="Base URL cannot be empty"):
        normalize_base_url("   ")
        
def test_cart_total_boundary_discounts_and_negative_values():
    items = [
        {"price": 199.99, "quantity": 2},
        {"price": 50.01, "quantity": 1},
    ]
    assert calculate_cart_total(items, discount_percent=0.0) == 449.99
    assert calculate_cart_total(items, discount_percent=100.0) == 0.0

    with pytest.raises(ValueError, match="Discount must be between 0 and 100"):
        calculate_cart_total(items, discount_percent=105.0)

    with pytest.raises(ValueError, match="Price and quantity must be non-negative"):
        calculate_cart_total([{"price": -10.0, "quantity": 1}])
        
def test_shipping_validation_rejects_blank_fields_and_invalid_email():
    with pytest.raises(ValueError, match="All shipping fields are required"):
        validate_shipping_data(
            first_name="   ",
            last_name="Смирнов",
            email="alexey@example.com",
            address="ул. Ленина, 10",
            city="Москва",
            pin_code="101000",
        )

    with pytest.raises(ValueError, match="Invalid email address"):
        validate_shipping_data(
            first_name="Алексей",
            last_name="Смирнов",
            email="not-an-email",
            address="ул. Ленина, 10",
            city="Москва",
            pin_code="101000",
        )        