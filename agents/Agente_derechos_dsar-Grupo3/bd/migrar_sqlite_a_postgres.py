"""Copia los datos del SQLite del agente al esquema dsar_g3 de PostgreSQL (una sola vez, idempotente).

Uso (dentro del contenedor del agente, con DSAR_PG_RW_DSN definido):
    python bd/migrar_sqlite_a_postgres.py /data/dsar.sqlite3
No borra nada del SQLite. Las filas que ya existen en PostgreSQL se omiten.
"""

from __future__ import annotations

import os
import sqlite3
import sys

import psycopg

from dsar.storage.postgres import PgRepository

TABLES = ["cases", "decisions", "handoffs", "llm_calls", "inbound_messages", "outbox", "dpo_alerts", "reminders"]
KEYS = {"cases": "case_id"}


def main(path: str) -> dict[str, int]:
    dsn = os.environ["DSAR_PG_RW_DSN"]
    PgRepository(dsn).list_cases()  # crea las tablas si faltan
    src = sqlite3.connect(path)
    src.row_factory = sqlite3.Row
    copied: dict[str, int] = {}
    with psycopg.connect(dsn) as pg:
        pg.execute("SET search_path TO dsar_g3")
        for table in TABLES:
            try:
                rows = src.execute(f"SELECT * FROM {table}").fetchall()
            except sqlite3.OperationalError:
                continue
            n = 0
            for row in rows:
                cols = list(row.keys())
                sql = (f"INSERT INTO {table} ({', '.join(cols)}) OVERRIDING SYSTEM VALUE "
                       f"VALUES ({', '.join(['%s'] * len(cols))}) ON CONFLICT DO NOTHING")
                n += pg.execute(sql, tuple(row)).rowcount
            if table not in KEYS and rows:
                pg.execute(f"SELECT setval(pg_get_serial_sequence('{table}', 'id'), (SELECT MAX(id) FROM {table}))")
            copied[table] = n
    return copied


if __name__ == "__main__":
    print(main(sys.argv[1] if len(sys.argv) > 1 else "/data/dsar.sqlite3"))
