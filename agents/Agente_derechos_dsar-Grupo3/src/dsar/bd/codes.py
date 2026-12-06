"""Códigos de las columnas de choices de Django. La BD guarda la letra; el significado vive aquí."""

from __future__ import annotations

DERECHO = {"A": "Acceso", "R": "Rectificación", "C": "Cancelación", "O": "Oposición", "P": "Portabilidad"}
CANAL = {"V": "Virtual", "P": "Presencial", "C": "Correo"}
ESTADO_ARCO = {"P": "Pendiente", "T": "En trámite", "A": "Atendida", "D": "Denegada"}
ESTADO_CONSENT = {"V": "Vigente", "R": "Revocado", "E": "Expirado"}
ABIERTOS = frozenset({"P", "T"})
SEDES = ("Arequipa", "Camaná", "Mollendo", "El Pedregal")


def _inverso(mapa: dict[str, str]) -> dict[str, str]:
    return {v.lower(): k for k, v in mapa.items()}


def codigo(mapa: dict[str, str], valor: str | None) -> str | None:
    """Acepta la letra o el nombre ('acceso', 'Acceso', 'A'); None si no se indica."""
    if not valor:
        return None
    v = valor.strip()
    if v.upper() in mapa:
        return v.upper()
    inv = _inverso(mapa)
    if v.lower() in inv:
        return inv[v.lower()]
    raise ValueError(f"Valor desconocido: {valor!r}. Válidos: {', '.join(mapa.values())}.")
