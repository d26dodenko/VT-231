import os
from pathlib import Path
from threading import Thread

import pytest
from playwright.sync_api import expect, sync_playwright
from werkzeug.serving import make_server

from shop import create_app


class ShopPage:
    def __init__(self, page):
        self.page = page
        self.notice = page.get_by_role("status")
        self.cart = page.get_by_role("heading", level=2)
        self.items = page.get_by_role("article")

    def click(self, name):
        self.page.get_by_role("button", name=name, exact=True).click()

    def account(self, action, password="paper-demo"):
        self.page.get_by_label("Имя").fill("reader")
        self.page.get_by_label("Пароль").fill(password)
        self.click(action)

    def search(self, term):
        self.page.get_by_label("Поиск").fill(term)
        self.click("Найти")

    def capture(self, name):
        Path("screenshots").mkdir(exist_ok=True)
        self.page.screenshot(path=f"screenshots/{name}.png")


@pytest.fixture
def shop():
    server = make_server("127.0.0.1", 0, create_app())
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
            page = browser.new_page(viewport={"width": 1100, "height": 680})
            page.goto(f"http://127.0.0.1:{server.server_port}")
            yield ShopPage(page)
            browser.close()
    finally:
        server.shutdown()
        thread.join()
        server.server_close()


def test_purchase(shop):
    shop.account("Регистрация")
    expect(shop.notice).to_have_text("Аккаунт создан")
    shop.account("Войти")
    expect(shop.cart).to_have_text("Корзина · 0 ₽")
    shop.search("блок")
    expect(shop.items).to_have_count(1)
    expect(shop.items).to_contain_text("Блокнот")
    shop.click("В корзину")
    try:
        expect(shop.cart).to_have_text(
            f"Корзина · {os.getenv('EXPECTED_PRICE', '320')} ₽", timeout=2000
        )
    except AssertionError:
        shop.capture("failed-cart")
        raise
    shop.capture("cart")
    shop.click("Оформить заказ")
    expect(shop.notice).to_have_text("Заказ №1 оформлен на 320 ₽")
    expect(shop.cart).to_have_text("Корзина · 0 ₽")
    shop.capture("order")
    shop.click("Выйти")
    expect(shop.page.get_by_label("Имя")).to_be_visible()
    expect(shop.cart).to_have_count(0)


def test_wrong_password(shop):
    shop.account("Регистрация")
    shop.account("Войти", "wrong-password")
    expect(shop.notice).to_have_text("Ошибка входа")
    expect(shop.cart).to_have_count(0)
