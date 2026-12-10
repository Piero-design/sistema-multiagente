"""Read-only proxy for Group 7's indicator views: /api/g7/indicadores/* -> agent-g7 /api/indicadores/*.

The page /agentes/controles (frontend/pages/controles.js) draws the PIMS dashboard, the gap and the differentiated
alerts with the platform's own styles; this router only forwards a whitelist of the agent's JSON routes,
plus the Word report of the PIMS indicators (DOC-G7-02), passed through as a file download.
Like the G1 proxy, it is outside the orchestration layer: it never touches the orchestrator, the flows or
ADAPTERS["controles"], and the agent only reads PostgreSQL (read-only role agente_g7). The alerts are drafts:
the agent sends no e-mail.
"""
from __future__ import annotations

import os
import re
from urllib.parse import quote

import httpx
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse, Response

router = APIRouter(prefix="/api/g7", tags=["g7-indicadores-ui"])

TIMEOUT = float(os.getenv("AGENT_TIMEOUT_SECONDS", "600"))
_DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

_ROUTES: list[tuple[str, re.Pattern[str]]] = [
    (m, re.compile(p)) for m, p in [
        ("GET", r"indicadores/(?:dashboard|sedes|brecha|vencidos)"),
        ("GET", r"indicadores/serie/[A-Za-z0-9_]{1,80}"),
        ("GET", r"indicadores/informe-docx"),
        ("POST", r"indicadores/(?:preguntar|alertas)"),
    ]
]


def _base() -> str:
    return os.getenv("AGENT_G7_URL", "http://agent-g7:5007").rstrip("/")


def allowed(method: str, path: str) -> bool:
    return any(method == m and rx.fullmatch(path) for m, rx in _ROUTES)


@router.api_route("/{path:path}", methods=["GET", "POST"])
async def proxy(path: str, request: Request):
    path = path.strip("/")
    if not allowed(request.method, path):
        raise HTTPException(404, "Ruta de G7 no disponible a través de la plataforma")
    url = f"{_base()}/api/{'/'.join(quote(seg, safe='') for seg in path.split('/'))}"
    body = await request.body() if request.method == "POST" else None
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(TIMEOUT, connect=10.0)) as client:
            r = await client.request(request.method, url, content=body,
                                     headers={"content-type": "application/json"} if body else None)
    except httpx.HTTPError as exc:
        raise HTTPException(502, f"El agente G7 no responde ({type(exc).__name__})") from None
    if r.status_code == 200 and r.headers.get("content-type", "").startswith(_DOCX):
        return Response(r.content, media_type=_DOCX, headers={
            "Content-Disposition": r.headers.get(
                "content-disposition", "attachment; filename=Informe_de_indicadores_del_PIMS_UNSA.docx")})
    try:
        data = r.json()
    except ValueError:
        raise HTTPException(502, f"Respuesta no válida del agente G7 (HTTP {r.status_code})") from None
    return JSONResponse(data, status_code=r.status_code)
