"""G5 v2.1 · ciclo de vida del proveedor, token de los webhooks, seudonimización, sensibilidad del puntaje y flujo G5 -> G2.
Sin modelo, red ni base de datos (la base se prueba con bd/pruebas/03_ciclo_vida.sql en la pila g5test)."""
import asyncio
import hashlib
import importlib.util
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[2]
G5 = RAIZ / "agents/Agente_terceros_dpa-Grupo5"
sys.path.insert(0, str(G5 / "n8n"))
sys.path.insert(0, str(RAIZ / "database" / "seeds" / "g5"))
import construir_flujos as F  # noqa: E402
import datos_unsa as D  # noqa: E402

EXT = (G5 / "bd/agente7_terceros_dpa.sql").read_text(encoding="utf-8")
ESCRITURA = ("INSERT ", "UPDATE ", "DELETE ", "DROP ", "ALTER ")


def _nodo(flujo, nombre):
    return next(n for n in flujo.nodos if n["name"] == nombre)


# ------------------------------------------------------------------ base de datos (extensión §10)
def test_extension_derives_lifecycle_inside_the_audit_transaction():
    guardar = EXT[EXT.index("FUNCTION agente7_guardar_auditoria"):EXT.index("FUNCTION agente7_registrar_decision")]
    assert "PERFORM g5_derivar_ciclo(v_as)" in guardar          # same transaction: all or nothing
    for t in ("g5_riesgo_propuesto", "g5_remediacion", "g5_subencargado", "g5_meta_indicador",
              "v_g5_remediacion", "v_g5_subencargados", "v_g5_transferencias", "v_g5_reevaluaciones"):
        assert t in EXT


def test_security_definer_functions_pin_search_path_and_are_not_public():
    for fn in re.findall(r"CREATE OR REPLACE FUNCTION (\w+)\([^)]*\)\s+RETURNS \w+\s+LANGUAGE plpgsql\s+SECURITY DEFINER", EXT):
        cuerpo = EXT[EXT.index(f"FUNCTION {fn}("):]
        assert cuerpo.index("SET search_path FROM CURRENT") < cuerpo.index("$$"), fn
        assert f"REVOKE ALL ON FUNCTION {fn}(" in EXT, fn


def test_approved_dossier_is_registered_after_legal_approval_row_exists():
    # the BEFORE trigger that changes approval_status runs before Legal's row exists: date and approver would be lost
    assert "AFTER INSERT ON core_dpaapproval" in EXT and "WHEN (NEW.step = 'L' AND NEW.decision = 'A')" in EXT
    reg = EXT[EXT.index("FUNCTION g5_registrar_expediente"):EXT.index("REVOKE ALL ON FUNCTION g5_registrar_expediente")]
    assert "'DIR.PS1-001-EV-'" in reg and "'RE'" in reg              # group convention + professor's category Registro
    assert "WHEN 'A' THEN 12 ELSE 36" in reg                         # 00_definiciones.md §4: 3 years, 1 if PII risk is high


def test_roles_grant_only_what_each_role_needs():
    roles = (G5 / "bd/roles_agente7.sql").read_text(encoding="utf-8")
    assert "GRANT INSERT, UPDATE ON g5_riesgo_propuesto, g5_remediacion, g5_subencargado TO agente7" in roles
    assert "g5_registrar_expediente" not in roles.split("TO agente7;")[-2]      # only the trigger calls it
    ro = (RAIZ / "database/roles/05_g5_documental.sql").read_text(encoding="utf-8")
    assert "GRANT UPDATE (estado, respuesta_g2, flujo_id, enviado_at) ON demo.g5_riesgo_propuesto TO orchestrator_rw" in ro


def test_seed_subprocessors_point_to_evaluations_of_their_own_contract():
    eval_contrato = {e: c for e, c, _, _ in D.EVALUACIONES}
    for contrato, subs in D.SUBENCARGADOS.items():
        assert contrato in D.CONTRATOS
        for nombre, pais, servicio, garantias, evaluacion, nuevo in subs:
            assert eval_contrato[evaluacion] == contrato, (contrato, evaluacion)
            assert not re.search(r"\b(Sr|Sra|Dr|Dra)\.", nombre)       # companies, never people


