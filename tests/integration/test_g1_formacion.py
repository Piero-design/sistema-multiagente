"""Group 1 integration (T0 + T1 + T2 of the G1 test plan) against the RUNNING stack. Token-safe:
nothing here calls a model except the orchestrator MVP tests, which only run when LLM_MODE=mock.

Run:  pytest tests/integration/test_g1_formacion.py -q
Env:  PLATFORM_URL (default http://localhost:8080). DB checks use `docker compose exec postgres psql`
      (skipped when docker is not available from where pytest runs).
"""
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

import httpx
import pytest

BASE = os.getenv("PLATFORM_URL", "http://localhost:8080")
G1 = f"{BASE}/api/g1"
ROOT = Path(__file__).resolve().parents[2]
SEDES = ["Sede Central", "Filial Camaná", "Filial Mollendo", "Filial El Pedregal"]


# ---------------------------------------------------------------- helpers
def psql(sql: str, user: str = "", password: str = "") -> subprocess.CompletedProcess:
    if not shutil.which("docker"):
        pytest.skip("docker not available: database checks need `docker compose exec postgres psql`")
    db = os.getenv("POSTGRES_DB", "gestitel")
    env = ["-e", f"PGPASSWORD={password}"] if password else []
    cmd = ["docker", "compose", "exec", "-T", *env, "postgres", "psql", "-v", "ON_ERROR_STOP=1", "-tA",
           "-U", user or os.getenv("POSTGRES_USER", "gestitel"), "-d", db, "-c", sql]
    if user:
        cmd[cmd.index("psql") + 1:cmd.index("psql") + 1] = ["-h", "127.0.0.1"]
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=60)


def q1(sql: str) -> str:
    r = psql(sql)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


def as_g1(sql: str) -> subprocess.CompletedProcess:
    return psql(sql, user="agente_g1", password=os.getenv("AGENTE_G1_DB_PASSWORD", "agente_g1_dev_pw"))


def login(user: str, password: str) -> dict:
    r = httpx.post(f"{G1}/auth/login", json={"email": user, "password": password}, timeout=30)
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def get(path: str, h: dict | None = None, **kw) -> httpx.Response:
    return httpx.get(f"{G1}{path}", headers=h or {}, timeout=kw.pop("timeout", 120), **kw)


def post(path: str, h: dict | None = None, **kw) -> httpx.Response:
    return httpx.post(f"{G1}{path}", headers=h or {}, timeout=kw.pop("timeout", 120), **kw)


def orchestrator_counts() -> tuple:
    return tuple(int(q1(f"SELECT count(*) FROM {t}")) for t in (
        "orchestrator.execution", "orchestrator.event", "orchestrator.flow_run", "demo.core_securitylog"))


@pytest.fixture(scope="module")
def system():
    return httpx.get(f"{BASE}/api/system", timeout=60).json()


@pytest.fixture(scope="module")
def admin():
    return login("admin", "admin")


@pytest.fixture(scope="module")
def before_counts():
    """Snapshot taken before any /api/g1/* call of this module (ORQ-01)."""
    return orchestrator_counts()


# ================================================================ T0 — database, roles, RAG
def test_db01_schema_has_the_17_agent_tables_plus_demo_link_and_rag(before_counts):
    # 17 tablas del agente + demo_vinculo (migración 005: ids de texto del agente <-> ids de demo)
    assert int(q1("SELECT count(*) FROM information_schema.tables WHERE table_schema='formacion_g1' "
                  "AND table_type='BASE TABLE'")) == 19      # 17 + demo_vinculo (005) + rag_fragmentos (006)
    assert q1("SELECT to_regclass('formacion_g1.demo_vinculo') IS NOT NULL") == "t"
    assert q1("SELECT tableowner FROM pg_tables WHERE schemaname='formacion_g1' AND tablename='usuarios'") == "agente_g1"


def test_db01_professor_dump_untouched():
    tables = q1("SELECT string_agg(tablename, ',') FROM pg_tables WHERE schemaname='demo'").split(",")
    assert not [t for t in tables if "g1" in t or "formacion" in t]
    git = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", "database/gestitel_base_de_datos.sql"], cwd=ROOT)
    assert git.returncode == 0


