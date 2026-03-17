from flask import Flask, request, jsonify
from kafka import KafkaProducer
import json
import time

app = Flask(__name__)
producer = KafkaProducer(
    bootstrap_servers=['localhost:29092'],
    value_serializer=lambda v: json.dumps(v).encode('utf-8'),
    key_serializer=lambda k: k.encode('utf-8') if k else None
)

@app.route('/send', methods=['POST'])
def send_message():
    data = request.get_json()
    message = data.get('message', '')
    key = data.get('key', None)
    
    future = producer.send('test-topic', key=key, value={'message': message, 'timestamp': time.time()})
    record_metadata = future.get(timeout=10)
    
    return jsonify({
        'status': 'sent',
        'topic': record_metadata.topic,
        'partition': record_metadata.partition,
        'offset': record_metadata.offset
    })

if __name__ == '__main__':
    app.run(port=5000)
