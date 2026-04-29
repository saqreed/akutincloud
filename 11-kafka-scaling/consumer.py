from kafka import KafkaConsumer
import psycopg2
import json
import os

def consume():
    conn = psycopg2.connect(
        host=os.getenv('POSTGRES_HOST', 'localhost'),
        port=int(os.getenv('POSTGRES_PORT', '5432')),
        database=os.getenv('POSTGRES_DB', 'kafka_db'),
        user=os.getenv('POSTGRES_USER', 'admin'),
        password=os.getenv('POSTGRES_PASSWORD', 'secret')
    )
    cur = conn.cursor()
    
    consumer = KafkaConsumer(
        os.getenv('KAFKA_TOPIC', 'test-topic'),
        bootstrap_servers=os.getenv('KAFKA_BOOTSTRAP_SERVERS', 'localhost:29092').split(','),
        group_id=os.getenv('KAFKA_CONSUMER_GROUP', 'my-consumer-group'),
        key_deserializer=lambda k: k.decode('utf-8') if k else None,
        value_deserializer=lambda m: json.loads(m.decode('utf-8'))
    )
    
    try:
        for message in consumer:
            cur.execute(
                "INSERT INTO messages (topic, partition, message_key, message_value) VALUES (%s, %s, %s, %s)",
                (message.topic, message.partition, message.key, json.dumps(message.value, ensure_ascii=False))
            )
            conn.commit()
            print(f"Saved: partition={message.partition}, offset={message.offset}")
    finally:
        consumer.close()
        cur.close()
        conn.close()

if __name__ == '__main__':
    consume()
