import pytest
import requests
from api_client import BookerClient


@pytest.fixture(scope="module")
def client():
    c = BookerClient()
    c.auth()
    return c


VALID = {
    "firstname": "Ivan",
    "lastname": "Petrov",
    "totalprice": 150,
    "depositpaid": True,
    "bookingdates": {"checkin": "2025-01-01", "checkout": "2025-01-10"},
    "additionalneeds": "Breakfast",
}


def test_ping(client):
    r = client.ping()
    assert r.status_code in (200, 201)


def test_auth_ok(client):
    r = client.auth()
    assert r.status_code == 200
    assert "token" in r.json()


def test_auth_bad(client):
    r = client.auth(password="wrong")
    assert r.status_code in (200, 401)
    assert "reason" in r.json() or "token" not in r.json()


def test_full_chain(client):
    r = client.create_booking(VALID)
    assert r.status_code == 200
    body = r.json()
    assert "bookingid" in body
    bid = body["bookingid"]

    assert client.get_booking(bid).status_code == 200

    updated = dict(VALID)
    updated["firstname"] = "Petr"
    assert client.update_put(bid, updated).json()["firstname"] == "Petr"

    assert client.update_patch(bid, {"firstname": "Sidor"}).json()["firstname"] == "Sidor"

    assert client.delete(bid).status_code in (200, 201, 204)
    assert client.get_booking(bid).status_code == 404


def test_nonexistent_id(client):
    assert client.get_booking(99999999).status_code == 404


def test_invalid_token(client):
    r = client.create_booking(VALID)
    bid = r.json()["bookingid"]
    resp = requests.put(
        f"{client.base_url}/booking/{bid}",
        json=VALID,
        headers={"Content-Type": "application/json", "Cookie": "token=invalid"},
        timeout=10,
    )
    assert resp.status_code in (401, 403)


def test_invalid_json(client):
    r = requests.post(
        f"{client.base_url}/booking",
        data="{bad json",
        headers={"Content-Type": "application/json"},
        timeout=10,
    )
    assert r.status_code in (400, 500)


def test_wrong_type(client):
    p = dict(VALID)
    p["totalprice"] = "abc"
    r = client.create_booking(p)
    assert r.status_code in (200, 400)


def test_missing_fields(client):
    r = client.create_booking({"firstname": "Ivan"})
    assert r.status_code in (200, 400, 500)


def test_empty_string(client):
    p = dict(VALID)
    p["firstname"] = ""
    assert client.create_booking(p).status_code in (200, 400)


def test_long_string(client):
    p = dict(VALID)
    p["firstname"] = "A" * 1000
    assert client.create_booking(p).status_code in (200, 400)


def test_zero_price(client):
    p = dict(VALID)
    p["totalprice"] = 0
    assert client.create_booking(p).status_code in (200, 400)


def test_negative_price(client):
    p = dict(VALID)
    p["totalprice"] = -100
    assert client.create_booking(p).status_code in (200, 400)


def test_checkout_before_checkin(client):
    p = dict(VALID)
    p["bookingdates"] = {"checkin": "2025-01-10", "checkout": "2025-01-01"}
    assert client.create_booking(p).status_code in (200, 400)


def test_bad_date_format(client):
    p = dict(VALID)
    p["bookingdates"] = {"checkin": "01/01/2025", "checkout": "10/01/2025"}
    assert client.create_booking(p).status_code in (200, 400)
