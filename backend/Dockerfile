# =============================================================================
# ureka Backend — Dockerfile
# =============================================================================
# Development:
#   docker compose up backend
# Production:
#   TODO: Phase 9 — multi-stage build with gunicorn + uvicorn workers
# =============================================================================

FROM python:3.11-slim AS dev

WORKDIR /app

# Ensure app module is importable
ENV PYTHONPATH=/app

# System dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Python dependencies (use Tsinghua mirror for faster installs in China)
COPY requirements.txt .
RUN pip install --no-cache-dir -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt

# Application code (mounted as volume during development)
COPY . .

# Make entrypoint executable
RUN chmod +x entrypoint.sh

EXPOSE 8000

ENTRYPOINT ["./entrypoint.sh"]
