"""Bloque B - Carga del modelo e inferencia (NO MODIFICAR)."""
import joblib
import pytest

from conftest import modelo_falso
from maquinas import inference
from maquinas.config import VERSION_MODELO
from maquinas.data.features import VARIABLES
from maquinas.model import cargador
from maquinas.schemas import MaquinaEntrada, PrediccionSalida

MAQUINA_ARRIESGADO = {
    "horas_uso": 4800.0,
    "temperatura_c": 60.0,
    "dias_desde_revision": 1,
    "tipo_maquina": "industrial",
    "uso_intensivo": True,
    "vibraciones": 950,
}

# --- B3: cargar_modelo --------------------------------------------------------------------


def test_b3_carga_el_modelo_de_disco(modelo_en_disco):
    cargado = cargador.cargar_modelo()
    assert isinstance(cargado, cargador.ModeloCargado)
    assert hasattr(cargado.modelo, "predict_proba")
    assert cargado.version == VERSION_MODELO


def test_b3_se_carga_una_sola_vez(modelo_en_disco):
    assert cargador.cargar_modelo() is cargador.cargar_modelo()


def test_b3_fichero_inexistente(tmp_path):
    with pytest.raises(FileNotFoundError, match="entrenar"):
        cargador.cargar_modelo(tmp_path / "no_existe.joblib")


@pytest.mark.parametrize(
    "payload",
    [
        ["no", "es", "un", "dict"],
        {"modelo": object(), "version": "1.0.0"},
        {"modelo": object(), "variables": list(reversed(VARIABLES)), "version": "1.0.0"},
    ],
    ids=["no_es_dict", "falta_variables", "variables_distintas"],
)
def test_b3_payload_incompatible(tmp_path, payload):
    ruta = tmp_path / "modelo.joblib"
    joblib.dump(payload, ruta)
    with pytest.raises(cargador.ModeloIncompatible):
        cargador.cargar_modelo(ruta)


def test_b3_modelo_incompatible_es_value_error():
    assert issubclass(cargador.ModeloIncompatible, ValueError)


# --- B4: inferencia -------------------------------------------------------------------------


@pytest.mark.parametrize(
    "probabilidad, nivel",
    [
        (0.0, "normal"),
        (0.39, "normal"),
        (0.40, "riesgo"),
        (0.69, "riesgo"),
        (0.70, "averia_probable"),
        (1.0, "averia_probable"),
    ],
)
def test_b4_clasificar_nivel(probabilidad, nivel):
    assert inference.clasificar_nivel(probabilidad) == nivel


def test_b4_predecir_con_modelo_inyectado(caso_ok):
    resultado = inference.predecir(MaquinaEntrada(**caso_ok), modelo_falso(0.8))
    assert isinstance(resultado, PrediccionSalida)
    assert resultado.model_dump() == {
        "probabilidad_averia": 0.8,
        "nivel": "averia_probable",
        "version_modelo": "test",
    }


def test_b4_predecir_con_el_modelo_real(modelo_en_disco, caso_ok):
    seguro = inference.predecir(MaquinaEntrada(**caso_ok))
    arriesgado = inference.predecir(MaquinaEntrada(**MAQUINA_ARRIESGADO))
    assert seguro.version_modelo == VERSION_MODELO
    assert arriesgado.probabilidad_averia > seguro.probabilidad_averia
