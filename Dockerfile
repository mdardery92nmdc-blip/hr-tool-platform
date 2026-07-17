FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    TEMP_DIR=/tmp/hr_tool_uploads

# OCR runtime dependencies:
# - tesseract-ocr: OCR engine used by pytesseract
# - poppler-utils: PDF rendering used by pdf2image
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       tesseract-ocr \
       poppler-utils \
       libgomp1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt ./
RUN python -m pip install --upgrade pip \
    && python -m pip install -r requirements.txt

COPY . .
RUN mkdir -p /tmp/hr_tool_uploads \
    && useradd --create-home --uid 10001 appuser \
    && chown -R appuser:appuser /app /tmp/hr_tool_uploads

USER appuser

EXPOSE 10000

CMD ["sh", "-c", "python -m uvicorn main:app --host 0.0.0.0 --port ${PORT:-10000} --proxy-headers --forwarded-allow-ips='*'"]
