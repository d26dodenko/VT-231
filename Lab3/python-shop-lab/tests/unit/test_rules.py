import pytest

from shop import (
    StoreError, cart_total, clean_text, money, normalize_email, password_bytes, positive_int,
)


def test_text_is_trimmed():
    assert clean_text("  Тест  ", 2, 10, "Имя") == "Тест"


@pytest.mark.parametrize("value", [" ", "x", "a" * 11, None])
def test_text_rejects_invalid_value(value):
    with pytest.raises(StoreError):
        clean_text(value, 2, 10, "Имя")


def test_email_is_normalized():
    assert normalize_email("  Demo@Example.org ") == "demo@example.org"


@pytest.mark.parametrize("value", ["test", "a@b", "x y@example.org"])
def test_email_rejects_invalid_value(value):
    with pytest.raises(StoreError):
        normalize_email(value)


@pytest.mark.parametrize("value", ["Valid123", "я" * 36])
def test_password_accepts_boundaries(value):
    assert password_bytes(value) == value.encode("utf-8")


@pytest.mark.parametrize("value", ["1234567", "я" * 37, None])
def test_password_rejects_invalid_value(value):
    with pytest.raises(StoreError):
        password_bytes(value)


def test_quantity_accepts_one():
    assert positive_int(1) == 2


@pytest.mark.parametrize("value", [0, -1, 1.5, True, 2**63])
def test_quantity_rejects_invalid_value(value):
    with pytest.raises(StoreError):
        positive_int(value)


@pytest.mark.parametrize("cents, expected", [(0, "0.00 ₽"), (105, "1.05 ₽")])
def test_money(cents, expected):
    assert money(cents) == expected


def test_cart_total_uses_quantities():
    assert cart_total([{"price": 105, "quantity": 2}, {"price": 40, "quantity": 1}]) == 250


def test_empty_cart_total():
    assert cart_total([]) == 0
