"""Flujo completo sobre el repositorio: caso -> decisión humana -> handoffs persistidos.

Corre con SQLite por defecto y contra PostgreSQL real (esquema temporal) con DSAR_TEST_PG_DSN; así la misma prueba
cubre PgRepository, que antes solo se ejercitaba con las herramientas de lectura.
"""

from __future__ import annotations

import hashlib
import json

from dsar.mcp import tools
from dsar.services import decisions, system


def _hash_valido(sobre: dict) -> bool:
    cuerpo = {k: v for k, v in sobre.items() if k not in ("sha256", "case_id", "status")}
    cuerpo["case_ref"] = sobre.get("case_ref", sobre.get("case_id"))
    return hashlib.sha256(json.dumps(cuerpo, sort_keys=True, ensure_ascii=False).encode()).hexdigest() == sobre["sha256"]


def test_decision_humana_persiste_caso_y_handoffs(service_ctx):
    caso = tools.crear_caso(service_ctx, "person-001", ["erasure"], received_at="2026-10-20",
                            identity_status="verified", identity_reference="REF-1")
    cid = caso["case_id"]
    assert caso["status"] == "APPROVAL_REQUIRED"            # nada se decide sin una persona

    # supresión: dos aprobaciones de personas distintas (DPO y Asesoría Legal); la primera no genera handoffs
    primera = decisions.decide(service_ctx, cid, "DPO Revisor", "APPROVED", "Procede la supresión", role="DPO")
    assert primera["case"]["status"] == "APPROVAL_REQUIRED" and primera["handoffs"] == []
    assert system.handoffs(service_ctx, cid) == []
    assert tools.estado(service_ctx, cid)["status"] == "APPROVAL_REQUIRED"
    resultado = decisions.decide(service_ctx, cid, "Asesora Legal", "APPROVED", "Sin impedimento legal", role="Legal")
    assert resultado["case"]["status"] == "APPROVED"
    assert resultado["case"]["human_decision"]["reviewer"] == "Asesora Legal"
    assert [a["role"] for a in resultado["case"]["approvals"]] == ["DPO", "Legal"]

    guardados = system.handoffs(service_ctx, cid)
    assert {h["to_agent"] for h in guardados} == {"evidencia", "terceros", "inventario"}
    inventario = next(h for h in guardados if h["to_agent"] == "inventario")
    assert inventario["action"] == "confirmar_cobertura" and inventario["payload"]["missing_systems"]
    # el sobre que se sirve a los receptores sale de la BD, es idéntico al generado y conserva su integridad
    originales = system.envelopes(service_ctx, cid)
    assert originales == resultado["handoffs"]
    servido = next(h for h in originales if h["to_agent"] == "inventario")
    assert servido["sha256"] == inventario["sha256"]
    assert _hash_valido(servido)
    # el estado leído de nuevo desde el repositorio refleja la decisión
    assert tools.estado(service_ctx, cid)["status"] == "APPROVED"
