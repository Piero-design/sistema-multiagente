"""Acción operativa: recordatorios de plazos a los responsables de las solicitudes ARCO-P abiertas.

El agente LEE PostgreSQL, da a cada responsable un estatus (atrasado / a medias / al día), clasifica sus casos
(vencido / por vencer / dentro del plazo) y PREPARA un borrador distinto por situación; se puede limitar a los
responsables de un estatus. Solo una persona los aprueba y envía; el envío sigue desactivado por defecto.
Los correos llevan códigos de caso, derecho, sede y fecha límite: nunca datos del titular.
"""

from __future__ import annotations

import re
import smtplib
import unicodedata
from email.message import EmailMessage
from email.utils import format_datetime, make_msgid
from typing import Any

from dsar.bd import analysis
from dsar.core.errors import CaseInputError, TransitionError
from dsar.services.context import ServiceContext
from dsar.services.errors import MailboxError, NotFoundError
from dsar.services.outbox import recipient_allowed

DRAFT, APPROVED, SENT, DISCARDED = "borrador", "aprobado", "enviado", "descartado"
SITUACIONES = ("atrasado", "por_vencer", "al_dia")
ASUNTO = {
    "atrasado": "URGENTE · {n} solicitud(es) ARCO-P con plazo vencido",
    "por_vencer": "Aviso · {n} solicitud(es) ARCO-P próximas a vencer",
    "al_dia": "Seguimiento · {n} solicitud(es) ARCO-P en curso y dentro del plazo",
}
ENCABEZADO = {
    "atrasado": ("El plazo legal de las solicitudes siguientes ya venció. Atiéndelas hoy y registra la respuesta; "
                 "si no puedes, avisa al DPO para que decida la prórroga o la escalación."),
    "por_vencer": ("Las solicitudes siguientes vencen en los próximos días hábiles. Revisa su estado y deja lista "
                   "la respuesta con anticipación."),
    "al_dia": ("Las solicitudes siguientes están dentro del plazo. No requieren acción inmediata; "
               "este es solo un recordatorio de seguimiento."),
}


def _slug(texto: str) -> str:
    base = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", ".", base).strip(".")


def direccion(responsable: str) -> str:
    """Correo provisional (lista blanca de la demo); el DPO puede corregirlo antes de aprobar."""
    return f"{_slug(responsable)}@example.test"


def _cuerpo(responsable: str, situacion: str, casos: list[dict[str, Any]], fecha: str) -> str:
    lineas = [f"- {c['caso']} · {c['derecho']} · sede {c['sede']} · {c['estado']} · vence {c['vence']} "
              f"({c['dias_habiles_restantes']} días hábiles)" for c in casos]
    return (f"Hola, {responsable}:\n\n{ENCABEZADO[situacion]}\n\n" + "\n".join(lineas) +
            f"\n\nSituación al {fecha}, según el registro de solicitudes de derechos. "
            "Borrador preparado por el Agente DSAR; el DPO lo revisa antes de enviarlo.\n\nOficina del DPO\n")


def preparar(ctx: ServiceContext, situacion: str | None = None, responsable: str | None = None,
             dias_aviso: int = 5, estatus: str | None = None) -> dict[str, Any]:
    """Crea un borrador por responsable y situación (omite los que ya tienen uno pendiente).

    `estatus` (atrasado / a_medias / al_dia) limita los borradores a los responsables con ese estatus."""
    if situacion is not None and situacion not in SITUACIONES:
        raise CaseInputError(f"situacion debe ser una de: {', '.join(SITUACIONES)}.")
    if estatus is not None and estatus not in analysis.ESTATUS:
        raise CaseInputError(f"estatus debe ser uno de: {', '.join(analysis.ESTATUS)}.")
    if not 0 <= dias_aviso <= 30:
        raise CaseInputError("dias_aviso debe estar entre 0 y 30.")
    alertas = analysis.alertas_plazos(ctx.pg_store().arco(), ctx.today(), dias_aviso, estatus)
    pendientes = {(r["responsible"], r["situation"]) for r in ctx.repository.list_reminders(DRAFT)}
    creados, omitidos = [], 0
    for nombre, grupos in alertas["por_responsable"].items():
        if responsable and nombre != responsable:
            continue
        for sit in SITUACIONES:
            casos = grupos[sit] if situacion in (None, sit) else []
            if not casos:
                continue
            if (nombre, sit) in pendientes:
                omitidos += 1
                continue
            rid = ctx.repository.add_reminder({
                "responsible": nombre, "situation": sit, "to_address": direccion(nombre),
                "subject": ASUNTO[sit].format(n=len(casos)), "cases": [c["caso"] for c in casos],
                "body": _cuerpo(nombre, sit, casos, alertas["fecha"]),
            })
            creados.append({"id": rid, "responsable": nombre, "estatus": alertas["estatus_responsable"][nombre],
                            "situacion": sit, "casos": len(casos)})
    return {"fecha": alertas["fecha"], "estatus_filtrado": estatus, "borradores_creados": creados, "omitidos_por_duplicado": omitidos,
            "aviso": "Son borradores: nada se envía hasta que una persona los apruebe y los envíe."}


