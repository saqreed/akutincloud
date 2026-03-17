#!/usr/bin/env python3


import os
import sys
import logging
import signal
from datetime import datetime
from contextlib import contextmanager

import psycopg2
from psycopg2.extras import RealDictCursor
from pymongo import MongoClient, UpdateOne
from pymongo.errors import BulkWriteError
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=os.getenv('LOG_LEVEL', 'INFO'),
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

LAST_SYNC_FILE = '.last_sync'


class ReplicationState:
    
    def __init__(self, state_file=LAST_SYNC_FILE):
        self.state_file = state_file
        self._last_sync = self._read_last_sync()
        self._running = True
    
    def _read_last_sync(self):
        if os.path.exists(self.state_file):
            with open(self.state_file, 'r') as f:
                timestamp = f.read().strip()
                try:
                    return datetime.fromisoformat(timestamp)
                except ValueError:
                    return datetime.min
        return datetime.min
    
    def save_last_sync(self, timestamp=None):
        timestamp = timestamp or datetime.now()
        with open(self.state_file, 'w') as f:
            f.write(timestamp.isoformat())
        self._last_sync = timestamp
        logger.info(f"Время синхронизации сохранено: {timestamp}")
    
    @property
    def last_sync(self):
        return self._last_sync
    
    def stop(self):
        self._running = False
    
    @property
    def running(self):
        return self._running


@contextmanager
def get_postgres_connection():
    conn = psycopg2.connect(
        host=os.getenv('POSTGRES_HOST', 'localhost'),
        port=int(os.getenv('POSTGRES_PORT', 5432)),
        database=os.getenv('POSTGRES_DB', 'shop'),
        user=os.getenv('POSTGRES_USER', 'admin'),
        password=os.getenv('POSTGRES_PASSWORD', 'secret')
    )
    try:
        yield conn
    finally:
        conn.close()


@contextmanager
def get_mongo_connection():
    mongo_uri = f"mongodb://{os.getenv('MONGO_USER', 'admin')}:{os.getenv('MONGO_PASSWORD', 'secret')}@{os.getenv('MONGO_HOST', 'localhost')}:{os.getenv('MONGO_PORT', 27017)}/{os.getenv('MONGO_DB', 'shop')}?authSource={os.getenv('MONGO_AUTH_DB', 'admin')}"
    client = MongoClient(mongo_uri)
    try:
        db = client[os.getenv('MONGO_DB', 'shop')]
        yield db
    finally:
        client.close()


def get_new_customers(cursor, last_sync):
    cursor.execute("""
        SELECT id, name, email, created_at, deleted_at
        FROM customers
        WHERE created_at > %s OR (deleted_at IS NOT NULL AND deleted_at > %s)
        ORDER BY id
    """, (last_sync, last_sync))
    return cursor.fetchall()


def get_new_products(cursor, last_sync):
    cursor.execute("""
        SELECT id, name, price, created_at, deleted_at
        FROM products
        WHERE created_at > %s OR (deleted_at IS NOT NULL AND deleted_at > %s)
        ORDER BY id
    """, (last_sync, last_sync))
    return cursor.fetchall()


def get_new_orders(cursor, last_sync):
    cursor.execute("""
        SELECT o.id, o.customer_id, o.product_id, o.amount, o.quantity,
               o.status, o.created_at, o.updated_at, o.deleted_at,
               c.name as customer_name, c.email as customer_email,
               p.name as product_name, p.price as product_price
        FROM orders o
        JOIN customers c ON c.id = o.customer_id
        JOIN products p ON p.id = o.product_id
        WHERE o.updated_at > %s OR (o.deleted_at IS NOT NULL AND o.deleted_at > %s)
        ORDER BY o.id
    """, (last_sync, last_sync))
    return cursor.fetchall()


def transform_customer_document(customer):
    return {
        "_id": customer['id'],
        "name": customer['name'],
        "email": customer['email'],
        "synced_at": datetime.now().isoformat(),
        "is_deleted": customer['deleted_at'] is not None,
        "deleted_at": customer['deleted_at'].isoformat() if customer['deleted_at'] else None,
        "orders": []
    }


def transform_order_subdocument(order):
    return {
        "order_id": order['id'],
        "product_id": order['product_id'],
        "product_name": order['product_name'],
        "amount": float(order['amount']),
        "quantity": order['quantity'],
        "status": order['status'],
        "placed_at": order['created_at'].isoformat() if order['created_at'] else None,
        "updated_at": order['updated_at'].isoformat() if order['updated_at'] else None,
        "is_deleted": order['deleted_at'] is not None
    }


def replicate_customers(pg_cursor, mongo_collection, customers):
    if not customers:
        return 0
    
    operations = []
    for customer in customers:
        doc = transform_customer_document(customer)
        operations.append(UpdateOne(
            {"_id": customer['id']},
            {"$set": doc, "$setOnInsert": {"created_at": datetime.now().isoformat()}},
            upsert=True
        ))
    
    if operations:
        try:
            result = mongo_collection.bulk_write(operations)
            return result.modified_count + result.upserted_count
        except BulkWriteError as e:
            logger.error(f"Ошибка при записи customers: {e.details}")
            return 0
    return 0


