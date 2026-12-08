"""Authenticated write bridge for G4. Models cannot invoke these human-decision endpoints via the adapter."""

import os
import uuid
from datetime import date
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
import httpx
from backend.services import auth

router = APIRouter(prefix="/api/human/auditoria", tags=["G4 human decisions"])


class Progress(BaseModel):
    avance: int = Field(ge=0, le=100)
    evidencia: str = Field(min_length=10, max_length=4000)


class Notices(BaseModel):
    desde: int = Field(default=2024, ge=2000, le=2100)
    hasta: int = Field(default=2026, ge=2000, le=2100)
    sede: str = ""
    estado: str = "todos"
    responsable: str = ""
    tema: str = ""
    solo_atrasadas: bool = False
    solo_reincidentes: bool = False
    tipo: str = "todas"
    corte: date
    fecha_citacion: date
    request_key: str = Field(min_length=8, max_length=120)
    orden: str = Field(default="", max_length=2000)


class Send(BaseModel):
    batch_id: uuid.UUID
    modo: Literal["ahora", "programado"] = "programado"


async def forward(path, body, who):
    token = os.getenv("G4_BRIDGE_TOKEN", "")
    if not token:
        raise HTTPException(503, "Configura G4_BRIDGE_TOKEN en backend y agent-g4")
    async with httpx.AsyncClient(timeout=120) as client:
        r = await client.post(
            os.getenv("AGENT_G4_URL", "http://agent-g4:8004") + path,
            json=body.model_dump(mode="json"),
            headers={"X-G4-Token": token, "X-G4-Actor": who["user"]},
        )
    if r.status_code >= 400:
        try:
            detail = r.json().get("detail", "Error en G4")
        except ValueError:
            detail = "G4 no pudo completar la operación. Revisa la conexión del agente y del gateway."
        raise HTTPException(r.status_code, detail)
    return r.json()


@router.post("/acciones/{action_id}/avance")
async def advance(action_id: int, b: Progress, who: dict = Depends(auth.require("Auditor", "DPO"))):
    return await forward(f"/api/audits/acciones/{action_id}/avance", b, who)


@router.post("/citaciones")
async def notices(b: Notices, who: dict = Depends(auth.require("Auditor", "DPO"))):
    return await forward("/api/audits/citaciones", b, who)


@router.post("/citaciones/asistente")
async def agent_notices(b: Notices, who: dict = Depends(auth.require("Auditor", "DPO"))):
    return await forward("/api/audits/citaciones/asistente", b, who)


@router.post("/citaciones/enviar")
async def send_notices(b: Send, who: dict = Depends(auth.require("Auditor", "DPO"))):
    """Human decision: send now (demo inbox) or schedule each notice for its own hour."""
    return await forward("/api/audits/citaciones/enviar", b, who)
