# Circuit Breaker Lab Solution

Реализация состоит из трёх сервисов:

- `client` - внешний HTTP API с двумя независимыми интеграциями.
- `primary-server` - нестабильный внешний сервис, каждый третий запрос возвращает `500`.
- `secondary-server` - стабильный внешний сервис.

В клиенте есть класс `ApiClient`, который инкапсулирует HTTP-интеграцию, retry и `CircuitBreaker`. Для двух интеграций создаются два разных экземпляра Circuit Breaker, поэтому паттерн не реализован как singleton.

## Запуск

```bash
docker compose up --build
```

## Демонстрация

Успешная интеграция:

```bash
curl http://localhost:8000/call/secondary
```

Нестабильная интеграция с retry:

```bash
curl http://localhost:8000/call/primary
curl http://localhost:8000/call/primary
curl http://localhost:8000/call/primary
```

Состояние circuit breakers:

```bash
curl http://localhost:8000/circuits
```

Принудительно включить отказ primary-сервиса:

```bash
docker compose exec primary-server python - <<'PY'
import httpx
httpx.post("http://localhost:8001/failure/on")
PY
```

После двух неудачных вызовов `primary` circuit перейдёт в `open`, и клиент начнёт быстро отвечать `503` без обращения к внешнему сервису.

## Тесты

```bash
python -m pip install -r requirements.txt
python -m pytest -v
```

## Что выполнено по требованиям

- Есть два HTTP-сервиса: клиент и серверы-интеграции.
- Сервер `primary` периодически возвращает HTTP `500`.
- Клиент делает retry после первой ошибки.
- Circuit Breaker вынесен в отдельный класс и вызывается через `ApiClient`.
- Поддерживаются две интеграции с отдельными экземплярами Circuit Breaker.
