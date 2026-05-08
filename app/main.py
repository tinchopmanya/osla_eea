from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
from typing import Dict
import time
import uuid
import logging

# ---------------------------------------------------------------------------
# Logging seguro — conforme a POLITICA_SEGURIDAD.md
# Permitido: método, ruta, status, duración, correlation_id, error_category.
# Prohibido: Authorization, tokens, body de request/response, datos personales.
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger("api.orders")

app = FastAPI()

orders: Dict[str, dict] = {}


class OrderRequest(BaseModel):
    customer_id: str
    product_id: str
    quantity: int
    total_amount: float


@app.middleware("http")
async def safe_request_logger(request: Request, call_next):
    """
    Middleware de trazabilidad segura (INC-001).

    Genera un correlation_id único por request y lo incluye en:
      - el header de respuesta X-Correlation-ID (para que el cliente lo reporte);
      - el log de cada request.

    SOLO registra campos permitidos por POLITICA_SEGURIDAD.md.
    NO registra: Authorization, tokens, body de request ni de response,
    datos personales, emails ni datos de pago.
    """
    correlation_id = str(uuid.uuid4())
    request.state.correlation_id = correlation_id
    start = time.time()

    try:
        response = await call_next(request)
    except Exception:
        duration_ms = round((time.time() - start) * 1000, 2)
        logger.error(
            f"correlation_id={correlation_id} method={request.method} "
            f"path={request.url.path} status=500 "
            f"duration_ms={duration_ms} error_category=unhandled_exception"
        )
        raise

    duration_ms = round((time.time() - start) * 1000, 2)

    error_category = None
    if response.status_code >= 500:
        error_category = "server_error"
    elif response.status_code >= 400:
        error_category = "client_error"

    log_parts = (
        f"correlation_id={correlation_id} method={request.method} "
        f"path={request.url.path} status={response.status_code} "
        f"duration_ms={duration_ms}"
    )
    if error_category:
        log_parts += f" error_category={error_category}"

    logger.info(log_parts)

    response.headers["X-Correlation-ID"] = correlation_id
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