#!/bin/sh
set -e

echo "Running database migrations..."
python -m migrations.runner

echo "Starting FastAPI application..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