def replicate_products(pg_cursor, mongo_db, products):
    if not products:
        return 0
    
    collection = mongo_db['products']
    operations = []
    
    for product in products:
        doc = {
            "_id": product['id'],
            "name": product['name'],
            "price": float(product['price']),
            "synced_at": datetime.now().isoformat(),
            "is_deleted": product['deleted_at'] is not None
        }
        operations.append(UpdateOne(
            {"_id": product['id']},
            {"$set": doc, "$setOnInsert": {"created_at": datetime.now().isoformat()}},
            upsert=True
        ))
    
    if operations:
        try:
            result = collection.bulk_write(operations)
            return result.modified_count + result.upserted_count
        except BulkWriteError as e:
            logger.error(f"Ошибка при записи products: {e.details}")
            return 0
    return 0


def replicate_orders(pg_cursor, mongo_collection, orders):
    if not orders:
        return 0
    
    orders_by_customer = {}
    for order in orders:
        cid = order['customer_id']
        if cid not in orders_by_customer:
            orders_by_customer[cid] = []
        orders_by_customer[cid].append(order)
    
    processed = 0
    for customer_id, customer_orders in orders_by_customer.items():
        customer_doc = mongo_collection.find_one({"_id": customer_id})
        
        if customer_doc is None:
            logger.warning(f"Клиент {customer_id} не найден в MongoDB, пропускаем его заказы")
            continue
        
        existing_orders = {o['order_id']: o for o in customer_doc.get('orders', [])}
        
        for order in customer_orders:
            order_doc = transform_order_subdocument(order)
            existing_orders[order['id']] = order_doc
        
        final_orders = [
            o for o in existing_orders.values()
            if not o.get('is_deleted', False)
        ]
        
        mongo_collection.update_one(
            {"_id": customer_id},
            {
                "$set": {
                    "orders": final_orders,
                    "synced_at": datetime.now().isoformat()
                }
            }
        )
        processed += len(customer_orders)
    
    return processed


def handle_soft_deletes(pg_cursor, mongo_db, last_sync):
    deleted_customers = mongo_db['customers'].update_many(
        {"is_deleted": True, "deleted_at": {"$gt": last_sync.isoformat() if last_sync != datetime.min else "1970-01-01T00:00:00"}},
        {"$set": {"synced_at": datetime.now().isoformat()}}
    )
    
    deleted_products = mongo_db['products'].update_many(
        {"is_deleted": True},
        {"$set": {"synced_at": datetime.now().isoformat()}}
    )
    
    if deleted_customers.modified_count or deleted_products.modified_count:
        logger.info(f"Обработаны soft deletes: customers={deleted_customers.modified_count}, products={deleted_products.modified_count}")


def replicate():
    state = ReplicationState()
    
    if state.last_sync == datetime.min:
        logger.info("Запуск начальной синхронизации...")
    else:
        logger.info(f"Запуск инкрементальной синхронизации с {state.last_sync}...")
    
    try:
        with get_postgres_connection() as pg_conn, get_mongo_connection() as mongo_db:
            pg_conn.set_session(readonly=True)
            
            with pg_conn.cursor(cursor_factory=RealDictCursor) as pg_cursor:
                mongo_customers = mongo_db['customers']
                logger.info("Извлечение новых данных из PostgreSQL...")
                new_customers = get_new_customers(pg_cursor, state.last_sync)
                new_products = get_new_products(pg_cursor, state.last_sync)
                new_orders = get_new_orders(pg_cursor, state.last_sync)
                
                logger.info(f"  Новых покупателей: {len(new_customers)}")
                logger.info(f"  Новых продуктов: {len(new_products)}")
                logger.info(f"  Новых/обновленных заказов: {len(new_orders)}")
                
                if new_customers:
                    logger.info("Репликация покупателей...")
                    count = replicate_customers(pg_cursor, mongo_customers, new_customers)
                    logger.info(f"  Реплицировано: {count}")
                
                if new_products:
                    logger.info("Репликация продуктов...")
                    count = replicate_products(pg_cursor, mongo_db, new_products)
                    logger.info(f"  Реплицировано: {count}")
                
                if new_orders:
                    logger.info("Репликация заказов...")
                    count = replicate_orders(pg_cursor, mongo_customers, new_orders)
                    logger.info(f"  Реплицировано: {count}")
                
                handle_soft_deletes(pg_cursor, mongo_db, state.last_sync)
                
                state.save_last_sync()
                
                total = len(new_customers) + len(new_products) + len(new_orders)
                logger.info(f"Синхронизация завершена. Всего обработано: {total}")
                return total
                
    except psycopg2.Error as e:
        logger.error(f"Ошибка PostgreSQL: {e}")
        return 0
    except Exception as e:
        logger.error(f"Ошибка репликации: {e}")
        return 0


def signal_handler(signum, frame):
    logger.info("Получен сигнал завершения, останавливаем репликацию...")
    sys.exit(0)


def main():
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    replicate()


if __name__ == '__main__':
    main()
