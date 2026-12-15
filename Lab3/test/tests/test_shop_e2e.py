import time

from pages.shop_page import ShopPage
from playwright.sync_api import Page, expect


BASE_URL = "http://localhost:5173"
DEFAULT_PASSWORD = "Password123!"


def _register_and_login(page: Page, suffix: str) -> tuple[ShopPage, str]:
    shop = ShopPage(page, base_url=BASE_URL)
    unique_email = f"user_{int(time.time())}_{suffix}@example.com"
    shop.register("Test User", unique_email, DEFAULT_PASSWORD)
    expect(page).to_have_url(f"{BASE_URL}/login", timeout=10000)
    shop.login(unique_email, DEFAULT_PASSWORD)
    expect(page).to_have_url(f"{BASE_URL}/", timeout=10000)
    return shop, unique_email


def _add_product_and_wait(shop: ShopPage, page: Page, product_name: str, size: str | None = None) -> None:
    with page.expect_response(lambda r: "/cart/add" in r.url, timeout=10000):
        shop.add_product_to_cart(product_name, size=size) if "size" in shop.add_product_to_cart.__code__.co_varnames else shop.add_product_to_cart(product_name)


def test_01_user_registration(page: Page):
    shop = ShopPage(page, base_url=BASE_URL)
    unique_email = f"user_{int(time.time())}@example.com"
    shop.register("Test User", unique_email, DEFAULT_PASSWORD)
    expect(page).to_have_url(f"{BASE_URL}/login", timeout=10000)


def test_02_user_login(page: Page):
    _register_and_login(page, "login")


def test_03_find_product_in_catalog(page: Page):
    shop = ShopPage(page, base_url=BASE_URL)
    card = shop.find_product("Graphic Logo T-Shirt")
    expect(card).to_be_visible()