def listar(ctx: ServiceContext, status: str | None = None) -> list[dict[str, Any]]:
    if status is not None and status not in (DRAFT, APPROVED, SENT, DISCARDED):
        raise CaseInputError(f"Estado desconocido: {status}")
    return ctx.repository.list_reminders(status)


def _obtener(ctx: ServiceContext, rid: int) -> dict[str, Any]:
    item = ctx.repository.get_reminder(rid)
    if item is None:
        raise NotFoundError(f"No existe el recordatorio {rid}.")
    return item


def _persona(valor: str, mensaje: str) -> str:
    if not isinstance(valor, str) or not valor.strip():
        raise CaseInputError(mensaje)
    return valor.strip()


def editar(ctx: ServiceContext, rid: int, reviewer: str, subject: str, body: str,
           to_address: str | None = None) -> dict[str, Any]:
    _persona(reviewer, "Indica quién edita el recordatorio.")
    item = _obtener(ctx, rid)
    if item["status"] != DRAFT:
        raise TransitionError(f"El recordatorio ya está {item['status']}.")
    campos = {"subject": _persona(subject, "Indica el asunto.")[:300], "body": _persona(body, "El correo está vacío.")[:20_000]}
    if to_address:
        campos["to_address"] = to_address.strip().lower()
    ctx.repository.update_reminder(rid, **campos)
    return _obtener(ctx, rid)


def aprobar(ctx: ServiceContext, rid: int, reviewer: str) -> dict[str, Any]:
    reviewer = _persona(reviewer, "Indica quién aprueba.")
    item = _obtener(ctx, rid)
    if item["status"] != DRAFT:
        raise TransitionError(f"El recordatorio ya está {item['status']}.")
    ctx.repository.update_reminder(rid, status=APPROVED, decided_by=reviewer)
    return _obtener(ctx, rid)


def descartar(ctx: ServiceContext, rid: int, reviewer: str, reason: str) -> dict[str, Any]:
    reviewer = _persona(reviewer, "Indica quién descarta.")
    item = _obtener(ctx, rid)
    if item["status"] not in (DRAFT, APPROVED):
        raise TransitionError(f"El recordatorio ya está {item['status']}.")
    ctx.repository.update_reminder(rid, status=DISCARDED, decided_by=reviewer, reason=_persona(reason, "Indica el motivo.")[:500])
    return _obtener(ctx, rid)


def enviar(ctx: ServiceContext, rid: int, reviewer: str) -> dict[str, Any]:
    """Solo un recordatorio aprobado, con envío activado y a un destinatario de la lista blanca."""
    reviewer = _persona(reviewer, "Indica quién envía.")
    item = _obtener(ctx, rid)
    if item["status"] != APPROVED:
        raise TransitionError("Primero debe aprobarse el recordatorio.")
    if not ctx.settings.mail.send_enabled:
        raise TransitionError("El envío de correos está desactivado (DSAR_MAIL_SEND_ENABLED=false).")
    if not recipient_allowed(ctx, item["to_address"]):
        raise TransitionError("El destinatario no está en la lista blanca de la demo.")
    sender = ctx.settings.mail.from_address
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = sender, item["to_address"], item["subject"]
    msg["Date"], msg["Message-ID"] = format_datetime(ctx.now()), make_msgid(domain=sender.rsplit("@", 1)[-1])
    msg.set_content(item["body"])
    try:
        ctx.mail_sender().send(msg)
    except (OSError, smtplib.SMTPException, ValueError) as exc:
        raise MailboxError(f"No se pudo enviar el correo: {exc}") from exc
    ctx.repository.update_reminder(rid, status=SENT, decided_by=reviewer, sent_at=ctx.now().isoformat())
    return _obtener(ctx, rid)
