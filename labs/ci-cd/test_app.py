"""Tests for Flask Calculator API."""

import pytest
import json
from app import app, add, subtract, multiply, divide, power, sqrt


@pytest.fixture
def client():
    """Create a test client."""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


class TestMathOperations:
    """Test basic math operations."""

    def test_add_positive_numbers(self):
        """Test adding positive numbers."""
        assert add(2, 3) == 5

    def test_add_negative_numbers(self):
        """Test adding negative numbers."""
        assert add(-2, -3) == -5

    def test_add_zero(self):
        """Test adding zero."""
        assert add(5, 0) == 5

    def test_subtract_positive_numbers(self):
        """Test subtracting positive numbers."""
        assert subtract(5, 3) == 2

    def test_subtract_negative_result(self):
        """Test subtracting with negative result."""
        assert subtract(3, 5) == -2

    def test_multiply_positive_numbers(self):
        """Test multiplying positive numbers."""
        assert multiply(4, 3) == 12

    def test_multiply_by_zero(self):
        """Test multiplying by zero."""
        assert multiply(5, 0) == 0

    def test_divide_positive_numbers(self):
        """Test dividing positive numbers."""
        assert divide(10, 2) == 5.0

    def test_divide_by_zero(self):
        """Test dividing by zero raises error."""
        with pytest.raises(ValueError, match="Cannot divide by zero"):
            divide(10, 0)

    def test_power_positive(self):
        """Test positive power."""
        assert power(2, 3) == 8

    def test_power_zero(self):
        """Test power of zero."""
        assert power(5, 0) == 1

    def test_sqrt_positive(self):
        """Test square root of positive number."""
        assert sqrt(16) == 4.0

    def test_sqrt_zero(self):
        """Test square root of zero."""
        assert sqrt(0) == 0.0

    def test_sqrt_negative(self):
        """Test square root of negative number raises error."""
        with pytest.raises(ValueError, match="Cannot calculate square root of negative number"):
            sqrt(-4)


class TestHealthEndpoint:
    """Test health check endpoint."""

    def test_health_check(self, client):
        """Test health endpoint returns healthy."""
        response = client.get('/health')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'healthy'


class TestAddEndpoint:
    """Test add endpoint."""

    def test_add_success(self, client):
        """Test successful add request."""
        response = client.post('/add',
                               data=json.dumps({'a': 5, 'b': 3}),
                               content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['result'] == 8.0

    def test_add_missing_fields(self, client):
        """Test add with missing fields."""
        response = client.post('/add',
                               data=json.dumps({'a': 5}),
                               content_type='application/json')
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data

    def test_add_no_data(self, client):
        """Test add with no data."""
        response = client.post('/add', content_type='application/json')
        assert response.status_code == 400


class TestSubtractEndpoint:
    """Test subtract endpoint."""

    def test_subtract_success(self, client):
        """Test successful subtract request."""
        response = client.post('/subtract',
                               data=json.dumps({'a': 10, 'b': 4}),
                               content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['result'] == 6.0

    def test_subtract_missing_fields(self, client):
        """Test subtract with missing fields."""
        response = client.post('/subtract',
                               data=json.dumps({'a': 5}),
                               content_type='application/json')
        assert response.status_code == 400


class TestMultiplyEndpoint:
    """Test multiply endpoint."""

    def test_multiply_success(self, client):
        """Test successful multiply request."""
        response = client.post('/multiply',
                               data=json.dumps({'a': 4, 'b': 5}),
                               content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['result'] == 20.0

    def test_multiply_missing_fields(self, client):
        """Test multiply with missing fields."""
        response = client.post('/multiply',
                               data=json.dumps({'a': 5}),
                               content_type='application/json')
        assert response.status_code == 400


class TestDivideEndpoint:
    """Test divide endpoint."""

    def test_divide_success(self, client):
        """Test successful divide request."""
        response = client.post('/divide',
                               data=json.dumps({'a': 20, 'b': 4}),
                               content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['result'] == 5.0

    def test_divide_by_zero_endpoint(self, client):
        """Test divide by zero through endpoint."""
        response = client.post('/divide',
                               data=json.dumps({'a': 10, 'b': 0}),
                               content_type='application/json')
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data


class TestPowerEndpoint:
    """Test power endpoint."""

    def test_power_success(self, client):
        """Test successful power request."""
        response = client.post('/power',
                               data=json.dumps({'base': 2, 'exponent': 8}),
                               content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['result'] == 256.0

    def test_power_missing_fields(self, client):
        """Test power with missing fields."""
        response = client.post('/power',
                               data=json.dumps({'base': 2}),
                               content_type='application/json')
        assert response.status_code == 400


class TestSqrtEndpoint:
    """Test sqrt endpoint."""

    def test_sqrt_success(self, client):
        """Test successful sqrt request."""
        response = client.post('/sqrt',
                               data=json.dumps({'number': 25}),
                               content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['result'] == 5.0

    def test_sqrt_negative_endpoint(self, client):
        """Test sqrt of negative through endpoint."""
        response = client.post('/sqrt',
                               data=json.dumps({'number': -4}),
                               content_type='application/json')
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data

    def test_sqrt_missing_field(self, client):
        """Test sqrt with missing field."""
        response = client.post('/sqrt',
                               data=json.dumps({}),
                               content_type='application/json')
        assert response.status_code == 400
