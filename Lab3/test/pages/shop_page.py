from playwright.sync_api import Page, expect


class ShopPage:
    def __init__(self, page: Page, base_url: str = "http://localhost:5173"):
        self.page = page
        self.base_url = base_url

    def open_home(self):
        self.page.goto(f"{self.base_url}/")
        return self

    # 1. Регистрация
    def register(self, name: str, email: str, password: str):
        self.page.goto(f"{self.base_url}/signup")
        self.page.get_by_placeholder("Name").fill(name)
        self.page.get_by_placeholder("Email").fill(email)
        self.page.get_by_placeholder("Password").fill(password)
        self.page.get_by_role("button", name="Sign Up").click()
        return self

    # 2. Вход в систему
    def login(self, email: str, password: str):
        self.page.goto(f"{self.base_url}/login")
        self.page.locator('input[type="email"]').fill(email)
        self.page.locator('input[type="password"]').fill(password)
        self.page.get_by_role("button", name="Login").click()
        return self

    # 3. Поиск / подбор товара в каталоге
    def find_product(self, name: str = "Graphic Logo T-Shirt"):
        self.page.goto(f"{self.base_url}/products")
        return (
            self.page.locator("div")
            .filter(has_text=name)
            .filter(has=self.page.get_by_role("button", name="Add Cart"))
            .last
        )

    # 4. Добавление товара в корзину
    def add_product_to_cart(self, name: str = "Graphic Logo T-Shirt", size: str | None = None):
        card = self.find_product(name)
        if size:
            card.locator("select").select_option(size)
        card.get_by_role("button", name="Add Cart").first.click()
        return self

    # 5. Оформление заказа
    def checkout(
        self,
        first_name: str,
        last_name: str,
        email: str,
        address: str,
        city: str,
        pin_code: str,
    ):
        self.page.goto(f"{self.base_url}/cart")
        self.page.get_by_role("button", name="Proceed to Checkout").click()

        self.page.locator('input[name="firstName"]').fill(first_name)
        self.page.locator('input[name="lastName"]').fill(last_name)
        self.page.locator('input[name="email"]').fill(email)
        self.page.locator('input[name="address"]').fill(address)
        self.page.locator('input[name="city"]').fill(city)


        try:
            pin_value = str(int(pin_code))
        except ValueError:
            pin_value = pin_code
        self.page.locator('input[name="pinCode"]').fill(pin_value)


        cod = self.page.get_by_label("Cash On Delivery")
        if cod.count() > 0:
            try:
                cod.check(timeout=3000)
            except Exception: # noqa: BLE001
                self.page.get_by_text("Cash On Delivery").click()
        else:
            cod_text = self.page.get_by_text("Cash On Delivery")
            if cod_text.count() > 0:
                cod_text.first.click()

        place_order = self.page.get_by_role("button", name="Place Order")
        print(f"DEBUG: Place Order disabled? {place_order.is_disabled()}", flush=True)


        expect(place_order).to_be_enabled(timeout=10000)
        place_order.click()
        return self

    # 6. Выход из системы
    def logout(self):
        logout_el = self.page.get_by_role("button", name="Logout")
        if logout_el.count() > 0:
            logout_el.first.click()
        else:
            logout_link = self.page.get_by_role("link", name="Logout")
            if logout_link.count() > 0:
                logout_link.first.click()
            else:
                self.page.evaluate(
                    "() => { localStorage.removeItem('token'); localStorage.removeItem('userId'); }"
                )
                self.page.goto(f"{self.base_url}/login")
        return self