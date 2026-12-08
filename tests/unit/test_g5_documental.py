"""G5 Gestión Documental: routing, diff, schedule rules, seed coherence and adapter wiring. No DB/network/model."""
import asyncio
import importlib.util
import sys
from datetime import date
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "database" / "seeds" / "g5"))
import datos_unsa as D  # noqa: E402
import generar_seeds as G  # noqa: E402

spec = importlib.util.spec_from_file_location(
    "g5_documental", RAIZ / "agents/Agente_terceros_dpa-Grupo5/pims-gestion-documental/scripts/documental.py")
doc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(doc)


# ------------------------------------------------------------------ assistant fallback router (mock mode)
@pytest.mark.parametrize("pregunta,herramienta,arg", [
    ("¿Qué cambió en el alcance entre la versión 2.00 y la 3.10?", "comparar", {"codigo": "LIN.PS4-001", "desde": "2.00", "hasta": "3.10"}),
    ("¿A quién hay que citar mañana?", "citaciones", {}),
    ("¿Qué documentos de la filial Camaná están vencidos?", "vigencias", {"sede": "Camaná", "situacion": "vencido"}),
    ("¿Qué vence en El Pedregal?", "vigencias", {"sede": "El Pedregal"}),
    ("Muéstrame la ficha de DIR.PS5-002", "consultar", {"codigo": "DIR.PS5-002"}),
    ("¿Qué requisitos de la ISO no tienen evidencia?", "cobertura", {}),
    ("Dame la lista maestra", "lista_maestra", {}),
])
def test_router_picks_tool_and_arguments(pregunta, herramienta, arg):
    h, a = doc.enrutar(pregunta)
    assert h == herramienta
    assert {k: v for k, v in a.items() if v} == arg or all(a.get(k) == v for k, v in arg.items())


def test_router_only_returns_known_tools():
    assert all(doc.enrutar(p)[0] in doc.HERRAMIENTAS for p in ("hola", "", "¿qué vence pronto?", "evolución del alcance"))


# ------------------------------------------------------------------ comparison and dates
def test_word_diff_marks_removed_and_added():
    d = doc._palabras("conforme a ISO/IEC 27701:2019 como extensión", "conforme a ISO/IEC 27701:2025 independiente")
    assert "[-27701:2019 como extensión-]" in d and "{+27701:2025 independiente+}" in d


def test_business_days_skip_weekends():
    assert doc._dia_habil(date(2026, 12, 11)) == date(2026, 12, 14)          # viernes -> lunes
    assert doc._mas_habiles(date(2026, 12, 8), 5) == date(2026, 12, 15)


def test_review_date_adds_months_safely():
    assert G.mas_meses(date(2024, 8, 31), 24) == date(2026, 8, 31)
    assert G.mas_meses(date(2025, 12, 31), 2) == date(2026, 2, 28)


# ------------------------------------------------------------------ data rules (00_definiciones.md)
def test_codes_follow_directiva_008_and_are_unique():
    import re
    codigos = [d["codigo"] for d in D.DOCUMENTOS]
    assert len(codigos) == len(set(codigos))
    patron = re.compile(r"^(DIR|GT|INS|LIN|MN|PT|RG|POL|PLN)\.P[EMS]\d-\d{3}(-F\d{2})?$")
    assert all(patron.match(c) for c in codigos), [c for c in codigos if not patron.match(c)]
    for d in D.DOCUMENTOS:
        assert d["codigo"].split(".P")[1][:2] == d["proceso"], d["codigo"]           # code carries its process
        assert d["revision"] is None or d["revision"] <= 24                          # Directiva 008 §7.6
        if d["padre"]:
            assert d["codigo"].startswith(d["padre"] + "-F")


def test_versions_are_increasing_and_only_last_can_be_in_review():
    for d in D.DOCUMENTOS:
        vs = d["versiones"]
        assert [float(v[0]) for v in vs] == sorted(float(v[0]) for v in vs), d["codigo"]
        assert all(v[4] == "A" for v in vs[:-1]), d["codigo"]
        assert vs[0][4] == "A" and all((v[2] is None) == (v[4] == "R") for v in vs), d["codigo"]


