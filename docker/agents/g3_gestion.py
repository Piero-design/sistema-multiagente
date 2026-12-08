"""G3 case work for the signed-in DPO (integration tooling, not part of the agent).

The rest of the agent's own panel (expediente, draft, extension, export, mail intake, outbox, indicators, policy),
added to the SAME internal bridge app as `g3_human.py` (which keeps only identity and decision). Same rule: only the
platform backend calls it, with the bridge token and the signed-in person's name as `reviewer`. Nothing here approves
a case or runs a right; sending stays off unless DSAR_MAIL_SEND_ENABLED=true. Started by g3_start.sh as g3_gestion:app.
"""
from fastapi import APIRouter, Depends, Header, HTTPException, Query
from pydantic import BaseModel

from dsar.core.errors import CaseInputError, TransitionError
from dsar.services import cases, controls, decisions, drafting, export, intake, metrics, alertas, org_policy, outbox, recordatorios, system
from dsar.services.context import build_context
from dsar.services.errors import LLMError, MailboxError, NotFoundError
from g3_human import _auth, app

ERROR_CODES = ((NotFoundError, 404), (TransitionError, 409), (CaseInputError, 422), (ValueError, 422),
               (LLMError, 502), (MailboxError, 502))


def _token(x_bridge_token: str | None = Header(default=None)) -> None:
    _auth(x_bridge_token)


gestion = APIRouter(prefix="/gestion", dependencies=[Depends(_token)])


def _run(call, *args):
    try:
        return call(build_context(), *args)
    except tuple(error for error, _ in ERROR_CODES) as e:
        raise HTTPException(next(code for error, code in ERROR_CODES if isinstance(e, error)), str(e))


class Reviewer(BaseModel):
    reviewer: str


class Extend(Reviewer):
    right: str
    reason: str
    days: int | None = None


class Note(Reviewer):
    note: str


class Draft(BaseModel):
    mode: str = "guided"
    letter: bool = True


class Export(BaseModel):
    draft: str
    reviewer: str = ""        # set by the backend to the signed-in person


class Confirm(Reviewer):
    request_types: list[str]
    subject_email: str


class Reason(Reviewer):
    reason: str


class Count(BaseModel):
    count: int = 25


class Limit(BaseModel):
    limit: int = 50


class Prepare(BaseModel):
    case_id: str
    kind: str = "respuesta"
    to_address: str | None = None
    missing: str | None = None


class Edit(Reviewer):
    subject: str
    body: str


class Policy(BaseModel):
    policy: dict
    text: str | None = None


@gestion.get("/casos")
def list_cases(estado: str | None = Query(default=None, max_length=30)):
    return _run(cases.list_cases, estado)


@gestion.get("/casos/{case_id}")
def get_case(case_id: str):
    return _run(cases.get, case_id) | {"controls": _run(controls.for_case, case_id)}


@gestion.post("/casos/{case_id}/borrador")
def draft(case_id: str, body: Draft):
    return _run(drafting.draft, case_id, body.mode, None, body.letter)


@gestion.get("/casos/{case_id}/prorroga")
def extension_options(case_id: str, derecho: str = Query(max_length=20), dias: int | None = Query(default=None, ge=1, le=60)):
    return _run(decisions.extension_options, case_id, derecho, dias)


@gestion.post("/casos/{case_id}/prorroga")
def extend(case_id: str, body: Extend):
    return _run(decisions.extend, case_id, body.right, body.reason, body.reviewer, body.days)


@gestion.post("/casos/{case_id}/reanudar")
def resume(case_id: str, body: Note):
    return _run(decisions.resume, case_id, body.reviewer, body.note)


@gestion.post("/casos/{case_id}/exportar")
def export_case(case_id: str, body: Export):
    # Recorded in the agent's database (no files in the volume); the DPO downloads the bundle from the browser.
    out = _run(export.export_case, case_id, body.draft, [], body.reviewer)
    return out | {"package": out["bundle"]["case-package.json"], "draft": body.draft}


@gestion.get("/correos")
def list_inbound(estado: str | None = Query(default=None, max_length=20), caso: str | None = Query(default=None, max_length=30)):
    return _run(intake.list_inbound, estado, caso)


