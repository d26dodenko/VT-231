import pytest
from store.views import Addition, Checkout, Credentials, Registration


@pytest.mark.parametrize("field,value", [
    ("productId", 0), ("productId", 2**63), ("productId", "abc"),
    ("quantity", 0), ("quantity", 101), ("quantity", 1.5),
    ("size", "XXL"), ("size", ""),
])
def test_bad_cart_field(field, value):
    form = Addition(data={"productId": 1, "size": "M", field: value})
    assert not form.is_valid()
    assert set(form.errors) == {field}


@pytest.mark.parametrize("quantity", [1, 100])
def test_quantity_limits(quantity):
    form = Addition(data={"productId": "1", "quantity": quantity, "size": "XL"})
    assert form.is_valid()
    assert form.validated_data["quantity"] == quantity


def test_default_quantity():
    form = Addition(data={"productId": 1, "size": "S"})
    assert form.is_valid()
    assert form.validated_data["quantity"] == 1


@pytest.mark.parametrize("address", ["   ", "a" * 501, None])
def test_bad_address(address):
    assert not Checkout(data={"shippingAddress": address}).is_valid()


def test_address_trim():
    form = Checkout(data={"shippingAddress": " Moscow "})
    assert form.is_valid()
    assert form.validated_data["shippingAddress"] == "Moscow"


def test_invalid_email():
    form = Credentials(data={"email": "invalid", "password": "valid pass"})
    assert not form.is_valid()
    assert "email" in form.errors


def test_password_spaces():
    form = Credentials(data={"email": "a@example.org", "password": " pass "})
    assert form.is_valid()
    assert form.validated_data["password"] == " pass "


def test_registration_requires_name():
    form = Registration(data={"email": "a@example.org", "password": "valid pass"})
    assert not form.is_valid()
    assert set(form.errors) == {"fullName"}
