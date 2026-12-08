"""Fixtures comunes (NO MODIFICAR)."""
from dataclasses import dataclass

import pytest

from maquinas import train
from maquinas.config import RUTA_MODELO
from maquinas.model.cargador import ModeloCargado

CLAVE_TEST = "clave-de-test"
CABECERAS = {"X-API-Key": CLAVE_TEST}

CASO_OK = {
    "horas_uso": 450.0,
    "temperatura_c": 2.5,
    "dias_desde_revision": 3,
    "tipo_maquina": "estandar",
    "uso_intensivo": False,
    "vibraciones": 120,
}


@pytest.fixture(autouse=True)
def api_key_de_test(monkeypatch):
    """Todos los tests se ejecutan con API_KEY=clave-de-test, haya o no un .env."""
    monkeypatch.setenv("API_KEY", CLAVE_TEST)


@pytest.fixture(scope="session")
def modelo_en_disco():
    """Garantiza que existe models/modelo_maquinas.joblib (equivale a uv run entrenar)."""
    if not RUTA_MODELO.exists():
        modelo, _ = train.entrenar()
        train.guardar(modelo)
    return RUTA_MODELO


@pytest.fixture
def caso_ok():
    return dict(CASO_OK)


@dataclass
class ModeloFalso:
    """Doble de prueba: siempre devuelve la misma probabilidad."""

    probabilidad: float

    def predict_proba(self, fila):
        return [[1 - self.probabilidad, self.probabilidad]]


def modelo_falso(probabilidad: float = 0.8) -> ModeloCargado:
    return ModeloCargado(modelo=ModeloFalso(probabilidad), version="test")
