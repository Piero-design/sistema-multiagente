"""Análisis puro (sin BD) de solicitudes ARCO y consentimientos: plazos, revocaciones y alertas.

Los plazos se cuentan en días hábiles: lunes a viernes sin los feriados nacionales del perfil PE-LEY29733, la
misma fuente que usan el motor (dsar.core) y el generador de datos (bd/generar_datos_g3.py). Un año sin feriados
en el perfil se cuenta solo sin fines de semana: el histórico nunca deja de responder por falta de calendario.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from functools import lru_cache
from typing import Any

from dsar.bd.codes import ABIERTOS, CANAL, DERECHO, ESTADO_ARCO, ESTADO_CONSENT
from dsar.paths import PROFILES_PATH

PERFIL_PLAZOS = "PE-LEY29733"


def _d(v: Any) -> date | None:
    return v.date() if isinstance(v, datetime) else v


@lru_cache(maxsize=1)
def feriados() -> frozenset[str]:
    perfil = json.loads(PROFILES_PATH.read_text(encoding="utf-8")).get(PERFIL_PLAZOS, {})
    return frozenset(dia for dias in (perfil.get("holidays") or {}).values() for dia in dias)


def es_habil(d: date) -> bool:
    return d.weekday() < 5 and d.isoformat() not in feriados()


def sumar_dias_habiles(inicio: date, n: int) -> date:
    d = inicio
    while n > 0:
        d += timedelta(days=1)
        if es_habil(d):
            n -= 1
    return d


def dias_habiles_entre(desde: date, hasta: date) -> int:
    """Días hábiles transcurridos después de `desde` hasta `hasta` (negativo si hasta < desde)."""
    if hasta < desde:
        return -dias_habiles_entre(hasta, desde)
    return sum(1 for i in range(1, (hasta - desde).days + 1) if es_habil(desde + timedelta(days=i)))


def _en_rango(f: date | None, desde: date | None, hasta: date | None) -> bool:
    return f is not None and (desde is None or f >= desde) and (hasta is None or f <= hasta)


def limite(row: dict[str, Any]) -> date:
    return sumar_dias_habiles(_d(row["reception_datetime"]), int(row["sla_days"] or 20))


def resumen_solicitudes(rows: list[dict[str, Any]], desde: date | None = None, hasta: date | None = None,
                        sede: str | None = None, derecho: str | None = None,
                        estado: str | None = None, hoy: date | None = None) -> dict[str, Any]:
    sel = [r for r in rows if _en_rango(_d(r["reception_datetime"]), desde, hasta)
           and (not sede or r["sede"] == sede) and (not derecho or r["right_type"] == derecho)
           and (not estado or r["status"] == estado)]
    cerradas = [r for r in sel if r["status"] not in ABIERTOS and r["response_datetime"]]
    tarde = [r for r in cerradas if _d(r["response_datetime"]) > limite(r)]
    dur = [dias_habiles_entre(_d(r["reception_datetime"]), _d(r["response_datetime"])) for r in cerradas]
    vencidas = [r for r in sel if hoy and r["status"] in ABIERTOS and limite(r) < hoy]
    por_sede: dict[str, dict[str, int]] = defaultdict(lambda: {"total": 0, "fuera_de_plazo": 0, "abiertas_vencidas": 0})
    for r in sel:
        por_sede[r["sede"] or "sin sede"]["total"] += 1
    for r in tarde:
        por_sede[r["sede"] or "sin sede"]["fuera_de_plazo"] += 1
    for r in vencidas:
        por_sede[r["sede"] or "sin sede"]["abiertas_vencidas"] += 1
    return {
        "total": len(sel),
        "por_anio": dict(sorted(Counter(_d(r["reception_datetime"]).year for r in sel).items())),
        "por_derecho": {DERECHO.get(k, k): v for k, v in Counter(r["right_type"] for r in sel).most_common()},
        "por_estado": {ESTADO_ARCO.get(k, k): v for k, v in Counter(r["status"] for r in sel).most_common()},
        "por_canal": {CANAL.get(k, k): v for k, v in Counter(r["channel"] for r in sel).most_common()},
        "por_sede": dict(sorted(por_sede.items(), key=lambda kv: -kv[1]["total"])),
        "atendidas_o_cerradas": len(cerradas),
        "fuera_de_plazo": len(tarde),
        "abiertas_vencidas": len(vencidas),
        "cumplimiento_plazo_pct": round(100 * (len(cerradas) - len(tarde)) / len(cerradas), 1) if cerradas else None,
        "dias_habiles_promedio_respuesta": round(sum(dur) / len(dur), 1) if dur else None,
    }


def resumen_consentimientos(rows: list[dict[str, Any]], desde: date | None = None, hasta: date | None = None,
                            sede: str | None = None, hoy: date | None = None) -> dict[str, Any]:
    sel = [r for r in rows if _en_rango(_d(r["granted_at"]), desde, hasta) and (not sede or r["sede"] == sede)]
    rev = [r for r in sel if r["status"] == "R"]
    por_cat: dict[str, dict[str, int]] = defaultdict(lambda: {"total": 0, "revocados": 0})
    for r in sel:
        por_cat[r["categoria"] or "sin categoría"]["total"] += 1
    for r in rev:
        por_cat[r["categoria"] or "sin categoría"]["revocados"] += 1
    for v in por_cat.values():
        v["tasa_revocacion_pct"] = round(100 * v["revocados"] / v["total"], 1)
    dias_rev = [(_d(r["revoked_at"]) - _d(r["granted_at"])).days for r in rev if r["revoked_at"]]
    en_periodo = [r for r in rows if r["status"] == "R" and r["revoked_at"] and (not sede or r["sede"] == sede)
                  and _en_rango(_d(r["revoked_at"]), desde, hasta)]
    cat_rev = Counter(r["categoria"] or "sin categoría" for r in en_periodo)
    por_vencer = 0
    if hoy:
        por_vencer = sum(1 for r in sel if r["status"] == "V" and r["expires_at"]
                         and hoy <= _d(r["expires_at"]) <= hoy + timedelta(days=90))
    return {
        "total": len(sel),
        "por_estado": {ESTADO_CONSENT.get(k, k): v for k, v in Counter(r["status"] for r in sel).most_common()},
        "tasa_revocacion_pct": round(100 * len(rev) / len(sel), 1) if sel else None,
        "dias_promedio_hasta_revocar": round(sum(dias_rev) / len(dias_rev), 1) if dias_rev else None,
        "revocaciones_por_anio": dict(sorted(Counter(_d(r["revoked_at"]).year for r in rev if r["revoked_at"]).items())),
        "por_categoria": dict(sorted(por_cat.items(), key=lambda kv: -kv[1]["revocados"])),
        # Revocaciones cuya FECHA DE REVOCACIÓN cae en el periodo (no la de otorgamiento)
        "revocaciones_en_periodo": {"total": len(en_periodo), "por_categoria": dict(cat_rev.most_common()),
                                    "por_sede": dict(Counter(r["sede"] or "sin sede" for r in en_periodo).most_common())},
        "por_sede": dict(Counter(r["sede"] or "sin sede" for r in sel).most_common()),
        "vigentes_que_vencen_en_90_dias": por_vencer,
    }


# Estatus de cada RESPONSABLE (Demo 2 del issue #12: «atrasados / a medias / al día»), a partir de sus casos abiertos.
ESTATUS = ("atrasado", "a_medias", "al_dia")
ESTATUS_ETIQUETA = {"atrasado": "Atrasado", "a_medias": "A medias", "al_dia": "Al día"}


def estatus_responsable(grupos: dict[str, list[dict[str, Any]]]) -> str:
    """Atrasado si tiene algún caso vencido; a medias si, sin vencidos, tiene casos por vencer; si no, al día."""
    if grupos["atrasado"]:
        return "atrasado"
    return "a_medias" if grupos["por_vencer"] else "al_dia"


def alertas_plazos(rows: list[dict[str, Any]], hoy: date, dias_aviso: int = 5,
                   estatus: str | None = None) -> dict[str, Any]:
    """Casos abiertos por responsable y situación: atrasado (plazo vencido), por vencer (≤ dias_aviso hábiles) o al día.

    Cada responsable recibe además un estatus (atrasado / a medias / al día); `estatus` deja solo los de ese estatus."""
    if estatus is not None and estatus not in ESTATUS:
        raise ValueError(f"estatus debe ser uno de: {', '.join(ESTATUS)}.")
    grupos: dict[str, dict[str, list[dict[str, Any]]]] = defaultdict(lambda: {"atrasado": [], "por_vencer": [], "al_dia": []})
    for r in (r for r in rows if r["status"] in ABIERTOS):
        vence = limite(r)
        faltan = dias_habiles_entre(hoy, vence)
        if vence < hoy and faltan == 0:  # venció en fin de semana o feriado: ya está atrasado
            faltan = -1
        situacion = "atrasado" if faltan < 0 else "por_vencer" if faltan <= dias_aviso else "al_dia"
        grupos[r["responsible"] or "sin responsable"][situacion].append({
            "caso": r["case_code"], "derecho": DERECHO.get(r["right_type"], r["right_type"]), "sede": r["sede"],
            "estado": ESTADO_ARCO.get(r["status"], r["status"]), "vence": vence.isoformat(),
            "dias_habiles_restantes": faltan,
        })
    de_cada = {nombre: estatus_responsable(g) for nombre, g in grupos.items()}
    if estatus:
        grupos = {nombre: g for nombre, g in grupos.items() if de_cada[nombre] == estatus}
    total = Counter()
    for g in grupos.values():
        for k, v in g.items():
            total[k] += len(v)
    return {
        "fecha": hoy.isoformat(), "dias_aviso": dias_aviso, "estatus_filtrado": estatus, "abiertos": sum(total.values()),
        "atrasados": total["atrasado"], "por_vencer": total["por_vencer"], "al_dia": total["al_dia"],
        "responsables_por_estatus": {e: sorted(n for n in grupos if de_cada[n] == e) for e in ESTATUS},
        "estatus_responsable": {n: de_cada[n] for n in sorted(grupos)},
        "por_responsable": {k: {s: v for s, v in g.items()} for k, g in sorted(grupos.items())},
    }
