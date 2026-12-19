import pytest
from rest_framework.test import APIClient


@pytest.mark.django_db
@pytest.mark.parametrize("action,password,status", [
    ("login", "unknown-password", 401),
    ("register", "short", 400),
    ("register", "", 400),
])
def test_rejected_account(action, password, status):
    response = APIClient().post("/api/users/" + action, {
        "email": "test@example.org", "password": password, "fullName": "Anna",
    })
    assert response.status_code == status
    assert response.json()["message"]
