class LoginPage:
    def __init__(self, page):
        self.page = page

    async def navigate(self, url):
        await self.page.goto(url)

    async def login(self, email, password):
        await self.page.fill('input[name="email"]', email)
        await self.page.fill('input[name="password"]', password)
        await self.page.click('button[type="submit"]')