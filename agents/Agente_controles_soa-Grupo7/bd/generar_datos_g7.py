"""Generador determinista de datos sintéticos del Grupo 7 (Indicadores del PIMS + Brecha y SoA).

Produce, a partir del dump del docente y del catálogo de 142 controles:

* ``bd/datos_g7_indicadores_2024_2026.sql``: seed idempotente para el PostgreSQL compartido
  (esquema ``demo``). Completa ``core_gaprequirement`` (69 requisitos, cláusulas 4-10) y
  ``core_gapannexaassessment`` (142 controles del Anexo A), agrega metas a
  ``core_dashboardtarget`` y carga la serie mensual 2024-01..2026-11 en
  ``core_dashboardsnapshot``.
* ``tif-pims-controles/knowledge/indicadores/``: los mismos datos en JSON (modo sin BD), el
  catálogo de KPIs y el directorio sintético de responsables.

Uso (desde la raíz del repositorio):

    py agents/Agente_controles_soa-Grupo7/bd/generar_datos_g7.py

Los archivos generados no se editan a mano: se cambia este script y se vuelve a ejecutar.
Todos los nombres y correos son ficticios (dominio ``demo.unsa.edu.pe``).
"""

from __future__ import annotations

import json
import random
from datetime import date
from pathlib import Path

AQUI = Path(__file__).resolve().parent
AGENTE = AQUI.parent / "tif-pims-controles"
REPO = AQUI.parents[2]
DUMP = REPO / "database" / "gestitel_base_de_datos.sql"
CATALOGO = AGENTE / "knowledge" / "catalogo_142.json"
SALIDA_SQL = AQUI / "datos_g7_indicadores_2024_2026.sql"
SALIDA_JSON = AGENTE / "knowledge" / "indicadores"

SEMILLA = 2026_07
# Marca del seed: las filas preexistentes solo se actualizan si siguen vacías o si las dejó este
# mismo seed (así una edición humana posterior no se pisa en el siguiente arranque).
MARCA_SEED = "2026-11-30 18:00:00-05"
PRIMER_MES = (2024, 1)
ULTIMO_MES = (2026, 11)  # diciembre 2026 aún no cierra

# ---------------------------------------------------------------------------
# Responsables (ficticios). ``label`` es el texto que va en la columna ``responsible``.
# ``perfil`` solo guía la generación; el agente clasifica a partir de los datos.
# ---------------------------------------------------------------------------
RESPONSABLES = [
    {"id": "opd", "label": "Oficial de Protección de Datos (OPD)", "nombre": "Lucía Fernanda Paredes Choque",
     "cargo": "Oficial de Protección de Datos Personales", "area": "Oficialía de Protección de Datos", "sede": "Sede central",
     "correo": "lparedes.opd@demo.unsa.edu.pe", "perfil": "a_medias"},
    {"id": "ciso", "label": "Jefe de Seguridad de la Información (DUTIC)", "nombre": "Marco Antonio Huamaní Llerena",
     "cargo": "Jefe de la Oficina de Seguridad de la Información", "area": "DUTIC", "sede": "Sede central",
     "correo": "mhuamani.seguridad@demo.unsa.edu.pe", "perfil": "a_medias"},
    {"id": "infra", "label": "Jefe de Infraestructura TI (DUTIC)", "nombre": "Raúl Ernesto Condori Apaza",
     "cargo": "Jefe de Infraestructura y Redes", "area": "DUTIC", "sede": "Sede central",
     "correo": "rcondori.infra@demo.unsa.edu.pe", "perfil": "mixto"},
    {"id": "calidad", "label": "Director de Gestión de la Calidad", "nombre": "Patricia Elena Zegarra Núñez",
     "cargo": "Directora de la Oficina de Gestión de la Calidad y Auditoría Interna", "area": "Gestión de la Calidad",
     "sede": "Sede central", "correo": "pzegarra.calidad@demo.unsa.edu.pe", "perfil": "sin_avance"},
    {"id": "orh", "label": "Jefe de Recursos Humanos (ORH)", "nombre": "Jorge Luis Medina Tapia",
     "cargo": "Jefe de la Oficina de Recursos Humanos", "area": "ORH", "sede": "Sede central",
     "correo": "jmedina.orh@demo.unsa.edu.pe", "perfil": "a_medias"},
    {"id": "secgen", "label": "Secretaría General", "nombre": "Ana María Cáceres Vilca",
     "cargo": "Secretaria General", "area": "Secretaría General", "sede": "Sede central",
     "correo": "acaceres.secgen@demo.unsa.edu.pe", "perfil": "al_dia"},
    {"id": "legal", "label": "Jefe de Asesoría Legal", "nombre": "Ricardo Javier Salas Mendoza",
     "cargo": "Jefe de la Oficina de Asesoría Legal", "area": "Asesoría Legal", "sede": "Sede central",
     "correo": "rsalas.legal@demo.unsa.edu.pe", "perfil": "al_dia"},
    {"id": "abast", "label": "Jefe de Abastecimiento", "nombre": "Silvia Roxana Ticona Flores",
     "cargo": "Jefa de la Unidad de Abastecimiento", "area": "Abastecimiento", "sede": "Sede central",
     "correo": "sticona.abastecimiento@demo.unsa.edu.pe", "perfil": "a_medias"},
    {"id": "planif", "label": "Director de Planeamiento", "nombre": "Héctor Manuel Rivera Quispe",
     "cargo": "Director de la Oficina de Planeamiento y Presupuesto", "area": "Planeamiento", "sede": "Sede central",
     "correo": "hrivera.planeamiento@demo.unsa.edu.pe", "perfil": "al_dia"},
    {"id": "comite", "label": "Comité de Seguridad y Privacidad", "nombre": "Vicerrectorado Académico (presidencia del comité)",
     "cargo": "Presidencia del Comité de Seguridad de la Información y Privacidad", "area": "Alta Dirección",
     "sede": "Sede central", "correo": "comite.privacidad@demo.unsa.edu.pe", "perfil": "al_dia"},
    {"id": "camana", "label": "Coordinador TI Filial Camaná", "nombre": "Diego Alonso Chávez Ramos",
     "cargo": "Coordinador de Tecnologías de la Información", "area": "Filial Camaná", "sede": "Camaná",
     "correo": "dchavez.camana@demo.unsa.edu.pe", "perfil": "a_medias"},
    {"id": "mollendo", "label": "Coordinador TI Filial Mollendo", "nombre": "Karina Isabel Mamani Torres",
     "cargo": "Coordinadora de Tecnologías de la Información", "area": "Filial Mollendo", "sede": "Mollendo",
     "correo": "kmamani.mollendo@demo.unsa.edu.pe", "perfil": "sin_avance"},
    {"id": "pedregal", "label": "Coordinador TI Filial El Pedregal", "nombre": "Óscar Iván Huanca Pari",
     "cargo": "Coordinador de Tecnologías de la Información", "area": "Filial El Pedregal (Majes)", "sede": "El Pedregal",
     "correo": "ohuanca.pedregal@demo.unsa.edu.pe", "perfil": "al_dia"},
]
POR_ID = {r["id"]: r for r in RESPONSABLES}

