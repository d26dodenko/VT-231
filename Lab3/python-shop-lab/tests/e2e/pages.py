class ShopNavigation:
    def __init__(self, page):
        self.page = page
        nav = page.get_by_role("navigation", name="Основное")
        self.user = nav.get_by_test_id("current-user")
        self.login = nav.get_by_role("link", name="Вход", exact=True)
        self.basket = nav.get_by_role("link", name="Корзина", exact=True)
        self.logout = nav.get_by_role("button", name="Выйти", exact=True)

    def open_catalog(self):
        self.page.get_by_role("link", name="Каталог", exact=True).click()


class AuthPage:
    def __init__(self, page):
        self.page = page
        self.status = page.get_by_role("status")

    def open_registration(self):
        self.page.goto("/")
        self.page.get_by_role("link", name="Регистрация", exact=True).click()

    def open_login(self):
        self.page.goto("/")
        ShopNavigation(self.page).login.click()

    def _credentials(self, account):
        self.page.get_by_label("Email", exact=True).fill(account["email"])
        self.page.get_by_label("Пароль", exact=True).fill(account["password"])

    def register(self, account):
        self.page.get_by_label("Имя", exact=True).fill(account["name"])
        self._credentials(account)
        self.page.get_by_role("button", name="Зарегистрироваться", exact=True).click()

    def sign_in(self, account):
        self._credentials(account)
        self.page.get_by_role("button", name="Войти", exact=True).click()


class CatalogPage:
    def __init__(self, page):
        self.page = page

    def open(self):
        self.page.goto("/")

    def search(self, query):
        self.page.get_by_label("Поиск товара").fill(query)
        self.page.get_by_role("button", name="Найти", exact=True).click()

    def heading_for(self, title):
        return self.page.get_by_role("heading", name=title, exact=True)

    def add(self, title):
        card = self.page.get_by_role("article").filter(has=self.heading_for(title))
        card.get_by_role("button", name="В корзину", exact=True).click()


class CartPage:
    def __init__(self, page):
        self.page = page
        self.heading = page.get_by_role("heading", name="Корзина", exact=True)
        self.empty = page.get_by_text("Корзина пуста", exact=True)

    def line(self, product):
        heading = self.page.get_by_role("heading", name=product, exact=True)
        return self.page.get_by_role("article").filter(has=heading)

    def checkout(self):
        self.page.get_by_role("link", name="Оформить заказ", exact=True).click()


class CheckoutPage:
    def __init__(self, page):
        self.page = page
        self.confirmation = page.get_by_role("heading", name="Заказ оформлен", exact=True)
        self.order_number = page.get_by_test_id("order-number")

    def submit(self, address):
        self.page.get_by_label("Адрес доставки").fill(address)
        self.page.get_by_role("button", name="Подтвердить заказ", exact=True).click()
