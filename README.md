# Лабораторная работа № 2 — Интеграционное и API-тестирование

Тестируемый сервис: **Restful-Booker** — https://restful-booker.herokuapp.com

## Структура
- `api_client.py` — обёртка над HTTP-запросами (аналог коллекции Postman)
- `test_booking_api.py` — 15 автотестов на pytest
- `discrepancies.md` — таблица расхождений с документацией

## Переменные
- `baseUrl` — задан в `api_client.py`
- `token` — получается автоматически в фикстуре `client` через `POST /auth`
- `bookingId` — получается в цепочке `test_full_chain`

## Запуск
pip install -r requirements.txt
pytest -v

## Покрытие
- Позитивные: `/ping`, `POST /auth`, `GET /booking/{id}`, `POST /booking`, `PUT`, `PATCH`, `DELETE`, повторный `GET` -> 404
- Негативные: неверный пароль, невалидный токен, несуществующий id, некорректный JSON, неверный тип totalprice, отсутствие обязательных полей
- Граничные: пустые строки, строка 1000+ символов, totalprice = 0, отрицательное число, checkout < checkin, невалидный формат даты
