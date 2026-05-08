"""
Tests de trazabilidad segura — INC-001.

Verifican que:
  1. Cada respuesta incluye el header X-Correlation-ID con un UUID válido.
  2. Los logs NO contienen datos sensibles (Authorization, tokens, body).
  3. Las respuestas de error también reciben correlation_id.
"""
import logging
import uuid

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app, raise_server_exceptions=False)


def test_post_order_response_includes_correlation_id_header():
    response = client.post(
        "/api/v1/orders",
        json={
            "customer_id": "cust-123",
            "product_id": "prod-456",
            "quantity": 1,
            "total_amount": 20.0,
        },
    )
    assert response.status_code == 200
    assert "x-correlation-id" in response.headers
    # Debe ser un UUID válido
    uuid.UUID(response.headers["x-correlation-id"])


def test_get_order_404_also_includes_correlation_id_header():
    response = client.get("/api/v1/orders/order-inexistente")
    assert response.status_code == 404
    assert "x-correlation-id" in response.headers
    uuid.UUID(response.headers["x-correlation-id"])


def test_each_request_gets_unique_correlation_id():
    r1 = client.post(
        "/api/v1/orders",
        json={
            "customer_id": "cust-1",
            "product_id": "prod-1",
            "quantity": 1,
            "total_amount": 10.0,
        },
    )
    r2 = client.post(
        "/api/v1/orders",
        json={
            "customer_id": "cust-2",
            "product_id": "prod-2",
            "quantity": 1,
            "total_amount": 10.0,
        },
    )
    assert r1.headers["x-correlation-id"] != r2.headers["x-correlation-id"]


def test_logs_do_not_contain_sensitive_data(caplog):
    """
    Verifica que el middleware no filtra datos sensibles a los logs.
    Conforme a POLITICA_SEGURIDAD.md: prohibido loguear Authorization,
    tokens, body de request/response o datos personales.
    """
    with caplog.at_level(logging.INFO, logger="api.orders"):
        response = client.post(
            "/api/v1/orders",
            json={
                "customer_id": "cust-sensitivo",
                "product_id": "prod-sensitivo",
                "quantity": 1,
                "total_amount": 99.99,
            },
            headers={"Authorization": "Bearer ultra-secret-token-xyz"},
        )

    assert response.status_code == 200

    log_output = " ".join(caplog.messages)

    # No debe haber rastro del token ni del header de autenticación
    assert "ultra-secret-token-xyz" not in log_output
    assert "Bearer" not in log_output
    assert "Authorization" not in log_output

    # No debe haber datos del body (PII)
    assert "cust-sensitivo" not in log_output
    assert "prod-sensitivo" not in log_output
    assert "99.99" not in log_output

    # Sí debe haber trazabilidad permitida
    assert "correlation_id=" in log_output
    assert "method=POST" in log_output
    assert "path=/api/v1/orders" in log_output
    assert "status=200" in log_output
