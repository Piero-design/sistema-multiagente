"""Multi-agent flows. Each step is a REAL execution of an agent through its adapter (persisted like any other).
Only connections that the agents' code or catalogs really support are implemented:

  dsar_handoffs        G3 -> G4 / G5 / G6   : G3 produces handoffs after a HUMAN decision; the orchestrator transports them.
                                              G4 evaluates the evidence envelope; G6 receives `confirmar_cobertura` (it verifies the
                                              producer's SHA-256). G5 receives `notificar_destinatarios` (verifies the SHA-256 and
                                              stores it pending a person, with a draft notice to the affected third parties).
  inventario_a_auditoria G6 -> G4           : G6's `exportar_evidencia` prepares a document for Group 4 (documented contract);
                                              the orchestrator hands it to G4's audit.
  terceros_a_controles G5 -> G7             : G7's catalog names the Third-Parties agent as owner of A.1.2.7 etc.; G5's per-control
                                              results become G7's `evidencias` input (Cumple -> implementado, Parcial -> parcial).
  terceros_a_riesgos   G5 -> G2             : a supplier with an unfavourable verdict is a privacy risk (ISO/IEC 27701 6.1.2). G5 derives
                                              the risk proposal in its own tables; the orchestrator asks G2 to assess it and stores
                                              G2's answer next to the proposal (columns granted to orchestrator_rw). Companies only, no PII.
  inventario_a_riesgos G6 -> G2             : the inventoried system (field NAMES, categories, declared purpose, data subjects; never values)
                                              becomes the question G2 answers about privacy risk (ISO/IEC 27701 6.1.2).
  incidente_a_formacion G8 -> G1            : G8's lessons learned (references only, no personal data) become the question to G1.
Data transformation happens here, at the boundary; no agent is modified."""
from __future__ import annotations

import asyncio
import json
import os
import re
import uuid
from datetime import datetime, timezone

import httpx

from backend.orchestrator import orchestrator as orch
from backend.services import db

_tasks: set = set()


class _Steps(list):
    """Persists the executed steps as they happen, so the UI shows real progress (who is doing what, what it reads, what it produced)."""

    def __init__(self, rid: str):
        super().__init__()
        self.rid = rid

    def _save(self) -> None:
        try:
            db.execute("UPDATE orchestrator.flow_run SET steps=%s::jsonb WHERE id=%s", (json.dumps(list(self), default=str), self.rid))
        except Exception:  # noqa: BLE001
            pass

    def begin(self, step: dict) -> dict:
        super().append(step)
        self._save()
        return step

    def finish(self, step: dict, **fields) -> None:
        step.update(fields)
        self._save()


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _cut(v, n: int = 170) -> str:
    t = " ".join(str(v if v is not None else "").split())
    return t if len(t) <= n else t[: n - 1] + "…"


def _severidad_g8(exp: dict) -> str:
    """G8 keeps the severity inside its markdown dossier (ENISA: SE = DPC x EI + CB); read the level and the score from there."""
    docs = (exp or {}).get("docs") or {}
    txt = next((v for k, v in docs.items() if "severidad" in k and isinstance(v, str)), "")
    nivel = re.search(r"(?i)nivel de severidad[^:\n]*:\**\s*\**([^\n*]+)", txt)
    se = re.search(r"mathbf\{([\d.,]+)\}", txt)
    if not nivel:
        return "no determinada"
    return f"{nivel.group(1).strip()}" + (f" (SE = {se.group(1)})" if se else "")


def _describe(agent: str, action: str, p: dict) -> tuple[str, str]:
    """What the agent is about to do and what it is given (field names / short excerpts; never raw data values)."""
    org = p.get("organizacion", "")
    if (agent, action) == ("inventario", "consultar_inventario"):
        return "Lee el inventario de activos de datos", f"Organización {org}"
    if (agent, action) == ("inventario", "exportar_evidencia"):
        return "Prepara su inventario como documento de evidencia", f"Organización {org} (solo nombres de campos, sin valores)"
    if (agent, action) == ("inventario", "recibir_handoff"):
        return "Verifica el hash del handoff de G3 y revisa qué cubre su inventario", f"Sobre de G3 (caso {_cut((p.get('handoff') or {}).get('case_ref'), 40)})"
    if (agent, action) == ("terceros", "recibir_handoff"):
        return "Verifica el hash del sobre de G3 y busca qué terceros y contratos DPA afecta", f"Sobre de G3 (caso {_cut((p.get('sobre') or {}).get('case_ref'), 40)})"
    if (agent, action) == ("auditoria", "auditar"):
        return "Audita el documento como evidencia (pertinencia, suficiencia, trazabilidad)", f"{p.get('nombre_archivo', 'documento')} · {len(str(p.get('contenido', '')))} caracteres"
    if (agent, action) == ("riesgos", "chat"):
        return "Evalúa los riesgos de privacidad (ISO/IEC 27701, cláusula 6.1.2)", _cut(p.get("message"))
    if (agent, action) == ("formacion", "chat"):
        return "Propone capacitaciones a partir de las lecciones", _cut(p.get("mensaje"))
    if (agent, action) == ("incidentes", "analizar"):
        return "Analiza el incidente: clasifica, calcula severidad y redacta borradores", _cut(p.get("reporte"))
    if (agent, action) == ("controles", "ejecutar"):
        n = len(p.get("evidencias") or [])
        return "Genera la declaración de aplicabilidad (SoA)", f"Rol {(p.get('perfil') or {}).get('rol', '—')} · {n} evidencias recibidas" if n else f"Rol {(p.get('perfil') or {}).get('rol', '—')} · sin evidencias enviadas (usa las suyas)"
    if (agent, action) == ("terceros", "auditar"):
        return "Audita el contrato del encargado (26 controles de la ISO/IEC 27701)", _cut(p.get("contrato_texto"), 120)
    if (agent, action) == ("incidentes", "expediente"):
        return "Entrega el expediente del incidente (severidad, plazo de 48 h y borradores)", f"Incidente {p.get('id', '')}"
    if (agent, action) == ("dsar", "dsar_crear_caso"):
        return "Registra la solicitud de acceso del titular afectado", f"Titular {p.get('principal_id')} · derecho: {', '.join(p.get('request_types') or [])}"
    if (agent, action) == ("terceros", "registro"):
        return "Busca sus expedientes de auditoría de contratos", f"Organización {org}"
    if (agent, action) == ("terceros", "cartera"):
        return "Lee su cartera de proveedores y las propuestas de riesgo", "Vistas de Gestitel (solo lectura)"
    if (agent, action) == ("dsar", "dsar_handoffs"):
        return "Entrega los handoffs que generó la decisión humana", f"Caso {p.get('case_id', '')}"
    return f"Ejecuta {action}", ""


