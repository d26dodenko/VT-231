from pages.base_page import BasePage

class CatalogPage(BasePage):
    def search(self, query):
        self.open("/")
        self.page.fill("input[placeholder*='Search']", query)
        self.page.press("input[placeholder*='Search']", "Enter")

    def add_to_cart(self, product_name):
        self.page.click(f"text={product_name} >> xpath=..//button[contains(., 'Add')]")
