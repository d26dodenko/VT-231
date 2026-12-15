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