def _produce(agent: str, action: str, out) -> tuple[str, list[str]]:
    """Short summary of what the step returned, plus the lines of activity the agent reported (if any)."""
    try:
        o = out if isinstance(out, dict) else {}
        d = o.get("data") if isinstance(o.get("data"), dict) else o
        if (agent, action) == ("inventario", "consultar_inventario"):
            acts = d.get("activos") or []
            return f"{len(acts)} sistemas inventariados; {sum(1 for a in acts for c in a.get('campos', []) if c.get('es_pii'))} campos de datos personales", []
        if (agent, action) == ("inventario", "exportar_evidencia"):
            return f"{d.get('nombre_archivo')} · SHA-256 {_cut(d.get('sha256'), 12)}", []
        if (agent, action) == ("inventario", "recibir_handoff"):
            return "Hash verificado; cobertura de su inventario respondida", []
        if (agent, action) == ("terceros", "recibir_handoff"):
            if not o.get("ok"):
                return f"Sobre rechazado: {_cut(o.get('error'), 80)}", []
            return (f"Hash verificado; {len(o.get('terceros_afectados') or [])} terceros afectados; "
                    f"queda pendiente de una persona{' (ya estaba registrado)' if o.get('duplicado') else ''}"), []
        if (agent, action) == ("auditoria", "auditar"):
            return f"Severidad propuesta: {o.get('severidad')} · SHA-256 {_cut(o.get('sha256'), 12)}", []
        if (agent, action) in (("riesgos", "chat"), ("formacion", "chat")):
            return f"Respuesta de {len(str(o.get('answer') or o.get('text') or ''))} caracteres", []
        if (agent, action) == ("incidentes", "analizar"):
            return f"Expediente {o.get('incidente')} en {o.get('segundos', '?')} s", [str(e.get("texto")) for e in (o.get("eventos") or []) if isinstance(e, dict)][:20]
        if (agent, action) == ("controles", "ejecutar"):
            r = (o.get("datos") or {}).get("resumen") or {}
            return f"SoA con {r.get('implementados', 0)} controles implementados y {r.get('parciales', 0)} parciales (de {r.get('controles_en_soa', '?')})", []
        if (agent, action) == ("terceros", "auditar"):
            ex = o.get("expediente") or {}
            r = ex.get("resultado") or {}
            return f"{len(r.get('controles') or [])} controles evaluados · aprobación: {(r.get('aprobacion') or {}).get('estado', '—')}", []
        if (agent, action) == ("incidentes", "expediente"):
            return f"Severidad {_severidad_g8(o)} · {len(o.get('files') or [])} documentos · plazo {_cut(o.get('limite'), 40)}", []
        if (agent, action) == ("dsar", "dsar_crear_caso"):
            return f"Caso {o.get('case_id')} en estado {o.get('status')}", []
        if (agent, action) == ("terceros", "registro"):
            return f"{len(o.get('registros') or [])} expedientes encontrados", []
        if (agent, action) == ("terceros", "cartera"):
            rp = o.get("riesgos_propuestos") or []
            return f"{len(rp)} riesgos propuestos ({sum(1 for x in rp if x.get('estado') == 'propuesto')} sin enviar a G2)", []
        if (agent, action) == ("dsar", "dsar_handoffs"):
            n = len(out) if isinstance(out, list) else 1
            return f"{n} handoffs generados", []
    except Exception:  # noqa: BLE001
        pass
    return "Completado", []


async def _step(agent: str, action: str, payload: dict, steps: list, wait: int = 600, prep: str | None = None) -> dict:
    """Runs one REAL agent execution. `prep` = what the orchestrator did at the boundary just before (data transformation)."""
    titulo, lee = _describe(agent, action, payload)
    t0 = asyncio.get_event_loop().time()
    eid = orch.submit(agent, action, payload)
    st = steps.begin({"agent": agent, "action": action, "execution_id": eid, "status": "running", "titulo": titulo, "lee": lee,
                      "prep": prep, "inicio": _now()})
    end = t0 + wait
    while asyncio.get_event_loop().time() < end:
        s = orch.get_status(eid)
        if s["status"] in ("succeeded", "failed"):
            res = orch.get_result(eid)
            secs = round(asyncio.get_event_loop().time() - t0, 1)
            if s["status"] == "failed":
                steps.finish(st, status="failed", segundos=secs, error=_cut(res.get("error"), 300))
                raise RuntimeError(f"{agent}.{action} falló: {res.get('error')}")
            out = res["result"]["output"]
            produce, actividad = _produce(agent, action, out)
            steps.finish(st, status="succeeded", segundos=secs, produce=produce, actividad_final=actividad)
            return out
        await asyncio.sleep(2)
    steps.finish(st, status="failed", error="tiempo agotado")
    raise TimeoutError(f"{agent}.{action}")


