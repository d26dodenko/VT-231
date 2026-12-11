import re
from uuid import uuid4

import pytest
from playwright.sync_api import expect

from tests.e2e.pages import AuthPage, CartPage, CatalogPage, CheckoutPage, ShopNavigation


@pytest.fixture
def account():
    return {
        "name": "UI Пользователь",
        "email": f"e2e-{uuid4().hex}@example.org",
        "password": "E2eTestPassword123!",
    }


@pytest.fixture
def registered(page, account):
    response = page.request.post("/api/users/register", data=account)
    assert response.status == 201, response.text()
    return account


@pytest.fixture
def signed_in(page, registered):
    auth = AuthPage(page)
    auth.open_login()
    auth.sign_in(registered)
    expect(ShopNavigation(page).user).to_have_text(registered["name"])


def test_registration(page, account):
    auth = AuthPage(page)
    auth.open_registration()
    auth.register(account)
    expect(auth.status).to_have_text("Аккаунт создан")
    expect(page.get_by_role("heading", name="Вход", exact=True)).to_be_visible()


def test_login(page, registered):
    auth = AuthPage(page)
    auth.open_login()
    auth.sign_in(registered)
    expect(ShopNavigation(page).user).to_have_text(registered["name"])
    expect(ShopNavigation(page).basket).to_be_visible()


def test_product_search(page):
    catalog = CatalogPage(page)
    catalog.open()
    expect(catalog.heading_for("Мышь")).to_be_visible()
    catalog.search("клав")
    expect(catalog.heading_for("Клавиатура")).to_be_visible()
    expect(catalog.heading_for("Мышь")).to_have_count(1)


def test_add_to_cart(page, signed_in):
    CatalogPage(page).add("Клавиатура")
    basket = CartPage(page)
    expect(basket.heading).to_be_visible()
    expect(basket.line("Клавиатура")).to_contain_text("Количество: 1")


def test_checkout(page, signed_in):
    CatalogPage(page).add("Мышь")
    CartPage(page).checkout()
    checkout = CheckoutPage(page)
    checkout.submit("Москва, ул. Примерная, д. 10")
    expect(checkout.confirmation).to_be_visible()
    expect(checkout.order_number).to_have_text(re.compile(r"^Заказ №[1-9]\d*$"))
    ShopNavigation(page).basket.click()
    expect(CartPage(page).empty).to_be_visible()


def test_logout(page, signed_in):
    navigation = ShopNavigation(page)
    navigation.logout.click()
    expect(navigation.login).to_be_visible()
    expect(navigation.user).to_have_count(0)
    page.goto("/cart")
    expect(page.get_by_role("heading", name="Вход", exact=True)).to_be_visible()
