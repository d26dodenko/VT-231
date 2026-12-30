from validators import (
    validate_email,
    validate_price,
    validate_password,
    calculate_total,
)

def test_valid_email():
    assert validate_email("user@example.com")

def test_invalid_email_no_at():
    assert not validate_email("userexample.com")

def test_invalid_email_none():
    assert not validate_email(None)

def test_valid_price():
    assert validate_price(10.5)

def test_invalid_price_negative():
    assert not validate_price(-5)

def test_invalid_price_string():
    assert not validate_price("abc")

def test_valid_password():
    assert validate_password("Passw0rd!")

def test_short_password():
    assert not validate_password("123")

def test_invalid_password_none():
    assert not validate_password(None)

def test_calculate_total_empty():
    assert calculate_total([]) == 0.0

def test_calculate_total_sum():
    assert calculate_total([10, 20, 30]) == 60.0

def test_calculate_total_discount():
    assert calculate_total([100, 50], 0.1) == 135.0
