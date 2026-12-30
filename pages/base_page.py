from playwright.sync_api import Page

class BasePage:
    BASE_URL = "https://edgistify-frontend.onrender.com"

    def __init__(self, page: Page):
        self.page = page

    def open(self, path=""):
        self.page.goto(self.BASE_URL + path)
