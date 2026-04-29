import os
from itertools import count

from fastapi import FastAPI, Response, status


SERVICE_NAME = os.getenv("SERVICE_NAME", "flaky-server")
FAIL_EVERY = int(os.getenv("FAIL_EVERY", "3"))

app = FastAPI(title=f"{SERVICE_NAME} API")
request_counter = count(1)
forced_failure = False


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": SERVICE_NAME}


@app.post("/failure/on")
def enable_failure() -> dict[str, bool]:
    global forced_failure
    forced_failure = True
    return {"forced_failure": forced_failure}


@app.post("/failure/off")
def disable_failure() -> dict[str, bool]:
    global forced_failure
    forced_failure = False
    return {"forced_failure": forced_failure}


@app.get("/service")
def service(response: Response) -> dict:
    request_number = next(request_counter)
    if forced_failure or (FAIL_EVERY > 0 and request_number % FAIL_EVERY == 0):
        response.status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
        return {
            "service": SERVICE_NAME,
            "request_number": request_number,
            "error": "simulated failure",
        }
    return {
        "service": SERVICE_NAME,
        "request_number": request_number,
        "message": "success",
    }