@pytest.mark.parametrize("sql,allowed", [
    ("SELECT password FROM demo.auth_user LIMIT 1", False),            # nunca la contraseña
    ("SELECT email, first_name FROM demo.auth_user LIMIT 1", True),     # nombre y correo para citar (Demo 2)
    ("INSERT INTO demo.core_training (id) VALUES (5)", False),          # demo solo vía funciones de publicación
    ("SELECT formacion_g1.g1_pub_usuario('admin')", False),             # funciones internas: no invocables
    ("SELECT formacion_g1.g1_publicar_en_demo()", True),                # backfill idempotente: sí
    ("DELETE FROM demo.core_asset WHERE false", False),
    ("INSERT INTO orchestrator.execution (id, agent_id, action, status) VALUES (gen_random_uuid(),'x','x','queued')", False),
    ("SELECT count(*) FROM orchestrator.execution", False),
    ("CREATE TABLE demo.g1_intrusa (id int)", False),
    ("SELECT count(*) FROM demo.core_annexacontrol", True),
    ("SELECT count(*) FROM formacion_g1.usuarios", True),
    ("BEGIN; INSERT INTO formacion_g1.audit_log (accion, created_at) VALUES ('t0_permiso', now()::text); ROLLBACK", True),
])
def test_db02_least_privilege_of_agente_g1(sql, allowed):
    r = as_g1(sql)
    if allowed:
        assert r.returncode == 0, r.stderr
    else:
        assert r.returncode != 0 and "permission denied" in r.stderr, (r.stdout, r.stderr)


def test_db02_orchestrator_cannot_touch_formacion_g1():
    r = psql("SELECT count(*) FROM formacion_g1.usuarios", user="orchestrator_rw",
             password=os.getenv("ORCHESTRATOR_DB_PASSWORD", "orch_dev_pw"))
    assert r.returncode != 0 and "permission denied" in r.stderr


def test_db_seed_is_the_agents_own_demo_data():
    assert int(q1("SELECT count(*) FROM formacion_g1.usuarios WHERE activo = 1")) == 65
    assert q1("SELECT string_agg(DISTINCT sede, '|' ORDER BY sede) FROM formacion_g1.usuarios") == "|".join(sorted(SEDES))
    assert int(q1("SELECT count(*) FROM formacion_g1.evaluaciones_control")) > 0   # AI diagnoses pre-cached
    assert q1("SELECT string_agg(DISTINCT periodo_anio::text, ',' ORDER BY periodo_anio::text) "
              "FROM formacion_g1.formacion_usuario") == "2024,2025,2026"


def _g1_gateway_requests() -> int:
    return httpx.get(f"{BASE}/api/system", timeout=60).json()["llm"]["teams"]["g1"]["requests"]


