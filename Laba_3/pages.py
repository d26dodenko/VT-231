class BasePage:
    def __init__(self, page):
        self.page = page

    def open(self, url):
        self.page.goto(url)


class ShopPages(BasePage):
    # селекторы — поправь под реальный сайт через F12
    NAME = "input[name='name']"
    EMAIL = "input[name='email']"
    PASSWORD = "input[name='password']"
    SUBMIT = "button[type='submit']"
    LOGOUT = "button.logout"
    SEARCH = "input[placeholder*='Search']"
    PRODUCT = ".product-card"
    ADD_CART = ".product-card button"
    CHECKOUT = "button.checkout"
    ADDRESS = "input[name='address']"
    PHONE = "input[name='phone']"
    PLACE = "button.place-order"
    SUCCESS = ".order-success"

    def register(self, name, email, pwd):
        self.page.goto("/register")
        self.page.fill(self.NAME, name)
        self.page.fill(self.EMAIL, email)
        self.page.fill(self.PASSWORD, pwd)
        self.page.click(self.SUBMIT)

    def login(self, email, pwd):
        self.page.goto("/login")
        self.page.fill(self.EMAIL, email)
        self.page.fill(self.PASSWORD, pwd)
        self.page.click(self.SUBMIT)

    def logout(self):
        self.page.click(self.LOGOUT)

    def search(self, text):
        self.page.fill(self.SEARCH, text)
        self.page.keyboard.press("Enter")

    def add_to_cart(self):
        self.page.click(self.ADD_CART)

    def checkout(self, addr, phone):
        self.page.goto("/cart")
        self.page.click(self.CHECKOUT)
        self.page.fill(self.ADDRESS, addr)
        self.page.fill(self.PHONE, phone)
        self.page.click(self.PLACE)