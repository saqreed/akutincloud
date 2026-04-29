# Практика 01: Background Replication

ETL-пайплайн переносит данные магазина из PostgreSQL в MongoDB. В PostgreSQL хранятся нормализованные таблицы `customers`, `products`, `orders`, а в MongoDB формируются документы покупателей с вложенными заказами.

## Запуск

```bash
cp .env.example .env
docker compose up -d
python -m pip install -r requirements.txt
python data_generator.py
python replicate.py
```

## Проверка результата

```bash
docker compose exec postgres psql -U admin -d shop -c "SELECT COUNT(*) FROM orders;"
docker compose exec mongodb mongosh -u admin -p secret --authenticationDatabase admin shop --eval "db.customers.countDocuments()"
```

Файл `.last_sync` хранит время последней синхронизации и позволяет повторно запускать `replicate.py` как инкрементальную репликацию.
