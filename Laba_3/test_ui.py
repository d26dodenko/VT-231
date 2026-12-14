import uuid
import pytest
from playwright.sync_api import sync_playwright
from pages import ShopPages

BASE = "http://localhost:3000"


@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        yield b
        b.close()


@pytest.fixture
def page(browser):
    ctx = browser.new_context(base_url=BASE)
    pg = ctx.new_page()
    yield pg
    ctx.close()


@pytest.fixture
def user():
    u = uuid.uuid4().hex[:6]
    return {"name": f"Alina {u}", "email": f"a_{u}@mail.com", "pwd": "Passw0rd!"}


@pytest.mark.e2e
def test_register(page, user):
    ShopPages(page).register(user["name"], user["email"], user["pwd"])
    page.wait_for_url("**/login")


@pytest.mark.e2e
def test_login(page, user):
    s = ShopPages(page)
    s.register(user["name"], user["email"], user["pwd"])
    s.login(user["email"], user["pwd"])
    page.wait_for_selector(s.LOGOUT)


@pytest.mark.e2e
def test_search(page, user):
    s = ShopPages(page)
    s.register(user["name"], user["email"], user["pwd"])
    s.login(user["email"], user["pwd"])
    s.search("phone")
    assert page.locator(s.PRODUCT).count() > 0


@pytest.mark.e2e
def test_cart(page, user):
    s = ShopPages(page)
    s.register(user["name"], user["email"], user["pwd"])
    s.login(user["email"], user["pwd"])
    s.add_to_cart()
    page.goto("/cart")
    assert page.locator(".cart-item").count() > 0


@pytest.mark.e2e
def test_order(page, user):
    s = ShopPages(page)
    s.register(user["name"], user["email"], user["pwd"])
    s.login(user["email"], user["pwd"])
    s.add_to_cart()
    s.checkout("Москва, Ленина 1", "+79990000000")
    assert page.locator(s.SUCCESS).is_visible()


@pytest.mark.e2e
def test_logout(page, user):
    s = ShopPages(page)
    s.register(user["name"], user["email"], user["pwd"])
    s.login(user["email"], user["pwd"])
    s.logout()
    page.wait_for_url("**/login")