def test_scope_has_text_for_every_version_to_compare():
    alc = next(d for d in D.DOCUMENTOS if d["codigo"] == "LIN.PS4-001")
    assert all(("LIN.PS4-001", v[0]) in D.SECCIONES for v in alc["versiones"])


def test_approved_assessments_are_never_not_recommendable():
    """Double gate coherence: what DPO and Legal approved cannot carry a critical gap."""
    for ecod, ccod, fecha, aprob in D.EVALUACIONES:
        riesgo = D.TERCEROS[D.CONTRATOS[ccod][0]][5]
        filas, base, punt, banda, ver, sec, alertas = G.evaluar(ecod, int(fecha[:4]), riesgo, aprob)
        assert len(filas) == 26 and 0 <= punt <= 100
        assert banda == ("B" if punt >= 80 else "M" if punt >= 50 else "A")
        if aprob in ("A", "L"):
            assert ver != "N", ecod
        if aprob == "R":
            assert ver == "N", ecod


def test_compliance_improves_2024_to_2026():
    media = {}
    for ecod, ccod, fecha, aprob in D.EVALUACIONES:
        p = G.evaluar(ecod, int(fecha[:4]), D.TERCEROS[D.CONTRATOS[ccod][0]][5], aprob)[2]
        media.setdefault(fecha[:4], []).append(p)
    m = {k: sum(v) / len(v) for k, v in media.items()}
    assert m["2024"] < m["2025"] < m["2026"]


def test_seeds_are_idempotent_and_never_use_fixed_ids():
    for fn in (G.seed_usuarios, G.seed_documentos, G.seed_terceros):
        sql = fn()
        assert "BEGIN;" in sql and "COMMIT;" in sql
        inserts = sql.count("INSERT INTO")
        guards = sql.count("ON CONFLICT") + sql.count("WHERE NOT EXISTS") + sql.count("AND NOT EXISTS")
        assert guards >= inserts, fn.__name__
    assert "@unsa.example" in G.seed_usuarios() and "@unsa.edu.pe" not in G.seed_usuarios()


# ------------------------------------------------------------------ platform adapter
def test_adapter_exposes_documental_actions_and_posts_to_its_route(monkeypatch):
    from backend.adapters.agents import G5
    a = G5()
    acciones = {c["action"] for c in a.get_capabilities()}
    assert set(G5.DOCUMENTAL) <= acciones
    llamadas = []

    async def falso(method, path, i, timeout=60):
        llamadas.append((method, path, i))
        return {"ok": True, "motor": "enrutador por palabras clave"}
    monkeypatch.setattr(a, "_call", falso)
    r = asyncio.run(a.execute({"action": "vigencias", "input": {"sede": "CAMANA"}}))
    assert llamadas[-1] == ("POST", "documental", {"accion": "vigencias", "entrada": {"sede": "CAMANA"}})
    assert r["simulated"] is False
    r = asyncio.run(a.execute({"action": "asistente", "input": {"pregunta": "x"}}))
    assert r["simulated"] is True                  # the model did not choose the tool: say so


def test_n8n_flow_whitelists_the_same_actions():
    sys.path.insert(0, str(RAIZ / "agents/Agente_terceros_dpa-Grupo5/n8n"))
    import construir_flujos as F
    assert set(F.ACCIONES_DOCUMENTAL) == set(doc.ACCIONES)
    f = F.flujo_documental()
    assert any(n["type"] == "n8n-nodes-base.webhook" and n["parameters"]["path"] == "pims/documental" for n in f.nodos)
    assert F.IDS["documental"] in __import__("instalar_flujos").IDS


# ------------------------------------------------------------------ phase 6: dossiers are read from PostgreSQL
def _llamadas(flujo):
    return {n["name"]: n["parameters"]["workflowId"]["value"] for n in flujo.nodos if n["type"] == "n8n-nodes-base.executeWorkflow"}


