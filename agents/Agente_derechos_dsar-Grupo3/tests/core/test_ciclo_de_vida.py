"""Cierre del ciclo de vida y doble aprobación: aprobado -> atendido (total o parcial) -> cerrado; rechazado -> cerrado.

Supresión y oposición se aprueban con dos personas distintas (DPO y Asesoría Legal); el resto, con una.
"""

from __future__ import annotations

from datetime import date, datetime, timezone

import pytest

from dsar.core.errors import CaseInputError, TransitionError
from dsar.core.procedures import apply_human_decision, approvals_required, close_case, record_fulfillment
from dsar.core.validator import validate

AT = datetime(2026, 10, 20, 15, 0, tzinfo=timezone.utc)
TODAY = date(2026, 10, 20)


@pytest.fixture
def access_case(build, peru_request):
    return build(peru_request(["access"]))


@pytest.fixture
def erasure_case(build, peru_request):
    return build(peru_request(["erasure"]))


def _approved(case):
    return apply_human_decision(case, "DPO Demo", "APPROVED", "Procede", AT, "DPO")


# ---------------------------------------------------------------- doble aprobación
def test_acceso_se_aprueba_con_una_persona(access_case):
    assert access_case["status"] in ("REVIEW", "APPROVAL_REQUIRED") and approvals_required(access_case) == 1
    decided = _approved(access_case)
    assert decided["status"] == "APPROVED" and decided["human_decision"]["approvals_required"] == 1
    assert validate(decided) == []


def test_supresion_necesita_dos_personas_de_roles_distintos(erasure_case):
    assert approvals_required(erasure_case) == 2
    first = _approved(erasure_case)
    assert first["status"] == "APPROVAL_REQUIRED" and "human_decision" not in first
    assert first["audit_trail"][-1]["state"] == "APPROVAL_REQUIRED" and "Primera aprobacion" in first["audit_trail"][-1]["description"]
    assert validate(first) == []
    with pytest.raises(TransitionError, match="otra persona"):
        apply_human_decision(first, "DPO Demo", "APPROVED", "Otra vez", AT, "DPO")
    with pytest.raises(TransitionError, match="otro rol"):
        apply_human_decision(first, "Otro DPO", "APPROVED", "Yo también", AT, "DPO")
    second = apply_human_decision(first, "Asesora Legal", "APPROVED", "Sin impedimento", AT, "Legal")
    assert second["status"] == "APPROVED" and [a["role"] for a in second["approvals"]] == ["DPO", "Legal"]
    assert second["human_decision"]["approvals_required"] == 2 and validate(second) == []


def test_una_sola_persona_basta_para_rechazar_aunque_haya_una_aprobacion(erasure_case):
    first = _approved(erasure_case)
    rejected = apply_human_decision(first, "Asesora Legal", "REJECTED", "Hay obligación de conservar", AT, "Legal")
    assert rejected["status"] == "REJECTED" and validate(rejected) == []


def test_validador_detecta_aprobacion_doble_incompleta(erasure_case):
    second = apply_human_decision(_approved(erasure_case), "Asesora Legal", "APPROVED", "Ok", AT, "Legal")
    second["approvals"] = second["approvals"][:1]
    assert any("2 personas" in e for e in validate(second))


# ---------------------------------------------------------------- atención
def test_atencion_total_en_plazo(access_case):
    done = record_fulfillment(_approved(access_case), "DPO Demo", "FULFILLED", "Constancia D2-0001",
                              date(2026, 10, 15), "", AT, TODAY)
    assert done["status"] == "FULFILLED" and done["fulfillment"]["on_time"] == {"access": True}
    assert all(a["executed"] is False for a in done["proposed_actions"])     # el agente sigue sin ejecutar nada
    assert validate(done) == []


def test_atencion_parcial_exige_explicacion(access_case):
    approved = _approved(access_case)
    with pytest.raises(CaseInputError, match="parte"):
        record_fulfillment(approved, "DPO Demo", "PARTIALLY_FULFILLED", "Constancia", TODAY, "", AT, TODAY)
    partial = record_fulfillment(approved, "DPO Demo", "PARTIALLY_FULFILLED", "Constancia", TODAY,
                                 "Se entregó todo salvo el historial clínico, que exige otro trámite", AT, TODAY)
    assert partial["status"] == "PARTIALLY_FULFILLED" and validate(partial) == []