@gestion.get("/correos/resumen")
def mail_summary():
    return _run(intake.summary)


@gestion.post("/correos/sincronizar")
def synchronize(body: Limit):
    return _run(intake.synchronize, max(1, min(body.limit, 200)))


@gestion.post("/correos/demo")
def mail_demo(body: Count):
    return _run(intake.load_demo, max(1, min(body.count, 50)), None)


@gestion.get("/correos/{inbound_id}")
def get_inbound(inbound_id: int):
    return _run(intake.get, inbound_id)


@gestion.post("/correos/{inbound_id}/confirmar")
def confirm(inbound_id: int, body: Confirm):
    return _run(intake.confirm, inbound_id, body.reviewer, body.request_types, body.subject_email)


@gestion.post("/correos/{inbound_id}/descartar")
def discard_inbound(inbound_id: int, body: Reason):
    return _run(intake.discard, inbound_id, body.reviewer, body.reason)


@gestion.get("/salida")
def list_outbox(estado: str | None = Query(default=None, max_length=20), caso: str | None = Query(default=None, max_length=30)):
    return _run(outbox.list_outbox, estado, caso)


@gestion.post("/salida")
def prepare(body: Prepare):
    return _run(lambda ctx: outbox.prepare(ctx, body.case_id, body.kind, body.to_address, missing=body.missing))


@gestion.put("/salida/{outbox_id}")
def edit(outbox_id: int, body: Edit):
    return _run(outbox.edit, outbox_id, body.reviewer, body.subject, body.body)


@gestion.post("/salida/{outbox_id}/enviar")
def send(outbox_id: int, body: Reviewer):
    return _run(outbox.send, outbox_id, body.reviewer)


@gestion.post("/salida/{outbox_id}/descartar")
def discard_outbox(outbox_id: int, body: Reason):
    return _run(outbox.discard, outbox_id, body.reviewer, body.reason)


class Prepararec(BaseModel):
    situacion: str | None = None
    estatus: str | None = None      # responsible status: atrasado | a_medias | al_dia
    responsable: str | None = None
    dias_aviso: int = 5


class EditRec(Edit):
    to_address: str | None = None


@gestion.get("/recordatorios")
def list_reminders(estado: str | None = Query(default=None, max_length=20)):
    return _run(recordatorios.listar, estado)


@gestion.post("/recordatorios/preparar")
def prepare_reminders(body: Prepararec):
    return _run(recordatorios.preparar, body.situacion, body.responsable, body.dias_aviso, body.estatus)


@gestion.put("/recordatorios/{rid}")
def edit_reminder(rid: int, body: EditRec):
    return _run(recordatorios.editar, rid, body.reviewer, body.subject, body.body, body.to_address)


@gestion.post("/recordatorios/{rid}/aprobar")
def approve_reminder(rid: int, body: Reviewer):
    return _run(recordatorios.aprobar, rid, body.reviewer)


@gestion.post("/recordatorios/{rid}/enviar")
def send_reminder(rid: int, body: Reviewer):
    return _run(recordatorios.enviar, rid, body.reviewer)


@gestion.post("/recordatorios/{rid}/descartar")
def discard_reminder(rid: int, body: Reason):
    return _run(recordatorios.descartar, rid, body.reviewer, body.reason)


@gestion.get("/alertas")
def list_alerts(estado: str | None = Query(default=None, max_length=10)):
    return _run(alertas.listar, estado)


@gestion.post("/alertas/revisar")
def check_alerts():
    return _run(alertas.revisar)


@gestion.post("/alertas/{alert_id}/leer")
def read_alert(alert_id: int, body: Reviewer):
    return _run(alertas.marcar_leida, alert_id, body.reviewer)


@gestion.get("/indicadores")
def indicators():
    return _run(metrics.indicators)


@gestion.get("/politica")
def get_policy():
    return _run(org_policy.get)


@gestion.put("/politica")
def save_policy(body: Policy):
    return _run(org_policy.save, body.policy, body.text)


@gestion.get("/auditoria")
def audit():
    return {"llm": _run(system.llm_log, 50), "skill": system.skill_fingerprint(), "modelos": _run(system.models)}


app.include_router(gestion)
