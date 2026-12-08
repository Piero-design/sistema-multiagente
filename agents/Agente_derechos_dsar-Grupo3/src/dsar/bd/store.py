"""Acceso a PostgreSQL (solo lectura). Devuelve únicamente columnas no personales: nunca nombre, documento ni correo."""

from __future__ import annotations

import re
from typing import Any, Protocol

ARCO_SQL = """SELECT case_code, right_type, channel, applicant_district AS sede, responsible, priority, status,
       reception_datetime, sla_days, response_datetime
  FROM demo.core_arcorequest WHERE NOT is_deleted ORDER BY reception_datetime"""
CONSENT_SQL = """SELECT consent_code, purpose_category AS categoria, capture_method, status, granted_at, expires_at,
       revoked_at, observations
  FROM demo.core_consent WHERE NOT is_deleted ORDER BY granted_at"""
# Procesos del Grupo 6 (issue #8): solo código e id, para enlazar el handoff de cobertura.
PROCESOS_SQL = "SELECT code, id FROM demo.core_process WHERE NOT is_deleted AND code = ANY(%s)"
SEDE_RE = re.compile(r"Sede:\s*([^.]+)")


class Store(Protocol):
    def arco(self) -> list[dict[str, Any]]: ...
    def consentimientos(self) -> list[dict[str, Any]]: ...
    def procesos(self, codigos: list[str]) -> dict[str, int]: ...


class PgStore:
    """Conexión por consulta, en sesión de solo lectura. Requiere el extra `pg` (psycopg)."""

    def __init__(self, dsn: str) -> None:
        self._dsn = dsn

    def _rows(self, query: str, params: tuple[Any, ...] | None = None) -> list[dict[str, Any]]:
        import psycopg
        from psycopg.rows import dict_row

        with psycopg.connect(self._dsn, row_factory=dict_row, connect_timeout=5) as conn:
            conn.read_only = True
            return conn.execute(query, params).fetchall()

    def arco(self) -> list[dict[str, Any]]:
        return self._rows(ARCO_SQL)

    def procesos(self, codigos: list[str]) -> dict[str, int]:
        return {r["code"]: r["id"] for r in self._rows(PROCESOS_SQL, (list(codigos),))}

    def consentimientos(self) -> list[dict[str, Any]]:
        rows = self._rows(CONSENT_SQL)
        for r in rows:
            m = SEDE_RE.search(r.pop("observations") or "")
            r["sede"] = m.group(1).strip() if m else None
        return rows
