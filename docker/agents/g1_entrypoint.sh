#!/bin/sh
# Integration wrapper for Group 1: idempotent bootstrap (wait for PostgreSQL, schema, seed if empty,
# RAG ingestion if empty), then the agent's own FastAPI app, unchanged.
set -e
cd /app/backend
python /opt/g1_bootstrap.py
exec uvicorn main:app --host 0.0.0.0 --port 8000
