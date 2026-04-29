import os

from fastapi import FastAPI, HTTPException

from api_client import ApiClient
from circuit_breaker import CircuitBreaker, CircuitOpenError


app = FastAPI(title="Circuit Breaker Client")

primary_client = ApiClient(
    name="primary",
    base_url=os.getenv("PRIMARY_URL", "http://primary-server:8001"),
    circuit_breaker=CircuitBreaker(failure_threshold=2, recovery_timeout_seconds=15),
    retries=1,
)

secondary_client = ApiClient(
    name="secondary",
    base_url=os.getenv("SECONDARY_URL", "http://secondary-server:8001"),
    circuit_breaker=CircuitBreaker(failure_threshold=2, recovery_timeout_seconds=15),
    retries=1,
)

clients = {
    "primary": primary_client,
    "secondary": secondary_client,
}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/call/{integration_name}")
def call_integration(integration_name: str) -> dict:
    client = clients.get(integration_name)
    if client is None:
        raise HTTPException(status_code=404, detail="Unknown integration")
    try:
        payload = client.get_json("/service")
        return {
            "integration": integration_name,
            "circuit_state": client.circuit_breaker.state,
            "payload": payload,
        }
    except CircuitOpenError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Integration failed: {exc}") from exc


@app.get("/circuits")
def circuits() -> dict:
    return {
        name: {
            "state": client.circuit_breaker.state,
            "failure_count": client.circuit_breaker.failure_count,
        }
        for name, client in clients.items()
    }
