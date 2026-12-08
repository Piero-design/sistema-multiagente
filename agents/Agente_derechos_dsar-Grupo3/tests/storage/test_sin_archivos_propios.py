"""Issue #12: el agente guarda en su base (PostgreSQL en la plataforma), no en archivos propios."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from dsar.mcp import tools
from dsar.services import decisions, export, system


def _archivos(base: Path) -> set[str]:
    """Todo lo que hay en el directorio temporal salvo la BD SQLite de la prueba y la política copiada."""
    return {p.relative_to(base).as_posix() for p in base.rglob("*") if p.is_file()
            and p.parts[len(base.parts)] not in ("data", "config")}


def test_decidir_y_exportar_no_escriben_archivos(service_ctx, tmp_path) -> None:
    antes = _archivos(tmp_path)
    caso = tools.crear_caso(service_ctx, "person-001", ["erasure"], received_at="2026-10-20",
                            identity_status="verified", identity_reference="REF-1")
    cid = caso["case_id"]
    decisions.decide(service_ctx, cid, "DPO Revisor", "APPROVED", "Procede la supresión", role="DPO")
    decisions.decide(service_ctx, cid, "Asesora Legal", "APPROVED", "Sin impedimento legal", role="Legal")
    salida = export.export_case(service_ctx, cid, "Borrador de respuesta", [{"rol": "dpo", "texto": "ok"}], "DPO Revisor")
    assert _archivos(tmp_path) == antes

    # la exportación quedó registrada y su hash corresponde al paquete que se entrega para descargar
    assert salida["files"] == export.FILES and set(salida["bundle"]) == set(export.FILES)
    calculado = hashlib.sha256(json.dumps(salida["bundle"], sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    assert salida["sha256"] == calculado
    [guardada] = export.list_exports(service_ctx, cid)
    assert guardada["id"] == salida["export_id"] and guardada["sha256"] == calculado
    assert guardada["reviewer"] == "DPO Revisor" and guardada["draft"] == "Borrador de respuesta"
    assert guardada["conversation"] == [{"rol": "dpo", "texto": "ok"}]

    # los sobres se sirven desde la base, con todos los campos del original
    sobres = system.envelopes(service_ctx, cid)
    assert {s["to_agent"] for s in sobres} == {"evidencia", "terceros", "inventario"}
    assert all(set(s) == {"from_agent", "to_agent", "case_ref", "control_ref", "action", "payload",
                          "requires_hitl", "created_at", "sha256"} for s in sobres)
