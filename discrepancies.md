# Таблица расхождений с документацией и REST-ожиданиями

| № | Запрос | Ожидалось (REST/документация) | Получено | Вывод |
|---|--------|-------------------------------|----------|-------|
| 1 | POST /auth с неверным паролем | 401 Unauthorized | 200 OK + reason | Особенность API |
| 2 | GET /ping | 200 OK | 201 Created | Дефект: нестандартный код |
| 3 | DELETE /booking/{id} | 200/204 | 201 Created | Дефект: нестандартный код |
| 4 | POST /booking с totalprice="abc" | 400 Bad Request | 200 OK | Дефект: нет валидации типа |
| 5 | POST /booking с checkout < checkin | 400 Bad Request | 200 OK | Дефект: нет валидации дат |
| 6 | POST /booking с totalprice=-100 | 400 Bad Request | 200 OK | Дефект: нет проверки отрицательных |
| 7 | POST /booking без обязательных полей | 400 Bad Request | 500 Internal Server Error | Дефект: сервер падает вместо валидации |
| 8 | PUT /booking/{id} с невалидным токеном | 401/403 | 403 Forbidden | Совпадает |
| 9 | GET /booking/{несуществующий id} | 404 Not Found | 404 Not Found | Совпадает |
| 10 | POST /booking с невалидным JSON | 400 Bad Request | 400 Bad Request | Совпадает |
