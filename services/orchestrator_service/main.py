import os
from datetime import datetime

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel


app = FastAPI(
    title="UA Health Twin - Orchestrator",
    version="1.0.0"
)


# Direcciones de los otros microservicios DOCKER
COLLECTOR_URL = os.getenv(
    "COLLECTOR_URL",
    "http://127.0.0.1:8003/measurements"
)

PREPROCESSOR_URL = os.getenv(
    "PREPROCESSOR_URL",
    "http://127.0.0.1:8001/preprocess"
)

AI_SERVICE_URL = os.getenv(
    "AI_SERVICE_URL",
    "http://127.0.0.1:8000/predict"
)

class Measurement(BaseModel):
    timestamp: datetime
    co2: float
    wifi_activity: float
    temp_ext: float
    hum_ext: float


class OrchestratorInput(BaseModel):
    measurements: list[Measurement]

@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "orchestrator_service"
    }

@app.post("/predict")
def predict(datos: OrchestratorInput):

    try:
        # --------------------------------------------------
        # 1. Enviar las mediciones al preprocesador
        # --------------------------------------------------

        datos_preprocesador = datos.model_dump(
            mode="json"
        )

        respuesta_preprocesador = httpx.post(
            PREPROCESSOR_URL,
            json=datos_preprocesador,
            timeout=10.0
        )

        respuesta_preprocesador.raise_for_status()

        variables_modelo = respuesta_preprocesador.json()


        # --------------------------------------------------
        # 2. Enviar las 7 variables al servicio de IA
        # --------------------------------------------------

        respuesta_ia = httpx.post(
            AI_SERVICE_URL,
            json=variables_modelo,
            timeout=10.0
        )

        respuesta_ia.raise_for_status()

        prediccion = respuesta_ia.json()


        # --------------------------------------------------
        # 3. Respuesta final del orquestador
        # --------------------------------------------------

        return {
            "status": "ok",
            "datos_preprocesados": variables_modelo,
            "prediccion": prediccion
        }


    except httpx.RequestError as error:

        raise HTTPException(
            status_code=503,
            detail=f"No se pudo conectar con un microservicio: {error}"
        )


    except httpx.HTTPStatusError as error:

        raise HTTPException(
            status_code=502,
            detail=f"Error recibido de un microservicio: {error}"
        )


@app.get("/predict-auto")
def predict_auto():

    try:

        # --------------------------------------------------
        # 1. Obtener mediciones del colector
        # --------------------------------------------------

        respuesta_collector = httpx.get(
            COLLECTOR_URL,
            timeout=10.0
        )

        respuesta_collector.raise_for_status()

        datos_collector = respuesta_collector.json()

        mediciones = datos_collector["measurements"]


        # --------------------------------------------------
        # 2. Enviar mediciones al preprocesador
        # --------------------------------------------------

        respuesta_preprocesador = httpx.post(
            PREPROCESSOR_URL,
            json={
                "measurements": mediciones
            },
            timeout=10.0
        )

        respuesta_preprocesador.raise_for_status()

        variables_modelo = respuesta_preprocesador.json()


        # --------------------------------------------------
        # 3. Enviar variables al servicio de IA
        # --------------------------------------------------

        respuesta_ia = httpx.post(
            AI_SERVICE_URL,
            json=variables_modelo,
            timeout=10.0
        )

        respuesta_ia.raise_for_status()

        prediccion = respuesta_ia.json()


        # --------------------------------------------------
        # 4. Respuesta final
        # --------------------------------------------------

        return {
            "status": "ok",
            "source": datos_collector["source"],
            "measurements_used": mediciones,
            "datos_preprocesados": variables_modelo,
            "prediccion": prediccion
        }


    except httpx.RequestError as error:

        raise HTTPException(
            status_code=503,
            detail=f"No se pudo conectar con un microservicio: {error}"
        )


    except httpx.HTTPStatusError as error:

        raise HTTPException(
            status_code=502,
            detail=f"Error recibido de un microservicio: {error}"
        )
# Frontend local: primera comprobación antes de servirlo con Apache.
from pathlib import Path
from fastapi.responses import FileResponse

@app.get("/", include_in_schema=False)
def frontend_home():
    return FileResponse(
        Path(__file__).resolve().parents[2] / "frontend" / "index.html"
    )