def _note(steps: list, agent: str, action: str, titulo: str, lee: str, produce: str, prep: str | None = None) -> None:
    """A step done by the platform on behalf of an agent without an execution of its own (a read-only HTTP query or a hand-off)."""
    st = steps.begin({"agent": agent, "action": action, "execution_id": None, "status": "succeeded", "titulo": titulo, "lee": lee,
                      "prep": prep, "inicio": _now(), "segundos": 0, "produce": produce, "actividad_final": []})
    steps.finish(st)


# What each flow will do, so the page can show the steps that have not started yet.
PLANS = {
    "caso_integral": [("inventario", "Lee qué se sabe del sistema afectado"), ("incidentes", "Analiza el incidente"), ("terceros", "Audita el contrato del proveedor"),
                      ("incidentes", "Entrega el expediente"), ("formacion", "Propone capacitaciones"), ("riesgos", "Reevalúa el riesgo del sistema"),
                      ("controles", "Genera la SoA de partida"), ("controles", "Genera la SoA con las evidencias del caso"),
                      ("dsar", "Registra la solicitud de un titular"), ("dsar", "Espera la decisión de una persona"), ("dsar", "Entrega los handoffs"),
                      ("auditoria", "Evalúa el sobre de evidencia"), ("inventario", "Verifica el sobre de inventario"), ("inventario", "Exporta el inventario"),
                      ("auditoria", "Audita el paquete de evidencia del caso")],
    "incidente_a_formacion": [("incidentes", "Analiza el incidente"), ("formacion", "Propone capacitaciones con las lecciones")],
    "terceros_a_controles": [("terceros", "Busca su último expediente"), ("terceros", "Entrega el detalle de sus 26 controles"),
                             ("controles", "Genera la SoA de partida"), ("controles", "Genera la SoA con las evidencias de G5")],
    "inventario_a_auditoria": [("inventario", "Exporta el inventario como evidencia"), ("auditoria", "Audita la evidencia")],
    "inventario_a_riesgos": [("inventario", "Lee el inventario"), ("riesgos", "Evalúa los riesgos del sistema elegido")],
    "terceros_a_riesgos": [("terceros", "Entrega su propuesta de riesgo del proveedor"), ("riesgos", "Evalúa el riesgo propuesto"),
                           ("terceros", "Guarda la respuesta de G2 junto a la propuesta")],
    "dsar_handoffs": [("dsar", "Entrega los handoffs del caso decidido"), ("auditoria", "G4 evalúa el sobre de evidencia"),
                      ("terceros", "G5 recibe su sobre (pendiente de una persona)"), ("inventario", "G6 verifica el sobre de inventario")],
}


def start(flow: str, params: dict) -> str:
    if flow not in FLOWS:
        raise KeyError(flow)
    rid = str(uuid.uuid4())
    db.execute("INSERT INTO orchestrator.flow_run (id, flow, status) VALUES (%s,%s,'running')", (rid, flow))
    t = asyncio.create_task(_run(rid, flow, params))
    _tasks.add(t)
    t.add_done_callback(_tasks.discard)
    return rid


async def _run(rid: str, flow: str, params: dict) -> None:
    steps = _Steps(rid)
    try:
        result = await FLOWS[flow](rid, params, steps)
        db.execute("UPDATE orchestrator.flow_run SET status='succeeded', steps=%s::jsonb, result=%s::jsonb, "
                   "finished_at=now() WHERE id=%s", (json.dumps(list(steps)), json.dumps(result, default=str), rid))
    except Exception as e:  # noqa: BLE001
        db.execute("UPDATE orchestrator.flow_run SET status='failed', steps=%s::jsonb, error=%s, finished_at=now() "
                   "WHERE id=%s", (json.dumps(list(steps)), f"{type(e).__name__}: {e}"[:1000], rid))


def get(rid: str) -> dict | None:
    r = db.query("SELECT id::text, flow, status, steps, result, error, created_at, finished_at "
                 "FROM orchestrator.flow_run WHERE id=%s", (rid,))
    if not r:
        return None
    f = r[0]
    for st in f.get("steps") or []:
        if st.get("execution_id"):
            ev = db.query("SELECT message, created_at FROM orchestrator.event WHERE execution_id=%s AND kind='actividad' "
                          "ORDER BY id LIMIT 60", (st["execution_id"],))
            st["actividad"] = [{"texto": e["message"], "hora": e["created_at"]} for e in ev]
    f["plan"] = [{"agent": a, "titulo": t} for a, t in PLANS.get(f["flow"], [])]
    return f


def history(limit: int = 20) -> list[dict]:
    return db.query("SELECT id::text, flow, status, created_at, finished_at, error FROM orchestrator.flow_run "
                    "ORDER BY created_at DESC LIMIT %s", (limit,))


def handoffs(limit: int = 50) -> list[dict]:
    return db.query("SELECT id, from_agent, to_agent, delivery_status, delivery_detail, envelope->>'action' AS action, "
                    "COALESCE(envelope->>'case_ref', envelope->>'case_id') AS case_ref, created_at FROM orchestrator.handoff ORDER BY id DESC LIMIT %s",
                    (limit,))


