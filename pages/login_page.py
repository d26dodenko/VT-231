from pages.base_page import BasePage

class LoginPage(BasePage):
    def login(self, email, password):
        self.open("/login")
        self.page.fill("input[name='email']", email)
        self.page.fill("input[name='password']", password)
        self.page.click("button[type='submit']")

    def logout(self):
        self.page.click("text=Logout")
