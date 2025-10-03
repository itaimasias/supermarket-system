FROM python:3.12-slim
WORKDIR /app
COPY migrations/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt
COPY migrations/alembic /app/migrations/alembic
COPY migrations/alembic.ini /app/migrations/alembic.ini
COPY shared /app/shared
ENV PYTHONUNBUFFERED=1
CMD ["alembic", "-c", "/app/migrations/alembic.ini", "upgrade", "head"]
