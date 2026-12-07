"""Isolated proxy for Group 1's own interface: /api/g1/* -> agent-g1 (its native REST API).

It serves the compiled Vue app at /g1-app/ (dashboards, nominal evaluations, calendar, exports, HITL chat).
By design it is NOT part of the orchestration layer:
- it imports neither the orchestrator nor the flows, and never writes orchestrator.* or demo.core_securitylog;
- it does not touch ADAPTERS["formacion"] nor /api/agents/formacion/execute (the MVP contract stays as is);
- only a whitelist of the agent's routes is forwarded; the user's own G1 JWT travels in Authorization, untouched,
  and is independent from the human-review session of the platform (HUMAN_USERS).
"""
from __future__ import annotations

import os
import re
from urllib.parse import quote

import httpx
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse
from starlette.background import BackgroundTask

router = APIRouter(prefix="/api/g1", tags=["g1-formacion-ui"])

TIMEOUT = float(os.getenv("AGENT_TIMEOUT_SECONDS", "600"))
_SEG = r"(?!\.{1,2}(?:/|$))[^/]+"      # one path segment, never "." or ".."

# (methods, path regex without leading slash) — the agent's routes the Vue app uses, nothing else.
_ROUTES: list[tuple[frozenset[str], re.Pattern[str]]] = [
    (frozenset(m.split()), re.compile(p.replace("{s}", _SEG))) for m, p in [
        ("POST", r"auth/login"),
        ("GET", r"auth/me"),
        ("GET POST", r"chat/conversaciones"),
        ("GET", r"chat/conversaciones/{s}"),
        ("POST", r"chat"),
        ("POST", r"chat/approve"),
        ("GET", r"dashboard/(?:estado|comparativa|brechas|heatmap|radar)"),
        ("POST", r"dashboard/(?:brechas|heatmap|radar)/diagnosticar"),
        ("GET", r"admin/correos"),
        ("GET", r"formularios"),
        ("GET", r"mis-evaluaciones"),
        ("GET POST", r"formularios/responder/{s}"),
        ("GET POST", r"formularios/responder-sesion/{s}"),
        ("GET", r"formularios/{s}/resultados"),
        ("POST", r"formularios/{s}/nivelacion/{s}"),
        ("GET", r"eventos/calendario"),
        ("POST", r"eventos/calendario/{s}/asistencia"),
        ("GET", r"eventos/calendario/{s}/ics"),
        ("GET", r"exportar/(?:plan-capacitacion|muestra-registro|brechas)"),
        ("GET", r"exportar/formulario/{s}"),
        ("GET", r"evidencias/{s}/descargar"),
        ("POST", r"integracion/evento-pims"),
        ("GET", r"integracion/campanas"),
        ("GET", r"integracion/campanas/{s}"),
        ("POST", r"integracion/campanas/{s}/despachar"),
        ("GET", r"integracion/(?:indicadores|soa/a3-17|plan-capacitacion/descargar)"),
        ("GET", r"health"),
    ]
]

_FWD_REQUEST = ("authorization", "content-type", "accept", "accept-language")
_FWD_RESPONSE = ("content-type", "content-disposition", "cache-control", "content-length")


def _base() -> str:
    return os.getenv("AGENT_G1_URL", "http://agent-g1:8000").rstrip("/")


def allowed(method: str, path: str) -> bool:
    return any(method in methods and rx.fullmatch(path) for methods, rx in _ROUTES)


@router.api_route("/{path:path}", methods=["GET", "POST"])
async def proxy(path: str, request: Request):
    path = path.strip("/")
    if not allowed(request.method, path):
        raise HTTPException(404, "Ruta de G1 no disponible a través de la plataforma")
    url = f"{_base()}/{'/'.join(quote(seg, safe='') for seg in path.split('/'))}"
    if request.url.query:
        url += f"?{request.url.query}"
    headers = {k: v for k, v in request.headers.items() if k.lower() in _FWD_REQUEST}
    body = await request.body() if request.method == "POST" else None

    client = httpx.AsyncClient(timeout=httpx.Timeout(TIMEOUT, connect=10.0))
    try:
        upstream = await client.send(client.build_request(request.method, url, headers=headers, content=body),
                                     stream=True)
    except httpx.HTTPError as exc:
        await client.aclose()
        raise HTTPException(502, f"El agente G1 no responde ({type(exc).__name__})") from None

    async def close() -> None:
        await upstream.aclose()
        await client.aclose()

    out = {k: v for k, v in upstream.headers.items() if k.lower() in _FWD_RESPONSE}
    if "content-disposition" in {k.lower() for k in out}:
        out["Access-Control-Expose-Headers"] = "Content-Disposition"
    if upstream.headers.get("content-type", "").startswith("text/event-stream"):
        out.pop("content-length", None)
        out.update({"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})   # SSE token by token
    return StreamingResponse(upstream.aiter_raw(), status_code=upstream.status_code, headers=out,
                             background=BackgroundTask(close))
