import pytest

from client.circuit_breaker import CircuitBreaker, CircuitOpenError, CircuitState


def test_circuit_opens_after_failure_threshold():
    breaker = CircuitBreaker(failure_threshold=2, recovery_timeout_seconds=60)

    with pytest.raises(ValueError):
        breaker.call(lambda: (_ for _ in ()).throw(ValueError("boom")))
    with pytest.raises(ValueError):
        breaker.call(lambda: (_ for _ in ()).throw(ValueError("boom")))

    assert breaker.state == CircuitState.OPEN
    assert breaker.failure_count == 2


def test_open_circuit_fails_fast_without_calling_operation():
    breaker = CircuitBreaker(failure_threshold=1, recovery_timeout_seconds=60)
    with pytest.raises(ValueError):
        breaker.call(lambda: (_ for _ in ()).throw(ValueError("boom")))

    called = False

    def operation():
        nonlocal called
        called = True

    with pytest.raises(CircuitOpenError):
        breaker.call(operation)

    assert called is False


def test_half_open_success_closes_circuit():
    breaker = CircuitBreaker(failure_threshold=1, recovery_timeout_seconds=0)
    with pytest.raises(ValueError):
        breaker.call(lambda: (_ for _ in ()).throw(ValueError("boom")))

    result = breaker.call(lambda: "ok")

    assert result == "ok"
    assert breaker.state == CircuitState.CLOSED
    assert breaker.failure_count == 0
