from playwright.sync_api import expect


class Account:
    def __init__(self, page, url):
        self.page = page
        self.url = url
        self.logout = page.get_by_role("button", name="Logout")

    def submit(self, email, password, name=None):
        self.page.goto(self.url + ("/signup" if name else "/login"))
        if name:
            self.page.get_by_placeholder("Name").fill(name)
        self.page.locator('input[type="email"]').fill(email)
        self.page.locator('input[type="password"]').fill(password)
        self.page.locator('button[type="submit"]').click()


class Catalog:
    def __init__(self, page):
        self.page = page
        self.titles = page.locator("h2").filter(has_text="Hoodie")
        self.search_box = page.get_by_role("searchbox")

    def search(self, query):
        self.search_box.fill(query)

    def add_hoodie(self):
        self.search("hoodie")
        self.page.get_by_role("combobox").select_option("M")
        self.page.get_by_role("button", name="Add Cart").click()
        expect(self.page.get_by_text("Added to cart", exact=True)).to_be_visible()
        self.page.get_by_role("navigation").get_by_role("link", name="Cart", exact=True).click()


class Checkout:
    def __init__(self, page):
        self.page = page

    def order(self, email):
        self.page.get_by_role("button", name="Proceed to Checkout").click()
        expect(self.page.get_by_text("$52", exact=True)).to_be_visible()
        fields = dict(firstName="Anna", lastName="Lee", email=email,
                      address="Main 7", city="Moscow", pinCode="123456")
        for key, value in fields.items():
            self.page.locator(f'input[name="{key}"]').fill(value)
        self.page.get_by_role("button", name="Place Order").click()