# ---------------------------------------------------------------- G3 -> G4 / G5 / G6
async def dsar_handoffs(rid: str, p: dict, steps: list) -> dict:
    case_id = p["case_id"]
    out = await _step("dsar", "dsar_handoffs", {"case_id": case_id}, steps)
    listed = out if isinstance(out, list) else ([out] if isinstance(out, dict) and out.get("to_agent") else [])
    if not listed:
        raise ValueError("El expediente no tiene handoffs: una persona debe verificar la identidad y decidir primero.")
    # The MCP tool returns a summary; receivers that verify the hash need the producer's original envelope.
    async with httpx.AsyncClient(timeout=30) as c:
        r = await c.get(f"{os.getenv('AGENT_G3_BRIDGE_URL', 'http://agent-g3:8002')}/handoffs/{case_id}",
                        headers={"X-Bridge-Token": os.getenv("HUMAN_BRIDGE_TOKEN", "")})
    envs = r.json() if r.status_code == 200 else listed
    report = []
    for env in envs:
        to = env.get("to_agent")
        status, detail = "sin_receptor", {"motivo": "El agente destino no tiene receptor de handoffs en esta entrega"}
        if env.get("requires_hitl") and to != "terceros":    # G5 registers it itself as pending (branch below)
            status, detail = "pendiente_humano", {"motivo": "El sobre exige revisión humana antes de actuar (requires_hitl)"}
            _note(steps, to, "recibir_handoff", f"Recibe un sobre de G3 ({env.get('action')})", f"Caso {env.get('case_ref') or env.get('case_id')}",
                  "Queda pendiente de una persona: el orquestador no ejecuta nada", prep="El orquestador guarda el sobre y lo marca para revisión humana (requires_hitl)")
        if to == "evidencia":
            # G4 evaluates evidence text; the envelope carries hashes/refs only (G3 never includes personal data values).
            res = await _step("auditoria", "auditar", {"nombre_archivo": f"handoff-{env.get('case_ref') or env.get('case_id')}.json",
                                                      "contenido": json.dumps(env, ensure_ascii=False, indent=2)}, steps,
                                prep="El orquestador toma el sobre original de G3 (con su hash intacto) y se lo entrega a G4 como evidencia")
            status = "entregado"
            detail = {"severidad": res.get("severidad"), "sha256": res.get("sha256"),
                      "nota": "Dictamen propuesto por G4: requiere validación de un auditor humano"}
        if to == "inventario":
            org = p.get("organizacion", "UNSA-DEMO")
            res = await _step("inventario", "recibir_handoff", {"organizacion": org, "handoff": env}, steps,
                              prep="El orquestador entrega a G6 el sobre original de G3 para que verifique su hash")
            d = res.get("data") or {}
            status = "entregado"
            detail = {"hash_verificado": True, "cobertura": d,
                      "nota": "G6 solo consulta su inventario; no busca personas ni modifica el expediente de G3"}
        if to == "terceros":
            # G5 verifies the producer's SHA-256, maps the source systems to its third parties / DPA contracts and stores the
            # case as pending a person, with a draft notice (A.1.3.8). Nothing is sent to any third party automatically.
            try:
                res = await _step("terceros", "recibir_handoff", {"sobre": env}, steps,
                                  prep="El orquestador entrega a G5 el sobre original de G3 (hash intacto) para que lo verifique")
            except Exception as e:  # G5 down must not stop the deliveries to G4/G6: the envelope stays pending a person
                res = {"ok": None, "error": str(e)}
            if res.get("ok") is None:
                status, detail = "pendiente_humano", {"motivo": f"G5 no respondió; el sobre queda para revisión humana ({_cut(res.get('error'), 120)})"}
            elif res.get("ok"):
                status = "pendiente_humano"
                detail = {"hash_verificado": True, "registro_g5": res.get("registro_id"), "duplicado": res.get("duplicado"),
                          "terceros_afectados": len(res.get("terceros_afectados") or []),
                          "sistemas_sin_tercero": res.get("sistemas_sin_tercero"),
                          "nota": "G5 lo registró con un borrador de comunicación; no envía nada sin una persona"}
            else:
                status, detail = "rechazado", {"motivo": res.get("error")}
        db.execute("INSERT INTO orchestrator.handoff (from_agent, to_agent, envelope, delivery_status, delivery_detail, "
                   "flow_run_id) VALUES (%s,%s,%s::jsonb,%s,%s::jsonb,%s)",
                   ("dsar", to, json.dumps(env, ensure_ascii=False), status, json.dumps(detail, ensure_ascii=False), rid))
        report.append({"to": to, "action": env.get("action"), "delivery": status, **detail})
    return {"case_id": case_id, "handoffs": report}


# ---------------------------------------------------------------- G5 -> G7
ESTADO_G5_A_G7 = {"Cumple": "implementado", "Parcial": "parcial"}


async def terceros_a_controles(rid: str, p: dict, steps: list) -> dict:
    org = p.get("organizacion", "unsa")
    rol = p.get("rol", "ambos")
    if "id_registro" in p:
        rid5 = p["id_registro"]
    else:
        reg = await _step("terceros", "registro", {"organizacion": org}, steps)
        if not reg.get("registros"):
            raise ValueError("No hay expedientes de G5: audita un contrato primero.")
        rid5 = reg["registros"][0]["id_registro"]
    async with httpx.AsyncClient(timeout=30) as c:
        d = (await c.get(f"{os.getenv('AGENT_G5_URL', 'http://agent-g5:5678')}/webhook/pims/registro/detalle",
                         params={"id": rid5})).json()
    ctrls = d["resultado"]["controles"]
    res5 = {**d["resultado"], **({"puntaje": reg["registros"][0].get("puntaje")} if "id_registro" not in p and reg.get("registros") else {})}
    _note(steps, "terceros", "detalle_expediente", "Entrega el detalle de su expediente (consulta de solo lectura)", f"Expediente {rid5}",
          f"{len(ctrls)} controles evaluados · puntaje {res5.get('puntaje', '—')} · {sum(1 for c in ctrls if c['estado'] in ESTADO_G5_A_G7)} cumplen o cumplen en parte")
    base = {"perfil": {"rol": rol, "organizacion": p.get("nombre_organizacion", "UNSA")}, "riesgos": []}
    before = await _step("controles", "ejecutar", {"operacion": "generar_soa", **base, "evidencias": []}, steps)
    evid = [{"control": c["control"], "estado": ESTADO_G5_A_G7[c["estado"]],
             "descripcion": f"[Agente de Terceros, expediente {rid5}] {c.get('evidencia') or c.get('observacion') or ''}"[:300]}
            for c in ctrls if c["estado"] in ESTADO_G5_A_G7]
    after = await _step("controles", "ejecutar", {"operacion": "generar_soa", **base, "evidencias": evid}, steps,
                        prep="El orquestador traduce los controles de G5 en evidencias para G7 (Cumple → implementado, Parcial → parcial) y se las entrega")
    rows = lambda o: {f["control"]: f for f in o["datos"]["soa"]}  # noqa: E731
    b, a = rows(before), rows(after)
    changed = [{"control": k, "antes": b[k]["estado"], "despues": a[k]["estado"]} for k in a if k in {e["control"] for e in evid} and a[k]["estado"] != b[k]["estado"]]
    in_catalog = [c["control"] for c in ctrls if c["control"] in a]
    # G7 reads its own evidence when none is sent, so "before" is not an empty baseline: what is checked is that each state
    # sent from G5 is the one G7 reports for that control
    # an A.3.x row is a compatibility alias: G7 records its evidence under the canonical control (A.5.x), so follow it
    canon = lambda c: (a[c].get("controles_canonicos") or [c])[0] if a[c].get("es_alias") else c  # noqa: E731
    reflejo = [{"control": e["control"], "registrado_en": canon(e["control"]), "enviado": e["estado"], "en_soa": a[canon(e["control"])]["estado"]}
               for e in evid if e["control"] in a and canon(e["control"]) in a]
    return {"expediente_g5": rid5, "controles_g5": len(ctrls), "controles_g5_en_catalogo_g7": len(in_catalog),
            "evidencias_enviadas_a_g7": len(evid), "controles_que_cambiaron_en_soa": changed,
            "estado_en_soa_de_lo_enviado": reflejo, "resumen_antes": before["datos"]["resumen"], "resumen_despues": after["datos"]["resumen"]}


