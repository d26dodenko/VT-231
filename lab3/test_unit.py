import pytest

from shop import search, total


@pytest.mark.parametrize(
    "query, expected",
    [
        ("  каРан ", ["Карандаш"]),
        ("", ["Блокнот", "Карандаш", "Пенал"]),
        ("кисть", []),
        ("Пенал", ["Пенал"]),
        ("а", ["Карандаш", "Пенал"]),
    ],
)
def test_search(query, expected):
    assert search(query) == expected


@pytest.mark.parametrize(
    "cart, expected",
    [([], 0), (["Пенал"], 480), (["Карандаш"] * 2, 140), (["Блокнот", "Пенал"], 800)],
)
def test_total(cart, expected):
    assert total(cart) == expected
