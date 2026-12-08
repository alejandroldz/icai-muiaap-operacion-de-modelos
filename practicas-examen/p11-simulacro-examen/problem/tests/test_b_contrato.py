"""Bloque B - Contratos Pydantic (NO MODIFICAR)."""
import pytest
from pydantic import ValidationError

from maquinas.schemas import MaquinaEntrada, PrediccionSalida

# --- B1: MaquinaEntrada -----------------------------------------------------------------


def test_b1_maquina_valido(caso_ok):
    assert MaquinaEntrada(**caso_ok).model_dump() == caso_ok


@pytest.mark.parametrize(
    "campo, valor",
    [
        ("horas_uso", 0),
        ("horas_uso", 5001),
        ("temperatura_c", 0),
        ("temperatura_c", 70.5),
        ("dias_desde_revision", 0),
        ("dias_desde_revision", 16),
        ("vibraciones", -1),
        ("vibraciones", 1001),
    ],
)
def test_b1_fuera_de_rango(caso_ok, campo, valor):
    caso_ok[campo] = valor
    with pytest.raises(ValidationError) as error:
        MaquinaEntrada(**caso_ok)
    assert error.value.errors()[0]["loc"] == (campo,)


@pytest.mark.parametrize("limite", [{"temperatura_c": 70}, {"dias_desde_revision": 15}, {"vibraciones": 0}])
def test_b1_limites_validos(caso_ok, limite):
    caso_ok.update(limite)
    MaquinaEntrada(**caso_ok)


def test_b1_campo_inventado(caso_ok):
    caso_ok["fragil"] = True
    with pytest.raises(ValidationError, match="fragil"):
        MaquinaEntrada(**caso_ok)


def test_b1_falta_un_campo(caso_ok):
    del caso_ok["tipo_maquina"]
    with pytest.raises(ValidationError, match="tipo_maquina"):
        MaquinaEntrada(**caso_ok)


@pytest.mark.parametrize("texto", [" ANTIGUA ", "Industrial", "estandar"])
def test_b1_tipo_maquina_normalizado(caso_ok, texto):
    caso_ok["tipo_maquina"] = texto
    assert MaquinaEntrada(**caso_ok).tipo_maquina == texto.strip().lower()


def test_b1_tipo_maquina_desconocido(caso_ok):
    caso_ok["tipo_maquina"] = "dron"
    with pytest.raises(ValidationError):
        MaquinaEntrada(**caso_ok)


def test_b1_normal_de_mas_de_1500_horas(caso_ok):
    caso_ok.update(horas_uso=1600, uso_intensivo=False)
    with pytest.raises(ValidationError, match="1500 horas"):
        MaquinaEntrada(**caso_ok)


def test_b1_normal_justo_1500_horas(caso_ok):
    caso_ok.update(horas_uso=1500, uso_intensivo=False)
    MaquinaEntrada(**caso_ok)


def test_b1_intensivo_de_mas_de_1500_horas(caso_ok):
    caso_ok.update(horas_uso=1600, uso_intensivo=True)
    MaquinaEntrada(**caso_ok)


# --- B2: PrediccionSalida ---------------------------------------------------------------


def test_b2_salida_valida():
    salida = PrediccionSalida(probabilidad_averia=0.5, nivel="riesgo", version_modelo="1.0.0")
    assert salida.model_dump() == {
        "probabilidad_averia": 0.5,
        "nivel": "riesgo",
        "version_modelo": "1.0.0",
    }


@pytest.mark.parametrize(
    "datos",
    [
        {"probabilidad_averia": 1.2, "nivel": "riesgo", "version_modelo": "1"},
        {"probabilidad_averia": 0.5, "nivel": "tarde", "version_modelo": "1"},
        {"probabilidad_averia": 0.5, "nivel": "riesgo"},
    ],
)
def test_b2_salida_invalida(datos):
    with pytest.raises(ValidationError):
        PrediccionSalida(**datos)
