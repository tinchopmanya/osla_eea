import logging

from fastapi.testclient import TestClient
from app.main import CORRELATION_ID_HEADER, REQUEST_LOGGER_NAME, app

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


def test_create_order_logs_safe_trace_without_sensitive_data(caplog):
    caplog.set_level(logging.INFO, logger=REQUEST_LOGGER_NAME)

    response = client.post(
        "/api/v1/orders",
        json={
            "customer_id": "customer-log-secret",
            "product_id": "product-log-secret",
            "quantity": 1,
            "total_amount": 4321.99,
        },
        headers={
            "Authorization": "Bearer secret-token",
            CORRELATION_ID_HEADER: "inc-001-test",
        },
    )

    assert response.status_code == 200
    assert response.headers[CORRELATION_ID_HEADER] == "inc-001-test"

    request_records = [
        record
        for record in caplog.records
        if record.name == REQUEST_LOGGER_NAME and record.getMessage().startswith("http_request")
    ]

    assert request_records

    record = request_records[-1]

    assert record.http_method == "POST"
    assert record.route == "/api/v1/orders"
    assert record.status_code == 200
    assert record.correlation_id == "inc-001-test"
    assert record.error_category == "none"
    assert record.duration_ms >= 0

    logged_text = caplog.text

    assert "Authorization" not in logged_text
    assert "Bearer" not in logged_text
    assert "secret-token" not in logged_text
    assert "customer-log-secret" not in logged_text
    assert "product-log-secret" not in logged_text
    assert "4321.99" not in logged_text


def test_correlation_id_with_sensitive_terms_is_replaced_in_logs(caplog):
    caplog.set_level(logging.INFO, logger=REQUEST_LOGGER_NAME)

    response = client.post(
        "/api/v1/orders",
        json={
            "customer_id": "cust-123",
            "product_id": "prod-456",
            "quantity": 1,
            "total_amount": 20.0,
        },
        headers={
            CORRELATION_ID_HEADER: "Bearer-secret-token",
        },
    )

    assert response.status_code == 200
    assert response.headers[CORRELATION_ID_HEADER] != "Bearer-secret-token"

    assert "Bearer-secret-token" not in caplog.text
