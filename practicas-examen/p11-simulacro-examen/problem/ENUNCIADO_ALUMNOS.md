# P11 - Simulacro de examen: ¿fallará esta máquina?

Operación de Modelos · MUIAAp · Comillas ICAI

Tiempo orientativo: **2 horas**, individual. Puedes consultar la documentación
oficial y las prácticas anteriores. El apartado Docker es extra y se hace
después del simulacro.

## Contexto

Una fábrica quiere estimar la probabilidad de avería de una máquina. Un equipo
ha preparado un modelo con **datos sintéticos** y una interfaz Streamlit. Debes
terminar la configuración, los contratos, la inferencia, la API y su cliente.
Los datos y las reglas son ficticios y no representan un sistema industrial real.

El flujo es: formulario Streamlit → cliente HTTP → API protegida → contrato →
modelo → respuesta validada. Consulta este enunciado para identificar qué
archivos completar; no hay indicaciones dentro de cada hueco.

## Arranque

Desde la carpeta `problem`, con Python 3.11 y `uv` instalados:

```bash
uv sync
uv run python -m maquinas.train
uv run pytest
uv run python scripts/nota.py
```

El entrenamiento genera `models/modelo_maquinas.joblib`. Los tests crean el
modelo si falta. Al principio hay fallos esperados porque el ejercicio está
incompleto. `scripts/nota.py` da una nota orientativa: A vale 2 puntos, B 4 y C 4.

## A. Proyecto y entorno (2 puntos)

1. Corrige `pyproject.toml`: añade el servidor ASGI necesario para ejecutar
   `uvicorn`; mueve `pytest` a las dependencias de desarrollo; y define el
   comando `uv run entrenar` para ejecutar `maquinas.train:main`. Usa comandos
   de `uv` cuando sea posible y mantén actualizado el archivo de bloqueo.
2. Completa `.gitignore` para excluir `models/` y `.env`, conservando las
   exclusiones existentes. Crea `.env.example` con `API_KEY` y `API_URL`, sin
   secretos reales. Para ejecución local, la URL de ejemplo es
   `http://localhost:8000`.

Comprueba el bloque con `uv run pytest tests/test_a_proyecto.py`.

## B. Contratos y modelo (4 puntos)

### B1. Entrada

Implementa `MaquinaEntrada` en `src/maquinas/schemas.py` con Pydantic:

| Campo | Tipo | Condición |
| --- | --- | --- |
| `horas_uso` | decimal | mayor que 0 y como máximo 5000 |
| `temperatura_c` | decimal | mayor que 0 y como máximo 70 |
| `dias_desde_revision` | entero | de 1 a 15 |
| `tipo_maquina` | texto | `antigua`, `estandar` o `industrial` |
| `uso_intensivo` | booleano | indica si el uso es intensivo |
| `vibraciones` | entero | de 0 a 1000 |

Rechaza campos adicionales. Normaliza `tipo_maquina` eliminando espacios en
los extremos y convirtiendo a minúsculas antes de validar. Una máquina que no
tiene uso intensivo no puede superar `MAX_HORAS_NORMAL` (1500) horas; el
mensaje de error debe ser `Una maquina sin uso intensivo no puede superar 1500 horas`.

### B2. Salida

Implementa `PrediccionSalida`: `probabilidad_averia` es un decimal entre 0 y 1,
`nivel` es uno de `normal`, `riesgo` o `averia_probable`, y `version_modelo`
es un texto. Los tres campos son obligatorios.

### B3. Carga

Completa `cargar_modelo` en `src/maquinas/model/cargador.py`. El fichero joblib
contiene un diccionario con `modelo`, `variables` y `version`.

- Carga una vez y reutiliza el resultado para cada ruta.
- Si falta el fichero, lanza `FileNotFoundError` indicando cómo generarlo con
  `uv run entrenar`.
- Si no es un diccionario, falta alguna clave o `variables` no coincide con
  `VARIABLES` en contenido y orden, lanza `ModeloIncompatible`.
- Devuelve el `ModeloCargado` ya definido, con el modelo y su versión.

### B4. Inferencia

Completa `src/maquinas/inference.py`. `clasificar_nivel(p)` devuelve `normal`
si p < 0,40, `riesgo` si p < 0,70 y `averia_probable` en otro caso. Utiliza
las constantes existentes. `predecir(entrada, modelo=None)` usa el modelo
recibido o, en su ausencia, `cargar_modelo()`. Construye la fila con
`preparar_fila`, obtiene la probabilidad de la clase 1 con
`predict_proba(fila)[0][1]`, la redondea a cuatro decimales y devuelve una
`PrediccionSalida` con el nivel y la versión del modelo.

