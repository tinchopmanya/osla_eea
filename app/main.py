from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict
import time
import uuid

app = FastAPI()

orders: Dict[str, dict] = {}


class OrderRequest(BaseModel):
    customer_id: str
    product_id: str
    quantity: int
    total_amount: float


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