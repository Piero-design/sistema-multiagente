"""Módulo de Indicadores del PIMS + Brecha normativa (Grupo 7).

Lee del PostgreSQL compartido (esquema ``demo``), siempre en modo solo lectura:

* ``core_dashboardtarget``: metas y umbrales de alerta de cada KPI.
* ``core_dashboardsnapshot``: cierres mensuales 2024-2026 de los KPIs del PIMS.
* ``core_gaprequirement``: brecha de las cláusulas 4-10.
* ``core_gapannexaassessment`` + ``core_annexacontrol``: brecha y aplicabilidad del Anexo A (SoA).

Si PostgreSQL no está configurado, falla, o el seed del grupo aún no se cargó, se usan
los mismos datos desde ``knowledge/indicadores/datos_demo.json`` (los genera
``bd/generar_datos_g7.py``). Cada respuesta indica de qué fuente salió.

Dos capacidades para la demo:

1. ``responder(pregunta)``: consultas analíticas históricas (evolución, comparativas por año,
   sedes, cláusulas, responsables). Todo se calcula aquí, de forma determinista; el LLM
   (opcional) solo redacta a partir de las cifras ya calculadas.
2. ``preparar_alertas()``: acción operativa. Clasifica a cada responsable en *sin avance*,
   *a medias* o *al día* y redacta un correo distinto para cada caso (no se envía nada).
"""

from __future__ import annotations

import json
import os
import re
import threading
import time
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

BASE_DIR = Path(__file__).resolve().parent
DIR_DATOS = BASE_DIR / "knowledge" / "indicadores"
DIR_ALERTAS = BASE_DIR / "runtime" / "alertas"

ESTADOS_FILA = {"P": "pendiente (sin avance)", "E": "en proceso", "C": "completado", "N": "no aplica"}
SEDES = {
    "compliance_sede_central": "Central",
    "compliance_sede_camana": "Camaná",
    "compliance_sede_mollendo": "Mollendo",
    "compliance_sede_el_pedregal": "El Pedregal",
}
FAMILIAS_ANEXO = {
    "A.5": "Controles organizacionales", "A.6": "Controles de personas", "A.7": "Controles físicos",
    "A.8": "Controles tecnológicos", "A.1": "Controles PII para responsables (A.1)",
    "A.2": "Controles PII para encargados (A.2)",
}
_ACENTOS = str.maketrans("áéíóúÁÉÍÓÚüÜñÑ", "aeiouAEIOUuUnN")

# Palabras de la pregunta -> KPI (para preguntas de evolución).
SINONIMOS_KPI = [
    (("capacitacion", "capacitados", "formacion", "entrenamiento"), "training_completion_rate"),
    (("nota", "examen", "puntaje"), "training_avg_score"),
    (("arco", "dsar", "derechos"), "arcop_ontime_rate"),
    (("incidente", "incidentes", "brechas de datos", "resolucion"), "incident_avg_resolution_days"),
    (("tratamiento de riesgo", "planes de tratamiento"), "risk_treatment_coverage"),
    (("riesgo", "riesgos"), "risk_evaluation_coverage"),
    (("documento", "documentos", "documental"), "documents_current"),
    (("consentimiento", "consentimientos"), "consent_active_rate"),
    (("madurez", "cmmi"), "maturity_global"),
    (("ley 29733", "29733", "ley de proteccion"), "law_29733_compliance"),
    (("mfa", "multifactor", "accesos fallidos"), "security_active_users_30d"),
    (("soa", "aplicabilidad", "cobertura"), "soa_coverage"),
    (("acciones correctivas", "auditoria", "auditorias"), "audit_overdue_actions"),
    (("cumplimiento", "global", "pims"), "compliance_global"),
]


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------

def _norm(texto: Any) -> str:
    valor = str(texto or "").translate(_ACENTOS).lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9.\s]", " ", valor)).strip()


def _num(valor: Any) -> float | None:
    if valor is None:
        return None
    try:
        return float(valor)
    except (TypeError, ValueError):
        return None


def _fecha(valor: Any) -> date | None:
    if valor is None or valor == "":
        return None
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    try:
        return date.fromisoformat(str(valor)[:10])
    except ValueError:
        return None


def _fmt(valor: float | None, unidad: str = "") -> str:
    if valor is None:
        return "sin dato"
    if unidad == "%":
        return f"{valor:.1f} %"
    if unidad == "nivel":
        return f"{valor:.2f}"
    if float(valor).is_integer():
        return f"{int(valor)} {unidad}".strip()
    return f"{valor:.1f} {unidad}".strip()


def _siguiente_habil(dia: date) -> date:
    dia += timedelta(days=1)
    while dia.weekday() >= 5:
        dia += timedelta(days=1)
    return dia


def semaforo(valor: float | None, meta: float | None, alerta: float | None, direccion: str) -> str:
    """verde / ambar / rojo / sin_meta / sin_dato."""
    if valor is None:
        return "sin_dato"
    if meta is None or alerta is None or direccion not in {"up", "down"}:
        return "sin_meta"
    if direccion == "up":
        if valor >= meta:
            return "verde"
        return "ambar" if valor >= alerta else "rojo"
    if valor <= meta:
        return "verde"
    return "ambar" if valor <= alerta else "rojo"


