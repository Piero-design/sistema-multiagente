"""Backend API for the unified frontend."""
from __future__ import annotations

import hmac
import os
import asyncio

import httpx
from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel

from backend.adapters.agents import ADAPTERS
from backend.api.controles_ui import router as controles_router
from backend.api.incidentes_ui import router as incidentes_router
from backend.api.formacion_ui import router as formacion_router
from backend.api.audits_actions import router as g4_router
from backend.api.human import router as human_router
from backend.api.riesgos_ui import router as riesgos_router
from backend.orchestrator import flows, orchestrator as orch
from backend.services import db, documents

app = FastAPI(title="Plataforma multiagente PIMS")
app.include_router(human_router)
app.include_router(formacion_router)   # G1 own UI (/api/g1/*): isolated, outside the orchestrator
app.include_router(riesgos_router)     # G2 ISO Studio exports (/api/g2/*); its chat goes through the orchestrator
app.include_router(g4_router)
app.include_router(controles_router)   # G7 indicators (/api/g7/indicadores/*): read-only, outside the orchestrator
app.include_router(incidentes_router)   # G8: descarga de los .docx del expediente (/api/g8/*), solo lectura
GATEWAY = os.getenv("GATEWAY_URL", "http://llm-gateway:8080")


class ExecuteBody(BaseModel):
    action: str
    input: dict = {}


@app.get("/api/health")
async def health():
    return {"ok": True}


@app.get("/api/agents")
async def agents():
    return await orch.health_all()


@app.get("/api/agents/{agent_id}")
async def agent(agent_id: str):
    try:
        a = orch.get_adapter(agent_id)
    except KeyError:
        raise HTTPException(404, "Agente desconocido")
    return {**a.get_info(), **await a.health_check(), "capabilities": a.get_capabilities()}


@app.post("/api/agents/{agent_id}/execute", status_code=202)
async def execute(agent_id: str, body: ExecuteBody):
    try:
        return {"execution_id": orch.submit(agent_id, body.action, body.input)}
    except KeyError:
        raise HTTPException(404, "Agente desconocido")
    except ValueError as e:
        raise HTTPException(422, str(e))


@app.post("/api/agents/controles/exportar-docx")
@app.get("/api/agents/controles/exportar-docx")
async def exportar_docx_controles(body: dict | None = None):
    try:
        a = orch.get_adapter("controles")
    except KeyError:
        raise HTTPException(404, "Agente controles desconocido")
    async with httpx.AsyncClient(timeout=120) as client:
        try:
            r = await client.post(f"{a.base}/api/controles/exportar-docx", json=body or {})
        except Exception as exc:
            raise HTTPException(502, f"No se pudo conectar con el agente G7: {exc}")
        if r.status_code >= 400:
            raise HTTPException(r.status_code, f"G7 error {r.status_code}: {r.text[:300]}")
        return Response(
            content=r.content,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={
                "Content-Disposition": 'attachment; filename="Declaracion_de_Aplicabilidad_ISO_27701_UNSA.docx"',
                "Access-Control-Expose-Headers": "Content-Disposition",
            },
        )


@app.get("/api/executions")
async def executions(agent_id: str | None = None, limit: int = 50):
    return orch.get_history(agent_id, min(limit, 200))


@app.get("/api/executions/{eid}")
async def execution(eid: str):
    s = orch.get_status(eid)
    if not s:
        raise HTTPException(404, "No existe")
    return {**s, **{k: v for k, v in (orch.get_result(eid) or {}).items() if k == "result"}}


def _exec_docs(eid: str) -> list[dict]:
    s = orch.get_status(eid)
    if not s:
        raise HTTPException(404, "No existe")
    out = ((orch.get_result(eid) or {}).get("result") or {}).get("output")
    return documents.extract(s["agent_id"], s["action"], out) if out is not None else []


@app.get("/api/executions/{eid}/documentos")
async def execution_documents(eid: str):
    return documents.listing(_exec_docs(eid))


@app.get("/api/executions/{eid}/documentos/{n}")
async def execution_document(eid: str, n: int):
    docs = _exec_docs(eid)
    if not 0 <= n < len(docs):
        raise HTTPException(404, "No existe ese documento")
    return docs[n]


