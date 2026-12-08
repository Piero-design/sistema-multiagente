"""Alertas automáticas al DPO por plazos de solicitudes ARCO-P.

El worker llama a `revisar` cada cierto tiempo: lee PostgreSQL, y si hay casos atrasados o por vencer deja una alerta
en el panel del DPO (una por día y situación, sin repetirse) y prepara los borradores de recordatorio a los
responsables. Nada se envía: avisar al DPO y preparar borradores es automático; aprobar y enviar es humano.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any

from dsar.bd import analysis
from dsar.core.errors import CaseInputError
from dsar.services import recordatorios
from dsar.services.context import ServiceContext
from dsar.services.errors import NotFoundError


def revisar(ctx: ServiceContext, dias_aviso: int = 5, preparar_borradores: bool = True) -> dict[str, Any]:
    """Una pasada. Devuelve qué hizo; no falla si PostgreSQL no está configurado."""
    if not ctx.settings.pg_dsn and ctx.pg_store_factory is None:
        return {"estado": "omitido", "motivo": "PostgreSQL no está configurado (DSAR_PG_DSN)."}
    alertas = analysis.alertas_plazos(ctx.pg_store().arco(), ctx.today(), dias_aviso)
    if not alertas["atrasados"] and not alertas["por_vencer"]:
        return {"estado": "sin_alertas", "abiertos": alertas["abiertos"]}
    # Solo códigos de caso por responsable: es lo que ve el DPO y lo que define si la alerta ya existe
    detalle = {nombre: {s: [c["caso"] for c in g[s]] for s in ("atrasado", "por_vencer")}
               for nombre, g in alertas["por_responsable"].items() if g["atrasado"] or g["por_vencer"]}
    firma = hashlib.sha256(json.dumps([alertas["fecha"], detalle], sort_keys=True).encode()).hexdigest()[:24]
    alert_id = ctx.repository.add_alert({
        "signature": firma, "day": alertas["fecha"], "overdue": alertas["atrasados"], "due_soon": alertas["por_vencer"],
        "on_time": alertas["al_dia"], "detail": detalle, "drafts": 0})
    borradores = 0
    # Solo una alerta NUEVA prepara borradores: si la situación ya se avisó, lo que el DPO aprobó, envió o descartó
    # no vuelve a aparecer en cada vuelta del worker. Preparar a mano (panel o herramienta MCP) sigue disponible.
    if alert_id and preparar_borradores:
        for sit in ("atrasado", "por_vencer"):
            borradores += len(recordatorios.preparar(ctx, situacion=sit, dias_aviso=dias_aviso)["borradores_creados"])
        ctx.repository.set_alert_drafts(alert_id, borradores)
    return {"estado": "alerta_nueva" if alert_id else "ya_avisada", "alerta": alert_id,
            "atrasados": alertas["atrasados"], "por_vencer": alertas["por_vencer"], "borradores": borradores}


def listar(ctx: ServiceContext, status: str | None = None) -> list[dict[str, Any]]:
    if status is not None and status not in ("nueva", "leida"):
        raise CaseInputError("estado debe ser nueva o leida.")
    return ctx.repository.list_alerts(status)


def marcar_leida(ctx: ServiceContext, alert_id: int, reader: str) -> dict[str, Any]:
    if not isinstance(reader, str) or not reader.strip():
        raise CaseInputError("Indica quién lee la alerta.")
    if not ctx.repository.mark_alert_read(alert_id, reader.strip()):
        raise NotFoundError(f"No existe la alerta {alert_id}.")
    return next(a for a in ctx.repository.list_alerts() if a["id"] == alert_id)