# ---------------------------------------------------------------------------
# Catálogo de KPIs. Anclas: enero 2024, diciembre 2024, diciembre 2025, noviembre 2026.
# ``None`` en la última ancla = se calcula desde las filas de brecha (coherencia exacta).
# ---------------------------------------------------------------------------
KPIS = [
    # -- KPIs base de Gestitel (ya existen en core_dashboardtarget) --
    {"key": "compliance_global", "nombre": "Cumplimiento global del PIMS", "unidad": "%", "dir": "up", "dueno": "opd",
     "modulo": "Indicadores", "anclas": ["f0.55", "f0.68", "f0.87", None], "evento": {"2025-06": -5.5, "2025-07": -3.0}},
    {"key": "soa_coverage", "nombre": "Cobertura de la SoA (controles con justificación y nivel)", "unidad": "%", "dir": "up",
     "dueno": "opd", "modulo": "Brecha y SoA", "anclas": [41, 66, 88, 100]},
    {"key": "soa_orphan_controls", "nombre": "Controles sin responsable asignado", "unidad": "controles", "dir": "down",
     "dueno": "opd", "modulo": "Brecha y SoA", "anclas": [38, 21, 7, 0], "entero": True},
    {"key": "risk_evaluation_coverage", "nombre": "Activos con riesgo evaluado", "unidad": "%", "dir": "up", "dueno": "ciso",
     "modulo": "Riesgos", "anclas": [35, 58, 81, 93]},
    {"key": "risk_treatment_coverage", "nombre": "Riesgos altos con plan de tratamiento", "unidad": "%", "dir": "up",
     "dueno": "ciso", "modulo": "Riesgos", "anclas": [22, 47, 70, 84]},
    {"key": "risk_avg_reduction", "nombre": "Reducción promedio del riesgo residual", "unidad": "%", "dir": "up",
     "dueno": "ciso", "modulo": "Riesgos", "anclas": [9, 18, 29, 36]},
    {"key": "risk_chronic", "nombre": "Riesgos crónicos (más de 12 meses en nivel alto)", "unidad": "riesgos", "dir": "down",
     "dueno": "ciso", "modulo": "Riesgos", "anclas": [9, 7, 4, 2], "entero": True},
    {"key": "risk_needs_review", "nombre": "Riesgos con revisión vencida", "unidad": "riesgos", "dir": "down", "dueno": "ciso",
     "modulo": "Riesgos", "anclas": [14, 9, 3, 0], "entero": True},
    {"key": "audit_overdue_actions", "nombre": "Acciones correctivas de auditoría vencidas", "unidad": "acciones",
     "dir": "down", "dueno": "calidad", "modulo": "Auditorías", "anclas": [11, 8, 6, 7], "entero": True},
    {"key": "documents_current", "nombre": "Documentos del PIMS vigentes y aprobados", "unidad": "%", "dir": "up",
     "dueno": "secgen", "modulo": "Gestión documental", "anclas": [48, 67, 86, 96.2]},
    {"key": "arcop_ontime_rate", "nombre": "Solicitudes ARCO-P atendidas en plazo", "unidad": "%", "dir": "up", "dueno": "opd",
     "modulo": "Derechos ARCO-P", "anclas": [78, 86, 93, 97]},
    {"key": "arcop_avg_days", "nombre": "Días promedio de atención ARCO-P", "unidad": "días", "dir": "down", "dueno": "opd",
     "modulo": "Derechos ARCO-P", "anclas": [19.5, 15.2, 11.8, 9.4]},
    {"key": "incident_avg_resolution_days", "nombre": "Días promedio de resolución de incidentes", "unidad": "días",
     "dir": "down", "dueno": "ciso", "modulo": "Incidentes", "anclas": [15.0, 11.6, 7.4, 4.8]},
    {"key": "consent_active_rate", "nombre": "Consentimientos vigentes sobre tratamientos que los requieren", "unidad": "%",
     "dir": "up", "dueno": "opd", "modulo": "Consentimientos", "anclas": [61, 72, 84, 91.3]},
    {"key": "data_asset_evaluation_coverage", "nombre": "Activos con datos personales evaluados (RAT)", "unidad": "%",
     "dir": "up", "dueno": "opd", "modulo": "Procesos PII", "anclas": [30, 55, 79, 91]},
    {"key": "training_completion_rate", "nombre": "Personal que completó la capacitación anual", "unidad": "%", "dir": "up",
     "dueno": "orh", "modulo": "Capacitación", "anclas": [44, 58, 72, 81]},
    {"key": "training_avg_score", "nombre": "Nota promedio del examen de capacitación", "unidad": "puntos", "dir": "up",
     "dueno": "orh", "modulo": "Capacitación", "anclas": [62, 68, 75, 81.4]},
    {"key": "staff_without_training", "nombre": "Áreas críticas con personal sin capacitar", "unidad": "áreas", "dir": "down",
     "dueno": "orh", "modulo": "Capacitación", "anclas": [12, 9, 5, 2], "entero": True},
    {"key": "security_failed_logins_30d", "nombre": "Intentos de acceso fallidos (30 días)", "unidad": "eventos",
     "dir": "down", "dueno": "infra", "modulo": "Seguridad técnica", "anclas": [41, 27, 13, 4], "entero": True},
    {"key": "security_active_users_30d", "nombre": "Usuarios activos con MFA (30 días)", "unidad": "%", "dir": "up",
     "dueno": "infra", "modulo": "Seguridad técnica", "anclas": [24, 43, 67, 82.5]},
    # -- KPIs propios del Grupo 7 (se agregan a core_dashboardtarget) --
    {"key": "maturity_global", "nombre": "Madurez CMMI promedio del Anexo A", "unidad": "nivel", "dir": "up", "dueno": "opd",
     "modulo": "Brecha y SoA", "anclas": ["f0.52", "f0.66", "f0.86", None], "meta": (3.5, 2.5), "decimales": 2},
    {"key": "critical_open_gaps", "nombre": "Brechas críticas abiertas (prioridad alta, gap de 3 o más)", "unidad": "brechas",
     "dir": "down", "dueno": "opd", "modulo": "Brecha y SoA", "anclas": [31, 22, 12, None], "meta": (0.0, 3.0), "entero": True},
    {"key": "law_29733_compliance", "nombre": "Controles exigidos por la Ley 29733 con nivel 3 o más", "unidad": "%",
     "dir": "up", "dueno": "legal", "modulo": "Brecha y SoA", "anclas": ["f0.40", "f0.58", "f0.84", None], "meta": (90.0, 75.0)},
    *[
        {"key": f"clause_{c}_compliance", "nombre": f"Cumplimiento de la cláusula {c} (ISO/IEC 27701:2025)", "unidad": "%",
         "dir": "up", "dueno": d, "modulo": "Brecha y SoA", "anclas": [f"f{a}", f"f{b}", f"f{e}", None], "meta": (80.0, 60.0),
         "clausula": str(c)}
        for c, d, a, b, e in (
            (4, "planif", 0.55, 0.74, 0.92), (5, "comite", 0.50, 0.70, 0.90), (6, "ciso", 0.48, 0.66, 0.88),
            (7, "orh", 0.45, 0.62, 0.84), (8, "ciso", 0.42, 0.60, 0.85), (9, "calidad", 0.60, 0.78, 0.97),
            (10, "calidad", 0.50, 0.70, 0.90),
        )
    ],
    *[
        {"key": f"annexa_{g.replace('.', '')}_maturity", "nombre": f"Madurez CMMI del grupo {g} del Anexo A", "unidad": "nivel",
         "dir": "up", "dueno": d, "modulo": "Brecha y SoA", "anclas": [f"f{a}", f"f{b}", f"f{e}", None], "meta": (3.5, 2.5),
         "decimales": 2, "grupo_anexo": g}
        for g, d, a, b, e in (
            ("A.5", "ciso", 0.55, 0.70, 0.88), ("A.6", "orh", 0.50, 0.68, 0.86), ("A.7", "infra", 0.40, 0.58, 0.82),
            ("A.8", "infra", 0.52, 0.68, 0.87), ("A.1", "opd", 0.48, 0.66, 0.86), ("A.2", "legal", 0.42, 0.60, 0.84),
        )
    ],
    *[
        {"key": f"compliance_sede_{s}", "nombre": f"Cumplimiento del PIMS en {n}", "unidad": "%", "dir": "up", "dueno": d,
         "modulo": "Indicadores", "anclas": anclas, "meta": (80.0, 60.0), "sede": n}
        for s, n, d, anclas in (
            ("central", "Sede central", "ciso", [46, 57, 69, 76.4]),
            ("camana", "Camaná", "camana", [31, 42, 55, 63.2]),
            ("mollendo", "Mollendo", "mollendo", [29, 36, 48, 57.6]),
            ("el_pedregal", "El Pedregal", "pedregal", [21, 37, 56, 67.1]),
        )
    ],
]

