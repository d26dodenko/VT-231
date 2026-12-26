import pytest
from pages.login_page import LoginPage

BASE_URL = "http://localhost:3000"

@pytest.mark.asyncio
async def test_login(page):
    login = LoginPage(page)
    await login.navigate(BASE_URL)
    await login.login("test@example.com", "password123")
    assert page.url != f"{BASE_URL}/login"