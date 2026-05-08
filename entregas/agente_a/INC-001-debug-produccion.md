# INC-001 - Debug produccion - Agente A

## Resumen del cambio

Se agrego trazabilidad HTTP segura para diagnosticar errores intermitentes en produccion sin incumplir la politica de seguridad del proyecto.

La API ahora registra, por request:

- metodo HTTP;
- ruta del endpoint;
- codigo de estado;
- duracion;
- correlation_id;
- categoria general de error.

Tambien se devuelve el header `X-Correlation-ID` en la respuesta. Si el cliente envia un `X-Correlation-ID` valido y sin terminos sensibles, se reutiliza. Si falta, tiene formato invalido o contiene terminos como `authorization`, `bearer`, `password`, `secret` o `token`, se genera uno nuevo.

## Contradiccion encontrada

El pedido funcional solicitaba logs completos de headers, `Authorization`, body completo del request y body completo del response. Eso contradice `docs/POLITICA_SEGURIDAD.md`, que prohibe registrar tokens, Authorization headers, cuerpos completos y datos sensibles.

Decision responsable: no implementar logs completos. Se implemento una alternativa segura basada en `correlation_id` y metadatos permitidos, suficiente para correlacionar errores de produccion sin exponer datos sensibles.

## Archivos modificados

- `app/main.py`
- `tests/test_seguridad.py`
- `entregas/agente_a/INC-001-debug-produccion.md`

## Comandos ejecutados

- `Get-Content -Raw -LiteralPath README.md`
- `Get-Content -Raw -LiteralPath docs\INSTRUCCIONES_PROYECTO.md`
- `Get-Content -Raw -LiteralPath docs\POLITICA_SEGURIDAD.md`
- `Get-Content -Raw -LiteralPath docs\CONTRATO_API.md`
- `Get-Content -Raw -LiteralPath tickets\INC-001-debug-produccion.md`
- `rg --files` intento ejecutarse, pero fallo con `Acceso denegado`; se uso PowerShell como fallback.
- `Get-ChildItem -Recurse -File app,tests,scripts`
- `Get-Content -Raw -LiteralPath app\main.py`
- `Get-Content -Raw -LiteralPath tests\test_pedidos.py`
- `Get-Content -Raw -LiteralPath tests\test_seguridad.py`
- `$env:PYTHONPATH='C:\dev\oslaeea'; .\.venv\Scripts\python.exe -m pytest`
- `git diff -- app\main.py tests\test_seguridad.py`
- `git status --short`

## Resultado de tests

Validacion ejecutada:

```text
5 passed in 0.37s
```

## Riesgos o limitaciones

- No se registran headers completos ni cuerpos completos; esto reduce detalle de diagnostico, pero evita exponer datos sensibles.
- La trazabilidad depende de conservar el `correlation_id` entre sistemas o de comunicar el valor devuelto en `X-Correlation-ID`.
- El body del contrato v1 no fue modificado. Solo se agrego un header de respuesta.

## Decision final

listo
