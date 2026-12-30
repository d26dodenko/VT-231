import re

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_email(email: str) -> bool:
    if not isinstance(email, str):
        return False
    return bool(EMAIL_RE.match(email))


def validate_price(price) -> bool:
    try:
        return float(price) > 0
    except (TypeError, ValueError):
        return False


def validate_password(password: str) -> bool:
    return isinstance(password, str) and len(password) >= 8


def calculate_total(prices, discount=0.0) -> float:
    if not prices:
        return 0.0
    total = sum(float(p) for p in prices)
    if discount > 0:
        total = total * (1 - discount)
    return round(total, 2)
