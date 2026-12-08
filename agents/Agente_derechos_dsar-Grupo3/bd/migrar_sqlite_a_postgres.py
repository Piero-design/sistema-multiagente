"""Copia los datos del SQLite del agente al esquema dsar_g3 de PostgreSQL (una sola vez, idempotente).

Uso (dentro del contenedor del agente, con DSAR_PG_RW_DSN definido):
    python bd/migrar_sqlite_a_postgres.py /data/dsar.sqlite3
No borra nada del SQLite. Si dsar_g3 ya tiene datos, se detiene sin copiar nada: los ids del SQLite chocarían con
los existentes y esas filas se perderían en silencio. Volver a correrlo sobre una migración ya hecha con los mismos
datos no copia nada (usa --force para permitirlo cuando el destino contiene exactamente lo migrado antes).
"""

from __future__ import annotations

import argparse
import os
import sqlite3
import sys

import psycopg

from dsar.storage.postgres import PgRepository

TABLES = ["cases", "decisions", "handoffs", "llm_calls", "inbound_messages", "outbox", "dpo_alerts", "reminders", "exports"]
KEYS = {"cases": "case_id"}


class DestinoConDatos(RuntimeError):
    """dsar_g3 ya tiene filas: copiar encima podría perder datos del SQLite sin avisar."""


def _con_datos(pg: psycopg.Connection) -> dict[str, int]:
    llenas = {}
    for table in TABLES:
        n = pg.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
        if n:
            llenas[table] = n
    return llenas


def main(path: str, force: bool = False, dsn: str | None = None, schema: str = "dsar_g3") -> dict[str, int]:
    if not os.path.isfile(path):
        raise FileNotFoundError(f"No existe el SQLite {path}")
    dsn = dsn or os.environ["DSAR_PG_RW_DSN"]
    PgRepository(dsn, schema).list_cases()  # crea las tablas si faltan
    src = sqlite3.connect(path)
    src.row_factory = sqlite3.Row
    copied: dict[str, int] = {}
    with psycopg.connect(dsn) as pg:
        pg.execute(f"SET search_path TO {schema}")
        llenas = _con_datos(pg)
        if llenas and not force:
            raise DestinoConDatos(
                f"El esquema {schema} ya tiene datos ({llenas}). No se copió nada. Usa una base vacía o --force "
                "si sabes que solo contiene esta misma migración.")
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
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("sqlite", nargs="?", default="/data/dsar.sqlite3")
    parser.add_argument("--force", action="store_true", help="copiar aunque dsar_g3 ya tenga datos")
    args = parser.parse_args()
    try:
        print(main(args.sqlite, args.force))
    except (DestinoConDatos, FileNotFoundError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(2)
