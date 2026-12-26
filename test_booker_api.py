import requests
import pytest

BASE = "https://restful-booker.herokuapp.com"

token = None
booking_id = None


def test_health_ping():
    """GET /ping — проверка работоспособности"""
    r = requests.get(f"{BASE}/ping")
    assert r.status_code == 201


def test_auth():
    """POST /auth — получение токена"""
    global token
    r = requests.post(f"{BASE}/auth", json={"username": "admin", "password": "password123"})
    assert r.status_code == 200
    data = r.json()
    assert "token" in data
    token = data["token"]


def test_create_booking():
    """POST /booking — создание бронирования"""
    global booking_id
    payload = {
        "firstname": "Jim",
        "lastname": "Brown",
        "totalprice": 111,
        "depositpaid": True,
        "bookingdates": {"checkin": "2025-01-01", "checkout": "2025-01-02"},
        "additionalneeds": "Breakfast"
    }
    r = requests.post(f"{BASE}/booking", json=payload)
    assert r.status_code == 200
    data = r.json()
    assert "bookingid" in data
    booking_id = data["bookingid"]


def test_get_booking():
    """GET /booking/{id} — получение бронирования"""
    r = requests.get(f"{BASE}/booking/{booking_id}")
    assert r.status_code == 200
    assert r.json()["firstname"] == "Jim"


def test_update_booking_put():
    """PUT /booking/{id} — полное обновление"""
    payload = {
        "firstname": "James",
        "lastname": "Brown",
        "totalprice": 222,
        "depositpaid": False,
        "bookingdates": {"checkin": "2025-02-01", "checkout": "2025-02-02"},
        "additionalneeds": "Lunch"
    }
    r = requests.put(
        f"{BASE}/booking/{booking_id}",
        json=payload,
        headers={"Cookie": f"token={token}"}
    )
    assert r.status_code == 200
    assert r.json()["firstname"] == "James"


def test_partial_update_patch():
    """PATCH /booking/{id} — частичное обновление"""
    r = requests.patch(
        f"{BASE}/booking/{booking_id}",
        json={"firstname": "Jimmy"},
        headers={"Cookie": f"token={token}"}
    )
    assert r.status_code == 200
    assert r.json()["firstname"] == "Jimmy"


def test_delete_booking():
    """DELETE /booking/{id} — удаление"""
    r = requests.delete(
        f"{BASE}/booking/{booking_id}",
        headers={"Cookie": f"token={token}"}
    )
    # Особенность Restful-Booker: возвращает 201 вместо 204
    assert r.status_code == 201


def test_get_deleted_returns_404():
    """GET удалённого бронирования — 404"""
    r = requests.get(f"{BASE}/booking/{booking_id}")
    assert r.status_code == 404


def test_invalid_auth():
    """POST /auth с неверным паролем — особенность: 200 + reason"""
    r = requests.post(f"{BASE}/auth", json={"username": "wrong", "password": "wrong"})
    assert r.status_code == 200
    assert "reason" in r.json()


def test_no_token_put():
    """PUT без токена — 403"""
    r = requests.put(f"{BASE}/booking/1", json={"firstname": "X"})
    assert r.status_code == 403


def test_nonexistent_booking():
    """GET несуществующего ID — 404"""
    r = requests.get(f"{BASE}/booking/99999999")
    assert r.status_code == 404


def test_invalid_json():
    """Некорректный JSON — 400"""
    r = requests.post(
        f"{BASE}/booking",
        data="{invalid json",
        headers={"Content-Type": "application/json"}
    )
    assert r.status_code == 400


def test_wrong_type_totalprice():
    """totalprice как строка — API не валидирует тип (дефект)"""
    payload = {
        "firstname": "A",
        "lastname": "B",
        "totalprice": "not_a_number",
        "depositpaid": True,
        "bookingdates": {"checkin": "2025-01-01", "checkout": "2025-01-02"}
    }
    r = requests.post(f"{BASE}/booking", json=payload)
    # Фактическое поведение API: возвращает 200 вместо 400/500
    assert r.status_code == 200


def test_missing_required_field():
    """Отсутствует firstname — 500 (особенность API)"""
    payload = {
        "lastname": "B",
        "totalprice": 100,
        "depositpaid": True,
        "bookingdates": {"checkin": "2025-01-01", "checkout": "2025-01-02"}
    }
    r = requests.post(f"{BASE}/booking", json=payload)
    assert r.status_code in (400, 500)


def test_empty_strings():
    """Пустые строки — API принимает (особенность)"""
    payload = {
        "firstname": "",
        "lastname": "",
        "totalprice": 0,
        "depositpaid": True,
        "bookingdates": {"checkin": "2025-01-01", "checkout": "2025-01-02"}
    }
    r = requests.post(f"{BASE}/booking", json=payload)
    assert r.status_code == 200


def test_totalprice_zero():
    """totalprice = 0 — граничное значение"""
    payload = {
        "firstname": "Zero",
        "lastname": "Price",
        "totalprice": 0,
        "depositpaid": False,
        "bookingdates": {"checkin": "2025-01-01", "checkout": "2025-01-02"}
    }
    r = requests.post(f"{BASE}/booking", json=payload)
    assert r.status_code == 200


def test_checkout_before_checkin():
    """checkout раньше checkin — API не проверяет логику дат (дефект)"""
    payload = {
        "firstname": "Bad",
        "lastname": "Dates",
        "totalprice": 100,
        "depositpaid": True,
        "bookingdates": {"checkin": "2025-12-31", "checkout": "2025-01-01"}
    }
    r = requests.post(f"{BASE}/booking", json=payload)
    assert r.status_code == 200


def test_invalid_date_format():
    """Невалидный формат даты — API принимает (дефект)"""
    payload = {
        "firstname": "Bad",
        "lastname": "Format",
        "totalprice": 100,
        "depositpaid": True,
        "bookingdates": {"checkin": "not-a-date", "checkout": "2025-01-02"}
    }
    r = requests.post(f"{BASE}/booking", json=payload)
    assert r.status_code == 200