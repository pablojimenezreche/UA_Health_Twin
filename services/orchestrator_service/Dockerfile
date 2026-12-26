FROM python:3.13-slim

WORKDIR /app

COPY services/orchestrator_service/requirements.txt /app/requirements.txt

RUN pip install --no-cache-dir -r /app/requirements.txt

COPY services/orchestrator_service /app/services/orchestrator_service

EXPOSE 8002

CMD ["uvicorn", "services.orchestrator_service.main:app", "--host", "0.0.0.0", "--port", "8002"]