# ---------------------------------------------------------------- G8 -> G1
async def incidente_a_formacion(rid: str, p: dict, steps: list) -> dict:
    inc = await _step("incidentes", "analizar", {"reporte": p["reporte"], "contexto": p.get("contexto", "demo/unsa-base")}, steps, wait=900)
    text = str(inc.get("resultado") or "")
    m = re.search(r"(?is)(lecciones aprendidas.*?)(?=\n#{1,3} |\Z)", text)
    lessons = (m.group(1) if m else text)[:1800]
    q = ("Un incidente reciente dejó estas lecciones aprendidas (solo referencias, sin datos personales):\n"
         f"{lessons}\n\nPropón 3 capacitaciones concretas de concientización para el personal, indicando a quién va dirigida cada una.")
    chat = await _step("formacion", "chat", {"mensaje": q}, steps,
                       prep="El orquestador extrae las lecciones aprendidas del informe de G8 (solo referencias, sin datos personales) y arma la pregunta para G1")
    return {"incidente_resumen": text[:400], "lecciones_enviadas_a_g1": lessons[:400], "recomendacion_g1": chat.get("text")}


# ---------------------------------------------------------------- G6 -> G4
async def inventario_a_auditoria(rid: str, p: dict, steps: list) -> dict:
    org = p.get("organizacion", "UNSA-DEMO")
    exp = await _step("inventario", "exportar_evidencia", {"organizacion": org}, steps)
    doc = (exp.get("data") or {})
    if not doc.get("contenido"):
        raise ValueError("El inventario está vacío: registra activos en G6 primero.")
    aud = await _step("auditoria", "auditar", {"nombre_archivo": doc.get("nombre_archivo", "inventario.json"),
                                               "contenido": doc["contenido"]}, steps,
                      prep="El orquestador entrega a G4 el documento que preparó G6, tal cual y con su SHA-256")
    return {"documento": doc.get("nombre_archivo"), "sha256_g6": doc.get("sha256"), "enviado_por_g6": doc.get("enviado"),
            "severidad_propuesta_g4": aud.get("severidad"), "sha256_g4": aud.get("sha256"),
            "nota": "Dictamen propuesto por G4: requiere validación de un auditor humano"}


# ---------------------------------------------------------------- G6 -> G2
def _declared(ctx: dict, key: str) -> str:
    v = (ctx.get(key) or {}).get("valor")
    v = ", ".join(v) if isinstance(v, list) else v
    return v if v and v != "Por determinar" else "no declarado"


async def inventario_a_riesgos(rid: str, p: dict, steps: list) -> dict:
    org = p.get("organizacion", "UNSA-DEMO")
    inv = (await _step("inventario", "consultar_inventario", {"organizacion": org}, steps)).get("data") or {}
    activos = inv.get("activos") or []
    if not activos:
        raise ValueError("El inventario está vacío: registra activos en G6 primero.")
    want = (p.get("sistema") or "").strip().lower()
    pool = [a for a in activos if want in str(a.get("sistema", "")).lower()] if want else activos
    if not pool:
        raise ValueError(f"Ningún activo del inventario coincide con «{p['sistema']}».")
    pii = lambda a: [c for c in a.get("campos", []) if c.get("es_pii")]  # noqa: E731
    a = max(pool, key=lambda x: len(pii(x)))                     # the system exposing the most personal-data fields
    ctx = a.get("contexto") or {}
    campos = [f"{c['nombre']} ({c.get('categoria')})" for c in pii(a)] or ["ningún campo clasificado como dato personal todavía"]
    resumen = {"sistema": a.get("sistema"), "campos_personales": campos, "total_campos": len(a.get("campos", [])),
               "finalidad": _declared(ctx, "finalidad"), "titulares": _declared(ctx, "titulares"), "responsable": _declared(ctx, "responsable"),
               "base_juridica": _declared(ctx, "base_juridica"), "retencion": _declared(ctx, "retencion"),
               "almacenamiento": _declared(ctx, "almacenamiento"), "transferencias": _declared(ctx, "transferencias"),
               "validado_por_persona": not a.get("requiere_validacion", True)}
    q = ("Necesito una evaluación de riesgos de privacidad (ISO/IEC 27701:2025, cláusula 6.1.2) de este sistema de información "
         "de una universidad. Solo conozco los NOMBRES de los campos, no sus valores.\n"
         f"- Sistema: {resumen['sistema']}\n- Campos de datos personales: {', '.join(campos)} (de {resumen['total_campos']} campos)\n"
         f"- Finalidad: {resumen['finalidad']}\n- Titulares: {resumen['titulares']}\n- Responsable: {resumen['responsable']}\n"
         f"- Base jurídica: {resumen['base_juridica']}; retención: {resumen['retencion']}; almacenamiento: {resumen['almacenamiento']}; "
         f"transferencias: {resumen['transferencias']}\n"
         "Lo que figura como «no declarado» es información que falta. Identifica los 5 riesgos de privacidad más relevantes, con "
         "probabilidad, impacto y nivel de cada uno, y propón un tratamiento. Indica qué información faltante cambiaría la evaluación.")
    chat = await _step("riesgos", "chat", {"message": q, "sessionId": f"flujo-{rid[:8]}-g6-g2"}, steps, wait=900,
                       prep=f"El orquestador elige el sistema con más datos personales ({resumen['sistema']}) y arma la pregunta con nombres de campos, finalidad y titulares; nunca valores")
    return {"activo": a.get("id"), "sistema_evaluado": resumen["sistema"], "enviado_a_g2": resumen,
            "evaluacion_g2": chat.get("answer") or chat.get("text") or chat.get("output"),
            "nota": "Evaluación propuesta por G2 a partir de nombres de campos y contexto declarado: la valida una persona. No se enviaron valores de datos."}