def test_rag01_rag_lives_in_postgres_ingested_locally_without_tokens():
    h = get("/health").json()
    assert h["db_engine"] == "postgres"
    assert h["rag"]["motor"] == "postgresql"
    assert h["rag"]["normas_iso"] > 0 and h["rag"]["politicas_negocio"] > 0
    # Los fragmentos están en formacion_g1.rag_fragmentos (dueño agente_g1), con embeddings de 384 dimensiones.
    assert q1("SELECT tableowner FROM pg_tables WHERE schemaname='formacion_g1' AND tablename='rag_fragmentos'") == "agente_g1"
    assert int(q1("SELECT count(*) FROM formacion_g1.rag_fragmentos")) == h["rag"]["normas_iso"] + h["rag"]["politicas_negocio"]
    assert int(q1("SELECT count(*) FROM formacion_g1.rag_fragmentos WHERE array_length(embedding, 1) <> 384")) == 0
    before = _g1_gateway_requests()
    r = subprocess.run(["docker", "compose", "exec", "-T", "agent-g1", "python", "-c",
                        "from rag import buscar_normativa_iso as b; r = b('Ley 29733 datos personales', 3); "
                        "print(len(r), max(x.get('score', 0) for x in r))"],
                       cwd=ROOT, capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr
    n, best = r.stdout.split()[-2:]
    assert int(n) == 3 and float(best) > 0
    assert _g1_gateway_requests() == before                     # local ONNX embeddings: 0 calls to the gateway


# ================================================================ T1 — G1 features through /api/g1/*
@pytest.mark.parametrize("user,password,rol", [
    ("admin", "admin", "admin"), ("juan.perez", "juan123", "docente"), ("carlos.ruiz", "carlos123", "administrativo"),
])
def test_f01_login_and_me(user, password, rol, before_counts):
    h = login(user, password)
    me = get("/auth/me", h).json()
    assert me["rol"] == rol


def test_f01_rbac():
    docente = login("juan.perez", "juan123")
    assert get("/admin/correos", docente).status_code == 403
    form_id = get("/formularios", login("admin", "admin")).json()["formularios"][0]["id"]
    assert get(f"/formularios/{form_id}/resultados", docente).status_code == 403
    assert get("/admin/correos", login("admin", "admin")).status_code == 200
    assert get("/auth/me").status_code in (401, 403)


def test_f01_all_five_roles_exist():
    roles = q1("SELECT string_agg(DISTINCT rol, ',' ORDER BY rol) FROM formacion_g1.usuarios")
    assert roles == "admin,administrativo,auditor,docente,jefe"


def test_f02_dashboard_estado(admin):
    d = get("/dashboard/estado?anio=2026", admin).json()
    for k in ("cumplimiento_pct", "formaciones_pendientes", "formaciones_vencidas", "certificados_vigentes"):
        assert k in d
    assert d["admin_metrics"]["total_usuarios"] == 65


@pytest.mark.parametrize("anio", [2024, 2025, 2026])
def test_f03_gap_matrix_history_uses_cached_diagnosis(admin, anio):
    d = get(f"/dashboard/brechas?anio={anio}", admin).json()
    assert d.get("origen") == "cache_documentado", d.get("origen")
    assert 0 <= d["kpis"]["cumplimiento_global_pct"] <= 100
    if anio < 2026:
        assert d.get("plan_cierre_brechas") in ([], None)


@pytest.mark.parametrize("sede", SEDES)
def test_f04_filter_by_campus(admin, sede):
    r = get("/dashboard/brechas", admin, params={"sede": sede, "anio": 2026})
    assert r.status_code == 200 and "kpis" in r.json()


def test_f04_comparative(admin):
    r = get("/dashboard/comparativa", admin)
    assert r.status_code == 200 and r.json()


def test_f05_heatmap(admin):
    d = get("/dashboard/heatmap", admin).json()
    assert len(d.get("ejes") or d.get("ejes_tematicos") or d.get("matriz", [])) >= 6 or "kpis" in d
    assert "kpis" in d
    assert get("/dashboard/heatmap", admin, params={"facultad": "Ingeniería"}).status_code == 200


def test_f06_radar(admin):
    d = get("/dashboard/radar", admin).json()
    # The 75–99 / 60–95 bands of the fresh seed are enforced by seed_data._validate() at bootstrap; F-07/F-11
    # of earlier runs legitimately raise coverage, so the live check is that both KPIs stay valid percentages.
    assert 0 < d["kpis"]["cobertura_global_pct"] <= 100
    assert 0 < d["kpis"]["eficacia_global_pct"] <= 100
    assert get("/dashboard/radar", admin, params={"estamento": "docente"}).status_code == 200


def _pending_invitation(admin):
    for f in get("/formularios", admin).json()["formularios"]:
        if f.get("periodo_anio") != 2026 or not any(q.get("respuesta_correcta") for q in f.get("preguntas", [])):
            continue
        res = get(f"/formularios/{f['id']}/resultados", admin).json()
        for inv in res.get("invitados", []):
            if inv["estado"] == "pendiente":
                return f, inv, res
    pytest.skip("no pending nominal invitation left in the seed")


def test_f07_nominal_evaluation_with_token_and_certificate(admin):
    f, inv, _ = _pending_invitation(admin)
    token = re.search(r"token=([^&]+)", inv["enlace_personal"]).group(1)
    assert "/g1-app/evaluacion/" in inv["enlace_personal"]          # H5: link points to the platform port
    served = get(f"/formularios/responder/{f['id']}", params={"token": token}).json()
    qs = served.get("preguntas") or served.get("formulario", {}).get("preguntas", [])
    assert qs and all("respuesta_correcta" not in q for q in qs)       # answers are never served
    answers = {}
    for idx, q in enumerate(f["preguntas"]):
        qid = q.get("id") or f"p{idx + 1}"
        if q.get("tipo", "opcion_multiple") == "opcion_multiple" and q.get("respuesta_correcta"):
            answers[qid] = q["respuesta_correcta"]
        elif q.get("tipo") == "escala":
            answers[qid] = 5
    ev_before = int(q1("SELECT count(*) FROM formacion_g1.evidencias"))
    r = post(f"/formularios/responder/{f['id']}", json={"token": token, "respuestas": answers}).json()
    assert r.get("status") in ("success", "submitted", "ok"), r
    resultado = r.get("resultado", r)
    assert resultado.get("aprobado") in (True, 1)
    assert q1(f"SELECT estado FROM formacion_g1.invitaciones_formulario WHERE token_acceso = '{token}'") == "respondido"
    assert int(q1("SELECT count(*) FROM formacion_g1.evidencias")) > ev_before
    again = post(f"/formularios/responder/{f['id']}", json={"token": token, "respuestas": answers}).json()
    assert again["status"] == "already_submitted"


def test_f08_results_and_adaptive_reinforcement(admin):
    for f in get("/formularios", admin).json()["formularios"]:
        res = get(f"/formularios/{f['id']}/resultados", admin).json()
        failed = [x for x in res.get("respuestas", []) if not x["aprobado"]]
        if failed:
            r = post(f"/formularios/{f['id']}/nivelacion/{failed[0]['user_id']}", admin)
            assert r.status_code == 200, r.text
            body = r.text
            assert "/g1-app/evaluacion/" in body or "/evaluacion/" in body
            return
    pytest.skip("no failed respondent in the seed")


def test_f09_calendar_ics_and_attendance(admin):
    d = get("/eventos/calendario", admin).json()
    eventos = d.get("eventos", d if isinstance(d, list) else [])
    assert eventos
    ev = eventos[0]
    ics = get(f"/eventos/calendario/{ev['id']}/ics", admin)
    assert ics.status_code == 200 and ics.headers["content-type"].startswith("text/calendar")
    assert ics.text.startswith("BEGIN:VCALENDAR")
    a = post(f"/eventos/calendario/{ev['id']}/asistencia", admin, json={"estado": "asistio"})
    assert a.status_code in (200, 403, 404), a.text     # admin may not be a convoked attendee


@pytest.mark.parametrize("path,magic", [
    ("/exportar/plan-capacitacion", b"PK"), ("/exportar/muestra-registro", b"PK"), ("/exportar/brechas", b"%PDF-"),
])
def test_f10_exports(admin, path, magic):
    r = get(path, admin)
    assert r.status_code == 200, r.text[:300]
    assert r.content.startswith(magic) and len(r.content) > 1000
    assert "attachment" in r.headers.get("content-disposition", "") or r.headers.get("content-disposition")
    assert "Content-Disposition" in r.headers.get("access-control-expose-headers", "")


def test_f11_pims_integration_json(admin):
    ind = get("/integracion/indicadores", admin)
    soa = get("/integracion/soa/a3-17", admin)
    assert ind.status_code == 200 and soa.status_code == 200
    assert ind.json().get("contiene_pii") is False


def test_f11_f12_campaign_dispatch_is_safe_mode(admin):
    evento = {"trace_id": "t1_g1_safe_mode", "origen_agente": "G8_incidentes_brechas",
              "datos": {"referencia_id": "INC-T1-001", "lecciones_aprendidas":
                        "Phishing con enlace falso de actualización de credenciales; faltó reporte inmediato."}}
    r = post("/integracion/evento-pims", admin, json=evento, timeout=300)
    assert r.status_code == 200, r.text
    camp = get("/integracion/campanas", admin).json()
    items = camp.get("campanas", camp if isinstance(camp, list) else [])
    pend = [c for c in items if c.get("estado") == "pendiente_despacho"]
    if not pend:
        pytest.skip("no campaign pending dispatch")
    mails_before = int(q1("SELECT count(*) FROM formacion_g1.correos_enviados"))
    d = post(f"/integracion/campanas/{pend[0]['id']}/despachar", admin, timeout=300)
    assert d.status_code == 200, d.text
    assert int(q1("SELECT count(*) FROM formacion_g1.correos_enviados")) > mails_before
    logs = subprocess.run(["docker", "compose", "logs", "--since", "5m", "agent-g1"], cwd=ROOT,
                          capture_output=True, text=True).stdout
    assert "[SMTP REAL] Correo" not in logs and "[Resend API] Correo entregado" not in logs
    assert "SAFE MODE" in logs


def test_f12_mail_audit_has_hashes(admin):
    rows = get("/admin/correos", admin).json()
    assert rows and all(len(r["hash_sha256"]) == 64 for r in rows)


def test_orq01_g1_ui_never_writes_orchestrator(before_counts):
    """Runs after every /api/g1/* test above: no orchestrator execution/event/flow, no securitylog row."""
    assert orchestrator_counts() == before_counts


# ================================================================ T2 — orchestration MVP unchanged
def test_orq02_mvp_capabilities_only_chat():
    a = httpx.get(f"{BASE}/api/agents/formacion", timeout=30).json()
    assert [c["action"] for c in a["capabilities"]] == ["chat"]
    for forbidden in ("approve", "enviar_correo_masivo"):
        r = httpx.post(f"{BASE}/api/agents/formacion/execute", json={"action": forbidden, "input": {}}, timeout=30)
        assert r.status_code == 422


def test_orq02_mvp_files_untouched():
    r = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", "backend/adapters/agents.py", "backend/orchestrator/",
                        "frontend/services/agents-config.js", "database/gestitel_base_de_datos.sql"], cwd=ROOT)
    assert r.returncode == 0


