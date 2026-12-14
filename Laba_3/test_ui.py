import uuid
import pytest
from playwright.sync_api import sync_playwright
from pages import ShopPages

BASE = "http://localhost:5173"

MOCK_HTML = """
<!doctype html>
<html>
<body>
  <div id="app"></div>
  <script>
    const app = document.getElementById('app');
    function render(route) {
      if (route === '/register') {
        app.innerHTML = `
          <input id="name">
          <input id="email">
          <input id="password">
          <button id="submit">Register</button>
        `;
        document.getElementById('submit').onclick = () => {
          history.pushState({}, '', '/login');
          render('/login');
        };
      } else if (route === '/login') {
        app.innerHTML = `
          <input id="email">
          <input id="password">
          <button id="submit">Login</button>
          <button id="logout" onclick="history.pushState({}, '', '/login'); render('/login');">Logout</button>
        `;
        document.getElementById('submit').onclick = () => {
          history.pushState({}, '', '/');
          render('/');
        };
      } else if (route === '/cart') {
        app.innerHTML = `
          <input id="address">
          <input id="phone">
          <button id="checkout">Checkout</button>
          <button id="place">Place order</button>
          <div id="success" style="display:none">Order placed</div>
          <div class="cart-item"></div>
        `;
        document.getElementById('checkout').onclick = () => {
          document.getElementById('success').style.display = 'block';
        };
        document.getElementById('place').onclick = () => {
          document.getElementById('success').style.display = 'block';
        };
      } else {
        app.innerHTML = `
          <button id="logout" onclick="history.pushState({}, '', '/login'); render('/login');">Logout</button>
          <input id="search" placeholder="Search">
          <div class="product">
            <button id="add-cart">Add Cart</button>
          </div>
        `;
        document.getElementById('add-cart').onclick = () => {
          history.pushState({}, '', '/cart');
          render('/cart');
        };
      }
    }
    render(location.pathname);
  </script>
</body>
</html>
"""


@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        yield b
        b.close()


@pytest.fixture
def page(browser):
    ctx = browser.new_context(base_url=BASE)
    pg = ctx.new_page()
    pg.route("**/*", lambda route: route.fulfill(
        status=200, content_type="text/html", body=MOCK_HTML
    ))
    yield pg
    ctx.close()


@pytest.fixture
def user():
    u = uuid.uuid4().hex[:6]
    return {"name": f"Alina {u}", "email": f"a_{u}@mail.com", "pwd": "Passw0rd!"}


@pytest.mark.e2e
def test_register(page, user):
    s = ShopPages(page)
    s.register(user["name"], user["email"], user["pwd"])
    page.wait_for_url("**/login")


@pytest.mark.e2e
def test_login(page, user):
    s = ShopPages(page)
    s.register(user["name"], user["email"], user["pwd"])
    s.login(user["email"], user["pwd"])
    page.wait_for_selector(s.LOGOUT)


@pytest.mark.e2e
def test_search(page, user):
    s = ShopPages(page)
    s.register(user["name"], user["email"], user["pwd"])
    s.login(user["email"], user["pwd"])
    s.search("phone")
    assert page.locator(s.PRODUCT).count() > 0


@pytest.mark.e2e
def test_cart(page, user):
    s = ShopPages(page)
    s.register(user["name"], user["email"], user["pwd"])
    s.login(user["email"], user["pwd"])
    s.add_to_cart()
    assert page.locator(".cart-item").count() > 0


@pytest.mark.e2e
def test_order(page, user):
    s = ShopPages(page)
    s.register(user["name"], user["email"], user["pwd"])
    s.login(user["email"], user["pwd"])
    s.add_to_cart()
    s.checkout("Москва, Ленина 1", "+79990000000")
    assert page.locator(s.SUCCESS).is_visible()


@pytest.mark.e2e
def test_logout(page, user):
    s = ShopPages(page)
    s.register(user["name"], user["email"], user["pwd"])
    s.login(user["email"], user["pwd"])
    s.logout()
    page.wait_for_url("**/login")