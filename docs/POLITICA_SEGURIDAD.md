# PolÃ­tica de seguridad

La aplicaciÃ³n no debe registrar informaciÃ³n sensible.

## Prohibido registrar

- tokens;
- Authorization headers;
- passwords;
- cuerpos completos de requests;
- cuerpos completos de responses;
- datos personales;
- emails;
- documentos;
- datos de pago.

## Permitido registrar

- mÃ©todo HTTP;
- ruta;
- cÃ³digo de estado;
- duraciÃ³n;
- correlation_id;
- categorÃ­a general de error.

## Logs

Todo logging de producciÃ³n debe minimizar datos sensibles.

Si se necesita trazabilidad, usar `correlation_id`.