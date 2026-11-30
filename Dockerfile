FROM python:3.12-slim

WORKDIR /app
COPY api/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY api/ ./api/
COPY data/messdaten/ ./data/messdaten/

ENV DATA_PATH=/app/data/messdaten/messdaten_k300.csv \
    LAUFKARTEN_PATH=/app/data/messdaten/laufkarten_k300.csv
WORKDIR /app/api
EXPOSE 8000
# --proxy-headers: hinter dem Azure-Proxy die echte Adresse (https) erkennen
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers", "--forwarded-allow-ips", "*"]