# ---------------------------------------------------------------- the 8 agents in one realistic case
CONTRATO_DEMO = (
    "CONTRATO DE ENCARGO DE TRATAMIENTO DE DATOS PERSONALES entre la Universidad Nacional de San Agustin (Responsable) y NubeAcademica SAC (Encargado). "
    "Cláusula 5. Subencargados: El Encargado divulgará por escrito la lista de subencargados y sus países de tratamiento antes de la firma, solo contratará "
    "subencargados con autorización previa del Responsable, les impondrá por contrato las mismas obligaciones de este DPA y avisará de cualquier cambio con "
    "30 días de anticipación, pudiendo el Responsable objetar. Cláusula 8. Gestión de incidentes: El Encargado mantendrá un plan formal de gestión de "
    "incidentes de seguridad con roles, procedimiento de detección, contención y escalamiento, y probado anualmente. Cláusula 9. Notificación de brechas: "
    "El Encargado notificará al Responsable todo incidente que afecte datos personales en un máximo de 24 horas desde su conocimiento, indicando naturaleza, "
    "categorías y volumen de datos y titulares, consecuencias probables y medidas adoptadas. Cláusula 3. El tratamiento se hará únicamente según "
    "instrucciones documentadas del Responsable. Cláusula 12. Al terminar el contrato el Encargado devolverá o eliminará los datos en 30 días con "
    "certificado de eliminación. Vigencia: 1 de enero de 2026 a 31 de diciembre de 2027.")


async def _wait_decision(case_id: str, steps: list, minutes: int) -> str:
    """Pauses the flow until a PERSON verifies the identity and decides the case in /revision. The platform never decides."""
    adapter = orch.get_adapter("dsar")
    st = steps.begin({"agent": "dsar", "action": "esperar_decision", "execution_id": None, "status": "running",
                      "titulo": "Espera a que una persona (DPO) verifique la identidad y decida el caso",
                      "lee": f"Caso {case_id}: identidad pendiente. Ninguna decisión la toma el sistema.",
                      "accion_humana": {"texto": "Entra a «Revisión humana» como DPO, pulsa «Verificar identidad» y luego «Aprobar» en el caso indicado.",
                                        "ruta": "/revision"},
                      "prep": "El orquestador pausa el flujo: la decisión sobre un derecho de un titular es siempre humana", "inicio": _now()})
    t0 = asyncio.get_event_loop().time()
    last = ""
    while asyncio.get_event_loop().time() - t0 < minutes * 60:
        try:
            s = await adapter._call("dsar_estado", {"case_id": case_id})
            status = str((s[0] if isinstance(s, list) else s).get("status", ""))
        except Exception as e:  # noqa: BLE001
            status = f"error: {type(e).__name__}"
        if status != last:
            last = status
            steps.finish(st, actividad_final=[*(st.get("actividad_final") or []), f"Estado del caso: {status}"])
        if status in ("APPROVED", "REJECTED"):
            steps.finish(st, status="succeeded", segundos=round(asyncio.get_event_loop().time() - t0, 1),
                         produce=f"Decisión humana registrada: {status}")
            return status
        await asyncio.sleep(5)
    steps.finish(st, status="pendiente", segundos=round(asyncio.get_event_loop().time() - t0, 1),
                 produce=f"Nadie decidió en {minutes} min: el caso sigue pendiente. Se continúa sin los handoffs.")
    return "PENDIENTE"


