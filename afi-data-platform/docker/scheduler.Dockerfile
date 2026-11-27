# Pipelines service: runs every source on its trigger (sources.yaml) + the HTTP API on :8800.
FROM python:3.12-slim
RUN echo 'Acquire::Check-Valid-Until "false";' > /etc/apt/apt.conf.d/99no-check \
    && echo 'Acquire::Check-Date "false";' >> /etc/apt/apt.conf.d/99no-check \
    && apt-get -o Acquire::Check-Valid-Until=false -o Acquire::Check-Date=false update \
    && apt-get install -y --no-install-recommends tesseract-ocr tesseract-ocr-fra tesseract-ocr-ara \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
ENV PYTHONUNBUFFERED=1 TZ=Africa/Tunis
CMD ["python", "-m", "pipelines.cli", "serve"]