# ------------------------------------------------------------------ cartera y enmiendas (n8n + adaptador + página)
def test_portfolio_query_stays_read_only_with_lifecycle_and_targets():
    sql = F.sql_cartera("demo").upper()
    assert not any(w in sql for w in ESCRITURA)
    for clave in ("'RIESGOS_PROPUESTOS'", "'ENMIENDAS'", "'SUBENCARGADOS'", "'TRANSFERENCIAS'", "'REEVALUACIONES'",
                  "'INDICADORES'", "'TENDENCIA'", "DEMO.G5_META_INDICADOR"):
        assert clave in sql
    assert "cicloDeVida" in (RAIZ / "frontend/pages/terceros.js").read_text(encoding="utf-8")


def test_amendment_follow_up_is_wired_and_parameterised():
    f = F.flujo_admin()
    assert any(n["type"] == "n8n-nodes-base.webhook" and n["parameters"]["path"] == "pims/remediacion" for n in f.nodos)
    codigo = _nodo(F.flujo_bd(), "Preparar consulta")["parameters"]["jsCode"]
    assert "agente7_actualizar_remediacion($1::bigint, $2, $3, $4)" in codigo        # values as parameters, never concatenated
    from backend.adapters.agents import G5 as A
    assert A.NATIVE["remediacion"] == ("POST", "remediacion", False)
    assert "remediacion" in {c["action"] for c in A().get_capabilities()}


# ------------------------------------------------------------------ token de los webhooks que cambian estado
PROTEGIDOS = [("aprobar", "Validar decisión"), ("aprobar", "Validar petición perfil"), ("eliminar", "Preparar eliminación"),
              ("admin", "Fusionar config"), ("admin", "Validar enmienda")]


@pytest.mark.parametrize("flujo,nodo", PROTEGIDOS)
def test_state_changing_webhooks_check_the_token_first(flujo, nodo):
    codigo = _nodo(getattr(F, f"flujo_{flujo}")(), nodo)["parameters"]["jsCode"]
    cuerpo = codigo.split("const tokenValido", 1)[1]
    primera = next(l for l in cuerpo.split("\n")[2:] if l.strip() and not l.strip().startswith("//"))
    assert "tokenValido(" in primera and "NO_AUTORIZADO" in primera
    assert "const PIMS_CALC" in codigo or "PIMS_CALC =" in codigo                    # sha256Hex is available in the node


def test_only_the_token_hash_is_written_into_the_flows(monkeypatch):
    monkeypatch.setenv("G5_WEBHOOK_TOKEN", "secreto-de-prueba")
    texto = F.flujo_aprobar().json("/app/g5")
    assert hashlib.sha256(b"secreto-de-prueba").hexdigest() in texto and "secreto-de-prueba" not in texto
    monkeypatch.delenv("G5_WEBHOOK_TOKEN")
    assert "const TOKEN_SHA = '';" in F.flujo_aprobar().json("/app/g5")               # local single-user mode: open


def test_platform_sends_the_token_to_g5(monkeypatch):
    from backend.adapters import agents as ad
    monkeypatch.setenv("G5_WEBHOOK_TOKEN", "t0k")
    vistos = []

    class R:
        status_code = 200
        text = "{}"

        def json(self):
            return {"ok": True}

    async def falso(url, **kw):
        vistos.append(kw.get("headers"))
        return R()
    monkeypatch.setattr(ad, "_post", falso)
    monkeypatch.setattr(ad, "_get", falso)
    asyncio.run(ad.G5()._call("POST", "remediacion", {"id": 1}))
    asyncio.run(ad.G5()._call("GET", "cartera", {}))
    assert vistos == [{"X-PIMS-Token": "t0k"}] * 2
    human = (RAIZ / "backend/api/human.py").read_text(encoding="utf-8")
    assert human.count("headers=G5_HEADERS") == 3                                      # aprobar, perfil/validar, eliminar


# ------------------------------------------------------------------ seudonimización antes de la nube
@pytest.mark.skipif(not shutil.which("node"), reason="requiere node")
def test_pseudonymisation_replaces_people_but_keeps_companies_and_clauses():
    texto = ("Contrato entre la UNSA, representada por el Sr. Juan Carlos Pérez Quispe, con DNI N.° 40123456, y NubeSur S.A.C. "
             "(RUC 20600000011). Contacto: jperez@nubesur.example, +51 987 654 321. Firmante: Juan Carlos Pérez Quispe. "
             "Cláusula 2. Datos tratados: Nombres, DNI, correo institucional.")
    js = (f"const P = require({json.dumps(str(G5 / 'n8n/lib/prompts.js'))});"
          f"process.stdout.write(JSON.stringify(P.seudonimizar({json.dumps(texto)})));")
    r = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, encoding="utf-8", check=True).stdout)
    t = r["texto"]
    for dato in ("Juan Carlos", "40123456", "jperez@", "987 654"):
        assert dato not in t
    assert t.count("[PERSONA_1]") == 2                         # same person -> same marker
    assert "NubeSur S.A.C." in t and "20600000011" in t        # a company RUC (20…) is not personal data
    assert "Datos tratados: Nombres, DNI, correo institucional" in t    # the clause the model evaluates is intact
    assert r["reemplazos"] == {"CORREO": 1, "DNI": 1, "TELEFONO": 1, "PERSONA": 1}


