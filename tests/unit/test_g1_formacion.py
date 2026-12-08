"""Group 1 integration pieces that need no running stack: schema copy, SQL translation, isolated proxy.
No model, network or database is used (the proxy is pointed at a closed local port)."""
import importlib.util
import os
import sys
import tempfile
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
G1_BACKEND = ROOT / "agents/Agente_formacion_conciencia-Grupo1/backend"


def _load_g1_db():
    """Import the agent's db.py in isolation (its config.py creates data folders: point them to a temp dir)."""
    tmp = tempfile.mkdtemp(prefix="g1-unit-")
    os.environ.update({"CHROMA_PATH": tmp + "/chroma", "EVIDENCIAS_PATH": tmp + "/evid", "DB_ENGINE": "sqlite",
                       "DB_PATH": tmp + "/agente.db"})
    sys.path.insert(0, str(G1_BACKEND))
    try:
        for name in ("config", "db"):
            sys.modules.pop(name, None)
        spec = importlib.util.spec_from_file_location("g1_db_under_test", G1_BACKEND / "db.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.path.remove(str(G1_BACKEND))


g1db = _load_g1_db()


# ---------------------------------------------------------------- schema: migration 004 == agent DDL
def test_migration_004_is_an_exact_copy_of_the_agent_schema():
    agent = (G1_BACKEND / "sql/schema_postgres.sql").read_text(encoding="utf-8")
    migration = (ROOT / "database/migrations/004_g1_formacion_schema.sql").read_text(encoding="utf-8")
    body = agent[agent.index("-- 1. Usuarios"):].strip()
    assert body in migration, "004_g1_formacion_schema.sql diverged from backend/sql/schema_postgres.sql"
    assert migration.count("CREATE TABLE IF NOT EXISTS") == 17
    assert "SET ROLE agente_g1" in migration and "AUTHORIZATION agente_g1" in migration


def test_migration_never_touches_demo_or_orchestrator():
    text = (ROOT / "database/migrations/004_g1_formacion_schema.sql").read_text(encoding="utf-8")
    code = "\n".join(line.split("--", 1)[0] for line in text.splitlines()).lower()   # SQL only, no comments
    assert "demo" not in code and "orchestrator" not in code and "public" not in code.replace("from public", "")


# ---------------------------------------------------------------- SQLite -> psycopg translation
@pytest.mark.parametrize("sql,params,expected", [
    ("SELECT * FROM t WHERE a = ? AND b = ?", True, "SELECT * FROM t WHERE a = %s AND b = %s"),
    ("SELECT '?' AS q, x FROM t WHERE y = ?", True, "SELECT '?' AS q, x FROM t WHERE y = %s"),
    ("SELECT 1 FROM t WHERE id NOT LIKE 'resp_pre_%' AND f = ?", True,
     "SELECT 1 FROM t WHERE id NOT ILIKE 'resp_pre_%%' AND f = %s"),
    ("SELECT 1 FROM t WHERE email NOT LIKE '%@unsa.edu.pe'", False,
     "SELECT 1 FROM t WHERE email NOT ILIKE '%@unsa.edu.pe'"),
    ("SELECT 'it''s ?' FROM t WHERE a = ?", True, "SELECT 'it''s ?' FROM t WHERE a = %s"),
    ("SELECT 1 -- ¿qué? 50%\nFROM t WHERE a = ?", True, "SELECT 1 -- ¿qué? 50%%\nFROM t WHERE a = %s"),
    ("SELECT 1 FROM t WHERE x ILIKE ?", True, "SELECT 1 FROM t WHERE x ILIKE %s"),
    ("SELECT likes, unlike_col FROM t", False, "SELECT likes, unlike_col FROM t"),
])
def test_translate_sql(sql, params, expected):
    assert g1db.translate_sql(sql, params) == expected


def test_sqlite_engine_is_still_the_default_behaviour():
    g1db.init_schema()
    with g1db.get_db_connection() as conn:
        tables = {r["name"] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    assert len(tables - {"sqlite_sequence"}) == 17


# ---------------------------------------------------------------- isolated proxy /api/g1/*
from backend.api import formacion_ui  # noqa: E402

proxy_app = FastAPI()
proxy_app.include_router(formacion_ui.router)


@pytest.mark.parametrize("method,path", [
    ("POST", "auth/login"), ("GET", "auth/me"), ("POST", "chat"), ("POST", "chat/approve"),
    ("GET", "chat/conversaciones/abc-123"), ("GET", "dashboard/brechas"), ("POST", "dashboard/radar/diagnosticar"),
    ("GET", "formularios/responder/form_1"), ("POST", "formularios/form_1/nivelacion/juan.perez"),
    ("GET", "eventos/calendario/ev_1/ics"), ("GET", "evidencias/ev_9/descargar"),
    ("POST", "integracion/campanas/c1/despachar"), ("GET", "integracion/soa/a3-17"), ("GET", "health"),
])
def test_whitelisted_routes(method, path):
    assert formacion_ui.allowed(method, path)


@pytest.mark.parametrize("method,path", [
    ("GET", "openapi.json"), ("GET", "docs"), ("DELETE", "chat"), ("GET", "chat"),
    ("GET", "formularios/../admin/correos"), ("GET", "formularios/../../etc/passwd"),
    ("POST", "auth/me"), ("GET", "dashboard/brechas/diagnosticar"), ("GET", "evidencias/../main.py/descargar"),
])
def test_everything_else_is_refused(method, path):
    assert not formacion_ui.allowed(method, path)


def test_proxy_returns_clean_404_and_502():
    os.environ["AGENT_G1_URL"] = "http://127.0.0.1:9"        # nothing listens there
    c = TestClient(proxy_app)
    assert c.get("/api/g1/openapi.json").status_code == 404
    r = c.get("/api/g1/health")
    assert r.status_code == 502 and "G1" in r.json()["detail"]


def test_proxy_is_outside_the_orchestration_layer():
    src = Path(formacion_ui.__file__).read_text(encoding="utf-8")
    assert "backend.orchestrator" not in src and "adapters" not in src.split('"""', 2)[2]


def test_migration_006_is_an_exact_copy_of_the_agent_rag_ddl():
    agent = (G1_BACKEND / "sql/rag_postgres.sql").read_text(encoding="utf-8")
    migration = (ROOT / "database/migrations/006_g1_rag_postgres.sql").read_text(encoding="utf-8")
    ddl = agent[agent.index("CREATE TABLE"):].strip()
    assert ddl in migration, "006_g1_rag_postgres.sql diverged from backend/sql/rag_postgres.sql"
    code = " ".join(line.split("--", 1)[0] for line in migration.splitlines()).lower()
    assert "set role agente_g1" in code and "demo." not in code and "orchestrator" not in code


def test_migration_005_writes_demo_only_through_range_checked_functions():
    sql = (ROOT / "database/migrations/005_g1_training_demo.sql").read_text(encoding="utf-8")
    code = "\n".join(line.split("--", 1)[0] for line in sql.splitlines())
    assert "CREATE TABLE demo." not in code and "ALTER TABLE demo." not in code and "DELETE FROM demo." not in code
    assert "lo := 1001; hi := 1999" in code and "lo := 1000001; hi := 1999999" in code
    # agente_g1 solo puede ejecutar el backfill y el trigger, nunca las funciones de escritura fila a fila
    assert "GRANT EXECUTE ON FUNCTION formacion_g1.g1_publicar_en_demo(), formacion_g1.g1_trg_publicar() TO agente_g1" in code
    assert "GRANT INSERT" not in code.split("TO g1_publicador")[-1]