async def caso_integral(rid: str, p: dict, steps: list) -> dict:
    org = p.get("organizacion", "UNSA-DEMO")
    # 1 · G6: what is inventoried about the affected system
    inv = (await _step("inventario", "consultar_inventario", {"organizacion": org}, steps)).get("data") or {}
    activos = inv.get("activos") or []
    if not activos:
        raise ValueError("El inventario está vacío: carga los datos de ejemplo de G6 primero (scripts/seed_demo_data.py).")
    want = (p.get("sistema") or "SISACAD").lower()
    pii = lambda a: [c for c in a.get("campos", []) if c.get("es_pii")]  # noqa: E731
    a = next((x for x in activos if want in str(x.get("sistema", "")).lower()), None) or max(activos, key=lambda x: len(pii(x)))
    sistema, ctx = a.get("sistema"), a.get("contexto") or {}
    campos = [c["nombre"] for c in pii(a)]
    reporte = p.get("reporte") or (f"Un funcionario de la Dirección de Estudios envió por error una hoja de cálculo extraída de {sistema} con DNI y notas de "
                                   "300 estudiantes a una lista externa de correo operada por el proveedor NubeAcademica SAC.")
    # 2 · G8 analyses the incident while G5 audits the provider's contract (independent, so in parallel)
    g8, g5 = await asyncio.gather(
        _step("incidentes", "analizar", {"reporte": reporte, "contexto": p.get("contexto", "demo/unsa-base")}, steps, wait=900,
              prep=f"El orquestador toma el sistema afectado del inventario de G6 ({sistema}) y se lo plantea a G8 como incidente"),
        _step("terceros", "auditar", {"organizacion": "unsa", "contrato_texto": p.get("contrato") or CONTRATO_DEMO}, steps, wait=900,
              prep="En paralelo, el orquestador pide a G5 auditar el contrato del proveedor que operó la lista externa"),
        return_exceptions=True)
    for r in (g8, g5):
        if isinstance(r, Exception):
            raise r
    exp = await _step("incidentes", "expediente", {"id": g8.get("incidente")}, steps)
    sev = _severidad_g8(exp)
    texto = str(g8.get("resultado") or "")
    m = re.search(r"(?is)(lecciones aprendidas.*?)(?=\n#{1,3} |\Z)", texto)
    lecciones = (m.group(1) if m else texto)[:1500]
    # 3 · G1 and G2 react to the incident (independent, in parallel)
    q1 = ("Un incidente reciente dejó estas lecciones aprendidas (solo referencias, sin datos personales):\n"
          f"{lecciones}\n\nPropón 3 capacitaciones concretas de concientización para el personal, indicando a quién va dirigida cada una.")
    q2 = (f"Se produjo un incidente en el sistema «{sistema}» de una universidad: un envío por error de datos de estudiantes a una lista externa. "
          f"Severidad según el agente de incidentes: {sev}. Campos personales del sistema: {', '.join(campos) or 'no clasificados'}. "
          f"Finalidad declarada: {_declared(ctx, 'finalidad')}. Reevalúa los riesgos de privacidad de este sistema (ISO/IEC 27701, cláusula 6.1.2) "
          "tras el incidente: 3 riesgos principales con probabilidad, impacto, nivel y tratamiento propuesto.")
    g1, g2 = await asyncio.gather(
        _step("formacion", "chat", {"mensaje": q1}, steps, prep="El orquestador extrae las lecciones aprendidas del informe de G8 y se las entrega a G1"),
        _step("riesgos", "chat", {"message": q2, "sessionId": f"integral-{rid[:8]}"}, steps, wait=900,
              prep="En paralelo, el orquestador pide a G2 reevaluar el riesgo del sistema afectado con la severidad que calculó G8"),
        return_exceptions=True)
    for r in (g1, g2):
        if isinstance(r, Exception):
            raise r
    # 4 · G7: evidence from G5 (the provider's contract) and from G8 (the incident response, still a draft) into the SoA
    ex5 = g5.get("expediente") or {}
    ctrls = (ex5.get("resultado") or {}).get("controles") or []
    evid = [{"control": c["control"], "estado": ESTADO_G5_A_G7[c["estado"]],
             "descripcion": f"[Agente de Terceros, contrato de NubeAcademica SAC] {c.get('evidencia') or c.get('observacion') or ''}"[:300]}
            for c in ctrls if c.get("estado") in ESTADO_G5_A_G7]
    evid += [{"control": "A.5.25", "estado": "parcial", "descripcion": f"[Agente de Incidentes] Evaluación de severidad hecha en el expediente {g8.get('incidente')} ({sev}); pendiente de validación humana"},
             {"control": "A.5.27", "estado": "parcial", "descripcion": f"[Agente de Incidentes] Lecciones aprendidas redactadas en el expediente {g8.get('incidente')}; sin capacitar todavía"}]
    base = {"perfil": {"rol": "ambos", "organizacion": "UNSA"}, "riesgos": []}
    antes = await _step("controles", "ejecutar", {"operacion": "generar_soa", **base, "evidencias": []}, steps)
    despues = await _step("controles", "ejecutar", {"operacion": "generar_soa", **base, "evidencias": evid}, steps,
                          prep="El orquestador traduce los resultados de G5 y del expediente de G8 en evidencias para G7 (Cumple → implementado, lo propuesto → parcial)")
    rows = {f["control"]: f for f in despues["datos"]["soa"]}
    canon = lambda c: (rows[c].get("controles_canonicos") or [c])[0] if rows[c].get("es_alias") else c  # noqa: E731
    reflejo = [{"control": e["control"], "registrado_en": canon(e["control"]), "enviado": e["estado"], "en_soa": rows[canon(e["control"])]["estado"]}
               for e in evid if e["control"] in rows and canon(e["control"]) in rows]
    # 5 · G3: a student whose data was exposed exercises the right of access → needs a human decision
    hoy = datetime.now(timezone.utc).date().isoformat()
    caso = await _step("dsar", "dsar_crear_caso", {"principal_id": p.get("titular", "person-001"), "request_types": ["access"], "policy_id": "PE-LEY29733",
                                                   "received_at": hoy, "identity_status": "pending", "identity_reference": "",
                                                   "request_text": f"Mi información pudo haber sido expuesta en el incidente de {sistema}; solicito acceso a mis datos (caso ficticio)."},
                       steps, prep="Un titular afectado ejerce su derecho de acceso: el orquestador registra la solicitud en G3")
    case_id = caso.get("case_id")
    decision = await _wait_decision(case_id, steps, int(p.get("espera_minutos", 30)))
    handoffs = None
    if decision in ("APPROVED", "REJECTED"):
        try:
            handoffs = await dsar_handoffs(rid, {"case_id": case_id, "organizacion": org}, steps)
        except ValueError as e:        # a rejected case may have produced no handoffs
            handoffs = {"case_id": case_id, "handoffs": [], "nota": str(e)}
    # 6 · G6 exports the inventory and G4 audits one consolidated evidence package of the whole case
    exp6 = (await _step("inventario", "exportar_evidencia", {"organizacion": org}, steps)).get("data") or {}
    paquete = {"caso": "Incidente en " + str(sistema), "generado": _now(),
               "inventario": {"documento": exp6.get("nombre_archivo"), "sha256": exp6.get("sha256"), "sistema": sistema, "campos_personales": campos},
               "incidente": {"id": g8.get("incidente"), "severidad": sev, "limite_notificacion": exp.get("limite"), "documentos": exp.get("files")},
               "terceros": {"proveedor": "NubeAcademica SAC", "controles_evaluados": len(ctrls), "aprobacion": (ex5.get("resultado") or {}).get("aprobacion")},
               "controles": {"evidencias_enviadas": len(evid), "reflejo_en_soa": reflejo},
               "derechos": {"caso": case_id, "decision": decision, "handoffs": [{"a": h.get("to"), "entrega": h.get("delivery")} for h in (handoffs or {}).get("handoffs", [])]},
               "nota": "Solo referencias, hashes y estados: ningún valor de datos personales"}
    aud = await _step("auditoria", "auditar", {"nombre_archivo": f"paquete-caso-{rid[:8]}.json", "contenido": json.dumps(paquete, ensure_ascii=False, indent=2, default=str)},
                      steps, prep="El orquestador reúne las referencias de los siete agentes en un solo paquete y lo entrega a G4 para su dictamen")
    return {"sistema": sistema, "incidente": g8.get("incidente"), "severidad": sev, "caso_dsar": case_id, "decision_humana": decision,
            "proveedor_auditado": "NubeAcademica SAC", "controles_reflejados_en_g7": reflejo,
            "recomendacion_g1": g1.get("text"), "evaluacion_g2": g2.get("answer") or g2.get("text"),
            "handoffs": (handoffs or {}).get("handoffs", []), "severidad_propuesta_g4": aud.get("severidad"), "sha256_g4": aud.get("sha256"),
            "nota": "Todo lo que proponen los agentes lo valida una persona; los datos del caso son ficticios"}


