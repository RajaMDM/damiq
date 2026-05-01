# DAMIQ — Dockerfile
# Image: python:3.12-slim, with all DAMIQ runtime dependencies preinstalled.
#
# Build:
#   docker build -f runtimes/docker/Dockerfile -t damiq:latest .
# Run end-to-end demo:
#   docker run --rm damiq:latest python -m runtimes.cli.damiq run --domain asset
# Run REST API:
#   docker run --rm -p 8080:8080 damiq:latest \
#       uvicorn runtimes.api.main:app --host 0.0.0.0 --port 8080

FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

COPY requirements.txt /app/requirements.txt
RUN pip install -r /app/requirements.txt fastapi uvicorn streamlit pandas mcp

COPY . /app/

RUN python shared/sample_data/generate_sample_data.py

CMD ["python", "-m", "runtimes.cli.damiq", "run", "--domain", "asset"]
