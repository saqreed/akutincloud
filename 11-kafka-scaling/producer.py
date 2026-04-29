from flask import Flask, request, jsonify
import json
import os
import time

app = Flask(__name__)
topic = os.getenv('KAFKA_TOPIC', 'test-topic')
producer = None


def build_message(message, timestamp=None):
    return {
        'message': message,
        'timestamp': time.time() if timestamp is None else timestamp,
    }


def get_producer():
    global producer
    if producer is None:
        from kafka import KafkaProducer

        producer = KafkaProducer(
            bootstrap_servers=os.getenv('KAFKA_BOOTSTRAP_SERVERS', 'localhost:29092').split(','),
            value_serializer=lambda v: json.dumps(v).encode('utf-8'),
            key_serializer=lambda k: k.encode('utf-8') if k else None
        )
    return producer

@app.route('/send', methods=['POST'])
def send_message():
    data = request.get_json()
    message = data.get('message', '')
    key = data.get('key', None)
    
    future = get_producer().send(topic, key=key, value=build_message(message))
    record_metadata = future.get(timeout=10)
    
    return jsonify({
        'status': 'sent',
        'topic': record_metadata.topic,
        'partition': record_metadata.partition,
        'offset': record_metadata.offset
    })

if __name__ == '__main__':
    app.run(port=5000)
