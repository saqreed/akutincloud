# Практика 03: Docker App

Минимальное Spring Boot приложение собирается внутри Docker и отдаёт HTTP endpoint `/hello`.

## Сборка и запуск

```bash
mvn test
docker build -t docker-app-demo .
docker run --rm -p 8080:8080 docker-app-demo
```

## Проверка

```bash
curl http://localhost:8080/hello
```

Ожидаемый ответ:

```text
Hello World!
```
