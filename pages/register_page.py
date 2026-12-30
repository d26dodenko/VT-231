from pages.base_page import BasePage

class RegisterPage(BasePage):
    def register(self, email, password):
        self.open("/register")
        self.page.fill("input[name='email']", email)
        self.page.fill("input[name='password']", password)
        self.page.click("button[type='submit']")
