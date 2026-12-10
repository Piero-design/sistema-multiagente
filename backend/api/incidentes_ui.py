"""G8 (Incidentes y brechas): descarga de los documentos Word del expediente desde la plataforma.

El agente G8 ya genera el .docx de cada documento (plantilla del ingeniero) y el .zip del expediente. Esta ruta solo las
reenvía, en lectura (GET), para que la página «Incidentes y brechas» de PIMS pueda ofrecerlas. No expone nada más de G8.
"""
from __future__ import annotations

import os
import re
from urllib.parse import quote

import httpx
from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

router = APIRouter(prefix="/api/g8", tags=["g8-descargas"])

TIMEOUT = float(os.getenv("AGENT_TIMEOUT_SECONDS", "600"))
_DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
_ID = re.compile(r"[\w.-]{1,120}")
_NOMBRE = re.compile(r"\d\d-[\w-]{1,80}\.docx")


def _base() -> str:
    return os.getenv("AGENT_G8_URL", "http://agent-g8:3100").rstrip("/")


def id_valido(valor: str) -> bool:
    return bool(_ID.fullmatch(valor)) and ".." not in valor


def nombre_valido(valor: str) -> bool:
    return bool(_NOMBRE.fullmatch(valor))


async def _pedir(ruta: str) -> httpx.Response:
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(TIMEOUT, connect=10.0)) as client:
            return await client.get(f"{_base()}{ruta}")
    except httpx.HTTPError as exc:
        raise HTTPException(502, f"El agente G8 no responde ({type(exc).__name__})") from None


@router.get("/expediente/{inc}/docx.zip")
async def expediente_zip(inc: str):
    if not id_valido(inc):
        raise HTTPException(400, "Identificador de expediente no válido")
    r = await _pedir(f"/api/expediente/{quote(inc, safe='')}/docx.zip")
    if r.status_code != 200:
        raise HTTPException(r.status_code if r.status_code < 500 else 502, "No se pudo descargar el expediente")
    return Response(r.content, media_type="application/zip",
                    headers={"Content-Disposition": f'attachment; filename="{inc}-docx.zip"'})


@router.get("/expediente/{inc}/docx/{nombre}")
async def documento_docx(inc: str, nombre: str):
    if not id_valido(inc) or not nombre_valido(nombre):
        raise HTTPException(400, "Expediente o documento no válido")
    r = await _pedir(f"/api/expediente/{quote(inc, safe='')}/docx/{quote(nombre, safe='')}")
    if r.status_code != 200:
        raise HTTPException(r.status_code if r.status_code < 500 else 502, "No se pudo descargar el documento")
    return Response(r.content, media_type=_DOCX, headers={"Content-Disposition": f'attachment; filename="{nombre}"'})
