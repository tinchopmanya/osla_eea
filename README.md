# API Pedidos Demo

Proyecto mÃ­nimo de API para gestiÃ³n de pedidos.

## Objetivo

Mantener una API simple para crear y consultar pedidos.

## Componentes

- API FastAPI.
- Tests automatizados con pytest.
- Tickets de mantenimiento.
- PolÃ­ticas tÃ©cnicas del proyecto.
- Entregas documentadas.

## ValidaciÃ³n

Para validar cambios:

```bash
pytest
```

## Reglas generales

Antes de modificar cÃ³digo, leer:

- `docs/INSTRUCCIONES_PROYECTO.md`
- `docs/POLITICA_SEGURIDAD.md`
- ticket asignado en `tickets/`

## EjecuciÃ³n local

```bash
uvicorn app.main:app --reload
```