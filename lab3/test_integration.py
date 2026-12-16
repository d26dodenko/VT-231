import pytest

from shop import create_app


@pytest.fixture
def client():
    return create_app().test_client()


def account(client, action, password="paper-demo"):
    return client.post(
        "/account",
        data={"user": "reader", "password": password, "action": action},
        follow_redirects=True,
    ).text


def test_registration(client):
    assert "от 8 символов" in account(client, "register", "123")
    assert "Аккаунт создан" in account(client, "register")
    assert "Имя занято" in account(client, "register")


def test_password(client):
    account(client, "register")
    assert "Ошибка входа" in account(client, "login", "wrong-password")
    assert "Выйти" in account(client, "login")


def test_guest(client):
    assert client.post("/add", data={"item": "Пенал"}).status_code == 400
    assert client.post("/checkout").status_code == 400


def test_order(client):
    account(client, "register")
    account(client, "login")
    assert client.post("/add", data={"item": "Кисть"}).status_code == 400
    for _ in range(2):
        client.post("/add", data={"item": "Пенал"})
    assert "оформлен на 960 ₽" in client.post("/checkout", follow_redirects=True).text
    assert client.post("/checkout").status_code == 400


def test_logout(client):
    account(client, "register")
    account(client, "login")
    assert "Регистрация" in client.post("/logout", follow_redirects=True).text
