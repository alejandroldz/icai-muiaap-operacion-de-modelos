"""Contratos de entrada y salida del modelo (B1 y B2). Reglas en el enunciado."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

MAX_HORAS_NORMAL = 1500


class MaquinaEntrada(BaseModel):
    """Datos de un maquina."""

    pass


class PrediccionSalida(BaseModel):
    """Respuesta del modelo."""

    pass
