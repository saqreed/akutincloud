from kafka import KafkaConsumer
import psycopg2
import json

def consume():
    conn = psycopg2.connect(
        host='localhost',
        port=5432,
        database='kafka_db',
        user='admin',
        password='secret'
    )
    cur = conn.cursor()
    
    consumer = KafkaConsumer(
        'test-topic',
        bootstrap_servers=['localhost:29092'],
        group_id='my-consumer-group',
        value_deserializer=lambda m: json.loads(m.decode('utf-8'))
    )
    
    for message in consumer:
        cur.execute(
            "INSERT INTO messages (topic, partition, message_key, message_value) VALUES (%s, %s, %s, %s)",
            (message.topic, message.partition, str(message.key) if message.key else None, json.dumps(message.value))
        )
        conn.commit()
        print(f"Saved: partition={message.partition}, offset={message.offset}")

if __name__ == '__main__':
    consume()