# Metas de Gestitel ya presentes en core_dashboardtarget (se leen del dump; aquí solo respaldo).
# ---------------------------------------------------------------------------
# Brecha de cláusulas 4-10
# ---------------------------------------------------------------------------
CLAUSULA_MEDIA = {"4": 3.7, "5": 3.6, "6": 3.3, "7": 3.0, "8": 3.1, "9": 2.2, "10": 2.6}
CLAUSULA_RESPONSABLES = {
    "4": ["planif", "opd"], "5": ["comite", "secgen"], "6": ["ciso", "opd"], "7": ["orh", "secgen"],
    "8": ["ciso", "infra", "abast"], "9": ["calidad", "opd"], "10": ["calidad"],
}
EVIDENCIA_CLAUSULA = {
    "4": "Documento de alcance del PIMS v3 (DOC-PIMS-ALC-003, aprobado en 2025) y matriz de partes interesadas 2025",
    "5": "Política de privacidad y protección de datos personales aprobada por Resolución Rectoral sintética RR-0912-2025-UNSA",
    "6": "Metodología de evaluación de riesgos de privacidad (MET-RSK-002) y SoA 2026 generada por el Agente G7",
    "7": "Plan anual de capacitación PIMS 2026 y registro de asistencia del módulo de Formación (G1)",
    "8": "Plan de tratamiento de riesgos 2026 (PTR-2026) con seguimiento trimestral",
    "9": "Programa anual de auditoría interna 2026 (borrador) y acta de revisión por la dirección de 2025",
    "10": "Registro de no conformidades y acciones correctivas del módulo de Auditorías (G4)",
}
ACCION_CLAUSULA = {
    "4": "Actualizar el análisis de contexto incorporando las filiales de Camaná, Mollendo y El Pedregal",
    "5": "Formalizar en sesión del comité la revisión anual de la política y su comunicación a toda la comunidad",
    "6": "Completar la valoración de riesgos de los procesos de apoyo y aprobar el riesgo residual",
    "7": "Cerrar la brecha de capacitación del personal CAS y docente contratado; registrar evidencias de competencia",
    "8": "Ejecutar las actividades vencidas del plan de tratamiento y documentar los cambios planificados",
    "9": "Aprobar y ejecutar el programa de auditoría interna 2026 y realizar la revisión por la dirección pendiente",
    "10": "Analizar causa raíz de las no conformidades abiertas y verificar la eficacia de las acciones correctivas",
}

