from pages.base_page import BasePage

class CartPage(BasePage):
    def open_cart(self):
        self.open("/cart")

    def checkout(self):
        self.page.click("text=Checkout")
