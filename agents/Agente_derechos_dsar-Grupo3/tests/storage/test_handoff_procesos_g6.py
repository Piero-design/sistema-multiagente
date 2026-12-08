"""Handoff G3 -> G6 contra los procesos UNSA del issue #8, sin depender de que el G6 los haya cargado."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import pytest

from dsar.mcp import tools
from dsar.services import decisions, procesos, system
from dsar.storage.handoffs import build_handoffs

REPO = Path(__file__).resolve().parents[4]
G6_MODELS = REPO / "agents" / "Agente_inventario_datos-Grupo6" / "inventario" / "models.py"
PROCESOS_ISSUE_8 = {"Admisión", "Matrícula", "Notas", "PayUNSA", "Planillas CAS/Docentes", "Bienestar/Centro Médico"}


class _Store:
    def __init__(self, ids: dict[str, int] | None = None, error: Exception | None = None) -> None:
        self.ids, self.error, self.pedidos = ids or {}, error, []

    def procesos(self, codigos):
        self.pedidos.append(list(codigos))
        if self.error:
            raise self.error
        return {c: i for c, i in self.ids.items() if c in codigos}


def _decidir_supresion(ctx) -> dict:
    caso = tools.crear_caso(ctx, "person-001", ["erasure"], received_at="2026-10-20",
                            identity_status="verified", identity_reference="REF-1")
    decisions.decide(ctx, caso["case_id"], "DPO Revisor", "APPROVED", "Procede la supresión", role="DPO")
    return decisions.decide(ctx, caso["case_id"], "Asesora Legal", "APPROVED", "Sin impedimento legal", role="Legal")


def test_catalogo_valido_y_con_los_procesos_del_issue_8() -> None:
    cat = procesos.catalog()
    assert {p["nombre"] for p in cat["procesos"].values()} == PROCESOS_ISSUE_8
    assert procesos.validate(cat) == []
    # todo sistema que declara la política de la organización tiene proceso
    politica = json.loads((REPO / "agents/Agente_derechos_dsar-Grupo3/config/politica-organizacion.json")
                          .read_text(encoding="utf-8"))
    assert set(politica["systems_to_query"]) <= set(cat["sistemas"])


def test_catalogo_rechaza_codigos_inexistentes_o_largos() -> None:
    malo = {"procesos": {"X" * 46: {"nombre": "Largo", "tipo": "core"}}, "sistemas": {"crm-demo": "PROC-NADA"}}
    errores = procesos.validate(malo)
    assert any("45" in e for e in errores) and any("PROC-NADA" in e for e in errores)


def test_sobre_de_inventario_lleva_codigos_de_proceso(service_ctx) -> None:
    service_ctx.pg_store_factory = lambda: _Store()
    resultado = _decidir_supresion(service_ctx)
    sobre = next(h for h in resultado["handoffs"] if h["to_agent"] == "inventario")
    assert sobre["payload"] == {"missing_systems": ["PROC-PLA"], "found_systems": ["PROC-ADM", "PROC-BIE"]}
    # el sobre de Terceros (G5) sigue con los sistemas: el G5 los mapea en g5_mapa_sistema_tercero
    terceros = next(h for h in resultado["handoffs"] if h["to_agent"] == "terceros")
    assert terceros["payload"]["source_systems"] == ["benefits-demo", "crm-demo"]
    # el persistido es el mismo
    guardado = next(h for h in system.handoffs(service_ctx, resultado["case"]["case_id"]) if h["to_agent"] == "inventario")
    assert guardado["sha256"] == sobre["sha256"]


def test_sin_mapa_el_sobre_no_cambia() -> None:
    paquete = {"status": "APPROVED", "case_id": "C-1", "request_type": "access", "request_types": ["access"],
               "discovered_records": [{"source_system": "crm-demo", "data": {"email": "x"}}],
               "policy": {"policy_id": "PE-LEY29733"}, "audit_trail": [], "human_decision": {"reviewer": "R"},
               "coverage": {"missing_systems": ["hris-demo", "otro-sistema"]}}
    inv = next(h for h in build_handoffs(paquete, "t") if h["to_agent"] == "inventario")
    assert inv["payload"]["missing_systems"] == ["hris-demo", "otro-sistema"]
    inv = next(h for h in build_handoffs(paquete, "t", {"hris-demo": "PROC-PLA"}) if h["to_agent"] == "inventario")
    assert inv["payload"]["missing_systems"] == ["PROC-PLA", "otro-sistema"]   # sin código viaja tal cual


def test_resuelve_ids_cuando_g6_ya_cargo_sus_procesos(service_ctx) -> None:
    store = _Store({"PROC-PLA": 101, "PROC-ADM": 102})
    service_ctx.pg_store_factory = lambda: store
    info = _decidir_supresion(service_ctx)["procesos"]
    assert info["consulta"]["consultada"] is True
    por_sistema = {p["sistema"]: p for p in info["procesos"]}
    assert por_sistema["hris-demo"] | {} == {"sistema": "hris-demo", "process_code": "PROC-PLA",
                                             "proceso": "Planillas CAS/Docentes", "process_id": 101, "en_bd": True}
    assert por_sistema["benefits-demo"]["en_bd"] is False and por_sistema["benefits-demo"]["process_id"] is None
    assert store.pedidos == [["PROC-ADM", "PROC-BIE", "PROC-PLA"]]


def test_sin_base_la_decision_sigue_y_lo_informa(service_ctx) -> None:
    service_ctx.pg_store_factory = lambda: _Store(error=ValueError("PostgreSQL no está configurado"))
    resultado = _decidir_supresion(service_ctx)
    assert resultado["case"]["status"] == "APPROVED"
    info = resultado["procesos"]
    assert info["consulta"]["consultada"] is False and "PostgreSQL" in info["consulta"]["motivo"]
    assert all(p["en_bd"] is None for p in info["procesos"])


@pytest.mark.skipif(not G6_MODELS.is_file(), reason="el agente G6 no está en este checkout")
def test_el_receptor_de_g6_acepta_el_sobre(service_ctx) -> None:
    """Contrato: el modelo estricto del G6 (extra='forbid') valida el sobre y su hash coincide como él lo calcula."""
    spec = importlib.util.spec_from_file_location("g6_models", G6_MODELS)
    g6 = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = g6          # pydantic resuelve las anotaciones diferidas por el módulo
    try:
        spec.loader.exec_module(g6)
    finally:
        sys.modules.pop(spec.name, None)
    service_ctx.pg_store_factory = lambda: _Store()
    sobre = next(h for h in _decidir_supresion(service_ctx)["handoffs"] if h["to_agent"] == "inventario")
    recibido = g6.Handoff.model_validate(sobre)
    assert recibido.payload.missing_systems == ["PROC-PLA"]
    cuerpo = {k: v for k, v in sobre.items() if k != "sha256"}
    assert hashlib.sha256(json.dumps(cuerpo, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest() == sobre["sha256"]
