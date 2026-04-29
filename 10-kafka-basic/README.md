# Kafka Basic

```bash
docker compose up -d
```

# Create topic

```bash
docker compose exec kafka kafka-topics --create --topic test-topic --bootstrap-server kafka:9092 --replication-factor 1 --partitions 1
```

# List topics

```bash
docker compose exec kafka kafka-topics --list --bootstrap-server kafka:9092
```

# Produce messages

```bash
docker compose exec kafka kafka-console-producer --topic test-topic --bootstrap-server kafka:9092
```

# Consume messages

```bash
docker compose exec kafka kafka-console-consumer --topic test-topic --from-beginning --bootstrap-server kafka:9092
```

# Stop

```bash
docker compose down
```
