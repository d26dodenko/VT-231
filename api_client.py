import requests

BASE_URL = "https://restful-booker.herokuapp.com"


class BookerClient:
    def __init__(self, base_url=BASE_URL):
        self.base_url = base_url
        self.token = None

    def auth(self, username="admin", password="password123"):
        r = requests.post(
            f"{self.base_url}/auth",
            json={"username": username, "password": password},
            timeout=10,
        )
        if r.status_code == 200 and "token" in r.json():
            self.token = r.json()["token"]
        return r

    def headers(self):
        return {
            "Content-Type": "application/json",
            "Cookie": f"token={self.token}" if self.token else "",
        }

    def ping(self):
        return requests.get(f"{self.base_url}/ping", timeout=10)

    def get_bookings(self, params=None):
        return requests.get(
            f"{self.base_url}/booking", params=params, timeout=10
        )

    def get_booking(self, booking_id):
        return requests.get(
            f"{self.base_url}/booking/{booking_id}", timeout=10
        )

    def create_booking(self, payload):
        return requests.post(
            f"{self.base_url}/booking", json=payload, timeout=10
        )

    def update_put(self, booking_id, payload):
        return requests.put(
            f"{self.base_url}/booking/{booking_id}",
            json=payload,
            headers=self.headers(),
            timeout=10,
        )

    def update_patch(self, booking_id, payload):
        return requests.patch(
            f"{self.base_url}/booking/{booking_id}",
            json=payload,
            headers=self.headers(),
            timeout=10,
        )

    def delete(self, booking_id):
        return requests.delete(
            f"{self.base_url}/booking/{booking_id}",
            headers=self.headers(),
            timeout=10,
        )
