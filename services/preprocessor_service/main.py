from datetime import datetime
from statistics import mean

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel


# --------------------------------------------------
# Aplicación FastAPI
# --------------------------------------------------

app = FastAPI(
    title="UA Health Twin - Preprocessor Service",
    description="Microservicio encargado de preparar las variables para el modelo de IA",
    version="1.0"
)


# --------------------------------------------------
# Estructura de una medición
# --------------------------------------------------

class Measurement(BaseModel):
    timestamp: datetime
    co2: float
    wifi_activity: float
    temp_ext: float
    hum_ext: float


class PreprocessInput(BaseModel):
    measurements: list[Measurement]

# --------------------------------------------------
# Health check
# --------------------------------------------------

@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "preprocessor_service"
    }


# --------------------------------------------------
# Preprocesamiento
# --------------------------------------------------

@app.post("/preprocess")
def preprocess(datos: PreprocessInput):

    # Necesitamos al menos 3 registros:
    # t-30, t-15 y t
    if len(datos.measurements) < 3:
        raise HTTPException(
            status_code=400,
            detail="Se necesitan al menos 3 mediciones"
        )

    # Ordenamos cronológicamente
    registros = sorted(
        datos.measurements,
        key=lambda x: x.timestamp
    )

    # Nos quedamos con las tres últimas mediciones
    ultimos = registros[-3:]

    anterior = ultimos[-2]
    actual = ultimos[-1]

    # Día de la semana
    day_of_week = actual.timestamp.weekday()

    # Fin de semana: 1 si sábado o domingo, 0 si no
    is_weekend = int(
        day_of_week >= 5
    )

    # Cambio reciente de actividad WiFi
    delta_wifi = (
        actual.wifi_activity
        - anterior.wifi_activity
    )

    # Media de CO2 de los últimos 30 minutos
    co2_mean_30min = mean(
        registro.co2
        for registro in ultimos
    )

    # Media de WiFi de los últimos 30 minutos
    wifi_mean_30min = mean(
        registro.wifi_activity
        for registro in ultimos
    )

    # Salida exacta que espera el modelo de 7 variables
    return {
        "co2": actual.co2,
        "wifi_activity": actual.wifi_activity,
        "hum_ext": actual.hum_ext,
        "is_weekend": is_weekend,
        "delta_wifi": delta_wifi,
        "co2_mean_30min": co2_mean_30min,
        "wifi_mean_30min": wifi_mean_30min
    }
