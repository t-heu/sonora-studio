FROM python:3.12-slim-bookworm

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=10000

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg fonts-dejavu-core ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY . .
RUN useradd --create-home --uid 10001 sonora \
    && mkdir -p /app/media && chown -R sonora:sonora /app
USER sonora

EXPOSE 10000

# Use the existing HTTP handler without changing local server.py startup.
CMD ["python", "-c", "import os; from server import ThreadingHTTPServer, Handler; port=int(os.environ.get('PORT', '10000')); print(f'Sonora Studio listening on 0.0.0.0:{port}', flush=True); ThreadingHTTPServer(('0.0.0.0', port), Handler).serve_forever()"]
