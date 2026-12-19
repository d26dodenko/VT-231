import os
import pytest
from django.contrib.auth.models import User
from django.core.management import call_command
from playwright.sync_api import expect, sync_playwright

from .pages import Account, Catalog, Checkout

EMAIL = "anna@example.org"
PASSWORD = "Fair-breeze-328"


@pytest.fixture
def shop(live_server):
    call_command("loaddata", "catalog", verbosity=0)
    User.objects.create_user(EMAIL, password=PASSWORD)
    return live_server.url


@pytest.fixture
def page(shop, request):
    # Stop the Playwright event loop before Django tears down the database.
    with sync_playwright() as driver:
        browser = driver.chromium.launch(channel=os.getenv("BROWSER_CHANNEL"))
        tab = browser.new_page()
        tab.set_default_timeout(7000)
        try:
            yield tab
        finally:
            tab.screenshot(path=f"reports/screens/{request.node.name}.png", full_page=True)
            browser.close()


@pytest.fixture
def logged_in(shop, page):
    account = Account(page, shop)
    account.submit(EMAIL, PASSWORD)
    expect(page).to_have_url(shop + "/")
    return account


def test_registration(shop, page):
    Account(page, shop).submit("new@example.org", PASSWORD, "Anna")
    expect(page).to_have_url(shop + "/login")
    expect(page.get_by_role("heading", name="Login")).to_be_visible()


def test_login(logged_in, page):
    expect(logged_in.logout).to_be_visible()
    page.get_by_role("navigation").get_by_role("link", name="Cart", exact=True).click()
    expect(page.get_by_text("Your cart is empty")).to_be_visible()


def test_search(shop, page):
    page.goto(shop)
    catalog = Catalog(page)
    tee = page.get_by_role("heading", name="Classic White Tee")
    expect(tee).to_be_visible()
    catalog.search("HoOdIe")
    expect(catalog.titles).to_have_text("Everyday Hoodie")
    expect(tee).to_have_count(0)


def test_cart(logged_in, page):
    Catalog(page).add_hoodie()
    expect(page.get_by_text("Everyday Hoodie", exact=True)).to_be_visible()
    expect(page.get_by_text("Qty: 1")).to_be_visible()
    expect(page.get_by_text("Total: $ 52")).to_be_visible()


def test_checkout(logged_in, page):
    Catalog(page).add_hoodie()
    Checkout(page).order(EMAIL)
    expect(page.get_by_role("heading", name="Order Placed Successfully!")).to_be_visible()
    expect(page.get_by_text("Main 7, Moscow, 123456")).to_be_visible()
    expect(page.get_by_text("Total Price: $52")).to_be_visible()


def test_logout(logged_in, page):
    logged_in.logout.click()
    expect(page).to_have_url(logged_in.url + "/login")
    page.goto(logged_in.url + "/cart")
    expect(page.get_by_role("heading", name="Login")).to_be_visible()

