FROM python:3.13-slim

WORKDIR /app

COPY services/collector_service/requirements.txt /app/requirements.txt

RUN pip install --no-cache-dir -r /app/requirements.txt

COPY services/collector_service /app/services/collector_service

COPY data/processed/dataset_ml_v1.csv /app/data/processed/dataset_ml_v1.csv

EXPOSE 8003

CMD ["uvicorn", "services.collector_service.main:app", "--host", "0.0.0.0", "--port", "8003"]