import os
import uuid
import pytest
from pages.register_page import RegisterPage
from pages.login_page import LoginPage
from pages.catalog_page import CatalogPage
from pages.cart_page import CartPage

pytestmark = [
    pytest.mark.e2e,
    pytest.mark.skipif(
        not os.getenv("APP_URL"),
        reason="Set APP_URL to a running app to execute E2E tests",
    ),
]


def unique_email():
    return f"user_{uuid.uuid4().hex[:8]}@example.com"


def test_register(page):
    RegisterPage(page).register(unique_email(), "Passw0rd!")
    page.wait_for_selector("text=Logout")


def test_login_logout(page):
    email = unique_email()
    RegisterPage(page).register(email, "Passw0rd!")

    login = LoginPage(page)
    login.login(email, "Passw0rd!")
    page.wait_for_selector("text=Logout")

    login.logout()
    page.wait_for_selector("text=Login")


def test_search_add_cart_checkout(page):
    catalog = CatalogPage(page)
    catalog.search("laptop")
    page.wait_for_timeout(1000)

    catalog.add_to_cart("Laptop")
    CartPage(page).open_cart()
    page.wait_for_selector("text=Checkout")
    CartPage(page).checkout()
    page.wait_for_selector("text=Order")