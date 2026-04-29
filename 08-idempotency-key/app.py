from flask import Flask, request, jsonify
import uuid

app = Flask(__name__)
processed_keys = {}

@app.route('/api/orders', methods=['POST'])
def create_order():
    idempotency_key = request.headers.get('Idempotency-Key')

    if not idempotency_key or not idempotency_key.strip():
        return jsonify({"error": "Idempotency-Key header is required"}), 400

    if not request.is_json or request.get_json(silent=True) is None:
        return jsonify({"error": "JSON body is required"}), 400
    
    if idempotency_key in processed_keys:
        return jsonify({"message": "Duplicate request", "order_id": processed_keys[idempotency_key]}), 200
    
    order_id = str(uuid.uuid4())
    processed_keys[idempotency_key] = order_id
    
    return jsonify({"message": "Order created", "order_id": order_id}), 201

if __name__ == '__main__':
    app.run(port=8080)
