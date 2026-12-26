FROM python:3.13-slim

WORKDIR /app

COPY services/ai_service/requirements.txt /app/requirements.txt

RUN pip install --no-cache-dir -r /app/requirements.txt

COPY services/ai_service /app/services/ai_service

COPY models/modelo_co2_30min_7features.onnx /app/models/modelo_co2_30min_7features.onnx
COPY models/modelo_co2_30min_7features.json /app/models/modelo_co2_30min_7features.json

EXPOSE 8000

CMD ["uvicorn", "services.ai_service.main:app", "--host", "0.0.0.0", "--port", "8000"]