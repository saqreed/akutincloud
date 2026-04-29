# Практика 05: GitHub Actions Auto Tests

Spring Boot приложение содержит endpoint `/api/hello`, а GitHub Actions запускает Maven-тесты при push и pull request.

## Локальная проверка

```bash
mvn test
```

## Что проверяет тест

`ApplicationTests` поднимает Spring-контекст и через `MockMvc` проверяет, что `/api/hello` возвращает `Hello World` со статусом `200 OK`.
