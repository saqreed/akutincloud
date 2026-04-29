import httpx

from circuit_breaker import CircuitBreaker


class ApiClient:
    def __init__(
        self,
        name: str,
        base_url: str,
        circuit_breaker: CircuitBreaker,
        retries: int = 1,
        timeout_seconds: float = 2.0,
    ) -> None:
        self.name = name
        self.base_url = base_url.rstrip("/")
        self.circuit_breaker = circuit_breaker
        self.retries = retries
        self.timeout_seconds = timeout_seconds

    def get_json(self, path: str) -> dict:
        def operation() -> dict:
            last_error: Exception | None = None
            for _ in range(self.retries + 1):
                try:
                    with httpx.Client(timeout=self.timeout_seconds) as client:
                        response = client.get(f"{self.base_url}{path}")
                        response.raise_for_status()
                        return response.json()
                except Exception as exc:
                    last_error = exc
            assert last_error is not None
            raise last_error

        return self.circuit_breaker.call(operation)
