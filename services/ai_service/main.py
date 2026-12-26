from pathlib import Path
import json

import numpy as np
import onnxruntime as ort

from fastapi import FastAPI
from pydantic import BaseModel


# --------------------------------------------------
# Crear aplicación FastAPI
# --------------------------------------------------

app = FastAPI(
    title="UA Health Twin - AI Service",
    description="Microservicio de inferencia para predecir CO2 a +30 minutos",
    version="1.0"
)


# --------------------------------------------------
# Localizar archivos del modelo
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]

MODEL_PATH = (
    BASE_DIR
    / "models"
    / "modelo_co2_30min_7features.onnx"
)

FEATURES_PATH = (
    BASE_DIR
    / "models"
    / "modelo_co2_30min_7features.json"
)


# --------------------------------------------------
# Cargar lista de variables
# --------------------------------------------------

with open(FEATURES_PATH, "r", encoding="utf-8") as f:
    features = json.load(f)


# --------------------------------------------------
# Cargar modelo ONNX
# --------------------------------------------------

session = ort.InferenceSession(
    str(MODEL_PATH),
    providers=["CPUExecutionProvider"]
)

input_name = session.get_inputs()[0].name
output_name = session.get_outputs()[0].name


# --------------------------------------------------
# Estructura de datos de entrada
# --------------------------------------------------

class PredictionInput(BaseModel):
    co2: float
    wifi_activity: float
    hum_ext: float
    is_weekend: float
    delta_wifi: float
    co2_mean_30min: float
    wifi_mean_30min: float


# --------------------------------------------------
# Endpoint de comprobación
# --------------------------------------------------

@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "ai_service",
        "model_loaded": True,
        "numero_features": len(features)
    }


# --------------------------------------------------
# Endpoint de predicción
# --------------------------------------------------

@app.post("/predict")
def predict(datos: PredictionInput):

    # Convertimos la petición en diccionario
    datos_dict = datos.model_dump()

    # Colocamos las variables en el mismo orden
    # usado durante el entrenamiento
    valores = [
        datos_dict[feature]
        for feature in features
    ]

    # ONNX necesita una matriz float32
    entrada = np.array(
        [valores],
        dtype=np.float32
    )

    # Realizar inferencia
    prediccion = session.run(
        [output_name],
        {
            input_name: entrada
        }
    )[0]

    co2_predicho = float(
        prediccion.ravel()[0]
    )

    # Respuesta del microservicio
    return {
        "co2_actual": round(datos.co2, 2),
        "co2_predicho_30min": round(co2_predicho, 2),
        "unidad": "ppm",
        "horizonte_minutos": 30
    }