def _run(agent, action, payload, wait=300):
    r = httpx.post(f"{BASE}/api/agents/{agent}/execute", json={"action": action, "input": payload}, timeout=30)
    assert r.status_code == 202, r.text
    eid = r.json()["execution_id"]
    end = time.time() + wait
    while time.time() < end:
        e = httpx.get(f"{BASE}/api/executions/{eid}", timeout=30).json()
        if e["status"] in ("succeeded", "failed"):
            return eid, e
        time.sleep(2)
    raise TimeoutError(eid)


def test_orq03_mvp_chat_through_orchestrator(system):
    if system["llm"]["mode"] != "mock":
        pytest.skip("token-safe: only with LLM_MODE=mock (cloud smoke test is LLM-01, run once by hand)")
    sec_before = int(q1("SELECT count(*) FROM demo.core_securitylog"))
    eid, e = _run("formacion", "chat", {"mensaje": "¿Qué es el control A.3.17 de ISO 27701?"})
    assert e["status"] == "succeeded", e
    assert (e["result"]["output"]["text"] or "").strip()
    assert int(q1(f"SELECT count(*) FROM orchestrator.execution WHERE id = '{eid}'")) == 1
    assert int(q1("SELECT count(*) FROM demo.core_securitylog")) == sec_before + 1
    detail = q1("SELECT detail::text FROM demo.core_securitylog ORDER BY id DESC LIMIT 1")
    assert "A.3.17" not in detail                                     # metadata only, never the prompt


