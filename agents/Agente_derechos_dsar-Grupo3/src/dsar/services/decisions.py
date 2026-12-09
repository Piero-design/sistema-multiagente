"""Revisión, prórroga y decisión humana. Nada se ejecuta: las acciones siguen con `executed: false`."""

from __future__ import annotations

import copy
from typing import Any

from dsar.core.errors import CaseInputError
from dsar.core.engine import parse_date
from dsar.core.procedures import (apply_human_decision, close_case, extend_deadline, extension_preview,
                                  record_fulfillment, resume_case)
from dsar.core.validator import validate
from dsar.services import cases, outbox, procesos
from dsar.services.context import ServiceContext
from dsar.storage.handoffs import build_handoffs, closure_handoffs, summary

REVIEW_OPTIONS = frozenset({"Observado", "Borrador revisado"})


def _text(value: str, message: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise CaseInputError(message)
    return value.strip()


def review(ctx: ServiceContext, case_id: str, reviewer: str, note: str, decision: str) -> dict[str, Any]:
    """Revisión simulada del borrador: queda registrada, pero no cambia el estado."""
    reviewer = _text(reviewer, "Indica revisor y observacion.")
    note = _text(note, "Indica revisor y observacion.")
    if decision not in REVIEW_OPTIONS:
        raise CaseInputError("Revision desconocida.")
    reviewed = copy.deepcopy(cases.get(ctx, case_id))
    reviewed.setdefault("human_reviews", []).append({
        "reviewer": reviewer, "note": note, "decision": decision, "simulated": True, "at": ctx.now().isoformat(),
    })
    return cases.save(ctx, reviewed)


def _check(package: dict[str, Any]) -> None:
    errors = validate(package)
    if errors:
        raise CaseInputError("Expediente invalido: " + "; ".join(errors))


def decide(ctx: ServiceContext, case_id: str, reviewer: str, decision: str, note: str,
           role: str | None = None) -> dict[str, Any]:
    """Única vía a APPROVED, REJECTED o CANCELLED. Registra la decisión y genera los handoffs.

    Supresión y oposición necesitan dos aprobaciones de personas distintas (DPO y Asesoría Legal): la primera se
    registra y el caso sigue pendiente (`pending_approval`), sin handoffs. El sobre de Inventario lleva códigos de
    proceso UNSA; `procesos` informa si el G6 ya los tiene en demo.core_process (solo lectura, no bloquea)."""
    decided = apply_human_decision(cases.get(ctx, case_id), reviewer, decision, note, ctx.now(), role)
    if decided["status"] not in ("APPROVED", "REJECTED", "CANCELLED"):
        _check(decided)
        approval = decided["approvals"][-1]
        ctx.repository.save_decision(decided, {"reviewer": approval["reviewer"], "decision": "APPROVED_1_OF_2",
                                               "note": approval["note"], "at": approval["at"]}, [])
        return {"case": decided, "handoffs": [],
                "pending_approval": {"approvals": decided["approvals"], "required": 2,
                                     "missing": decided["hitl"].get("approver")}}
    handoffs = build_handoffs(decided, ctx.now().isoformat(), procesos.system_map())
    decided["handoffs"] = [summary(item) for item in handoffs]
    _check(decided)
    # Caso, decisión y handoffs en una sola transacción. Los sobres viven solo en la base (sin archivos propios).
    ctx.repository.save_decision(decided, decided["human_decision"], handoffs)
    outbox.after_decision(ctx, decided)
    result: dict[str, Any] = {"case": decided, "handoffs": handoffs}
    if any(item["to_agent"] == "inventario" for item in handoffs):
        coverage = decided.get("coverage") or {}
        result["procesos"] = procesos.resolve(ctx, [*coverage.get("missing_systems", []),
                                                     *coverage.get("found_systems", [])])
    return result


def fulfill(ctx: ServiceContext, case_id: str, reviewer: str, outcome: str, evidence: str, responded_on: str,
            note: str = "") -> dict[str, Any]:
    """La persona registra que atendió la solicitud aprobada (toda o en parte): APPROVED -> FULFILLED/PARTIALLY_FULFILLED."""
    done = record_fulfillment(cases.get(ctx, case_id), reviewer, outcome, evidence,
                              parse_date(responded_on or "", "responded_on"), note, ctx.now(), ctx.today())
    _check(done)
    ctx.repository.save_decision(done, {"reviewer": done["fulfillment"]["reviewer"], "decision": outcome,
                                        "note": done["fulfillment"]["note"] or evidence, "at": done["fulfillment"]["at"]}, [])
    return {"case": done}


def close(ctx: ServiceContext, case_id: str, reviewer: str, note: str, evidence: str | None = None) -> dict[str, Any]:
    """Cierre del expediente atendido o rechazado; deja a Evidencia (G4) el sobre con el estado final."""
    closed = close_case(cases.get(ctx, case_id), reviewer, note, ctx.now(), evidence)
    handoffs = closure_handoffs(closed, ctx.now().isoformat())
    closed["handoffs"] = [*(closed.get("handoffs") or []), *(summary(item) for item in handoffs)]
    _check(closed)
    ctx.repository.save_decision(closed, {"reviewer": closed["closure"]["reviewer"], "decision": "CLOSED",
                                          "note": note, "at": closed["closure"]["at"]}, handoffs)
    return {"case": closed, "handoffs": handoffs}


def extension_options(ctx: ServiceContext, case_id: str, right: str, days: int | None = None) -> dict[str, Any]:
    """Límites y fecha resultante de una prórroga, sin guardar nada: es lo que muestra el formulario."""
    return extension_preview(cases.get(ctx, case_id), ctx.profiles, right, ctx.today(), days)


def extend(ctx: ServiceContext, case_id: str, right: str, reason: str, reviewer: str,
           days: int | None = None) -> dict[str, Any]:
    """Prórroga del art. 71, decidida por una persona en la fecha de hoy."""
    extended = extend_deadline(cases.get(ctx, case_id), ctx.profiles, right, reason, reviewer, ctx.today(), days)
    # La fecha del núcleo es un día; el instante UTC permite a la interfaz mostrarlo en la zona de quien lo mira.
    extended["deadlines"][right]["extension"]["decided_at_utc"] = ctx.now().isoformat()
    return cases.save(ctx, extended)


def resume(ctx: ServiceContext, case_id: str, reviewer: str, note: str) -> dict[str, Any]:
    """Una persona reanuda un trámite suspendido (p. ej. el titular subsanó); el motor desplaza los plazos."""
    return cases.save(ctx, resume_case(cases.get(ctx, case_id), ctx.profiles, ctx.today(), reviewer, note))
