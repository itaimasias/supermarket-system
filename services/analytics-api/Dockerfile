FROM python:3.12-slim
WORKDIR /app
COPY services/analytics-api/app/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt
COPY services/analytics-api/app /app/app
COPY shared /app/shared
ENV PYTHONUNBUFFERED=1
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