# ---------------------------------------------------------------- G5 -> G2
NIVEL = {"B": "bajo", "M": "medio", "A": "alto", "C": "crítico"}


async def terceros_a_riesgos(rid: str, p: dict, steps: list) -> dict:
    cart = await _step("terceros", "cartera", {}, steps)
    props = cart.get("riesgos_propuestos") or []
    if not props:
        raise ValueError("G5 no tiene propuestas de riesgo: solo se generan con un dictamen «No recomendable» o una banda «Riesgo alto».")
    want = (p.get("id_registro") or "").strip()
    pr = next((x for x in props if x.get("id_registro") == want), None) if want else \
        next((x for x in props if x.get("estado") == "propuesto"), props[0])
    if not pr:
        raise ValueError(f"No hay propuesta de riesgo para el expediente «{want}».")
    q = ("El agente de Terceros (G5) auditó el contrato de encargo de tratamiento de un proveedor y propone este riesgo de "
         "privacidad para el registro de riesgos (ISO/IEC 27701:2025, cláusula 6.1.2). Solo hay datos de la empresa, ninguno personal.\n"
         f"- Proveedor: {pr['tercero']} (contrato {pr['contrato']}, expediente {pr['id_registro']})\n"
         f"- Riesgo: {pr['titulo']}\n- Escenario: {pr['amenaza']}\n"
         f"- Controles críticos del Anexo A sin garantizar: {', '.join(pr.get('controles') or []) or 'ninguno'}\n"
         f"- Estimación de G5 (reglas fijas): probabilidad {NIVEL.get(pr['probabilidad'])}, impacto {NIVEL.get(pr['impacto'])}, "
         f"nivel {NIVEL.get(pr['nivel'])}\n- Tratamiento sugerido: {pr['tratamiento']}\n"
         "Valida o corrige la probabilidad, el impacto y el nivel, propone el tratamiento (mitigar, transferir, evitar o aceptar) "
         "con 3 acciones concretas y di qué información adicional del proveedor cambiaría tu evaluación.")
    chat = await _step("riesgos", "chat", {"message": q, "sessionId": f"flujo-{rid[:8]}-g5-g2"}, steps, wait=900,
                       prep=f"El orquestador toma la propuesta de G5 sobre {pr['tercero']} (nivel {NIVEL.get(pr['nivel'])}) y la convierte en la pregunta para G2")
    resp = chat.get("answer") or chat.get("text") or chat.get("output") or ""
    db.execute("UPDATE demo.g5_riesgo_propuesto SET estado = 'enviado_g2', respuesta_g2 = %s, flujo_id = %s, enviado_at = now() "
               "WHERE id = %s", (str(resp)[:20000], rid, pr["id"]))
    _note(steps, "terceros", "registrar_respuesta_g2", "Guarda la respuesta de G2 junto a su propuesta de riesgo",
          f"Propuesta {pr['id']} ({pr['tercero']})", "Estado: enviado_g2 (la acepta o descarta una persona)")
    return {"propuesta_g5": pr, "evaluacion_g2": resp,
            "nota": "Riesgo propuesto por G5 con reglas fijas y evaluado por G2: lo acepta, trata o descarta una persona (DPO)."}


FLOWS = {"caso_integral": caso_integral, "terceros_a_riesgos": terceros_a_riesgos, "inventario_a_riesgos": inventario_a_riesgos, "inventario_a_auditoria": inventario_a_auditoria, "dsar_handoffs": dsar_handoffs, "terceros_a_controles": terceros_a_controles,
         "incidente_a_formacion": incidente_a_formacion}