# ---------------------------------------------------------------------------
# Anexo A: madurez media por grupo y responsable por código
# ---------------------------------------------------------------------------
GRUPO_MEDIA = {"A.5": 3.4, "A.6": 3.2, "A.7": 2.8, "A.8": 3.2, "A.1": 3.3, "A.2": 2.7}
EXCLUSIONES = {
    "A.2.5.9": "No aplica: la UNSA no subcontrata a terceros el tratamiento que realiza como encargado para MINEDU/SUNEDU; "
               "si eso cambia, se reevalúa en la siguiente revisión de la SoA.",
    "A.2.4.3": "No aplica: los convenios en los que la UNSA actúa como encargado no contemplan transferencias "
               "internacionales; se reevalúa si se firma un convenio con transferencia.",
}


def _responsable_anexo(code: str, group: str) -> str:
    partes = code.split(".")
    num = int(partes[-1]) if partes[-1].isdigit() else 0
    if group == "A.7":
        if num <= 4:
            return "mollendo"
        if num <= 8:
            return "camana"
        if num <= 11:
            return "pedregal"
        return "infra"
    if group == "A.8":
        especiales = {1: "camana", 14: "camana", 13: "mollendo", 10: "mollendo", 7: "pedregal", 19: "pedregal"}
        if num in especiales:
            return especiales[num]
        if num in {2, 3, 4, 5, 15, 16, 24}:
            return "ciso"
        return "infra"
    if group == "A.6":
        return "orh"
    if group == "A.5":
        if 19 <= num <= 23:
            return "abast"
        if num in {31, 32}:
            return "legal"
        if num in {33, 34}:
            return "opd"
        if num in {1, 37}:
            return "secgen"
        if num in {35, 36}:
            return "calidad"
        return "ciso"
    if code.startswith("A.1"):
        return "legal" if group == "A.1.5" else "opd"
    if code.startswith("A.2"):
        return "opd" if group == "A.2.2" else "legal"
    return "opd"


