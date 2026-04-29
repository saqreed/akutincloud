"""Simple Flask Calculator API."""

from flask import Flask, request, jsonify

app = Flask(__name__)


def add(a, b):
    """Add two numbers."""
    return a + b


def subtract(a, b):
    """Subtract two numbers."""
    return a - b


def multiply(a, b):
    """Multiply two numbers."""
    return a * b


def divide(a, b):
    """Divide two numbers."""
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b


def power(base, exponent):
    """Calculate power."""
    return base ** exponent


def sqrt(number):
    """Calculate square root."""
    if number < 0:
        raise ValueError("Cannot calculate square root of negative number")
    return number ** 0.5


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({"status": "healthy"}), 200


@app.route('/add', methods=['POST'])
def add_endpoint():
    """Add two numbers endpoint."""
    data = request.get_json()
    if not data or 'a' not in data or 'b' not in data:
        return jsonify({"error": "Missing required fields: a, b"}), 400
    try:
        result = add(float(data['a']), float(data['b']))
        return jsonify({"result": result}), 200
    except (TypeError, ValueError) as e:
        return jsonify({"error": str(e)}), 400


@app.route('/subtract', methods=['POST'])
def subtract_endpoint():
    """Subtract two numbers endpoint."""
    data = request.get_json()
    if not data or 'a' not in data or 'b' not in data:
        return jsonify({"error": "Missing required fields: a, b"}), 400
    try:
        result = subtract(float(data['a']), float(data['b']))
        return jsonify({"result": result}), 200
    except (TypeError, ValueError) as e:
        return jsonify({"error": str(e)}), 400


@app.route('/multiply', methods=['POST'])
def multiply_endpoint():
    """Multiply two numbers endpoint."""
    data = request.get_json()
    if not data or 'a' not in data or 'b' not in data:
        return jsonify({"error": "Missing required fields: a, b"}), 400
    try:
        result = multiply(float(data['a']), float(data['b']))
        return jsonify({"result": result}), 200
    except (TypeError, ValueError) as e:
        return jsonify({"error": str(e)}), 400


@app.route('/divide', methods=['POST'])
def divide_endpoint():
    """Divide two numbers endpoint."""
    data = request.get_json()
    if not data or 'a' not in data or 'b' not in data:
        return jsonify({"error": "Missing required fields: a, b"}), 400
    try:
        result = divide(float(data['a']), float(data['b']))
        return jsonify({"result": result}), 200
    except (TypeError, ValueError) as e:
        return jsonify({"error": str(e)}), 400


@app.route('/power', methods=['POST'])
def power_endpoint():
    """Calculate power endpoint."""
    data = request.get_json()
    if not data or 'base' not in data or 'exponent' not in data:
        return jsonify({"error": "Missing required fields: base, exponent"}), 400
    try:
        result = power(float(data['base']), float(data['exponent']))
        return jsonify({"result": result}), 200
    except (TypeError, ValueError) as e:
        return jsonify({"error": str(e)}), 400


@app.route('/sqrt', methods=['POST'])
def sqrt_endpoint():
    """Calculate square root endpoint."""
    data = request.get_json()
    if not data or 'number' not in data:
        return jsonify({"error": "Missing required field: number"}), 400
    try:
        result = sqrt(float(data['number']))
        return jsonify({"result": result}), 200
    except (TypeError, ValueError) as e:
        return jsonify({"error": str(e)}), 400


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
