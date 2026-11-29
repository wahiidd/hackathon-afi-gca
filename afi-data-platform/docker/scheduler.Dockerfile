# Pipelines service: runs every source on its trigger (sources.yaml) + the HTTP API on :8800.
FROM python:3.12-slim
# poppler-utils: pdftotext keeps Arabic ligatures right in text-layer PDFs (procurement_guides)
RUN apt-get update && apt-get install -y --no-install-recommends tesseract-ocr tesseract-ocr-fra tesseract-ocr-ara poppler-utils \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
ENV PYTHONUNBUFFERED=1 TZ=Africa/Tunis
CMD ["python", "-m", "pipelines.cli", "serve"]