def test_dossier_readers_use_the_database_subflow():
    sys.path.insert(0, str(RAIZ / "agents/Agente_terceros_dpa-Grupo5/n8n"))
    import construir_flujos as F
    reg = F.IDS["registros"]
    assert reg in __import__("instalar_flujos").IDS and F.flujo_registros in F.FLUJOS
    # registros asks the database first and falls back to the files
    assert set(_llamadas(F.flujo_registros()).values()) == {F.IDS["bd"], F.IDS["leer"]}
    assert _llamadas(F.flujo_aprobar())["Leer registro"] == reg
    assert {v for k, v in _llamadas(F.flujo_renovar()).items() if k.startswith("Leer registros")} == {reg}
    assert _llamadas(F.flujo_chat())["Leer archivos"] == reg
    c = _llamadas(F.flujo_consultas())
    assert c["Leer (registro)"] == c["Leer (registro/detalle)"] == c["Leer (organizaciones)"] == reg
    assert c["Leer (perfil)"] == F.IDS["leer"]           # what is not a dossier keeps reading files
    # deleting a dossier also marks it in the database, otherwise it would come back from there
    assert F.IDS["bd"] in _llamadas(F.flujo_eliminar()).values()


def test_dossier_query_is_read_only_and_hides_deleted_rows():
    sys.path.insert(0, str(RAIZ / "agents/Agente_terceros_dpa-Grupo5/n8n"))
    import construir_flujos as F
    sql = F.sql_registros("demo").upper()
    assert "WHERE NOT A.IS_DELETED" in sql
    assert not any(w in sql for w in ("INSERT ", "UPDATE ", "DELETE ", "DROP ", "ALTER "))
    # the approval state always comes from the immutable approvals table / triggers, not from the stored JSON
    assert "CORE_DPAAPPROVAL" in sql and "APPROVAL_STATUS" in sql
    assert "'{CONTRATO}'" in sql and "'ESTADO_DPA'" in sql          # contrato.estado_dpa follows the database too


def test_portfolio_tab_is_wired_end_to_end_and_read_only():
    sys.path.insert(0, str(RAIZ / "agents/Agente_terceros_dpa-Grupo5/n8n"))
    import construir_flujos as F
    from backend.adapters import agents as ad
    assert ad.G5.NATIVE["cartera"] == ("GET", "cartera", False)
    assert "cartera" in {c["action"] for c in ad.G5().get_capabilities()}
    f = F.flujo_consultas()
    assert any(n["type"] == "n8n-nodes-base.webhook" and n["parameters"]["path"] == "pims/cartera" for n in f.nodos)
    assert _llamadas(f)["Base de datos (cartera)"] == F.IDS["bd"]
    sql = F.sql_cartera("demo").upper()
    assert not any(w in sql for w in ("INSERT ", "UPDATE ", "DELETE ", "DROP ", "ALTER "))
    for vista in ("V_DPA_ULTIMA_AUDITORIA", "V_DPA_CONTROLES_MAS_INCUMPLIDOS", "V_DPA_VENCIMIENTOS", "V_DPA_TERCEROS_SIN_AUDITORIA"):
        assert f"DEMO.{vista}" in sql
    assert "tabCartera" in (RAIZ / "frontend/pages/terceros.js").read_text(encoding="utf-8")


# ------------------------------------------------------------------ common Grupo B labels and identities
@pytest.mark.parametrize("entrada,sede", [("CAMANA", "Camaná"), ("camaná", "Camaná"), ("CAM", "Camaná"), ("Filial Camaná", "Camaná"),
                                         ("PEDREGAL", "El Pedregal"), ("Majes", "El Pedregal"), ("central", "Central"),
                                         ("Institucional", "Institucional"), (None, None), ("", None)])
def test_sede_accepts_old_codes_and_g6_codes(entrada, sede):
    assert doc.norm_sede(entrada) == sede


def test_unknown_sede_is_rejected():
    with pytest.raises(ValueError):
        doc.norm_sede("Lima")


