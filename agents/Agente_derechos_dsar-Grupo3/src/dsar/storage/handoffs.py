"""Handoffs: lo que el Agente DSAR entrega a otros agentes del PIMS.

Cada handoff es un sobre JSON con un formato común. Nunca lleva valores de datos personales:
solo referencias, sistemas, nombres de campos y hashes.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any

MUTATING_RIGHTS = frozenset({"rectification", "erasure", "objection"})
DECIDED_STATES = frozenset({"APPROVED", "REJECTED", "CANCELLED"})
EVIDENCE_CONTROLS = ["A.1.3.7", "A.1.3.9", "A.1.3.10", "A.3.14", "A.3.25"]


def package_hash(package: dict[str, Any]) -> str:
    canonical = json.dumps(package, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def envelope(package: dict[str, Any], to_agent: str, control_ref: str, action: str,
             payload: dict[str, Any], requires_hitl: bool, created_at: str) -> dict[str, Any]:
    body = {
        "from_agent": "dsar",
        "to_agent": to_agent,
        "case_ref": package["case_id"],
        "control_ref": control_ref,
        "action": action,
        "payload": payload,
        "requires_hitl": requires_hitl,
        "created_at": created_at,
    }
    body["sha256"] = hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
    return body


def _as_processes(systems: list[str], process_map: dict[str, str] | None) -> list[str]:
    """Sistemas del expediente traducidos a códigos de proceso UNSA, ordenados y sin repetir; uno sin código viaja tal cual."""
    return sorted({(process_map or {}).get(system, system) for system in systems})


def build_handoffs(package: dict[str, Any], created_at: str,
                   process_map: dict[str, str] | None = None) -> list[dict[str, Any]]:
    """Handoffs de un expediente con decisión humana: Evidencia siempre; Terceros e Inventario si aplican.

    `process_map` (sistema -> código de demo.core_process) traduce los sistemas del sobre de Inventario a los
    procesos que publica el Grupo 6. La forma del sobre no cambia: su receptor no admite campos nuevos."""
    if package["status"] not in DECIDED_STATES:
        return []
    rights = package.get("request_types") or [package["request_type"]]
    records = package["discovered_records"]
    systems = sorted({item["source_system"] for item in records})
    result = [envelope(package, "evidencia", "A.3.14", "archivar_expediente", {
        "status": package["status"],
        "request_types": rights,
        "policy_id": package["policy"]["policy_id"],
        "package_sha256": package_hash(package),
        "audit_events": len(package["audit_trail"]),
        "decided_by": package["human_decision"]["reviewer"],
        "controls": EVIDENCE_CONTROLS,
    }, requires_hitl=False, created_at=created_at)]
    mutating = [right for right in rights if right in MUTATING_RIGHTS]
    if package["status"] == "APPROVED" and mutating and systems:
        result.append(envelope(package, "terceros", "A.1.3.8", "notificar_destinatarios", {
            "rights": mutating,
            "source_systems": systems,
            "fields": sorted({field for item in records for field in item["data"]}),
            "note": "Identificar destinatarios con los registros de transferencias (A.1.5.4) y monitorear acuse.",
        }, requires_hitl=True, created_at=created_at))
    missing = (package.get("coverage") or {}).get("missing_systems") or []
    if missing:
        result.append(envelope(package, "inventario", "A.1.2.9", "confirmar_cobertura",
                               {"missing_systems": _as_processes(missing, process_map),
                                "found_systems": _as_processes(systems, process_map)},
                               requires_hitl=False, created_at=created_at))
    return result


def closure_handoffs(package: dict[str, Any], created_at: str) -> list[dict[str, Any]]:
    """Al cerrar el expediente, un nuevo sobre de Evidencia con el estado final y el hash del expediente cerrado.

    Mismo formato y acción que el de la decisión (`archivar_expediente`): el receptor no necesita cambios."""
    if package["status"] != "CLOSED":
        return []
    return [envelope(package, "evidencia", "A.3.14", "archivar_expediente", {
        "status": package["status"],
        "request_types": package.get("request_types") or [package["request_type"]],
        "policy_id": package["policy"]["policy_id"],
        "package_sha256": package_hash(package),
        "audit_events": len(package["audit_trail"]),
        "decided_by": package["human_decision"]["reviewer"],
        "controls": EVIDENCE_CONTROLS,
    }, requires_hitl=False, created_at=created_at)]


def summary(handoff: dict[str, Any]) -> dict[str, Any]:
    return {key: handoff[key] for key in ("to_agent", "control_ref", "action", "sha256")}


def original(row: dict[str, Any]) -> dict[str, Any]:
    """El sobre tal como se generó, a partir de su fila en la base (la tabla guarda todos sus campos).

    Es lo que reciben los agentes que verifican el SHA-256 del productor (G5, G6): mismo contenido, mismo hash."""
    return {
        "from_agent": "dsar",
        "to_agent": row["to_agent"],
        "case_ref": row["case_id"],
        "control_ref": row["control_ref"],
        "action": row["action"],
        "payload": row["payload"],
        "requires_hitl": bool(row["requires_hitl"]),
        "created_at": row["created_at"],
        "sha256": row["sha256"],
    }
