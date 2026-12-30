import os
from playwright.sync_api import Page

BASE_URL = os.getenv("APP_URL", "http://localhost:3000")

class BasePage:
    def __init__(self, page: Page):
        self.page = page

    def open(self, path=""):
        self.page.goto(BASE_URL + path, wait_until="domcontentloaded")