def test_audit_prompt_uses_the_pseudonymised_text_and_keeps_the_original_hash():
    codigo = _nodo(F.flujo_auditar(), "Construir prompt")["parameters"]["jsCode"]
    assert "mensajeAuditoria({ contrato: seud.texto" in codigo
    assert "hash = PIMS_CALC.sha256Hex(contrato)" in codigo                    # the hash is of the original contract
    assert "cfgModelo.proveedor !== 'ollama'" in codigo                         # auto: on unless the model is local


# ------------------------------------------------------------------ sensibilidad de la fórmula
def test_sensitivity_analysis_reference_is_stable_and_missing_evidence_never_changes_verdicts():
    spec = importlib.util.spec_from_file_location("sens", G5 / "pims-dpa-auditor_pruebas/sensibilidad_puntaje.py")
    s = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(s)
    casos = s.casos()
    assert len(casos) == len(D.EVALUACIONES) + 5
    ref = {c: s.calcular(f, a, b, s.VIGENTE) for c, f, a, b in casos}
    for factor_s in (0.0, 0.5):
        prm = {**s.VIGENTE, "factor": {**s.VIGENTE["factor"], "S": factor_s}}
        assert all(s.calcular(f, a, b, prm)[2] == ref[c][2] for c, f, a, b in casos)
    # the reference matches the expected UNSA dossiers (same rules as calcular.js)
    for p in (G5 / "pims-dpa-auditor_pruebas/unsa/esperado").glob("esperado_*.json"):
        r = json.loads(p.read_text(encoding="utf-8"))
        assert ref[p.stem.replace("esperado_", "")][0] == r["puntaje_proveedor"]["valor"], p.name


# ------------------------------------------------------------------ flujo G5 -> G2
def test_supplier_risk_flow_sends_company_data_to_g2_and_records_the_answer(monkeypatch):
    from backend.orchestrator import flows
    assert "terceros_a_riesgos" in flows.FLOWS and "terceros_a_riesgos" in flows.PLANS
    assert "terceros_a_riesgos" in (RAIZ / "frontend/pages/flows.js").read_text(encoding="utf-8")
    prop = {"id": 7, "tercero": "Vigilancia Integral del Sur S.R.L.", "contrato": "C-2024-005", "id_registro": "G5-2024-0005",
            "titulo": "Encargado con garantías contractuales insuficientes", "amenaza": "El encargado …",
            "controles": ["A.2.5.8", "A.3.10"], "probabilidad": "A", "impacto": "M", "nivel": "A",
            "tratamiento": "Mitigar", "estado": "propuesto"}
    pasos, sql = [], []

    async def paso(agent, action, payload, steps, **kw):
        pasos.append((agent, action, payload))
        return {"riesgos_propuestos": [prop]} if action == "cartera" else {"answer": "Nivel alto; mitigar con 3 acciones."}
    monkeypatch.setattr(flows, "_step", paso)
    monkeypatch.setattr(flows, "_note", lambda *a, **k: None)
    monkeypatch.setattr(flows.db, "execute", lambda q, p=None: sql.append((q, p)))
    out = asyncio.run(flows.terceros_a_riesgos("rid-123456789", {}, []))
    assert [(a, b) for a, b, _ in pasos] == [("terceros", "cartera"), ("riesgos", "chat")]
    pregunta = pasos[1][2]["message"]
    assert "6.1.2" in pregunta and "A.3.10" in pregunta and "@" not in pregunta
    q, p = sql[0]
    assert q.startswith("UPDATE demo.g5_riesgo_propuesto SET estado = 'enviado_g2'") and p[1:] == ("rid-123456789", 7)
    assert out["evaluacion_g2"].startswith("Nivel alto")
