FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1     PYTHONUNBUFFERED=1     PIP_NO_CACHE_DIR=1     BIND=0.0.0.0     PORT=8000     SQLITE=/app/data/ansiaudit.db

RUN apt-get update && apt-get install -y --no-install-recommends     nmap git ca-certificates build-essential     && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt ./
RUN pip install --upgrade pip && pip install -r requirements.txt

COPY app ./app
RUN mkdir -p /app/data /app/logs /app/content

EXPOSE 8000
CMD ["python", "-c", "from app.app import create_app; create_app()"]
