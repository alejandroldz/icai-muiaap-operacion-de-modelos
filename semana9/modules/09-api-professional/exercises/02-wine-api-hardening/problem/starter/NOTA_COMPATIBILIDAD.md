# Nota de compatibilidad (S9)

- Compatible de esta semana: añadir `served_at` a la respuesta, filtrar `raw_score` con `PredictionResponse` y unificar los errores en el sobre `ErrorResponse` que S7 ya definía (`code`, `message`, `fields` y `request_id`).
- Compatible también: ampliar descripciones, docstrings y ejemplos de OpenAPI; documentar no cambia el contrato.
- Rompería a los clientes de S7: quitar o renombrar `request_id` u otros campos, cambiar tipos o códigos de error, endurecer los rangos de `WineFeatures` y añadir un valor a `QualityBand` si hacen `switch` exhaustivo.
- Versionado: cambios compatibles -> versión menor (`1.0.0 → 1.1.0`); solo descripciones o ejemplos -> parche.
- Cambios incompatibles → versión mayor (`2.0.0`) y nueva ruta `/v2`, regenerando `contracts/openapi.json`.
