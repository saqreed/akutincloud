# Практика 08: Idempotency Key

Flask API показывает, как `Idempotency-Key` защищает создание заказа от повторной обработки одного и того же POST-запроса.

## Запуск

```bash
python -m pip install -r requirements.txt
python app.py
```

## Проверка

```bash
python -m unittest -v test_app.py
```

Повторный POST с тем же `Idempotency-Key` возвращает тот же `order_id` и статус `200`, а запрос без ключа отклоняется со статусом `400`.
