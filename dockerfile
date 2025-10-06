FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TF_CPP_MIN_LOG_LEVEL=2

WORKDIR /app
COPY requirements.txt /app/

# Dependencias nativas que ayudan a TF/NumPy (livianas)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgomp1 \
 && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir -r requirements.txt

# Copia el proyecto
COPY . /app

EXPOSE 8080
CMD ["bash","-lc","gunicorn -w 2 -k gthread --threads 8 -b 0.0.0.0:${PORT:-8080} app:app"]
