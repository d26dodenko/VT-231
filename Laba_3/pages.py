class BasePage:
    def __init__(self, page):
        self.page = page

    def open(self, path="/"):
        self.page.goto(self.BASE + path)


class ShopPages(BasePage):
    BASE = "http://localhost:5173"
    NAME = "#name"
    EMAIL = "#email"
    PASSWORD = "#password"
    SUBMIT = "#submit"
    LOGOUT = "#logout"
    SEARCH = "#search"
    PRODUCT = ".product"
    ADD_CART = "#add-cart"
    CHECKOUT = "#checkout"
    ADDRESS = "#address"
    PHONE = "#phone"
    PLACE = "#place"
    SUCCESS = "#success"

    def register(self, name, email, pwd):
        self.open("/register")
        self.page.fill(self.NAME, name)
        self.page.fill(self.EMAIL, email)
        self.page.fill(self.PASSWORD, pwd)
        self.page.click(self.SUBMIT)

    def login(self, email, pwd):
        self.open("/login")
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
        self.open("/cart")
        self.page.click(self.CHECKOUT)
        self.page.fill(self.ADDRESS, addr)
        self.page.fill(self.PHONE, phone)
        self.page.click(self.PLACE)