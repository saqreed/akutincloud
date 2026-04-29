# Kafka Lab Solution: Student Grades

Система состоит из четырёх компонентов:

- `api-service` - внешний HTTP API, публикует оценки в Kafka и проксирует поиск/отчёты.
- `data-service` - Kafka consumer, пишет оценки в PostgreSQL и отдаёт HTTP API для поиска/отчётов.
- `postgres` - база данных с двумя связанными таблицами: `students` и `grades`.
- `kafka` + `zookeeper` - брокер сообщений.

Наружу опубликован только `api-service` на `http://localhost:8000` и Kafka listener для отладки на `localhost:29092`. PostgreSQL и `data-service` доступны только внутри Docker-сети.

## Запуск

```bash
docker compose up --build
```

Kafka стартует не мгновенно. Если первый POST вернул ошибку подключения, повторите запрос через 20-30 секунд.

## Добавление данных

```bash
curl -X POST http://localhost:8000/grades \
  -H "Content-Type: application/json" \
  -d "{\"student_name\":\"Ivan Petrov\",\"group_name\":\"IKBO-01\",\"subject\":\"Math\",\"grade\":5}"

curl -X POST http://localhost:8000/grades \
  -H "Content-Type: application/json" \
  -d "{\"student_name\":\"Anna Smirnova\",\"group_name\":\"IKBO-01\",\"subject\":\"Math\",\"grade\":4}"

curl -X POST http://localhost:8000/grades \
  -H "Content-Type: application/json" \
  -d "{\"student_name\":\"Ivan Petrov\",\"group_name\":\"IKBO-01\",\"subject\":\"Cloud Computing\",\"grade\":5}"
```

## Поиск

```bash
curl "http://localhost:8000/grades?student=Ivan"
curl "http://localhost:8000/grades?subject=Math"
```

## Отчёты

```bash
curl http://localhost:8000/reports/top-students
curl http://localhost:8000/reports/subject-average
curl http://localhost:8000/reports/group-average
```

## Остановка

```bash
docker compose down
```

Удалить данные:

```bash
docker compose down -v
```

## Что выполнено по требованиям

- API Service принимает данные и отправляет их в Kafka.
- Data Service читает Kafka topic и сохраняет данные в PostgreSQL.
- В БД две таблицы, связанные внешним ключом.
- Реализован поиск по оценкам.
- Реализованы 3 отчёта: топ студентов, среднее по предметам, среднее по группам.
- Каждый компонент запускается в Docker-контейнере.