# ---------------------------------------------------------------------------
# Fuente de datos (PostgreSQL de solo lectura con respaldo JSON)
# ---------------------------------------------------------------------------

class FuenteIndicadores:
    """Carga metas, cierres mensuales y filas de brecha con una caché corta."""

    SQL = {
        "targets": """
            SELECT kpi_key, target_value, warning_value, is_enabled
              FROM demo.core_dashboardtarget
             WHERE is_deleted = false
        """,
        "snapshots": """
            SELECT month, kpi_key, value, has_data
              FROM demo.core_dashboardsnapshot
             WHERE has_data = true
             ORDER BY kpi_key, month
        """,
        "gap_requirements": """
            SELECT requirement_code, soa_clause, standard, description, current_level, target_level, gap,
                   compliance, evidence, improvement_action, responsible, priority, due_date, status
              FROM demo.core_gaprequirement
             WHERE is_deleted = false
             ORDER BY id
        """,
        "gap_annexa": """
            SELECT ac.id AS control_id, ac.code, ac.name, ac.group_code, g.is_applicable,
                   g.applicability_justification, g.current_level, g.target_level, g.gap, g.compliance,
                   g.evidence, g.improvement_action, g.responsible, g.priority, g.due_date, g.status
              FROM demo.core_gapannexaassessment g
              JOIN demo.core_annexacontrol ac ON ac.id = g.annex_a_control_id
             WHERE g.is_deleted = false
             ORDER BY ac.sort_order, ac.id
        """,
    }

    def __init__(self, conexion: Any = None, *, ttl: float = 60.0, dir_datos: Path | None = None):
        """``conexion``: objeto con ``_connect()`` (``repository.PostgresSoA``) o ``None`` para solo JSON."""
        self.conexion = conexion
        self.ttl = ttl
        self.dir_datos = Path(dir_datos or os.getenv("G7_INDICADORES_DIR") or DIR_DATOS)
        self._lock = threading.Lock()
        self._cache: dict[str, Any] | None = None
        self._cache_t = 0.0
        self.ultimo_error: str | None = None

    # -- JSON local ------------------------------------------------------
    def _json(self, nombre: str) -> Any:
        return json.loads((self.dir_datos / nombre).read_text(encoding="utf-8"))

    def catalogo_kpis(self) -> list[dict[str, Any]]:
        return self._json("kpis.json")

    def responsables(self) -> list[dict[str, Any]]:
        return self._json("responsables.json")

    # -- PostgreSQL ------------------------------------------------------
    def _desde_postgres(self) -> dict[str, list[dict[str, Any]]]:
        out: dict[str, list[dict[str, Any]]] = {}
        with self.conexion._connect() as conn:  # noqa: SLF001 - conexión compartida del repositorio
            # El agente nunca escribe en estas tablas.
            try:
                conn.read_only = True
            except Exception:  # noqa: BLE001 - algunos drivers no lo permiten
                pass
            with conn.cursor() as cur:
                for nombre, sql in self.SQL.items():
                    cur.execute(sql)
                    out[nombre] = [dict(fila) for fila in cur.fetchall()]
        return out

    def cargar(self, *, forzar: bool = False) -> dict[str, Any]:
        with self._lock:
            if not forzar and self._cache is not None and time.monotonic() - self._cache_t < self.ttl:
                return self._cache
            local = self._json("datos_demo.json")
            datos: dict[str, Any] = {
                "targets": [], "snapshots": local["snapshots"], "gap_requirements": local["gap_requirements"],
                "gap_annexa": local["gap_annexa"], "fuente": {},
            }
            fuente_pg = "postgres" if self.conexion is not None and getattr(self.conexion, "configured", False) else None
            pg: dict[str, list[dict[str, Any]]] = {}
            if fuente_pg:
                try:
                    pg = self._desde_postgres()
                    self.ultimo_error = None
                except Exception as exc:  # noqa: BLE001 - se degrada al JSON
                    self.ultimo_error = f"{type(exc).__name__}: {exc}"
                    pg = {}
            for nombre in ("snapshots", "gap_requirements", "gap_annexa"):
                filas = pg.get(nombre) or []
                # Si el seed del G7 no está cargado (niveles en NULL o serie vacía), se usa el JSON.
                cargado = bool(filas) and (nombre == "snapshots" or any(f.get("current_level") is not None for f in filas))
                if cargado:
                    datos[nombre] = filas
                    datos["fuente"][nombre] = "postgres"
                else:
                    datos["fuente"][nombre] = "local" if not pg else "local (seed G7 no cargado en PostgreSQL)"
            catalogo = {k["kpi_key"]: k for k in self.catalogo_kpis()}
            metas_pg = {t["kpi_key"]: t for t in pg.get("targets") or []}
            datos["targets"] = [
                {
                    "kpi_key": key,
                    "target_value": _num(metas_pg[key]["target_value"]) if key in metas_pg else _num(k.get("meta")),
                    "warning_value": _num(metas_pg[key]["warning_value"]) if key in metas_pg else _num(k.get("alerta")),
                    "is_enabled": bool(metas_pg[key]["is_enabled"]) if key in metas_pg else True,
                }
                for key, k in catalogo.items()
            ]
            datos["fuente"]["targets"] = "postgres" if metas_pg else "local"
            datos["fuente"]["error"] = self.ultimo_error
            self._cache, self._cache_t = datos, time.monotonic()
            return datos

    def estado(self) -> dict[str, Any]:
        datos = self.cargar()
        return {"fuentes": datos["fuente"], "ultimo_error": self.ultimo_error}


