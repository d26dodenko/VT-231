import re
import sqlite3

import pytest

from shop import create_app

USER = {"name": "Тестовый Пользователь", "email": "qa@example.org", "password": "Valid123456!"}


@pytest.fixture
def app(tmp_path):
    return create_app({
        "TESTING": True, "DATABASE": str(tmp_path / "shop.sqlite3"),
        "SECRET_KEY": "testing-only-random-key-for-local-tests",
        "BCRYPT_ROUNDS": 4, "SEED_DEMO": True, "SESSION_COOKIE_SECURE": False,
    })


@pytest.fixture
def client(app):
    return app.test_client()


def api_auth(client, user=USER):
    assert client.post("/api/users/register", json=user).status_code == 201
    response = client.post("/api/users/login", json=user)
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json['token']}"}


def form(client, path, values, prepare=None):
    page = client.get(prepare or path)
    csrf = re.search(r'name="csrf" value="([^"]+)"', page.get_data(as_text=True))
    assert csrf is not None
    return client.post(path, data={"csrf": csrf[1], **values}, follow_redirects=True)


def test_api_registration_duplicate_and_bcrypt(client, app):
    result = client.post("/api/users/register", json=USER)
    assert result.status_code == 201
    assert set(result.json) == {"id", "name", "email"}
    with sqlite3.connect(app.config["DATABASE"]) as db:
        digest = db.execute("SELECT password_hash FROM users").fetchone()[0]
    assert digest.startswith(b"$2b$") and USER["password"].encode() not in digest
    assert client.post("/api/users/register", json={**USER, "email": "QA@example.org"}).status_code == 409


def test_api_rejects_bad_login_and_payload(client):
    assert client.post("/api/users/login", json=[]).status_code == 400
    assert client.post("/api/users/login", json=USER).status_code == 401
    api_auth(client)
    assert client.post("/api/users/login", json={**USER, "password": "NotThePassword"}).status_code == 401


def test_protected_api_rejects_missing_and_invalid_token(client):
    assert client.get("/api/cart/").status_code == 401
    assert client.get("/api/orders/", headers={"Authorization": "Bearer invalid"}).status_code == 401


def test_catalog_search_is_case_insensitive(client):
    response = client.get("/api/products", query_string={"q": "кЛАВ"})
    assert [p["name"] for p in response.json] == ["Клавиатура"]
    assert client.get("/api/products", query_string={"q": "несуществующий"}).json == []


def test_cart_merge_delete_and_total(client):
    headers = api_auth(client)
    for body in [{"product_id": 1}, {"product_id": 1, "quantity": 2}]:
        assert client.post("/api/cart/add", headers=headers, json=body).status_code == 201
    cart = client.get("/api/cart/", headers=headers).json
    assert cart["items"][0]["quantity"] == 3
    assert cart["total"] == 1047000
    assert client.delete("/api/cart/1", headers=headers).status_code == 204
    assert client.get("/api/cart/", headers=headers).json["items"] == []


@pytest.mark.parametrize("body, status", [
    ({"product_id": 1, "quantity": 0}, 400), ({"product_id": 999}, 404),
    ({"product_id": 3}, 409),
])
def test_cart_rejects_invalid_lines(client, body, status):
    headers = api_auth(client)
    assert client.post("/api/cart/add", headers=headers, json=body).status_code == status


def test_order_persists_with_correct_total_and_clears_cart(client):
    headers = api_auth(client)
    assert client.post("/api/cart/add", headers=headers, json={
        "product_id": 2, "quantity": 2,
    }).status_code == 201
    result = client.post("/api/orders/place", headers=headers, json={"address": "Ленина, 10"})
    assert result.status_code == 201
    assert result.json["total"] == 318000
    assert result.json["products"][0]["price"] == 159000
    assert result.json["payment_status"] == result.json["order_status"] == "Pending"
    assert client.get("/api/orders/", headers=headers).json == [result.json]
    assert client.get("/api/cart/", headers=headers).json["items"] == []
    assert client.get("/api/products").json[1]["stock"] == 98
    assert client.post("/api/orders/place", headers=headers, json={"address": "Ленина, 10"}).status_code == 409


def test_order_rolls_back_when_one_item_runs_out(client, app):
    headers = api_auth(client)
    for pid in (1, 2):
        assert client.post("/api/cart/add", headers=headers, json={"product_id": pid}).status_code == 201
    with sqlite3.connect(app.config["DATABASE"]) as db:
        db.execute("UPDATE products SET stock = 0 WHERE id = 2")
    assert client.post("/api/orders/place", headers=headers, json={"address": "Ленина, 10"}).status_code == 409
    assert client.get("/api/orders/", headers=headers).json == []
    assert len(client.get("/api/cart/", headers=headers).json["items"]) == 2
    assert client.get("/api/products").json[0]["stock"] == 100


def test_cart_and_order_history_are_isolated(client):
    first = api_auth(client)
    second = api_auth(client, {**USER, "email": "second@example.org"})
    assert client.post("/api/cart/add", headers=first, json={"product_id": 1}).status_code == 201
    assert client.get("/api/cart/", headers=second).json["items"] == []
    assert client.post("/api/orders/place", headers=first, json={"address": "Ленина, 10"}).status_code == 201
    assert client.get("/api/orders/", headers=second).json == []


def test_web_checkout_and_logout(client):
    assert "Аккаунт создан" in form(client, "/signup", USER).get_data(as_text=True)
    assert "Корзина" in form(client, "/login", USER).get_data(as_text=True)
    assert client.get("/api/cart/").status_code == 401
    assert "Количество: 1" in form(client, "/cart/add/1", {}, prepare="/").get_data(as_text=True)
    assert "Корзина пуста" in form(client, "/cart/remove/1", {}, prepare="/cart").get_data(as_text=True)
    form(client, "/cart/add/1", {}, prepare="/")
    checked = form(client, "/checkout", {"address": "Ленина, 10"})
    assert "Заказ оформлен" in checked.get_data(as_text=True)
    assert client.get("/orders/999").status_code == 404
    assert "Вход" in form(client, "/logout", {}, prepare="/").get_data(as_text=True)
    assert client.get("/cart").headers["Location"].endswith("/login")


def test_web_blocks_post_without_csrf(client):
    assert client.post("/signup", data=USER).status_code == 400