def test_atencion_solo_de_una_aprobada_y_con_fechas_validas(access_case):
    with pytest.raises(TransitionError, match="aprobada"):
        record_fulfillment(access_case, "DPO Demo", "FULFILLED", "Constancia", TODAY, "", AT, TODAY)
    approved = _approved(access_case)
    for wrong in (date(2025, 1, 1), date(2026, 10, 21)):            # antes de la recepción o en el futuro
        with pytest.raises(CaseInputError, match="fecha"):
            record_fulfillment(approved, "DPO Demo", "FULFILLED", "Constancia", wrong, "", AT, TODAY)
    with pytest.raises(CaseInputError, match="evidencia"):
        record_fulfillment(approved, "DPO Demo", "FULFILLED", " ", TODAY, "", AT, TODAY)


def test_atencion_fuera_de_plazo_queda_registrada(build, peru_request):
    request = peru_request(["access"]) | {"received_at": "2026-08-03"}
    approved = _approved(build(request))
    late = record_fulfillment(approved, "DPO Demo", "FULFILLED", "Constancia", TODAY, "", AT, TODAY)
    assert late["fulfillment"]["on_time"] == {"access": False}
    assert "fuera de plazo" in late["audit_trail"][-1]["description"]


# ---------------------------------------------------------------- cierre
def test_cierre_de_un_expediente_atendido(access_case):
    done = record_fulfillment(_approved(access_case), "DPO Demo", "FULFILLED", "Constancia", TODAY, "", AT, TODAY)
    closed = close_case(done, "DPO Demo", "Expediente completo", AT)
    assert closed["status"] == "CLOSED" and closed["closure"]["previous_status"] == "FULFILLED"
    assert validate(closed) == []
    with pytest.raises(TransitionError):
        close_case(closed, "DPO Demo", "Otra vez", AT)


def test_cierre_de_un_rechazo_exige_la_comunicacion_al_titular(access_case):
    rejected = apply_human_decision(access_case, "DPO Demo", "REJECTED", "Identidad dudosa", AT, "DPO")
    with pytest.raises(CaseInputError, match="denegacion"):
        close_case(rejected, "DPO Demo", "Cerrado", AT)
    closed = close_case(rejected, "DPO Demo", "Cerrado", AT, "Carta de denegación enviada, envío 123")
    assert validate(closed) == []


def test_no_se_cierra_un_aprobado_sin_atender(access_case):
    with pytest.raises(TransitionError, match="atendido"):
        close_case(_approved(access_case), "DPO Demo", "Cerrar", AT)


def test_validador_detecta_cierre_sin_registro(access_case):
    done = record_fulfillment(_approved(access_case), "DPO Demo", "FULFILLED", "Constancia", TODAY, "", AT, TODAY)
    closed = close_case(done, "DPO Demo", "Ok", AT)
    closed.pop("closure")
    assert any("cierre" in e for e in validate(closed))
    stray = dict(_approved(access_case), fulfillment={"reviewer": "x", "evidence": "y"})
    assert any("fuera de los estados" in e for e in validate(stray))


# ---------------------------------------------------------------- servicio: de la solicitud al cierre, todo en la base
def test_servicio_supresion_aprobada_atendida_y_cerrada(service_ctx):
    from dsar.mcp import tools
    from dsar.services import decisions, system

    caso = tools.crear_caso(service_ctx, "person-001", ["erasure"], received_at="2026-10-14",
                            identity_status="verified", identity_reference="REF-1")
    cid = caso["case_id"]
    pendiente = decisions.decide(service_ctx, cid, "dpo", "APPROVED", "Procede", role="DPO")
    assert pendiente["pending_approval"]["required"] == 2 and system.handoffs(service_ctx, cid) == []
    aprobado = decisions.decide(service_ctx, cid, "legal", "APPROVED", "Sin impedimento", role="Legal")
    sobres = len(aprobado["handoffs"])

    with pytest.raises(TransitionError):                       # aún no se puede cerrar: falta registrar la atención
        decisions.close(service_ctx, cid, "dpo", "Cerrar")
    atendido = decisions.fulfill(service_ctx, cid, "dpo", "FULFILLED", "Constancia de supresión 0042", "2026-10-20")
    assert atendido["case"]["fulfillment"]["on_time"] == {"erasure": True}
    cerrado = decisions.close(service_ctx, cid, "dpo", "Expediente completo")
    assert cerrado["case"]["status"] == "CLOSED" and validate(cerrado["case"]) == []
    assert tools.estado(service_ctx, cid)["status"] == "CLOSED"

    # el cierre deja a Evidencia (G4) un sobre más, con el estado final; queda en la base con los de la decisión
    [cierre] = cerrado["handoffs"]
    assert (cierre["to_agent"], cierre["action"], cierre["payload"]["status"]) == ("evidencia", "archivar_expediente", "CLOSED")
    guardados = system.envelopes(service_ctx, cid)
    assert len(guardados) == sobres + 1 and guardados[-1]["sha256"] == cierre["sha256"]
