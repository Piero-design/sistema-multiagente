"""Exportación del expediente validado: queda registrada en la base del agente y se entrega para descargar.

No se escriben archivos (issue #12: el agente guarda en PostgreSQL, no en archivos propios). Cada exportación guarda
el borrador, la conversación y los hashes del expediente y del paquete completo; el expediente y la solicitud ya
están en la base. La persona descarga el paquete desde el navegador.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any

from dsar.assistant.guard import executed_claims
from dsar.core.errors import CaseInputError
from dsar.core.procedures import ensure_exportable
from dsar.core.validator import validate
from dsar.services import cases
from dsar.services.context import ServiceContext
from dsar.services.errors import check_case_id

MAX_DRAFT = 200_000
# Nombres de las partes del paquete (los que tenían los archivos de la versión anterior).
FILES = ["case-package.json", "request.json", "conversation.json", "response-draft.md"]


def _sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def export_case(ctx: ServiceContext, case_id: str, draft: str, conversation: list[dict[str, Any]],
                reviewer: str | None = None) -> dict[str, Any]:
    case_id = check_case_id(case_id)
    package = cases.get(ctx, case_id)
    ensure_exportable(package)
    errors = validate(package)
    if errors:
        raise CaseInputError("No se puede exportar un expediente invalido: " + "; ".join(errors))
    if not isinstance(draft, str) or len(draft) > MAX_DRAFT:
        raise CaseInputError("Borrador invalido.")
    bundle = {"case-package.json": package, "request.json": cases.payload(ctx, case_id),
              "conversation.json": conversation, "response-draft.md": draft}
    sha256 = _sha256(bundle)
    export_id = ctx.repository.add_export({
        "case_id": case_id, "reviewer": (reviewer or "").strip() or None, "package_sha256": _sha256(package),
        "draft": draft, "conversation": conversation, "sha256": sha256,
    })
    return {"case_id": case_id, "export_id": export_id, "sha256": sha256, "files": FILES, "bundle": bundle,
            "warnings": executed_claims(draft)}


def list_exports(ctx: ServiceContext, case_id: str) -> list[dict[str, Any]]:
    return ctx.repository.list_exports(check_case_id(case_id))