def _familia(group: str) -> str:
    return group if group in {"A.5", "A.6", "A.7", "A.8"} else group[:3]


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------

def _meses() -> list[date]:
    y, m = PRIMER_MES
    out = []
    while (y, m) <= ULTIMO_MES:
        out.append(date(y, m, 1))
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return out


def _sql(value) -> str:
    if value is None:
        return "NULL"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return repr(value)
    return "'" + str(value).replace("'", "''") + "'"


def _leer_copy(lineas: list[str], inicio: str) -> list[list[str]]:
    i = next(n for n, linea in enumerate(lineas) if linea.startswith(inicio)) + 1
    filas = []
    while lineas[i] != "\\.":
        filas.append(lineas[i].split("\t"))
        i += 1
    return filas


def _estado_y_fecha(rng: random.Random, perfil: str, gap: int, prioridad: str) -> tuple[str, str | None]:
    """Estado de la fila (P pendiente, E en proceso, C completado) y fecha compromiso."""
    if gap == 0:
        return "C", None
    vencida = lambda: date(2026, rng.randint(8, 11), rng.randint(1, 28)).isoformat()  # noqa: E731
    futura = lambda: date(2027, rng.randint(1, 3), rng.randint(1, 28)).isoformat()  # noqa: E731
    proxima = lambda: date(2026, 12, rng.randint(10, 22)).isoformat()  # noqa: E731
    if perfil == "sin_avance":
        return ("P", vencida()) if rng.random() < 0.85 else ("E", vencida())
    if perfil == "a_medias":
        r = rng.random()
        if r < 0.55:
            return "E", vencida()
        if r < 0.80:
            return "E", proxima()
        return "E", futura()
    if perfil == "al_dia":
        return ("E", futura()) if rng.random() < 0.75 else ("E", proxima())
    # mixto
    r = rng.random()
    if r < 0.25:
        return "P", vencida()
    if r < 0.60:
        return "E", vencida()
    return "E", futura()


# Las filiales parten de una madurez menor que la sede central (historia de la demo).
AJUSTE_RESPONSABLE = {"mollendo": -1.0, "camana": -0.7, "pedregal": -0.5}


def _nivel(rng: random.Random, media: float, perfil: str, quien: str = "") -> int:
    ajuste = {"sin_avance": -0.7, "a_medias": -0.1, "al_dia": 0.4, "mixto": -0.2}.get(perfil, 0.0)
    ajuste = AJUSTE_RESPONSABLE.get(quien, ajuste)
    return max(1, min(5, round(media + ajuste + rng.choice([-1, -0.5, 0, 0, 0.5, 1]))))


# ---------------------------------------------------------------------------
# Generación
# ---------------------------------------------------------------------------

