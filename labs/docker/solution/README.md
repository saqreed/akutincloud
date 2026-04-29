# Docker Lab Solution: Todo API

Система состоит из двух контейнеров в одной Docker-сети:

- `api` - FastAPI CRUD API для задач.
- `db` - PostgreSQL с volume для сохранения данных.

Наружу опубликован только HTTP API на порту `8000`. PostgreSQL доступен только внутри Docker-сети.

## Запуск

```bash
cp .env.example .env
docker compose up --build
```

## Проверка

```bash
curl http://localhost:8000/health

curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d "{\"title\":\"Prepare lab\",\"description\":\"Docker compose demo\",\"priority\":2}"

curl http://localhost:8000/tasks

curl -X PATCH http://localhost:8000/tasks/1 \
  -H "Content-Type: application/json" \
  -d "{\"completed\":true}"

curl -X DELETE http://localhost:8000/tasks/1
```

## Остановка

```bash
docker compose down
```

Чтобы удалить данные PostgreSQL:

```bash
docker compose down -v
```

## Что выполнено по требованиям

- API и база данных находятся в отдельных контейнерах.
- Компоненты соединены через отдельную Docker-сеть `todo-network`.
- У базы данных нет `ports`, снаружи доступен только API.
- Данные PostgreSQL хранятся в volume `todo-db-data`.
- Пароли и URL подключения передаются через `.env`, пример хранится в `.env.example`.
- Dockerfile собирает образ приложения из исходников и зависимостей.
