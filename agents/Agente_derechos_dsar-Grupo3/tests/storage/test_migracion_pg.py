"""bd/migrar_sqlite_a_postgres.py contra PostgreSQL real (se omite sin DSAR_TEST_PG_DSN)."""

from __future__ import annotations

import importlib.util
import os
import uuid

import pytest

from support import BACKEND_ROOT

DSN = os.environ.get("DSAR_TEST_PG_DSN")
pytestmark = pytest.mark.skipif(not DSN, reason="requiere DSAR_TEST_PG_DSN (PostgreSQL real)")


def _modulo():
    spec = importlib.util.spec_from_file_location("migrar", BACKEND_ROOT / "bd" / "migrar_sqlite_a_postgres.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def esquema():
    import psycopg

    nombre = "t_mig_" + uuid.uuid4().hex[:10]
    with psycopg.connect(DSN, autocommit=True) as conn:
        conn.execute(f"CREATE SCHEMA {nombre}")
    yield nombre
    with psycopg.connect(DSN, autocommit=True) as conn:
        conn.execute(f"DROP SCHEMA IF EXISTS {nombre} CASCADE")


@pytest.fixture
def sqlite_con_datos(tmp_path):
    from dsar.storage.sqlite import SqliteRepository

    repo = SqliteRepository(tmp_path / "dsar.sqlite3")
    repo.add_alert({"signature": "s1", "day": "2026-12-07", "overdue": 1, "due_soon": 0, "on_time": 0,
                    "detail": {"Soporte TI": {"atrasado": ["G3-ARCO-2026-0188"]}}})
    for sit in ("atrasado", "por_vencer"):
        repo.add_reminder({"responsible": "Soporte TI", "situation": sit, "to_address": "soporte.ti@example.test",
                           "subject": sit, "body": "cuerpo", "cases": ["G3-ARCO-2026-0188"]})
    return tmp_path / "dsar.sqlite3"


def test_copia_en_esquema_vacio_y_las_secuencias_siguen(esquema, sqlite_con_datos):
    from dsar.storage.postgres import PgRepository

    copiado = _modulo().main(str(sqlite_con_datos), dsn=DSN, schema=esquema)
    assert copiado["dpo_alerts"] == 1 and copiado["reminders"] == 2
    repo = PgRepository(DSN, esquema)
    assert [r["situation"] for r in repo.list_reminders()] == ["por_vencer", "atrasado"]
    # el siguiente id lo da la secuencia, ya ajustada al mayor id copiado
    assert repo.add_reminder({"responsible": "X", "situation": "al_dia", "to_address": "x@example.test",
                              "subject": "s", "body": "b", "cases": []}) == 3


def test_se_niega_si_el_destino_ya_tiene_datos(esquema, sqlite_con_datos):
    from dsar.storage.postgres import PgRepository

    mod = _modulo()
    PgRepository(DSN, esquema).add_alert({"signature": "otra", "day": "2026-12-01", "overdue": 0, "due_soon": 0,
                                          "on_time": 0, "detail": {}})
    with pytest.raises(mod.DestinoConDatos, match="dpo_alerts"):
        mod.main(str(sqlite_con_datos), dsn=DSN, schema=esquema)
    assert PgRepository(DSN, esquema).list_reminders() == []   # no copió nada
    # con --force copia lo que no choca (la alerta id 1 ya existe y se omite)
    assert mod.main(str(sqlite_con_datos), force=True, dsn=DSN, schema=esquema) == {
        "cases": 0, "decisions": 0, "handoffs": 0, "llm_calls": 0, "inbound_messages": 0, "outbox": 0,
        "dpo_alerts": 0, "reminders": 2, "exports": 0}