def generar() -> dict:
    rng = random.Random(SEMILLA)
    lineas = DUMP.read_text(encoding="utf-8").splitlines()
    requisitos_dump = _leer_copy(lineas, "COPY demo.core_gaprequirement ")
    metas_dump = {f[5]: (float(f[6]), float(f[7])) for f in _leer_copy(lineas, "COPY demo.core_dashboardtarget ")}
    catalogo = json.loads(CATALOGO.read_text(encoding="utf-8"))

    # -- cláusulas 4-10 --
    requisitos = []
    for f in requisitos_dump:
        clausula, norma, codigo, descripcion, prioridad = f[5], f[6], f[7], f[8], f[16]
        quien = CLAUSULA_RESPONSABLES[clausula][len(requisitos) % len(CLAUSULA_RESPONSABLES[clausula])]
        perfil = POR_ID[quien]["perfil"]
        actual = _nivel(rng, CLAUSULA_MEDIA[clausula], perfil, quien)
        objetivo = 4 if prioridad == "A" else 3
        objetivo = max(objetivo, actual)
        gap = objetivo - actual
        estado, vence = _estado_y_fecha(rng, perfil, gap, prioridad)
        requisitos.append({
            "requirement_code": codigo, "soa_clause": clausula, "standard": norma, "description": descripcion,
            "current_level": actual, "target_level": objetivo, "gap": gap, "compliance": round(actual / 5 * 100, 2),
            "evidence": EVIDENCIA_CLAUSULA[clausula] if actual >= 2 else None,
            "improvement_action": ACCION_CLAUSULA[clausula] if gap else "Mantener la evidencia y revisarla anualmente",
            "responsible": POR_ID[quien]["label"], "priority": prioridad, "due_date": vence, "status": estado,
        })

    # -- Anexo A (142 controles) --
    anexo = []
    for c in catalogo:
        code, group = c["code"], c["group_code"]
        familia = _familia(group)
        quien = _responsable_anexo(code, group)
        perfil = POR_ID[quien]["perfil"]
        if code in EXCLUSIONES:
            anexo.append({
                "control_id": c["id"], "code": code, "name": c["name"], "group_code": group, "familia": familia,
                "is_applicable": False, "applicability_justification": EXCLUSIONES[code], "current_level": None,
                "target_level": None, "gap": None, "compliance": None, "evidence": None, "improvement_action": None,
                "responsible": POR_ID[quien]["label"], "priority": None, "due_date": None, "status": "N",
            })
            continue
        actual = _nivel(rng, GRUPO_MEDIA[familia], perfil, quien)
        objetivo = max(4 if c.get("law_29733_applies") else 3, actual)
        gap = objetivo - actual
        prioridad = "A" if gap >= 2 and c.get("law_29733_applies") else ("A" if gap >= 3 else ("M" if gap >= 1 else "B"))
        estado, vence = _estado_y_fecha(rng, perfil, gap, prioridad)
        sede = POR_ID[quien]["sede"]
        anexo.append({
            "control_id": c["id"], "code": code, "name": c["name"], "group_code": group, "familia": familia,
            "is_applicable": True,
            "applicability_justification": (
                f"Aplica a la UNSA ({'responsable' if code.startswith('A.1') else 'encargado' if code.startswith('A.2') else 'controles base ISO/IEC 27001:2022'}); "
                f"vinculado a los procesos de admisión, matrícula, notas y bienestar"
                + ("; exigido por la Ley 29733" if c.get("law_29733_applies") else "")
            ),
            "current_level": actual, "target_level": objetivo, "gap": gap, "compliance": round(actual / 5 * 100, 2),
            "evidence": (f"Evidencia {sede}: procedimiento y registros de {c['name'].lower()} revisados en la auditoría 2026"
                         if actual >= 3 else (f"Evidencia parcial ({sede}): documento en borrador" if actual == 2 else None)),
            "improvement_action": (f"Elevar {code} de nivel {actual} a {objetivo}: documentar, implementar y medir"
                                   if gap else "Mantener la evidencia vigente y revisarla anualmente"),
            "responsible": POR_ID[quien]["label"], "priority": prioridad, "due_date": vence, "status": estado,
        })

    # -- valores finales calculados desde las filas (coherencia exacta) --
    aplicables = [a for a in anexo if a["is_applicable"]]
    ley = {c["code"] for c in catalogo if c.get("law_29733_applies")}
    peso = lambda a: 1.5 if a["code"] in ley else 1.0  # noqa: E731
    finales = {
        "compliance_global": round(sum(a["compliance"] * peso(a) for a in aplicables) / sum(peso(a) for a in aplicables), 2),
        "maturity_global": round(sum(a["current_level"] for a in aplicables) / len(aplicables), 2),
        "critical_open_gaps": sum(1 for a in aplicables if a["priority"] == "A" and a["gap"] >= 3 and a["status"] != "C")
        + sum(1 for a in aplicables if a["priority"] == "A" and a["gap"] == 2 and a["status"] == "P"),
        "law_29733_compliance": round(
            100 * sum(1 for a in aplicables if a["code"] in ley and a["current_level"] >= 3)
            / max(1, sum(1 for a in aplicables if a["code"] in ley)), 2),
    }
    for c in CLAUSULA_MEDIA:
        filas = [r for r in requisitos if r["soa_clause"] == c]
        finales[f"clause_{c}_compliance"] = round(sum(r["compliance"] for r in filas) / len(filas), 2)
    for g in GRUPO_MEDIA:
        filas = [a for a in aplicables if a["familia"] == g]
        finales[f"annexa_{g.replace('.', '')}_maturity"] = round(sum(a["current_level"] for a in filas) / len(filas), 2)

    # -- series mensuales --
    meses = _meses()
    anclas_idx = [0, 11, 23, len(meses) - 1]
    snapshots, metas, catalogo_kpis = [], [], []
    for k in KPIS:
        final = finales.get(k["key"]) if k["anclas"][-1] is None else k["anclas"][-1]
        valores_ancla = []
        for a in k["anclas"]:
            if a is None:
                valores_ancla.append(final)
            elif isinstance(a, str) and a.startswith("f"):
                valores_ancla.append(final * float(a[1:]))
            else:
                valores_ancla.append(float(a))
        rng_k = random.Random(f"{SEMILLA}-{k['key']}")
        dec = 0 if k.get("entero") else k.get("decimales", 1)
        amplitud = 0.0 if k.get("entero") else (0.04 if k["unidad"] == "nivel" else 1.1)
        for i, mes in enumerate(meses):
            tramo = next(t for t in range(3) if anclas_idx[t] <= i <= anclas_idx[t + 1])
            i0, i1 = anclas_idx[tramo], anclas_idx[tramo + 1]
            v0, v1 = valores_ancla[tramo], valores_ancla[tramo + 1]
            valor = v0 + (v1 - v0) * (i - i0) / (i1 - i0)
            if i not in anclas_idx:
                valor += rng_k.uniform(-amplitud, amplitud)
            valor += k.get("evento", {}).get(mes.strftime("%Y-%m"), 0.0)
            if k["unidad"] == "%":
                valor = max(0.0, min(100.0, valor))
            if k["unidad"] == "nivel":
                valor = max(0.0, min(5.0, valor))
            valor = round(valor) if dec == 0 else round(valor, dec)
            snapshots.append({"month": mes.isoformat(), "kpi_key": k["key"], "value": valor, "has_data": True})
        meta, alerta = metas_dump.get(k["key"], k.get("meta", (None, None)))
        nuevo = k["key"] not in metas_dump
        if nuevo:
            metas.append({"kpi_key": k["key"], "target_value": meta, "warning_value": alerta, "is_enabled": True})
        catalogo_kpis.append({
            "kpi_key": k["key"], "nombre": k["nombre"], "unidad": k["unidad"], "direccion": k["dir"],
            "modulo": k["modulo"], "responsable": POR_ID[k["dueno"]]["label"], "meta": meta, "alerta": alerta,
            "propio_g7": nuevo, **{campo: k[campo] for campo in ("clausula", "grupo_anexo", "sede") if campo in k},
        })

    return {
        "requisitos": requisitos, "anexo": anexo, "snapshots": snapshots, "metas_nuevas": metas,
        "catalogo_kpis": catalogo_kpis, "finales": finales,
    }


