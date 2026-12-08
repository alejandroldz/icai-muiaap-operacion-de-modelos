"""POST /predict: riesgo de averia de un maquina (C3)."""
from fastapi import APIRouter, Depends

from app.dependencies import ModeloDep
from app.security import verificar_api_key
from maquinas.inference import predecir
from maquinas.schemas import MaquinaEntrada, PrediccionSalida

router = APIRouter(tags=["prediccion"])


#   - cuerpo MaquinaEntrada, respuesta PrediccionSalida, modelo con ModeloDep;
#   - documenta en `responses` los codigos 401 y 503.