# ---------------------------------------------------------------------------
# Servicio analítico
# ---------------------------------------------------------------------------

class IndicadoresService:
    def __init__(self, fuente: FuenteIndicadores, *, hoy: date | None = None):
        self.fuente = fuente
        self._hoy = hoy

    @property
    def hoy(self) -> date:
        return self._hoy or date.today()

    # -- datos base ------------------------------------------------------
    def _kpis(self) -> dict[str, dict[str, Any]]:
        datos = self.fuente.cargar()
        metas = {t["kpi_key"]: t for t in datos["targets"]}
        out = {}
        for k in self.fuente.catalogo_kpis():
            meta = metas.get(k["kpi_key"], {})
            out[k["kpi_key"]] = {**k, "meta": meta.get("target_value", k.get("meta")),
                                 "alerta": meta.get("warning_value", k.get("alerta"))}
        return out

    def _series(self) -> dict[str, list[tuple[date, float]]]:
        series: dict[str, list[tuple[date, float]]] = defaultdict(list)
        for s in self.fuente.cargar()["snapshots"]:
            mes, valor = _fecha(s.get("month")), _num(s.get("value"))
            if mes and valor is not None:
                series[str(s["kpi_key"])].append((mes, valor))
        for valores in series.values():
            valores.sort()
        return series

    def _filas_brecha(self) -> list[dict[str, Any]]:
        datos = self.fuente.cargar()
        filas = []
        for r in datos["gap_requirements"]:
            filas.append({
                "tipo": "requisito", "codigo": r.get("requirement_code"),
                "descripcion": f"Cláusula {r.get('soa_clause')} - {r.get('standard')}",
                "agrupador": f"Cláusula {r.get('soa_clause')}", **self._comunes(r),
            })
        for a in datos["gap_annexa"]:
            if a.get("is_applicable") is False:
                continue
            filas.append({
                "tipo": "control", "codigo": a.get("code"), "descripcion": a.get("name"),
                "agrupador": self._familia(a.get("group_code") or a.get("code") or ""), **self._comunes(a),
            })
        return filas

    def _comunes(self, r: Mapping[str, Any]) -> dict[str, Any]:
        vence = _fecha(r.get("due_date"))
        return {
            "nivel_actual": r.get("current_level"), "nivel_objetivo": r.get("target_level"),
            "gap": int(r.get("gap") or 0), "cumplimiento": _num(r.get("compliance")),
            "responsable": (r.get("responsible") or "Sin responsable").strip(), "prioridad": r.get("priority"),
            "vence": vence.isoformat() if vence else None, "estado_fila": r.get("status"),
            "accion": r.get("improvement_action"),
            "dias_vencido": (self.hoy - vence).days if vence and vence < self.hoy else 0,
            "dias_para_vencer": (vence - self.hoy).days if vence and vence >= self.hoy else None,
        }

    @staticmethod
    def _familia(group_code: str) -> str:
        g = str(group_code)
        return g if g in {"A.5", "A.6", "A.7", "A.8"} else g[:3]

    # -- 1. Dashboard ----------------------------------------------------
    def dashboard(self) -> dict[str, Any]:
        kpis, series = self._kpis(), self._series()
        tarjetas = []
        for key, k in kpis.items():
            serie = series.get(key, [])
            if not serie:
                continue
            mes, valor = serie[-1]
            hace_un_ano = next((v for m, v in serie if m == date(mes.year - 1, mes.month, 1)), None)
            inicio = serie[0][1]
            tarjetas.append({
                "kpi_key": key, "nombre": k["nombre"], "modulo": k.get("modulo"), "unidad": k["unidad"],
                "direccion": k["direccion"], "responsable": k.get("responsable"), "mes": mes.isoformat(),
                "valor": valor, "meta": k["meta"], "alerta": k["alerta"],
                "semaforo": semaforo(valor, k["meta"], k["alerta"], k["direccion"]),
                "variacion_anual": None if hace_un_ano is None else round(valor - hace_un_ano, 2),
                "variacion_desde_2024": round(valor - inicio, 2),
                "propio_g7": k.get("propio_g7", False),
                "tendencia": [v for _, v in serie[-12:]],
            })
        conteo = defaultdict(int)
        for t in tarjetas:
            conteo[t["semaforo"]] += 1
        return {
            "corte": max((t["mes"] for t in tarjetas), default=None),
            "resumen": {"verdes": conteo["verde"], "ambar": conteo["ambar"], "rojos": conteo["rojo"], "total": len(tarjetas)},
            "kpis": tarjetas,
            "fuente": self.fuente.cargar()["fuente"],
        }

    # -- 2. Serie y comparativa anual -------------------------------------
    def serie(self, kpi_key: str) -> dict[str, Any]:
        kpis, series = self._kpis(), self._series()
        if kpi_key not in kpis:
            raise KeyError(f"KPI desconocido: {kpi_key}")
        k, serie = kpis[kpi_key], series.get(kpi_key, [])
        por_ano: dict[int, list[tuple[date, float]]] = defaultdict(list)
        for mes, valor in serie:
            por_ano[mes.year].append((mes, valor))
        anual = []
        for ano, valores in sorted(por_ano.items()):
            solo = [v for _, v in valores]
            rojos = [m.strftime("%Y-%m") for m, v in valores if semaforo(v, k["meta"], k["alerta"], k["direccion"]) == "rojo"]
            anual.append({
                "ano": ano, "promedio": round(sum(solo) / len(solo), 2), "cierre": solo[-1],
                "mes_cierre": valores[-1][0].strftime("%Y-%m"), "minimo": min(solo), "maximo": max(solo),
                "meses": len(solo), "meses_en_rojo": len(rojos), "detalle_rojo": rojos,
            })
        caidas = []
        for (m0, v0), (m1, v1) in zip(serie, serie[1:]):
            delta = v1 - v0 if k["direccion"] != "down" else v0 - v1
            if delta <= -2.5 and k["unidad"] in {"%", "puntos"}:
                caidas.append({"mes": m1.strftime("%Y-%m"), "de": v0, "a": v1})
        return {
            "kpi": {key: k.get(key) for key in ("kpi_key", "nombre", "unidad", "direccion", "meta", "alerta", "responsable", "modulo")},
            "serie": [{"mes": m.isoformat(), "valor": v,
                       "semaforo": semaforo(v, k["meta"], k["alerta"], k["direccion"])} for m, v in serie],
            "anual": anual,
            "caidas_relevantes": caidas,
        }

    # -- 3. Sedes ----------------------------------------------------------
    def sedes(self) -> dict[str, Any]:
        filas = []
        for key, nombre in SEDES.items():
            s = self.serie(key)
            anual = {a["ano"]: a for a in s["anual"]}
            primero, ultimo = s["serie"][0], s["serie"][-1]
            filas.append({
                "sede": nombre, "kpi_key": key, "actual": ultimo["valor"], "mes": ultimo["mes"],
                "semaforo": ultimo["semaforo"], "inicio_2024": primero["valor"],
                "mejora_total": round(ultimo["valor"] - primero["valor"], 2),
                "cierres": {str(a): anual[a]["cierre"] for a in sorted(anual)},
                "promedios": {str(a): anual[a]["promedio"] for a in sorted(anual)},
                "meta": s["kpi"]["meta"], "alerta": s["kpi"]["alerta"],
            })
        filas.sort(key=lambda f: f["actual"])
        return {
            "sedes": filas,
            "mas_rezagada": filas[0]["sede"] if filas else None,
            "mayor_mejora": max(filas, key=lambda f: f["mejora_total"])["sede"] if filas else None,
        }

    # -- 4. Brecha por cláusula y por grupo del Anexo A --------------------
    def brecha_clausulas(self) -> dict[str, Any]:
        datos = self.fuente.cargar()
        por_clausula: dict[str, list[Mapping[str, Any]]] = defaultdict(list)
        for r in datos["gap_requirements"]:
            por_clausula[str(r.get("soa_clause"))].append(r)
        series = self._series()
        filas = []
        for clausula in sorted(por_clausula, key=lambda c: int(c) if c.isdigit() else 99):
            rs = por_clausula[clausula]
            niveles = [_num(r.get("compliance")) for r in rs if _num(r.get("compliance")) is not None]
            abiertas = [r for r in rs if int(r.get("gap") or 0) > 0 and r.get("status") != "C"]
            vencidas = [r for r in abiertas if (_fecha(r.get("due_date")) or date.max) < self.hoy]
            serie = series.get(f"clause_{clausula}_compliance", [])
            hace_un_ano = next((v for m, v in serie if serie and m == date(serie[-1][0].year - 1, serie[-1][0].month, 1)), None)
            filas.append({
                "clausula": clausula, "requisitos": len(rs),
                "cumplimiento": round(sum(niveles) / len(niveles), 2) if niveles else None,
                "gap_total": sum(int(r.get("gap") or 0) for r in rs),
                "brechas_abiertas": len(abiertas), "vencidas": len(vencidas),
                "sin_avance": sum(1 for r in abiertas if r.get("status") == "P"),
                "cumplimiento_2024": serie[0][1] if serie else None,
                "cumplimiento_hace_un_ano": hace_un_ano,
                "responsables": sorted({(r.get("responsible") or "").strip() for r in abiertas if r.get("responsible")}),
            })
        peor = min((f for f in filas if f["cumplimiento"] is not None), key=lambda f: f["cumplimiento"], default=None)
        return {"clausulas": filas, "mas_debil": peor["clausula"] if peor else None}

    def brecha_anexo(self) -> dict[str, Any]:
        datos = self.fuente.cargar()
        grupos: dict[str, list[Mapping[str, Any]]] = defaultdict(list)
        excluidos = []
        for a in datos["gap_annexa"]:
            if a.get("is_applicable") is False:
                excluidos.append({"control": a.get("code"), "nombre": a.get("name"),
                                  "justificacion": a.get("applicability_justification")})
                continue
            grupos[self._familia(a.get("group_code") or "")].append(a)
        filas = []
        for familia, filas_g in sorted(grupos.items()):
            niveles = [int(a["current_level"]) for a in filas_g if a.get("current_level") is not None]
            filas.append({
                "grupo": familia, "nombre": FAMILIAS_ANEXO.get(familia, familia), "controles": len(filas_g),
                "madurez_promedio": round(sum(niveles) / len(niveles), 2) if niveles else None,
                "implementados": sum(1 for a in filas_g if a.get("status") == "C"),
                "en_proceso": sum(1 for a in filas_g if a.get("status") == "E"),
                "sin_avance": sum(1 for a in filas_g if a.get("status") == "P"),
                "vencidos": sum(1 for a in filas_g if int(a.get("gap") or 0) > 0 and a.get("status") != "C"
                                and (_fecha(a.get("due_date")) or date.max) < self.hoy),
            })
        peor = min((f for f in filas if f["madurez_promedio"] is not None), key=lambda f: f["madurez_promedio"], default=None)
        return {"grupos": filas, "excluidos": excluidos, "mas_debil": peor["grupo"] if peor else None,
                "total_aplicables": sum(f["controles"] for f in filas)}

    # -- 5. Vencidos por responsable ----------------------------------------
    def vencidos(self) -> dict[str, Any]:
        abiertas = [f for f in self._filas_brecha() if f["gap"] > 0 and f["estado_fila"] != "C"]
        por_resp: dict[str, dict[str, Any]] = {}
        for f in abiertas:
            r = por_resp.setdefault(f["responsable"], {"responsable": f["responsable"], "vencidas": 0,
                                                       "vencidas_sin_avance": 0, "por_vencer_15d": 0, "en_plazo": 0,
                                                       "max_dias_vencido": 0})
            if f["dias_vencido"] > 0:
                r["vencidas"] += 1
                r["max_dias_vencido"] = max(r["max_dias_vencido"], f["dias_vencido"])
                if f["estado_fila"] == "P":
                    r["vencidas_sin_avance"] += 1
            elif f["dias_para_vencer"] is not None and f["dias_para_vencer"] <= 15:
                r["por_vencer_15d"] += 1
            else:
                r["en_plazo"] += 1
        filas = sorted(por_resp.values(), key=lambda r: (-r["vencidas_sin_avance"], -r["vencidas"], r["responsable"]))
        return {"fecha_referencia": self.hoy.isoformat(), "responsables": filas,
                "total_vencidas": sum(r["vencidas"] for r in filas)}

    def kpis_fuera_de_meta(self) -> list[dict[str, Any]]:
        return [t for t in self.dashboard()["kpis"] if t["semaforo"] in {"rojo", "ambar"}]

    # -- 6. Demo 2: alertas diferenciadas ------------------------------------
    def preparar_alertas(self, *, guardar: bool = True, solo: Sequence[str] | None = None) -> dict[str, Any]:
        directorio = {r["label"]: r for r in self.fuente.responsables()}
        opd = next((r for r in directorio.values() if r["id"] == "opd"), None)
        comite = next((r for r in directorio.values() if r["id"] == "comite"), None)
        filas = [f for f in self._filas_brecha() if f["gap"] > 0 and f["estado_fila"] != "C"]
        kpis_mal = [k for k in self.kpis_fuera_de_meta() if k["semaforo"] == "rojo"]

        por_resp: dict[str, dict[str, Any]] = {}
        for f in filas:
            por_resp.setdefault(f["responsable"], {"items": [], "kpis": []})["items"].append(f)
        for k in kpis_mal:
            por_resp.setdefault(k["responsable"], {"items": [], "kpis": []})["kpis"].append(k)

        envio = _siguiente_habil(self.hoy)
        reunion = _siguiente_habil(envio)
        alertas = []
        for label, grupo in por_resp.items():
            persona = directorio.get(label, {"label": label, "nombre": label, "cargo": label, "sede": "Central",
                                             "correo": None, "id": None})
            items = sorted(grupo["items"], key=lambda f: (-f["dias_vencido"], f["vence"] or "9999"))
            vencidas_p = [f for f in items if f["dias_vencido"] > 0 and f["estado_fila"] == "P"]
            vencidas_e = [f for f in items if f["dias_vencido"] > 0 and f["estado_fila"] != "P"]
            por_vencer = [f for f in items if f["dias_vencido"] == 0 and f["dias_para_vencer"] is not None
                          and f["dias_para_vencer"] <= 15]
            en_plazo = [f for f in items if f not in vencidas_p and f not in vencidas_e and f not in por_vencer]
            if vencidas_p:
                estado = "sin_avance"
            elif vencidas_e or grupo["kpis"]:
                estado = "a_medias"
            else:
                estado = "al_dia"
            cc = [r["correo"] for r in (opd, comite) if r and r["correo"] and r["correo"] != persona.get("correo")][:1]
            correo = self._redactar(persona, estado, vencidas_p, vencidas_e, por_vencer, en_plazo, grupo["kpis"],
                                    envio, reunion, cc)
            alertas.append({
                "responsable": label, "nombre": persona.get("nombre"), "cargo": persona.get("cargo"),
                "sede": persona.get("sede"), "correo_destino": persona.get("correo"), "estado": estado,
                "resumen": {"vencidas_sin_avance": len(vencidas_p), "vencidas_en_proceso": len(vencidas_e),
                            "por_vencer_15d": len(por_vencer), "en_plazo": len(en_plazo),
                            "kpis_en_rojo": len(grupo["kpis"])},
                "items": [{k: f[k] for k in ("tipo", "codigo", "descripcion", "estado_fila", "vence", "dias_vencido",
                                             "prioridad", "gap")} for f in items],
                "kpis": [{k: v for k, v in kpi.items() if k in ("kpi_key", "nombre", "valor", "meta", "unidad", "semaforo")}
                         for kpi in grupo["kpis"]],
                "correo": correo,
            })
        orden = {"sin_avance": 0, "a_medias": 1, "al_dia": 2}
        alertas.sort(key=lambda a: (orden[a["estado"]], -a["resumen"]["vencidas_sin_avance"],
                                    -a["resumen"]["vencidas_en_proceso"], a["responsable"]))
        if solo:
            alertas = [a for a in alertas if a["estado"] in set(solo)]
        conteo = {e: sum(1 for a in alertas if a["estado"] == e) for e in orden}
        resultado = {
            "fecha_referencia": self.hoy.isoformat(), "conteo": conteo, "alertas": alertas,
            "modo": "borradores (no se envía ningún correo; requiere revisión del DPO)",
            "fuente": self.fuente.cargar()["fuente"],
        }
        if guardar:
            resultado["archivos"] = self._guardar_eml(alertas)
        return resultado

    def _redactar(self, persona, estado, vencidas_p, vencidas_e, por_vencer, en_plazo, kpis, envio, reunion, cc):
        nombre = str(persona.get("nombre") or persona.get("label")).split(" (")[0]
        saludo = f"Estimado(a) {nombre}:"

        def lista(filas: Iterable[Mapping[str, Any]], con_dias: bool = True, limite: int = 8) -> str:
            lineas = []
            filas = list(filas)
            for f in filas[:limite]:
                extra = f" (vencida hace {f['dias_vencido']} días)" if con_dias and f["dias_vencido"] else (
                    f" (vence el {f['vence']})" if f.get("vence") else "")
                lineas.append(f"  - {f['codigo']} {f['descripcion']}: {ESTADOS_FILA.get(f['estado_fila'], f['estado_fila'])}{extra}")
            if len(filas) > limite:
                lineas.append(f"  - ... y {len(filas) - limite} más (detalle en el dashboard del PIMS)")
            return "\n".join(lineas)

        def lista_kpis() -> str:
            return "\n".join(f"  - {k['nombre']}: {_fmt(k['valor'], k['unidad'])} (meta {_fmt(k['meta'], k['unidad'])})"
                             for k in kpis)

        firma = ("\n\nAtentamente,\nAgente de Indicadores del PIMS (Grupo 7) - borrador para revisión del "
                 "Oficial de Datos Personales (DPO)\nUniversidad Nacional de San Agustín de Arequipa")
        if estado == "sin_avance":
            asunto = f"[PIMS UNSA] CITACIÓN: {len(vencidas_p)} acciones de brecha vencidas sin avance"
            cuerpo = (
                f"{saludo}\n\nEl seguimiento del PIMS al {self.hoy.strftime('%d/%m/%Y')} muestra acciones a su cargo "
                f"vencidas y sin ningún avance registrado:\n{lista(vencidas_p)}\n"
                + (f"\nAdemás, vencidas con avance parcial:\n{lista(vencidas_e)}\n" if vencidas_e else "")
                + (f"\nIndicadores a su cargo en rojo:\n{lista_kpis()}\n" if kpis else "")
                + f"\nLe citamos a una reunión de seguimiento el {reunion.strftime('%d/%m/%Y')} a las 09:00 en la "
                  "oficina del Oficial de Datos Personales (o por videoconferencia). Traiga un plan de regularización con "
                  "fechas y la evidencia de lo que ya tenga avanzado."
                + firma
            )
            hora, tipo = "08:00", "citación"
        elif estado == "a_medias":
            asunto = f"[PIMS UNSA] Recordatorio: {len(vencidas_e) + len(por_vencer)} acciones de brecha en curso requieren cierre"
            cuerpo = (
                f"{saludo}\n\nGracias por el avance registrado. Para no afectar el cumplimiento del PIMS, quedan "
                f"pendientes de cierre:\n"
                + (f"\nVencidas (con avance parcial):\n{lista(vencidas_e)}\n" if vencidas_e else "")
                + (f"\nPor vencer en los próximos 15 días:\n{lista(por_vencer, con_dias=False)}\n" if por_vencer else "")
                + (f"\nIndicadores a su cargo en rojo:\n{lista_kpis()}\n" if kpis else "")
                + "\nLe pedimos registrar la evidencia de cierre o proponer una nueva fecha compromiso dentro de los "
                  "próximos 5 días hábiles."
                + firma
            )
            hora, tipo = "10:30", "recordatorio"
        else:
            asunto = "[PIMS UNSA] Reconocimiento: sus acciones del PIMS están al día"
            cuerpo = (
                f"{saludo}\n\nLe informamos que todas las acciones de brecha a su cargo están dentro del plazo"
                + (f":\n{lista(por_vencer + en_plazo, con_dias=False)}\n" if (por_vencer or en_plazo) else ".\n")
                + "\nGracias por su compromiso con la protección de datos personales en la UNSA. Le recordaremos cada "
                  "fecha compromiso con anticipación."
                + firma
            )
            hora, tipo = "16:00", "reconocimiento"
        return {
            "para": persona.get("correo"), "cc": cc, "asunto": asunto, "cuerpo": cuerpo, "tipo": tipo,
            "envio_programado": f"{envio.isoformat()}T{hora}:00-05:00",
        }

    @staticmethod
    def _guardar_eml(alertas: Sequence[Mapping[str, Any]]) -> list[str]:
        """Deja cada borrador como .eml (sin enviarlo) para revisión o envío manual."""
        try:
            carpeta = DIR_ALERTAS / datetime.now().strftime("%Y%m%d_%H%M%S")
            carpeta.mkdir(parents=True, exist_ok=True)
            rutas = []
            for i, a in enumerate(alertas, 1):
                c = a["correo"]
                if not c.get("para"):
                    continue
                slug = re.sub(r"[^a-z0-9]+", "_", _norm(a["responsable"])).strip("_")[:40]
                ruta = carpeta / f"{i:02d}_{a['estado']}_{slug}.eml"
                ruta.write_text(
                    f"To: {c['para']}\nCc: {', '.join(c['cc'])}\nSubject: {c['asunto']}\n"
                    f"X-PIMS-Envio-Programado: {c['envio_programado']}\nX-PIMS-Estado: {a['estado']}\n"
                    "Content-Type: text/plain; charset=utf-8\n\n" + c["cuerpo"] + "\n",
                    encoding="utf-8",
                )
                rutas.append(str(ruta.relative_to(BASE_DIR)).replace("\\", "/"))
            return rutas
        except OSError:
            return []

    # -- 7. Demo 1: preguntas en lenguaje natural ----------------------------
    def detectar_kpi(self, pregunta: str) -> str | None:
        texto = _norm(pregunta)
        for clave in self._kpis():
            if clave in texto:
                return clave
        m = re.search(r"clausula\s*(10|[4-9])", texto)
        if m:
            return f"clause_{m.group(1)}_compliance"
        for palabras, clave in SINONIMOS_KPI:
            if any(p in texto for p in palabras):
                return clave
        return None

    def detectar_intencion(self, pregunta: str) -> str:
        t = _norm(pregunta)

        def hay(*palabras: str) -> bool:
            # Coincidencia al inicio de palabra: "citacion" no debe activarse con "capacitacion".
            return any(re.search(r"\b" + re.escape(p), t) for p in palabras)

        clausula = re.search(r"clausula\s*(10|[4-9])", t)
        if hay("correo", "citacion", "citar", "cita ", "avisa", "avisar", "notifica", "redacta", "envia", "alertas",
               "no hizo nada", "prepara"):
            return "alertas"
        if hay("vencid", "atrasad", "quien", "quienes", "responsable"):
            return "vencidos"
        if hay("sede", "filial", "camana", "mollendo", "pedregal", "majes"):
            return "sedes"
        evolucion = hay("evolucion", "evoluciono", "historic", "tendencia", "compar", "2024", "2025", "2026",
                        "ano", "mejoro", "cayo", "subio")
        if clausula and evolucion:
            return "serie"
        if hay("clausula", "requisito"):
            return "clausulas"
        if hay("anexo", "a.5", "a.6", "a.7", "a.8", "excluid", "familia", "grupo a"):
            return "anexo"
        if hay("bajo meta", "debajo de la meta", "en rojo", "rojo", "semaforo", "fuera de meta", "no cumple", "incumpl"):
            return "fuera_de_meta"
        if evolucion or self.detectar_kpi(pregunta):
            return "serie"
        return "dashboard"

    def responder(self, pregunta: str) -> dict[str, Any]:
        intencion = self.detectar_intencion(pregunta)
        fuente = self.fuente.cargar()["fuente"]
        if intencion == "alertas":
            datos = self.preparar_alertas()
            c = datos["conteo"]
            texto = (f"Preparé {len(datos['alertas'])} borradores de correo con fecha de referencia {datos['fecha_referencia']}: "
                     f"{c['sin_avance']} citaciones (sin avance), {c['a_medias']} recordatorios (a medias) y "
                     f"{c['al_dia']} reconocimientos (al día).\n\n"
                     + "\n".join(f"- {a['responsable']} ({a['sede']}): **{a['estado'].replace('_', ' ')}** - "
                                 f"{a['resumen']['vencidas_sin_avance']} vencidas sin avance, "
                                 f"{a['resumen']['vencidas_en_proceso']} vencidas en proceso, "
                                 f"{a['resumen']['kpis_en_rojo']} KPI en rojo; envío programado "
                                 f"{a['correo']['envio_programado'][11:16]}"
                                 for a in datos["alertas"])
                     + "\n\nNo se envió ningún correo: quedan como borradores para revisión del Oficial de Datos Personales (DPO).")
            tablas = ["core_gaprequirement", "core_gapannexaassessment", "core_dashboardsnapshot", "core_dashboardtarget"]
        elif intencion == "vencidos":
            datos = self.vencidos()
            filas = [r for r in datos["responsables"] if r["vencidas"]]
            texto = (f"Al {datos['fecha_referencia']} hay {datos['total_vencidas']} acciones de brecha vencidas, "
                     f"repartidas entre {len(filas)} responsables:\n\n"
                     + "\n".join(f"- {r['responsable']}: {r['vencidas']} vencidas ({r['vencidas_sin_avance']} sin ningún "
                                 f"avance), la más antigua con {r['max_dias_vencido']} días de atraso"
                                 for r in filas))
            tablas = ["core_gaprequirement", "core_gapannexaassessment"]
        elif intencion == "sedes":
            datos = self.sedes()
            texto = ("Cumplimiento del PIMS por sede (último cierre y evolución desde enero de 2024):\n\n"
                     + "\n".join(f"- {s['sede']}: {s['actual']:.1f} % ({s['semaforo']}); cierres "
                                 + ", ".join(f"{a}: {v:.1f} %" for a, v in s["cierres"].items())
                                 + f"; mejora total {s['mejora_total']:+.1f} puntos"
                                 for s in datos["sedes"])
                     + f"\n\nLa sede más rezagada es **{datos['mas_rezagada']}** y la que más mejoró es "
                       f"**{datos['mayor_mejora']}**.")
            tablas = ["core_dashboardsnapshot", "core_dashboardtarget"]
        elif intencion == "clausulas":
            datos = self.brecha_clausulas()
            texto = ("Brecha de las cláusulas 4 a 10 (ISO/IEC 27701:2025 sobre ISO/IEC 27001):\n\n"
                     + "\n".join(f"- Cláusula {c['clausula']}: {c['cumplimiento']:.1f} % de cumplimiento, "
                                 f"{c['brechas_abiertas']} brechas abiertas ({c['vencidas']} vencidas, "
                                 f"{c['sin_avance']} sin avance)"
                                 + (f"; hace un año: {c['cumplimiento_hace_un_ano']:.1f} %" if c["cumplimiento_hace_un_ano"] is not None else "")
                                 for c in datos["clausulas"])
                     + f"\n\nLa cláusula más débil es la **{datos['mas_debil']}**.")
            tablas = ["core_gaprequirement", "core_dashboardsnapshot"]
        elif intencion == "anexo":
            datos = self.brecha_anexo()
            texto = (f"Madurez CMMI del Anexo A ({datos['total_aplicables']} controles aplicables, "
                     f"{len(datos['excluidos'])} excluidos con justificación):\n\n"
                     + "\n".join(f"- {g['grupo']} {g['nombre']}: madurez {g['madurez_promedio']:.2f}/5, "
                                 f"{g['implementados']} implementados, {g['en_proceso']} en proceso, "
                                 f"{g['sin_avance']} sin avance, {g['vencidos']} vencidos"
                                 for g in datos["grupos"])
                     + f"\n\nEl grupo más débil es **{datos['mas_debil']}**.")
            tablas = ["core_gapannexaassessment", "core_annexacontrol"]
        elif intencion == "fuera_de_meta":
            kpis = self.kpis_fuera_de_meta()
            datos = {"kpis": kpis}
            rojos = [k for k in kpis if k["semaforo"] == "rojo"]
            ambar = [k for k in kpis if k["semaforo"] == "ambar"]
            texto = (f"En el último cierre hay {len(rojos)} KPIs en rojo y {len(ambar)} en ámbar:\n\n"
                     + "\n".join(f"- [{k['semaforo']}] {k['nombre']}: {_fmt(k['valor'], k['unidad'])} "
                                 f"(meta {_fmt(k['meta'], k['unidad'])}, alerta {_fmt(k['alerta'], k['unidad'])}); "
                                 f"responsable: {k['responsable']}" for k in rojos + ambar))
            tablas = ["core_dashboardsnapshot", "core_dashboardtarget"]
        elif intencion == "serie":
            clave = self.detectar_kpi(pregunta) or "compliance_global"
            datos = self.serie(clave)
            k = datos["kpi"]
            texto = (f"Evolución de **{k['nombre']}** (meta {_fmt(k['meta'], k['unidad'])}, alerta "
                     f"{_fmt(k['alerta'], k['unidad'])}):\n\n"
                     + "\n".join(f"- {a['ano']}: promedio {_fmt(a['promedio'], k['unidad'])}, cierre "
                                 f"{_fmt(a['cierre'], k['unidad'])} ({a['mes_cierre']}), {a['meses_en_rojo']} de "
                                 f"{a['meses']} meses en rojo" for a in datos["anual"]))
            if datos["caidas_relevantes"]:
                texto += "\n\nCaídas relevantes: " + ", ".join(
                    f"{c['mes']} ({c['de']} -> {c['a']})" for c in datos["caidas_relevantes"])
            tablas = ["core_dashboardsnapshot", "core_dashboardtarget"]
        else:
            datos = self.dashboard()
            r = datos["resumen"]
            texto = (f"Dashboard del PIMS al cierre {datos['corte']}: {r['total']} indicadores, {r['verdes']} en verde, "
                     f"{r['ambar']} en ámbar y {r['rojos']} en rojo. Pregúnteme por la evolución de un KPI, por sedes, "
                     "por cláusulas, por el Anexo A, por responsables con brechas vencidas o pídame preparar las alertas.")
            tablas = ["core_dashboardsnapshot", "core_dashboardtarget"]
        return {
            "intencion": intencion, "respuesta": texto, "datos": datos,
            "tablas_consultadas": [f"demo.{t}" for t in tablas], "fuente": fuente,
        }


__all__ = ["FuenteIndicadores", "IndicadoresService", "semaforo"]
