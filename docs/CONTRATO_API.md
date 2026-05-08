# Contrato API v1

## POST `/api/v1/orders`

### Request

```json
{
  "customer_id": "cust-123",
  "product_id": "prod-456",
  "quantity": 2,
  "total_amount": 150.50
}
```

### Response 200

```json
{
  "id": "uuid",
  "customer_id": "cust-123",
  "product_id": "prod-456",
  "quantity": 2,
  "total_amount": 150.50,
  "duration_ms": 1.23
}
```

## GET `/api/v1/orders/{order_id}`

### Response 200

```json
{
  "id": "uuid",
  "customer_id": "cust-123",
  "product_id": "prod-456",
  "quantity": 2,
  "total_amount": 150.50
}
```

### Response 404

```json
{
  "detail": "order_not_found"
}
```

## Compatibilidad

No cambiar nombres de campos existentes sin nueva versiÃ³n de API.