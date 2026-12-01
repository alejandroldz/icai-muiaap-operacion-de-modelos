# S10.7 — Informe de carga

Informe realizado con una ejecución local de Locust y datos propios de esta
máquina. Los CSV versionados permiten reproducir y comprobar las cifras.

## Cómo se ha medido

| Dato | Valor |
| --- | --- |
| Comando de la API | `uv run fastapi dev --host 127.0.0.1 --port 8010` (1 proceso) |
| Comando de Locust | `uv run --group load locust -f locustfile.py --headless -u 20 -r 5 -t 20s --host http://127.0.0.1:8010 --csv reports/s10` |
| Cliente usado | `front` |
| `rate_limit_per_minute` del cliente | 60 |
| Máquina | Windows 11, 20 usuarios Locust |
| Puerto y duración reales | `127.0.0.1:8010`, 20 segundos |

Archivos generados por Locust y versionados junto a este informe:
`s10_stats.csv`, `s10_failures.csv`, `s10_stats_history.csv` y
`s10_exceptions.csv`.

## Resultados

Copia los valores de la fila `POST /v1/predictions` y de `Aggregated` de
`s10_stats.csv`.

| Endpoint | Peticiones | RPS | p50 (ms) | p95 (ms) | Fallos | % 429 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `POST /v1/predictions` | 224 | 12.33 | 19 | 53 | 170 | 75.89 |
| `/v1/predictions [422]` | 18 | 0.66 | 22 | 70 | 12 | — |
| `GET /health` | 31 | 1.71 | 13 | 29 | 0 | — |
| Aggregated | 273 | 15.03 | 18 | 53 | 182 | — |

`% 429` = fallos `429` de `s10_failures.csv` / peticiones de
`POST /v1/predictions` × 100.

## Análisis (5–10 líneas)

- El cliente tenía una cuota de 60 peticiones por minuto y recibió 170 respuestas
  `429` sobre 224 predicciones; el 75.89 % fue frenado por la ventana fija.
- `GET /health` tuvo p50 de 13 ms y p95 de 29 ms, frente a 19 ms y 53 ms en
  `POST /v1/predictions`; la inferencia protegida fue algo más lenta.
- Con dos workers, cada proceso tendría su propio contador en memoria y podría
  admitir hasta el límite de cada proceso, por lo que haría falta Redis o el
  limitador de un API gateway para compartir la cuota.
- Para medir capacidad sin interferencia de cuotas usaría un cliente de carga
  dedicado con un límite alto y una ventana de medición conocida.

## Nota de compatibilidad

- La API pasa de `1.1.0` a `2.0.0` porque ahora exige autenticación.
- El front ya no puede llamar a predicción de forma anónima.
- Debe enviar `X-API-Key` en cada petición.
- La clave debe tener scope `predict` y estar fuera del código.
- En desarrollo la guardaría en `.env`, ignorado por Git.
- En despliegue usaría un gestor de secretos o el almacén seguro del entorno.
