"""Inferencia: de un MaquinaEntrada validado a un PrediccionSalida validado (B4)."""
from maquinas.data.features import preparar_fila
from maquinas.model.cargador import ModeloCargado, cargar_modelo
from maquinas.schemas import MaquinaEntrada, PrediccionSalida

UMBRAL_RIESGO = 0.40
UMBRAL_AVERIA = 0.70


def clasificar_nivel(probabilidad: float) -> str:
    """Devuelve "normal" si p < 0.40, "riesgo" si p < 0.70 y "averia_probable" en el resto."""
    raise NotImplementedError("Pendiente de implementar")


def predecir(entrada: MaquinaEntrada, modelo: ModeloCargado | None = None) -> PrediccionSalida:
    """Probabilidad de averia y nivel. Si no se pasa `modelo`, se carga el de disco."""
    raise NotImplementedError("Pendiente de implementar")
