import re

VALID_SIZES = ("XS", "S", "M", "L", "XL")
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def normalize_base_url(url: str) -> str:
    cleaned = url.strip().rstrip("/")
    if not cleaned:
        raise ValueError("Base URL cannot be empty")
    return cleaned


def build_unique_email(prefix: str, timestamp: int, domain: str = "example.com") -> str:
    clean_prefix = prefix.strip().lower()
    if not clean_prefix:
        raise ValueError("Email prefix cannot be empty")
    return f"{clean_prefix}_{timestamp}@{domain}"


def is_valid_email(email: str) -> bool:
    return bool(EMAIL_PATTERN.match(email.strip()))


def validate_product_size(size: str) -> str:
    normalized = size.strip().upper()
    if normalized not in VALID_SIZES:
        raise ValueError(f"Unsupported size: {size}")
    return normalized


def calculate_cart_total(items: list[dict[str, float | int]], discount_percent: float = 0.0) -> float:
    if not 0 <= discount_percent <= 100:
        raise ValueError("Discount must be between 0 and 100")
    subtotal = 0.0
    for item in items:
        price = float(item["price"])
        quantity = int(item["quantity"])
        if price < 0 or quantity < 0:
            raise ValueError("Price and quantity must be non-negative")
        subtotal += price * quantity
    total = subtotal * (1 - discount_percent / 100.0)
    return round(total, 2)


def validate_shipping_data(
    first_name: str,
    last_name: str,
    email: str,
    address: str,
    city: str,
    pin_code: str,
) -> dict[str, str]:
    fields = {
        "first_name": first_name.strip(),
        "last_name": last_name.strip(),
        "email": email.strip(),
        "address": address.strip(),
        "city": city.strip(),
        "pin_code": pin_code.strip(),
    }
    if any(not value for value in fields.values()):
        raise ValueError("All shipping fields are required")
    if not is_valid_email(fields["email"]):
        raise ValueError("Invalid email address")
    if not fields["pin_code"].isdigit() or not (4 <= len(fields["pin_code"]) <= 6):
        raise ValueError("Invalid pin code")
    return fields