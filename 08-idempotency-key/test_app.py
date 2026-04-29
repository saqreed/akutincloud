import unittest

from app import app, processed_keys


class IdempotencyKeyTests(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()
        processed_keys.clear()

    def test_reuses_order_id_for_duplicate_idempotency_key(self):
        headers = {"Idempotency-Key": "order-123"}
        payload = {"product": "Laptop", "amount": 1000}

        first_response = self.client.post("/api/orders", json=payload, headers=headers)
        second_response = self.client.post("/api/orders", json=payload, headers=headers)

        self.assertEqual(first_response.status_code, 201)
        self.assertEqual(second_response.status_code, 200)
        self.assertEqual(
            first_response.get_json()["order_id"],
            second_response.get_json()["order_id"],
        )

    def test_rejects_request_without_idempotency_key(self):
        response = self.client.post(
            "/api/orders",
            json={"product": "Laptop", "amount": 1000},
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.get_json(),
            {"error": "Idempotency-Key header is required"},
        )

    def test_rejects_invalid_json_body(self):
        response = self.client.post(
            "/api/orders",
            data="not json",
            headers={"Idempotency-Key": "order-123"},
            content_type="text/plain",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json(), {"error": "JSON body is required"})


if __name__ == "__main__":
    unittest.main()
