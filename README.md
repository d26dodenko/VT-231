# Лабораторная работа № 3 — UI-автоматизация и CI/CD

[![CI](https://github.com/d26dodenko/VT-231/actions/workflows/ci.yml/badge.svg?branch=opoku2468%2Flab3)](https://github.com/d26dodenko/VT-231/actions/workflows/ci.yml)

## Пирамида тестирования

- **Unit (~60%)**: `validators.py` — email, price, password, total (11 тестов)
- **Integration (~30%)**: `tests/test_integration_cart.py` — корзина и скидка (2 теста)
- **E2E (~10%)**: `tests/test_e2e_shop.py` — Playwright + Page Object Model (3 сценария: регистрация, вход/выход, поиск → корзина → заказ)

E2E запускаются только при заданной переменной `APP_URL` (стенд приложения). Если `APP_URL` не задан — они помечаются `skipped` и не валят CI.

## Запуск локально

    pip install -r requirements.txt
    playwright install chromium
    pytest -v

## Quality gates (GitHub Actions)

- coverage < 80% → пайплайн падает (`--cov-fail-under=80`)
- bandit critical/high → пайплайн падает (`-ll -ii`)
- падение unit/integration блокирует E2E (`needs: lint-and-unit`)
- branch protection: merge в `main` только при зелёном CI

## Выводы

Автоматизация встроена в CI/CD: быстрые unit-тесты и линтер идут на каждый push, integration — после сборки, E2E — перед релизом. Quality gates не дают смержить код с низким покрытием, уязвимостями или падающими тестами.
