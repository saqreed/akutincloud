# Практика 02: Basic Containers

Практика показывает базовую работу с Docker-контейнерами: запуск, остановку, просмотр статуса и ограничение ресурсов контейнера.

## Redis-контейнеры

```bash
docker pull redis:7-alpine
docker run --name redis-1 -d redis:7-alpine
docker run --name redis-2 -d redis:7-alpine
docker run --name redis-3 -d redis:7-alpine
docker ps
docker stop redis-1
docker start redis-1
docker exec -it redis-1 redis-cli ping
```

## Контейнер с ограничениями ресурсов

```bash
docker compose up -d
docker stats postgres-limited
docker compose down
```