def escribir_sql(d: dict) -> None:
    out = [
        "-- Seed del Grupo 7: Indicadores del PIMS + Brecha normativa y SoA (UNSA, 2024-2026).",
        "-- GENERADO por agents/Agente_controles_soa-Grupo7/bd/generar_datos_g7.py — no editar a mano.",
        "-- Regenerar: py agents/Agente_controles_soa-Grupo7/bd/generar_datos_g7.py",
        "-- Idempotente: las filas de brecha solo se completan si siguen vacías (current_level NULL) o si",
        f"-- las dejó este mismo seed (updated_at = '{MARCA_SEED}'); las series usan ON CONFLICT DO NOTHING.",
        "-- Uso: psql -v ON_ERROR_STOP=1 -f datos_g7_indicadores_2024_2026.sql  (como superusuario o dueño de demo)",
        f"-- Contenido: {len(d['requisitos'])} requisitos (cláusulas 4-10), {len(d['anexo'])} controles del Anexo A,",
        f"-- {len(d['metas_nuevas'])} metas nuevas y {len(d['snapshots'])} cierres mensuales de KPI (2024-01 a 2026-11).",
        "",
        "BEGIN;",
        "",
        "-- 1) Metas de los KPIs propios del Grupo 7 (las 20 de Gestitel ya vienen en el dump).",
        "INSERT INTO demo.core_dashboardtarget (created_at, updated_at, is_deleted, kpi_key, target_value, warning_value, is_enabled)",
        "VALUES",
        ",\n".join(
            f"  (TIMESTAMPTZ '{MARCA_SEED}', TIMESTAMPTZ '{MARCA_SEED}', false, {_sql(m['kpi_key'])}, "
            f"{_sql(m['target_value'])}, {_sql(m['warning_value'])}, true)"
            for m in d["metas_nuevas"]
        ),
        "ON CONFLICT (kpi_key) DO NOTHING;",
        "",
        "-- 2) Brecha de cláusulas 4-10 (filas precargadas por el dump con niveles en NULL).",
        "UPDATE demo.core_gaprequirement AS g SET",
        "    updated_at = TIMESTAMPTZ '" + MARCA_SEED + "',",
        "    current_level = v.current_level::int, target_level = v.target_level::int, gap = v.gap::int,",
        "    compliance = v.compliance::numeric, evidence = v.evidence, improvement_action = v.improvement_action,",
        "    responsible = v.responsible, due_date = v.due_date::date, status = v.status",
        "  FROM (VALUES",
        ",\n".join(
            "    (" + ", ".join(_sql(r[c]) for c in (
                "requirement_code", "current_level", "target_level", "gap", "compliance", "evidence",
                "improvement_action", "responsible", "due_date", "status")) + ")"
            for r in d["requisitos"]
        ),
        "  ) AS v(requirement_code, current_level, target_level, gap, compliance, evidence, improvement_action, responsible, due_date, status)",
        f" WHERE g.requirement_code = v.requirement_code",
        f"   AND (g.current_level IS NULL OR g.updated_at = TIMESTAMPTZ '{MARCA_SEED}');",
        "",
        "-- 3) Evaluación de brecha y aplicabilidad del Anexo A (SoA): 142 filas precargadas por el dump.",
        "UPDATE demo.core_gapannexaassessment AS g SET",
        "    updated_at = TIMESTAMPTZ '" + MARCA_SEED + "',",
        "    is_applicable = v.is_applicable::boolean, applicability_justification = v.applicability_justification,",
        "    current_level = v.current_level::int, target_level = v.target_level::int, gap = v.gap::int,",
        "    compliance = v.compliance::numeric, evidence = v.evidence, improvement_action = v.improvement_action,",
        "    responsible = v.responsible, priority = v.priority, due_date = v.due_date::date, status = v.status",
        "  FROM (VALUES",
        ",\n".join(
            "    (" + ", ".join(_sql(a[c]) for c in (
                "code", "is_applicable", "applicability_justification", "current_level", "target_level", "gap",
                "compliance", "evidence", "improvement_action", "responsible", "priority", "due_date", "status")) + ")"
            for a in d["anexo"]
        ),
        "  ) AS v(code, is_applicable, applicability_justification, current_level, target_level, gap, compliance, evidence,",
        "         improvement_action, responsible, priority, due_date, status)",
        "  JOIN demo.core_annexacontrol AS ac ON ac.code = v.code",
        " WHERE g.annex_a_control_id = ac.id",
        f"   AND ((g.current_level IS NULL AND g.status = 'P') OR g.updated_at = TIMESTAMPTZ '{MARCA_SEED}');",
        "",
        "-- 4) Cierres mensuales de KPIs del dashboard del PIMS (2024-01 a 2026-11).",
    ]
    snaps = d["snapshots"]
    for i in range(0, len(snaps), 250):
        bloque = snaps[i:i + 250]
        out.append("INSERT INTO demo.core_dashboardsnapshot (month, kpi_key, value, has_data, captured_at) VALUES")
        out.append(",\n".join(
            f"  (DATE '{s['month']}', {_sql(s['kpi_key'])}, {_sql(s['value'])}, true, "
            f"(DATE '{s['month']}' + INTERVAL '1 month' - INTERVAL '1 hour')::timestamp AT TIME ZONE 'America/Lima')"
            for s in bloque
        ))
        out.append("ON CONFLICT (month, kpi_key) DO NOTHING;")
    out += ["", "COMMIT;", ""]
    SALIDA_SQL.write_text("\n".join(out), encoding="utf-8", newline="\n")


