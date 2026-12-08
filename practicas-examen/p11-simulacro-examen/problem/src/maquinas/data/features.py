"""Variables del modelo y preparacion de la fila (HECHO)."""
import pandas as pd

NUMERICAS = ["horas_uso", "temperatura_c", "dias_desde_revision", "vibraciones", "uso_intensivo"]
CATEGORICAS = ["tipo_maquina"]
# Orden exacto de columnas con el que se entreno el modelo
VARIABLES = NUMERICAS + CATEGORICAS


def preparar_fila(datos: dict) -> pd.DataFrame:
    """DataFrame de una fila con las columnas en el orden de VARIABLES."""
    return pd.DataFrame([[datos[v] for v in VARIABLES]], columns=VARIABLES)
