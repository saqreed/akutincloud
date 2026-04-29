# Практика 11: Kafka Scaling

Практика показывает связку `producer -> Kafka topic -> consumer group -> PostgreSQL`.

## Запуск инфраструктуры

```bash
docker compose up -d
python -m pip install -r requirements.txt
```

Создайте topic с несколькими partition, чтобы увидеть распределение сообщений:

```bash
docker compose exec kafka kafka-topics --create --topic test-topic --bootstrap-server kafka:9092 --replication-factor 1 --partitions 3
```

## Producer

```bash
python -m unittest -v test_producer.py
python producer.py
```

Пример запроса:

```bash
curl -X POST http://localhost:5000/send -H "Content-Type: application/json" -d "{\"key\":\"user-1\",\"message\":\"hello\"}"
```

## Consumer

В отдельном терминале:

```bash
python consumer.py
```

Для демонстрации scaling можно запустить несколько consumer-процессов с одним `KAFKA_CONSUMER_GROUP`.

## Переменные окружения

- `KAFKA_BOOTSTRAP_SERVERS`, по умолчанию `localhost:29092`
- `KAFKA_TOPIC`, по умолчанию `test-topic`
- `KAFKA_CONSUMER_GROUP`, по умолчанию `my-consumer-group`
- `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`