@app.get("/api/activity")
async def activity(limit: int = 100):
    return {"events": orch.activity(min(limit, 500)), **orch.stats()}


@app.get("/api/system")
async def system():
    llm: dict = {"ok": False}
    try:
        async with httpx.AsyncClient(timeout=60) as c:
            h = (await c.get(f"{GATEWAY}/health")).json()
            m = (await c.get(f"{GATEWAY}/metrics")).json()
            teams = (await c.get(f"{GATEWAY}/teams")).json()
        llm = {"ok": True, **h, "last_latency_ms": m.get("last_latency_ms"), "requests": m["requests"],
               "errors": m["errors"], "avg_latency_ms": m["avg_latency_ms"],
               "prompt_tokens": m["prompt_tokens"], "completion_tokens": m["completion_tokens"],
               "shared_fallback": teams["shared_fallback"], "teams": teams["teams"]}
    except Exception as e:  # noqa: BLE001
        llm = {"ok": False, "error": type(e).__name__}
    return {"llm": llm, "database": db.ping()}


@app.post("/api/system/llm/probe")
async def probe():
    async with httpx.AsyncClient(timeout=120) as c:
        r = await c.get(f"{GATEWAY}/probe")
    return r.json()


class FlowBody(BaseModel):
    params: dict = {}


@app.post("/api/flows/{flow}", status_code=202)
async def start_flow(flow: str, body: FlowBody):
    try:
        return {"flow_run_id": flows.start(flow, body.params)}
    except KeyError:
        raise HTTPException(404, "Flujo desconocido")


@app.get("/api/flows")
async def list_flows():
    return {"available": list(flows.FLOWS), "history": flows.history(), "handoffs": flows.handoffs()}


@app.get("/api/flows/{rid}")
async def get_flow(rid: str):
    r = flows.get(rid)
    if not r:
        raise HTTPException(404, "No existe")
    return r


# ---------------------------------------------------------------- each team sets its own Gemini key
class TeamKeyBody(BaseModel):
    code: str
    key: str = ""


def _check_team_code(team: str, code: str) -> None:
    if team not in [f"g{i}" for i in range(1, 9)]:
        raise HTTPException(404, "Equipo desconocido")
    expected = os.getenv(f"TEAM_CODE_{team.upper()}", "").strip()
    if not expected:
        raise HTTPException(403, "Este equipo todavía no tiene código de acceso: pídelo al administrador de la plataforma.")
    if not hmac.compare_digest(expected.encode(), code.strip().encode()):
        import time
        time.sleep(1.5)                       # slows down guessing
        raise HTTPException(403, "Código de equipo incorrecto")


async def _gateway_key(method: str, team: str, body: dict | None = None):
    async with httpx.AsyncClient(timeout=40) as c:
        r = await c.request(method, f"{GATEWAY}/teams/{team}/key", json=body,
                            headers={"X-Admin-Token": os.getenv("GATEWAY_ADMIN_TOKEN", "")})
    if r.status_code >= 400:
        detail = r.json().get("error") if r.headers.get("content-type", "").startswith("application/json") else r.text[:200]
        raise HTTPException(r.status_code if r.status_code < 500 else 502, detail or "No se pudo guardar la clave")
    return r.json()


@app.post("/api/teams/{team}/key")
async def set_team_key(team: str, b: TeamKeyBody):
    _check_team_code(team, b.code)
    res = await _gateway_key("PUT", team, {"key": b.key})
    orch._event(None, "plataforma", "team_key_set", f"equipo {team.upper()} configuró su clave de Gemini")
    return {"ok": True, "team": team, "key_source": res.get("key_source")}


@app.delete("/api/teams/{team}/key")
async def delete_team_key(team: str, b: TeamKeyBody):
    _check_team_code(team, b.code)
    res = await _gateway_key("DELETE", team)
    orch._event(None, "plataforma", "team_key_removed", f"equipo {team.upper()} quitó su clave de Gemini")
    return {"ok": True, "team": team, "key_source": res.get("key_source")}