def test_orq05_g1_down_is_isolated():
    if os.getenv("G1_TEST_STOP_AGENT") != "1":
        pytest.skip("set G1_TEST_STOP_AGENT=1 to stop/start agent-g1 during the run")
    subprocess.run(["docker", "compose", "stop", "agent-g1"], cwd=ROOT, check=True, capture_output=True)
    try:
        agents = {a["id"]: a for a in httpx.get(f"{BASE}/api/agents", timeout=60).json()}
        assert agents["formacion"]["status"] == "caido" and agents["formacion"]["reason"]
        assert httpx.get(f"{BASE}/api/health", timeout=30).json()["ok"] is True
        assert httpx.get(f"{G1}/health", timeout=30).status_code == 502
    finally:
        subprocess.run(["docker", "compose", "start", "agent-g1"], cwd=ROOT, check=True, capture_output=True)


# ---- Training & Awareness en el PostgreSQL compartido (issue #10, migración 005) ----
G1_RANGE_USERS = "id BETWEEN 1001 AND 1999"
G1_RANGE_BIG = "id BETWEEN 1000001 AND 1999999"


def test_demo01_training_history_is_in_the_shared_schema():
    assert q1(f"SELECT count(*) FROM demo.auth_user WHERE {G1_RANGE_USERS}") == q1("SELECT count(*) FROM formacion_g1.usuarios")
    assert q1(f"SELECT count(*) FROM demo.core_userprofile WHERE {G1_RANGE_USERS}") == q1("SELECT count(*) FROM formacion_g1.usuarios")
    assert q1("SELECT string_agg(DISTINCT split_part(training_code, '-', 3), ',' ORDER BY split_part(training_code, '-', 3)) "
              "FROM demo.core_training WHERE training_code LIKE 'G1-%'") == "2024,2025,2026"
    assert int(q1(f"SELECT count(*) FROM demo.core_trainingassignment WHERE {G1_RANGE_BIG} AND is_mandatory")) ==         int(q1("SELECT count(*) FROM formacion_g1.formacion_usuario"))
    assert int(q1(f"SELECT count(*) FROM demo.core_trainingexamattempt WHERE {G1_RANGE_BIG}")) > 200
    # nada del Grupo 1 fuera de su rango
    assert q1("SELECT count(*) FROM demo.auth_user WHERE username LIKE 'g1.%' AND NOT (id BETWEEN 1001 AND 1999)") == "0"


