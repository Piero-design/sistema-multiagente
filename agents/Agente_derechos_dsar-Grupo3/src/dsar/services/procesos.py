"""Procesos UNSA para el handoff al Agente de Inventario (G6, issue #8).

El G3 traduce sus sistemas de origen a códigos de proceso (`config/procesos_unsa.json`) y comprueba, solo
leyendo, si el Grupo 6 ya los cargó en `demo.core_process`. No depende de que existan: sin G6, o sin base, el
sobre viaja igual con el código y aquí queda `en_bd` en falso o desconocido.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from dsar.core.errors import CaseInputError
from dsar.paths import PROCESSES_PATH
from dsar.services.context import ServiceContext

MAX_CODE = 45  # demo.core_process.code es varchar(45)
TIPOS = ("core", "apoyo")


def validate(catalog: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    procesos = catalog.get("procesos")
    sistemas = catalog.get("sistemas")
    if not isinstance(procesos, dict) or not procesos:
        return ["procesos debe ser un objeto con al menos un proceso"]
    if not isinstance(sistemas, dict):
        return ["sistemas debe ser un objeto sistema -> código de proceso"]
    for code, info in procesos.items():
        if not code or len(code) > MAX_CODE:
            errors.append(f"{code!r}: el código debe tener entre 1 y {MAX_CODE} caracteres")
        if not isinstance(info, dict) or not str(info.get("nombre") or "").strip():
            errors.append(f"{code}: falta el nombre")
        elif info.get("tipo") not in TIPOS:
            errors.append(f"{code}: tipo debe ser {' o '.join(TIPOS)}")
    for system, code in sistemas.items():
        if code not in procesos:
            errors.append(f"{system}: el código {code!r} no está en procesos")
    return errors


def catalog(path: Path = PROCESSES_PATH) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    errors = validate(data)
    if errors:
        raise CaseInputError("Catálogo de procesos inválido: " + "; ".join(errors))
    return data


def system_map(path: Path = PROCESSES_PATH) -> dict[str, str]:
    """Sistema de origen -> código de proceso (lo que usa el sobre de Inventario)."""
    return dict(catalog(path)["sistemas"])


def resolve(ctx: ServiceContext, systems: list[str], path: Path = PROCESSES_PATH) -> dict[str, Any]:
    """Cada sistema con su proceso y, si G6 ya lo cargó, el id de demo.core_process. Nunca lanza por la base."""
    data = catalog(path)
    codes = sorted({data["sistemas"][s] for s in systems if s in data["sistemas"]})
    ids: dict[str, int] = {}
    consulta: dict[str, Any] = {"consultada": False, "motivo": None}
    if codes:
        try:
            ids = ctx.pg_store().procesos(codes)
            consulta["consultada"] = True
        except Exception as exc:  # sin DSN, sin psycopg o base caída: el handoff no depende de esto
            consulta["motivo"] = f"{type(exc).__name__}: {str(exc)[:160]}"
    items = []
    for system in systems:
        code = data["sistemas"].get(system)
        info = data["procesos"].get(code) if code else None
        items.append({
            "sistema": system,
            "process_code": code,
            "proceso": info["nombre"] if info else None,
            "process_id": ids.get(code) if code else None,
            # None = no se pudo consultar; False = consultado y G6 aún no lo cargó
            "en_bd": (code in ids) if (code and consulta["consultada"]) else None,
        })
    return {"procesos": items, "consulta": consulta}
