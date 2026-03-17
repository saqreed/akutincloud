#!/usr/bin/env python3
import os
import random
import psycopg2
from psycopg2.extras import execute_values
from dotenv import load_dotenv
from datetime import datetime, timedelta

load_dotenv()

NUM_CUSTOMERS = 10000
NUM_PRODUCTS = 1000
NUM_ORDERS = 600000

FIRST_NAMES = [
    'Иван', 'Мария', 'Алексей', 'Ольга', 'Сергей', 'Елена', 'Дмитрий', 'Анна',
    'Андрей', 'Татьяна', 'Михаил', 'Наталья', 'Владимир', 'Светлана', 'Павел',
    'Екатерина', 'Николай', 'Марина', 'Александр', 'Оксана', 'Роман', 'Ирина',
    'Максим', 'Юлия', 'Константин', 'Виктория', 'Евгений', 'Алина', 'Денис',
    'Людмила', 'Игорь', 'Галина', 'Виктор', 'Ксения', 'Артем', 'Надежда',
    'Василий', 'Валентина', 'Глеб', 'Полина', 'Захар', 'Алиса', 'Тимофей',
    'Вера', 'Матвей', 'Лариса', 'Федор', 'Яна', 'Лев', 'Инна'
]

LAST_NAMES = [
    'Иванов', 'Смирнов', 'Кузнецов', 'Попов', 'Васильев', 'Петров', 'Соколов',
    'Михайлов', 'Новиков', 'Федоров', 'Морозов', 'Волков', 'Алексеев', 'Лебедев',
    'Семенов', 'Егоров', 'Павлов', 'Козлов', 'Степанов', 'Николаев', 'Орлов',
    'Андреев', 'Макаров', 'Зайцев', 'Соловьев', 'Борисов', 'Яковлев', 'Григорьев',
    'Романов', 'Воробьев', 'Шестаков', 'Давыдов', 'Ефимов', 'Калинин', 'Белов',
    'Мельников', 'Тарасов', 'Медведев', 'Киселев', 'Тихонов', 'Казаков', 'Афанасьев',
    'Данилов', 'Майоров', 'Сорокин', 'Комаров', 'Карпов', 'Плотников', 'Гусев'
]

PRODUCT_NAMES = [
    'Ноутбук', 'Мышь', 'Клавиатура', 'Монитор', 'Процессор', 'Видеокарта', 'Оперативная память',
    'SSD диск', 'HDD диск', 'Блок питания', 'Корпус', 'Кулер', 'Материнская плата',
    'Web-камера', 'Микрофон', 'Наушники', 'Колонки', 'Принтер', 'Сканер', 'Флешка',
    'Роутер', 'Кабель HDMI', 'Кабель USB', 'Коврик для мыши', 'Подставка для ноутбука',
    'USB-хаб', 'Карта памяти', 'Внешний HDD', 'Зарядное устройство', 'ИБП',
    'Смартфон', 'Планшет', 'Чехол', 'Защитное стекло', 'Powerbank', 'Док-станция',
    'Графический планшет', 'Джойстик', 'Игровая консоль', 'VR-шлем', 'Смарт-часы',
    'Фитнес-браслет', 'Электронная книга', 'Робот-пылесос', 'Умная колонка',
    'IP-камера', 'Умная лампочка', 'Датчик движения', 'Умный замок', 'WiFi репитер'
]


def generate_email(first_name, last_name, customer_id):
    domains = ['gmail.com', 'mail.ru', 'yandex.ru', 'outlook.com', 'rambler.ru', 'sstu.ru']
    patterns = [
        f"{first_name.lower()}.{last_name.lower()}@{random.choice(domains)}",
        f"{last_name.lower()}{customer_id}@{random.choice(domains)}",
        f"{first_name.lower()[0]}{last_name.lower()}@{random.choice(domains)}",
        f"user{customer_id}@{random.choice(domains)}",
    ]
    return random.choice(patterns)


def generate_customers():
    customers = []
    for i in range(1, NUM_CUSTOMERS + 1):
        first_name = random.choice(FIRST_NAMES)
        last_name = random.choice(LAST_NAMES)
        name = f"{first_name} {last_name}"
        email = generate_email(first_name, last_name, i)
        created_at = datetime.now() - timedelta(days=random.randint(1, 365))
        customers.append((name, email, created_at))
    return customers


def generate_products():
    products = []
    for i in range(1, NUM_PRODUCTS + 1):
        base_name = random.choice(PRODUCT_NAMES)
        name = f"{base_name} {random.randint(100, 999)} Pro"
        price = round(random.uniform(500, 200000), 2)
        created_at = datetime.now() - timedelta(days=random.randint(1, 365))
        products.append((name, price, created_at))
    return products


def generate_orders():
    orders = []
    statuses = ['pending', 'completed', 'shipped', 'cancelled', 'refunded']
    
    for i in range(1, NUM_ORDERS + 1):
        customer_id = random.randint(1, NUM_CUSTOMERS)
        product_id = random.randint(1, NUM_PRODUCTS)
        quantity = random.randint(1, 5)
        amount = round(random.uniform(500, 200000) * quantity, 2)
        status = random.choice(statuses)
        created_at = datetime.now() - timedelta(days=random.randint(0, 180))
        updated_at = created_at + timedelta(days=random.randint(0, 30))
        orders.append((customer_id, product_id, amount, quantity, status, created_at, updated_at))
    return orders


def main():
    print("Подключение к PostgreSQL...")
    conn = psycopg2.connect(
        host=os.getenv('POSTGRES_HOST', 'localhost'),
        port=os.getenv('POSTGRES_PORT', 5432),
        database=os.getenv('POSTGRES_DB', 'shop'),
        user=os.getenv('POSTGRES_USER', 'admin'),
        password=os.getenv('POSTGRES_PASSWORD', 'secret')
    )
    
    try:
        with conn.cursor() as cur:
            print("Генерация customers...")
            customers = generate_customers()
            execute_values(
                cur,
                "INSERT INTO customers (name, email, created_at) VALUES %s ON CONFLICT (email) DO NOTHING",
                customers,
                page_size=10000
            )
            conn.commit()
            print(f"  Добавлено {len(customers)} покупателей")

            print("Генерация products...")
            products = generate_products()
            execute_values(
                cur,
                "INSERT INTO products (name, price, created_at) VALUES %s",
                products,
                page_size=10000
            )
            conn.commit()
            print(f"  Добавлено {len(products)} продуктов")

            print("Генерация orders (это может занять время)...")
            orders = generate_orders()
            batch_size = 50000
            for i in range(0, len(orders), batch_size):
                batch = orders[i:i + batch_size]
                execute_values(
                    cur,
                    """INSERT INTO orders (customer_id, product_id, amount, quantity, status, created_at, updated_at) 
                       VALUES %s""",
                    batch,
                    page_size=10000
                )
                conn.commit()
                print(f"  Записано {min(i + batch_size, len(orders))}/{len(orders)} заказов")

            print("\nСтатистика:")
            cur.execute("SELECT COUNT(*) FROM customers")
            print(f"  Customers: {cur.fetchone()[0]}")
            cur.execute("SELECT COUNT(*) FROM products")
            print(f"  Products: {cur.fetchone()[0]}")
            cur.execute("SELECT COUNT(*) FROM orders")
            print(f"  Orders: {cur.fetchone()[0]}")

    finally:
        conn.close()

    print("\nГенерация данных завершена!")


if __name__ == '__main__':
    main()
