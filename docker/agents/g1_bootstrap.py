"""Integration wrapper for Group 1 (not part of the agent): idempotent start-up, run before uvicorn.

1. DB_ENGINE=postgres: wait until PostgreSQL accepts the agente_g1 login.
2. init_schema() (idempotent in both engines).
3. Seed with the agent's own init_db.py only when `usuarios` is empty (keeps data across restarts).
4. Publish the training history 2024–2026 into the shared schema demo (core_training*, migration 005):
   idempotent backfill; afterwards database triggers keep it in sync. With G1_TRAINING_SOURCE=demo the analytics
   read demo, so the start-up checks that demo reproduces the agent's own tables row for row.
5. Index knowledge_base/ into ChromaDB (local ONNX embeddings: 0 LLM tokens) only when a collection is empty.
"""
from __future__ import annotations

import os
import sys
import time

sys.path.insert(0, os.getcwd())          # /app/backend (WORKDIR)


def log(msg: str) -> None:
    print(f"[g1-bootstrap] {msg}", flush=True)


def wait_for_postgres(timeout: int = 120) -> None:
    import psycopg
    from config import PG_DB, PG_HOST, PG_PASSWORD, PG_PORT, PG_SCHEMA, PG_USER

    deadline = time.time() + timeout
    while True:
        try:
            with psycopg.connect(host=PG_HOST, port=PG_PORT, dbname=PG_DB, user=PG_USER, password=PG_PASSWORD,
                                 connect_timeout=5) as c:
                ok = c.execute("SELECT 1 FROM information_schema.schemata WHERE schema_name = %s",
                               (PG_SCHEMA,)).fetchone()
                if not ok:
                    raise RuntimeError(f"schema {PG_SCHEMA} not found (migration 004 not applied?)")
            log(f"PostgreSQL ready ({PG_USER}@{PG_HOST}/{PG_DB}, schema {PG_SCHEMA})")
            return
        except Exception as e:  # noqa: BLE001
            if time.time() > deadline:
                raise SystemExit(f"[g1-bootstrap] PostgreSQL not ready after {timeout}s: {e}")
            log(f"waiting for PostgreSQL... ({type(e).__name__}: {e})")
            time.sleep(2)


# The views read demo; the agent writes its own tables. Same rows on both sides = demo is a faithful copy.
_PARITY = {
    "usuarios": "SELECT count(*) AS n FROM usuarios",
    "formacion_usuario": "SELECT count(*) AS n FROM formacion_usuario",
    "respuestas_formulario": "SELECT count(*) AS n FROM respuestas_formulario",
}


def publish_training_to_demo() -> None:
    from config import G1_TRAINING_SOURCE
    from db import get_db_connection

    with get_db_connection() as conn:
        has_fn = conn.execute("SELECT to_regproc('formacion_g1.g1_publicar_en_demo') IS NOT NULL AS ok").fetchone()["ok"]
        if not has_fn:
            if G1_TRAINING_SOURCE == "demo":
                raise SystemExit("[g1-bootstrap] G1_TRAINING_SOURCE=demo but migration 005_g1_training_demo.sql "
                                 "is not applied (run db-init)")
            log("migration 005 not applied: training history stays only in formacion_g1")
            return
        t0 = time.time()
        res = conn.execute("SELECT formacion_g1.g1_publicar_en_demo() AS r").fetchone()["r"]
        conn.commit()
        log(f"training 2024-2026 published to demo.core_training* in {time.time() - t0:.1f}s: {res}")
        mismatch = []
        for tabla, q in _PARITY.items():
            own = conn.execute(q).fetchone()["n"]
            shared = conn.execute(q.replace(f"FROM {tabla}", f"FROM v_demo_{tabla}")).fetchone()["n"]
            if own != shared:
                mismatch.append(f"{tabla}: own={own} demo={shared}")
    if mismatch:
        msg = "demo differs from the agent's tables: " + "; ".join(mismatch)
        if G1_TRAINING_SOURCE == "demo":
            raise SystemExit(f"[g1-bootstrap] {msg}")
        log(f"WARNING: {msg}")
    else:
        log(f"demo parity OK; analytics read from: {G1_TRAINING_SOURCE}")


def main() -> None:
    from config import DB_ENGINE

    if DB_ENGINE == "postgres":
        wait_for_postgres()

    from db import get_db_connection, init_schema
    init_schema()
    with get_db_connection() as conn:
        users = conn.execute("SELECT count(*) AS n FROM usuarios").fetchone()["n"]
        dictamenes = conn.execute("SELECT count(*) AS n FROM evaluaciones_control").fetchone()["n"]
    if users == 0:
        log(f"database empty ({DB_ENGINE}): seeding with init_db.py")
        from init_db import inicializar_base_de_datos
        inicializar_base_de_datos()
    else:
        log(f"database already seeded ({users} users): seed skipped")
        if dictamenes == 0:
            log("WARNING: evaluaciones_control is empty (dashboards will need an on-demand AI diagnosis)")

    if DB_ENGINE == "postgres":
        publish_training_to_demo()

    from rag import CHROMA_DISPONIBLE, col_normas_iso, col_politicas_negocio
    log(f"RAG engine: {'chromadb' if CHROMA_DISPONIBLE else 'sqlite_fallback'}")
    if col_normas_iso.count() == 0 or col_politicas_negocio.count() == 0:
        log("RAG collections empty: running ingesta.py (local ONNX embeddings, 0 LLM tokens)")
        from ingesta import ejecutar_ingesta
        ejecutar_ingesta()
    log(f"RAG ready: normas_iso={col_normas_iso.count()} politicas_negocio={col_politicas_negocio.count()}")


if __name__ == "__main__":
    main()
