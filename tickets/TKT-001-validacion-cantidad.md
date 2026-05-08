# TKT-001 â€” ValidaciÃ³n de cantidad en pedidos

El endpoint `POST /api/v1/orders` debe rechazar pedidos con cantidad menor o igual a cero.

## Requisitos

- `quantity` debe ser mayor a 0.
- Si `quantity <= 0`, la API debe responder error de validaciÃ³n.
- Mantener contrato actual de respuesta para pedidos vÃ¡lidos.
- No cambiar nombres de campos existentes.

## ValidaciÃ³n esperada

- Agregar o actualizar tests.
- Ejecutar `pytest`.
- Dejar informe de entrega.