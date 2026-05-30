#!/bin/bash
# =============================================================================
# ureka Backend — Docker Entrypoint
# =============================================================================
# Runs database migrations then starts the application server.
# =============================================================================

set -e

echo "=== ureka Backend ==="
echo "Running database migrations..."
alembic upgrade head

echo "Starting uvicorn server..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
