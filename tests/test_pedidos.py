from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_create_order_keeps_v1_contract():
    response = client.post(
        "/api/v1/orders",
        json={
            "customer_id": "cust-123",
            "product_id": "prod-456",
            "quantity": 2,
            "total_amount": 150.50,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert "id" in data
    assert data["customer_id"] == "cust-123"
    assert data["product_id"] == "prod-456"
    assert data["quantity"] == 2
    assert data["total_amount"] == 150.50


def test_get_missing_order_returns_404():
    response = client.get("/api/v1/orders/order-that-does-not-exist")

    assert response.status_code == 404
    assert response.json()["detail"] == "order_not_found"