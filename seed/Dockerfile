FROM python:3.12-slim
WORKDIR /app
COPY seed/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt
COPY seed/load_all.py /app/load_all.py
COPY seed/db.py /app/db.py
COPY shared /app/shared
COPY seed/data /data
ENV PYTHONUNBUFFERED=1
CMD ["python", "load_all.py"]
