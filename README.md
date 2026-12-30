# Лабораторная работа № 3 — UI-автоматизация и CI/CD

[![CI](https://github.com/opoku2468/lab3-ui-cicd/actions/workflows/ci.yml/badge.svg)](https://github.com/opoku2468/lab3-ui-cicd/actions/workflows/ci.yml)

## Пирамида тестирования

- **Unit** (~60%): валидаторы email, цены — быстрые, без браузера
- **Integration** (~30%): API + БД, связка сервисов
- **E2E** (~10%): Playwright — регистрация, вход, поиск, корзина, заказ, выход

## Запуск локально

    pip install -r requirements.txt
    playwright install chromium
    pytest -v
    pre-commit install

## Quality gates

- coverage < 80% → fail
- bandit critical/high → fail
- падение unit/integration → E2E skipped
- branch protection: merge в main только при зелёном CI