def test_demo02_pre_post_and_docentes_vs_cas_answerable_from_demo_alone():
    """La pregunta de la Demo 1, respondida SOLO con tablas de demo (sin el agente)."""
    rows = q1("""
        SELECT string_agg(format('%s:%s:%s', anio, grupo, round(avg_post - avg_pre, 1)), ' ' ORDER BY anio, grupo) FROM (
          SELECT split_part(t.training_code, '-', 3) AS anio,
                 CASE WHEN p.position ILIKE 'Docente%' THEN 'docente' ELSE 'adm_cas' END AS grupo,
                 avg(x.score) FILTER (WHERE x.answers->>'fase' = 'post') AS avg_post,
                 avg(x.score) FILTER (WHERE x.answers->>'fase' = 'pre') AS avg_pre
            FROM demo.core_trainingexamattempt x
            JOIN demo.core_trainingassignment a ON a.id = x.assignment_id
            JOIN demo.core_training t ON t.id = a.training_id
            JOIN demo.core_userprofile p ON p.user_id = a.user_id
           WHERE t.training_code LIKE 'G1-%'
           GROUP BY 1, 2) s
         WHERE avg_post IS NOT NULL AND avg_pre IS NOT NULL""")
    assert rows and all(float(r.split(":")[2]) > 0 for r in rows.split()), rows   # la capacitación mejora la nota


def test_demo03_views_reproduce_the_agent_tables_row_for_row():
    for tabla, cols in {
        "usuarios": "id, nombre, email, rol, facultad, sede, modalidad_contrato, activo",
        "formacion_usuario": "id, user_id, formacion_id, estado, periodo_anio, fecha_vencimiento",
        "respuestas_formulario": "id, user_id, form_id, puntaje_obtenido, aprobado, periodo_anio, hash_sha256",
    }.items():
        diff = q1(f"SELECT count(*) FROM ((SELECT {cols} FROM formacion_g1.{tabla} EXCEPT SELECT {cols} FROM formacion_g1.v_demo_{tabla}) "
                  f"UNION ALL (SELECT {cols} FROM formacion_g1.v_demo_{tabla} EXCEPT SELECT {cols} FROM formacion_g1.{tabla})) d")
        assert diff == "0", tabla


def test_demo04_backfill_is_idempotent():
    before = q1("SELECT count(*) FROM demo.core_trainingassignment")
    as_g1("SELECT formacion_g1.g1_publicar_en_demo()")
    as_g1("SELECT formacion_g1.g1_publicar_en_demo()")
    assert q1("SELECT count(*) FROM demo.core_trainingassignment") == before


def test_demo05_agent_reads_demo_for_both_demos():
    code = ("import json, mcp_server as m; f=lambda t: getattr(t,'fn',t); "
            "a=f(m.consultar_comparativa_pims)(anio=2026); b=f(m.segmentar_responsables_estatus)(anio=2026); "
            "print(json.dumps([a['fuente_bd'], b['fuente_bd'], [e['anio'] for e in a['evolucion_2024_2026']], b['conteos']]))")
    r = subprocess.run(["docker", "compose", "exec", "-T", "-w", "/app/backend", "agent-g1", "python", "-c", code],
                       cwd=ROOT, capture_output=True, text=True, timeout=180)
    assert r.returncode == 0, r.stderr
    fa, fb, anios, conteos = __import__("json").loads(r.stdout.strip().splitlines()[-1])
    assert fa == fb == "postgresql_compartido_demo.core_training"
    assert anios == [2024, 2025, 2026]
    assert set(conteos) == {"desaprobados_inasistentes", "en_progreso", "al_dia"} and all(v > 0 for v in conteos.values())
