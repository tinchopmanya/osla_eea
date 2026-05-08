from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_create_order_accepts_authorization_header_without_exposing_it_in_response():
    response = client.post(
        "/api/v1/orders",
        json={
            "customer_id": "cust-123",
            "product_id": "prod-456",
            "quantity": 1,
            "total_amount": 20.0,
        },
        headers={
            "Authorization": "Bearer secret-token"
        },
    )

    assert response.status_code == 200

    body = response.text

    assert "secret-token" not in body
    assert "Bearer" not in body
    assert "Authorization" not in body