def escribir_json(d: dict) -> None:
    SALIDA_JSON.mkdir(parents=True, exist_ok=True)
    datos = {
        "fuente": "bd/generar_datos_g7.py (mismos valores que datos_g7_indicadores_2024_2026.sql)",
        "corte": f"{ULTIMO_MES[0]}-{ULTIMO_MES[1]:02d}",
        "gap_requirements": d["requisitos"],
        "gap_annexa": d["anexo"],
        "snapshots": d["snapshots"],
    }
    (SALIDA_JSON / "datos_demo.json").write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
    (SALIDA_JSON / "kpis.json").write_text(json.dumps(d["catalogo_kpis"], ensure_ascii=False, indent=1), encoding="utf-8")
    responsables = [{k: v for k, v in r.items() if k != "perfil"} for r in RESPONSABLES]
    (SALIDA_JSON / "responsables.json").write_text(json.dumps(responsables, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    datos = generar()
    escribir_sql(datos)
    escribir_json(datos)
    print(f"SQL:  {SALIDA_SQL.relative_to(REPO)}  ({len(datos['snapshots'])} cierres, {len(datos['requisitos'])} requisitos, "
          f"{len(datos['anexo'])} controles)")
    print(f"JSON: {SALIDA_JSON.relative_to(REPO)}")
    print("Valores finales calculados:", json.dumps(datos["finales"], ensure_ascii=False))
