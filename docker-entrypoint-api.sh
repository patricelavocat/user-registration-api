#!/bin/sh
set -e

# Run migrations first


# Start the FastAPI app with uvicorn
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
