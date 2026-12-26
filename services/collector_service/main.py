from datetime import datetime, timezone, timedelta
import time
from pathlib import Path

import pandas as pd

from fastapi import FastAPI, HTTPException


# --------------------------------------------------
# Aplicación FastAPI
# --------------------------------------------------

app = FastAPI(
    title="UA Health Twin - Collector Service",
    description="Microservicio encargado de obtener las mediciones ambientales",
    version="1.0.0"
)


# --------------------------------------------------
# Ruta del dataset
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "dataset_ml_v1.csv"
)
# Cada cuánto avanza una fila del dataset simulado
SIMULATION_STEP_SECONDS = 15*60

# --------------------------------------------------
# Health check
# --------------------------------------------------

@app.get("/health")
def health():

    return {
        "status": "ok",
        "service": "collector_service",
        "data_source": str(DATA_PATH),
        "data_exists": DATA_PATH.exists()
    }


# --------------------------------------------------
# Obtener las últimas mediciones
# --------------------------------------------------

@app.get("/measurements")
def get_measurements():

    if not DATA_PATH.exists():
        raise HTTPException(
            status_code=500,
            detail="No se encuentra el archivo de datos"
        )

    # Cargar dataset
    dataset = pd.read_csv(DATA_PATH)

    dataset["timestamp"] = pd.to_datetime(
        dataset["timestamp"],
        utc=True
    )

    dataset = dataset.sort_values(
        "timestamp"
    ).reset_index(drop=True)

    columnas = [
        "timestamp",
        "co2",
        "wifi_activity",
        "temp_ext",
        "hum_ext"
    ]

    dataset = dataset[columnas].copy()

    if len(dataset) < 3:
        raise HTTPException(
            status_code=500,
            detail="El dataset necesita al menos 3 registros"
        )

    # --------------------------------------------------
    # SIMULACIÓN TEMPORAL
    # --------------------------------------------------

    # Cambia de posición cada 15 minutos
    slot_actual = int(
        time.time() // SIMULATION_STEP_SECONDS
    )

    # Elegimos una posición válida del dataset
    indice_final = 2 + (
        slot_actual % (len(dataset) - 2)
    )

    # Cogemos t-30, t-15 y t
    ultimos = dataset.iloc[
        indice_final - 2:
        indice_final + 1
    ].copy()

    # --------------------------------------------------
    # Hacemos que los timestamps correspondan
    # al momento actual de la simulación
    # --------------------------------------------------

    ahora = datetime.now(timezone.utc)

    # Redondear al bloque actual de 15 minutos
    minuto = (ahora.minute // 15) * 15

    ahora = ahora.replace(
        minute=minuto,
        second=0,
        microsecond=0
    )

    ultimos["timestamp"] = [
        (ahora - timedelta(minutes=30)).isoformat(),
        (ahora - timedelta(minutes=15)).isoformat(),
        ahora.isoformat()
    ]

    return {
        "source": "dataset_ml_v1.csv",
        "mode": "simulation",
        "simulation_step_minutes": 15,
        "numero_mediciones": len(ultimos),
        "measurements": ultimos.to_dict(
            orient="records"
        )
    }