def test_data_uses_common_sede_labels_and_g5_users_without_person_names():
    assert set(D.SEDES) == {"Institucional", "Central", "Camaná", "Mollendo", "El Pedregal"}
    assert all(d["sede"] in D.SEDES for d in D.DOCUMENTOS) and all(t[7] in D.SEDES for t in D.TERCEROS.values())
    sql = G.seed_usuarios()
    usernames = __import__("re").findall(r"SELECT '!', false, '([^']+)'", sql)
    assert usernames and all(u.startswith("g5.") for u in usernames)
    assert "is_staff, is_active" in sql and ", false, false, '2019-10-01" in sql          # inactive, fixed date
    assert all(len(v) == 3 for v in D.USUARIOS.values())                                # (cargo, unidad, sede)


def test_seeds_carry_only_data_and_never_now():
    for fn in (G.seed_usuarios, G.seed_documentos, G.seed_terceros):
        sql = fn()
        assert "CREATE TABLE" not in sql and "CREATE OR REPLACE VIEW" not in sql and "GRANT" not in sql, fn.__name__
        assert "now()" not in sql.replace("(nunca now())", ""), fn.__name__
    mig = (RAIZ / "database/migrations/007_g5_gestion_documental.sql").read_text(encoding="utf-8")
    for t in ("g5_document_control", "g5_documentversion_detail", "g5_documentversion_section", "g5_handoff_recibido",
              "g5_mapa_sistema_tercero", "v_g5_vigencia_documentos", "v_g5_versiones"):
        assert t in mig
    assert "ALTER TABLE demo.core_" not in mig                                         # professor's tables untouched
    ext = (RAIZ / "agents/Agente_terceros_dpa-Grupo5/bd/agente7_terceros_dpa.sql").read_text(encoding="utf-8")
    assert "g5_contract_control" in ext and "v_g5_vigencia_contratos" in ext


# ------------------------------------------------------------------ receiver G3 -> G5 (A.1.3.8)
def _g3_envelope():
    """An envelope built by the G3 producer itself (agents/Agente_derechos_dsar-Grupo3/src/dsar/storage/handoffs.py)."""
    spec_g3 = importlib.util.spec_from_file_location(
        "g3_handoffs", RAIZ / "agents/Agente_derechos_dsar-Grupo3/src/dsar/storage/handoffs.py")
    g3 = importlib.util.module_from_spec(spec_g3)
    spec_g3.loader.exec_module(g3)
    return g3.envelope({"case_id": "DSAR-2026-0042"}, "terceros", "A.1.3.8", "notificar_destinatarios",
                       {"rights": ["erasure"], "source_systems": ["crm-demo", "hris-demo", "sistema-x"],
                        "fields": ["correo", "telefono"], "note": "Identificar destinatarios"},
                       requires_hitl=True, created_at="2026-12-08T10:00:00-05:00")


def test_receiver_hash_matches_the_g3_producer():
    sobre = _g3_envelope()
    assert doc.hash_sobre(sobre) == sobre["sha256"]
    assert doc.validar_sobre(sobre) == ["crm-demo", "hris-demo", "sistema-x"]


def test_receiver_rejects_tampered_or_foreign_envelopes():
    sobre = _g3_envelope()
    alterado = dict(sobre, payload=dict(sobre["payload"], source_systems=["crm-demo"]))
    with pytest.raises(ValueError, match="SHA-256"):
        doc.validar_sobre(alterado)
    with pytest.raises(ValueError, match="solo acepta"):
        doc.validar_sobre(dict(sobre, to_agent="evidencia"))
    with pytest.raises(ValueError, match="incompleto"):
        doc.validar_sobre({"from_agent": "dsar"})


def test_receiver_draft_never_sends_and_lists_processors():
    sobre = _g3_envelope()
    md = doc.borrador_comunicacion(sobre, [{"source_system": "crm-demo", "tercero_codigo": "TER-008", "tercero": "Contacto Total S.A.C.",
                                           "contrato": None, "sede": None, "situacion": None, "responsable": None}])
    assert "DSAR-2026-0042" in md and "Contacto Total" in md and "sin contrato vigente" in md and "No se ha enviado nada" in md


def test_every_mapped_system_points_to_a_known_processor():
    assert {"crm-demo", "benefits-demo", "hris-demo"} <= set(D.MAPA_SISTEMAS)          # what G3 queries
    assert all(t in D.TERCEROS for filas in D.MAPA_SISTEMAS.values() for t, _ in filas)
