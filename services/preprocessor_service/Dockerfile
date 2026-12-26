FROM python:3.13-slim

WORKDIR /app

COPY services/preprocessor_service/requirements.txt /app/requirements.txt

RUN pip install --no-cache-dir -r /app/requirements.txt

COPY services/preprocessor_service /app/services/preprocessor_service

EXPOSE 8001

CMD ["uvicorn", "services.preprocessor_service.main:app", "--host", "0.0.0.0", "--port", "8001"]