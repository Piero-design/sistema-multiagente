FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends build-essential && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY backend/requirements.txt backend/requirements.txt
# Windows-only wheels are dropped; psycopg + pool are the PostgreSQL driver for DB_ENGINE=postgres.
RUN grep -viE "^(pywin32|pywin32-ctypes|pyreadline3|win32)" backend/requirements.txt > /tmp/req.txt \
 && pip install --no-cache-dir -r /tmp/req.txt "psycopg[binary]>=3.2" "psycopg-pool>=3.2"
# ChromaDB's default embedding model (ONNX all-MiniLM-L6-v2, ~80 MB) is downloaded at build time,
# so the container starts without internet and the RAG never calls the LLM gateway (0 tokens).
RUN python -c "from chromadb.utils import embedding_functions as ef; ef.DefaultEmbeddingFunction()(['warmup'])"
COPY . .
# Boundary wrapper (not part of the agent): idempotent bootstrap before uvicorn.
COPY --from=wrap g1_bootstrap.py /opt/g1_bootstrap.py
COPY --from=wrap g1_entrypoint.sh /opt/g1_entrypoint.sh
RUN chmod +x /opt/g1_entrypoint.sh
WORKDIR /app/backend
EXPOSE 8000
ENTRYPOINT ["/opt/g1_entrypoint.sh"]