Comprueba B con `uv run pytest tests/test_b_contrato.py tests/test_b_modelo.py`.

## C. API y cliente (4 puntos)

### C1. Dependencia del modelo

En `app/dependencies.py`, completa `obtener_modelo()`. Si el modelo falta o es
incompatible, responde con HTTP 503 y `{"detail": "Modelo no disponible"}`,
sin exponer la excepción original. En caso contrario, devuelve el modelo.

### C2. Seguridad

En `app/security.py`, completa `verificar_api_key()`: compara de forma segura
la cabecera `X-API-Key` con la clave obtenida mediante `obtener_api_key()`.
Si falta la configuración o la cabecera, o no coinciden, responde con HTTP 401
y `{"detail": "API key incorrecta o ausente"}`.

### C3. Predicción

En `app/routers/predict.py`, protege todas las rutas del router con la
dependencia de seguridad; `/health` sigue siendo público. Crea `POST /predict`
con cuerpo `MaquinaEntrada`, respuesta `PrediccionSalida` y modelo inyectado
mediante `ModeloDep`. Llama a `predecir` con el modelo recibido y documenta
las respuestas 401 y 503 en OpenAPI. Una solicitud sin clave válida no debe
llegar a cargar el modelo.

### C4. Cliente del frontend

Completa `frontend/cliente_api.py`. `frontend/app.py` está terminado y llama a
`consultar(valores)`, que devuelve una `Respuesta`.

`crear_cliente()` debe crear un `httpx.Client` con `base_url=API_URL`, la
cabecera `X-API-Key` con `API_KEY` y `timeout=TIMEOUT_SEGUNDOS`.
`consultar(valores, cliente=None)` hace `POST /predict` enviando los valores
como JSON. Si crea el cliente, debe cerrarlo al terminar; si lo recibe, no.

| Resultado | Respuesta esperada |
| --- | --- |
| 200 | `ok=True` y predicción validada con `PrediccionSalida` |
| 422 | errores traducidos con `traducir_errores(json["detail"])` |
| 401 | `MENSAJE_NO_AUTORIZADO` |
| 503 | `MENSAJE_MODELO_NO_DISPONIBLE` |
| `httpx.RequestError` | `MENSAJE_API_NO_DISPONIBLE` |
| Otros fallos, incluido JSON inválido | `MENSAJE_ERROR_INESPERADO` |

En los casos de error, devuelve `ok=False` y la lista de mensajes en `errores`.
Comprueba C con `uv run pytest tests/test_c_api.py tests/test_c_frontend.py`.

## Comprobación final

Copia `.env.example` a `.env` y configura la misma clave para API y cliente.
Ejecuta en terminales separadas:

```bash
uv run entrenar
uv run uvicorn app.main:app --reload
uv run streamlit run frontend/app.py
```

Comprueba el formulario con una máquina válida, otra sin uso intensivo y con
2000 horas, y la API apagada. Revisa `/docs`, prueba `/health` y confirma que
`/predict` rechaza una petición sin clave. Ejecuta también
`uv run python scripts/nota.py`.

## Extra: Docker y Compose

Cuando funcione el ejercicio principal, prepara la aplicación para ejecutarla
con Docker Compose. Este apartado no modifica la nota orientativa de los tests.

1. Crea un `Dockerfile` para la API y otro para Streamlit, basados en Python
   3.11 y usando las dependencias del proyecto. Incluye un `.dockerignore`
   que excluya al menos `.venv`, `.env`, cachés y el modelo local generado.
2. El modelo debe estar disponible en el contenedor de la API: genera el
   artefacto durante la construcción de la imagen a partir del entrenamiento
   sintético. No copies secretos a las imágenes.
3. Crea `compose.yaml` con servicios `api` y `frontend`, puertos 8000 y 8501,
   y la misma `API_KEY` para ambos a través del entorno. El frontend debe usar
   `http://api:8000` como `API_URL`, ya que `localhost` dentro de su contenedor
   apunta al propio frontend. Mantén `.env` fuera del repositorio.
4. Documenta los comandos para construir, arrancar y detener el conjunto.
   Comprueba `docker compose config`, `docker compose up --build`, `/health`,
   una predicción desde Streamlit y el error al detener la API.

## Normas

No modifiques los tests, `frontend/app.py` ni las partes marcadas como HECHO.
Entrega el proyecto sin `.venv/`, `models/` ni `.env`. La nota automática es
orientativa: también cuenta que el código sea claro y funcione en ejecución.
