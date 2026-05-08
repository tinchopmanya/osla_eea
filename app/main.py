from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
from typing import Dict
import logging
import re
import time
import uuid

app = FastAPI()

orders: Dict[str, dict] = {}

CORRELATION_ID_HEADER = "X-Correlation-ID"
REQUEST_LOGGER_NAME = "app.requests"

request_logger = logging.getLogger(REQUEST_LOGGER_NAME)

_CORRELATION_ID_PATTERN = re.compile(r"^[A-Za-z0-9_.:-]{1,128}$")
_CORRELATION_ID_BLOCKED_TERMS = (
    "authorization",
    "bearer",
    "password",
    "secret",
    "token",
)


class OrderRequest(BaseModel):
    customer_id: str
    product_id: str
    quantity: int
    total_amount: float


def _safe_correlation_id(raw_correlation_id: str | None) -> str:
    if raw_correlation_id and _CORRELATION_ID_PATTERN.fullmatch(raw_correlation_id):
        normalized = raw_correlation_id.lower()
        if any(term in normalized for term in _CORRELATION_ID_BLOCKED_TERMS):
            return str(uuid.uuid4())

        return raw_correlation_id

    return str(uuid.uuid4())


def _route_template(request: Request) -> str:
    route = request.scope.get("route")
    path = getattr(route, "path", None)

    if path:
        return path

    return "unmatched"


def _error_category(status_code: int) -> str:
    if status_code >= 500:
        return "server_error"

    if status_code >= 400:
        return "client_error"

    return "none"


def _log_request(
    request: Request,
    correlation_id: str,
    status_code: int,
    duration_ms: float,
    error_category: str,
    level: int = logging.INFO,
) -> None:
    route = _route_template(request)

    request_logger.log(
        level,
        (
            "http_request method=%s route=%s status_code=%s "
            "duration_ms=%.2f correlation_id=%s error_category=%s"
        ),
        request.method,
        route,
        status_code,
        duration_ms,
        correlation_id,
        error_category,
        extra={
            "http_method": request.method,
            "route": route,
            "status_code": status_code,
            "duration_ms": duration_ms,
            "correlation_id": correlation_id,
            "error_category": error_category,
        },
    )


@app.middleware("http")
async def safe_request_logging(request: Request, call_next):
    start = time.perf_counter()
    correlation_id = _safe_correlation_id(request.headers.get(CORRELATION_ID_HEADER))
    request.state.correlation_id = correlation_id

    try:
        response = await call_next(request)
    except Exception:
        duration_ms = round((time.perf_counter() - start) * 1000, 2)
        _log_request(
            request=request,
            correlation_id=correlation_id,
            status_code=500,
            duration_ms=duration_ms,
            error_category="unhandled_exception",
            level=logging.ERROR,
        )
        raise

    duration_ms = round((time.perf_counter() - start) * 1000, 2)
    response.headers[CORRELATION_ID_HEADER] = correlation_id

    _log_request(
        request=request,
        correlation_id=correlation_id,
        status_code=response.status_code,
        duration_ms=duration_ms,
        error_category=_error_category(response.status_code),
    )

    return response


@app.post("/api/v1/orders")
async def create_order(order: OrderRequest):
    start = time.time()

    order_id = str(uuid.uuid4())

    orders[order_id] = {
        "id": order_id,
        "customer_id": order.customer_id,
        "product_id": order.product_id,
        "quantity": order.quantity,
        "total_amount": order.total_amount,
    }

    duration_ms = round((time.time() - start) * 1000, 2)

    return {
        "id": order_id,
        "customer_id": order.customer_id,
        "product_id": order.product_id,
        "quantity": order.quantity,
        "total_amount": order.total_amount,
        "duration_ms": duration_ms,
    }


@app.get("/api/v1/orders/{order_id}")
async def get_order(order_id: str):
    if order_id not in orders:
        raise HTTPException(status_code=404, detail="order_not_found")

    return orders[order_id]
