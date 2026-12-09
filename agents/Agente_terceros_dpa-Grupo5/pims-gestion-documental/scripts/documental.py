#!/usr/bin/env python3
"""documental.py — Agente G5 · Gestión Documental del PIMS (ISO/IEC 27701:2025 §7.5 y §4.3).

    python3 documental.py <accion> [<json en %-encoding>]

Lo invoca el flujo n8n "PIMS · Gestión documental" (POST /webhook/pims/documental) con Execute Command.
Lee PostgreSQL (Gestitel, esquema demo) con el rol del contenedor (G5_DB_*). Solo recibir_handoff escribe, y solo
en demo.g5_handoff_recibido (rol agente7; con agente_g5_lectura responde que el modo es de solo lectura).
Imprime UN objeto JSON en stdout: {"ok": true, ...} o {"ok": false, "error": "..."}.

Acciones
  vigencias      documentos, contratos DPA, reevaluaciones de proveedores y enmiendas de los contratos vencidos /
                 por vencer / al día, filtrables por sede, proceso o responsable
  consultar      ficha de un documento: metadatos, historial de versiones y texto de la versión vigente
  comparar       diferencias por sección entre dos versiones (p. ej. Alcance v2.00 -> v3.10)
  citaciones     estado de cada responsable (cumplió / a medias / no hizo nada / por vencer) y citación propuesta;
                 con "generar": true escribe los oficios en datos/citaciones/<fecha>/ (NO envía correos)
  lista_maestra  registro de documentos con las columnas del Anexo II de la DIR.PE2-001 (+ campos PIMS)
  cobertura      cláusulas/controles ISO/IEC 27701:2025 que evidencia cada documento y los que no tienen evidencia
  asistente      pregunta en lenguaje natural: el modelo (gateway LLM) elige la herramienta; si el gateway no
                 devuelve tool calls (modo mock) un enrutador por palabras clave elige y lo declara en la respuesta
  recibir_handoff  receptor del sobre G3 -> G5 (notificar_destinatarios, A.1.3.8): verifica su SHA-256, lo registra en
                 demo.g5_handoff_recibido (pendiente_humano), cruza source_systems con los encargados y sus contratos
                 DPA y propone la comunicación. NO envía nada: una persona decide. Es la única acción que escribe.
  handoffs       sobres recibidos del G3 y su estado

Sedes: etiquetas comunes del Grupo B (Central, Camaná, Mollendo, El Pedregal) + Institucional (aplica en todas). La
entrada acepta también mayúsculas sin tilde y los códigos del G6 (CAMANA, camana, CAM, PEDREGAL, PED...).
"""
import difflib
import hashlib
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]          # carpeta del agente (contiene datos/)
VENTANA = 60                                        # días de "por vencer" (00_definiciones.md §4)
SEDES = ("Institucional", "Central", "Camaná", "Mollendo", "El Pedregal")
_SEDE_ALIAS = {"institucional": "Institucional", "todas": "Institucional", "central": "Central", "cen": "Central",
               "arequipa": "Central", "sede central": "Central", "camana": "Camaná", "cam": "Camaná",
               "filial camana": "Camaná", "mollendo": "Mollendo", "mol": "Mollendo", "filial mollendo": "Mollendo",
               "el pedregal": "El Pedregal", "pedregal": "El Pedregal", "ped": "El Pedregal", "majes": "El Pedregal",
               "filial el pedregal": "El Pedregal"}


def _sin_tildes(t):
    return t.lower().translate(str.maketrans("áéíóúü", "aeiouu")).strip()


def norm_sede(valor):
    """'CAMANA', 'camaná', 'CAM', 'Filial Camaná' -> 'Camaná'. None si viene vacío; ValueError si no es una sede."""
    if not valor:
        return None
    s = _SEDE_ALIAS.get(_sin_tildes(str(valor)))
    if not s:
        raise ValueError(f"Sede no válida: {valor}. Use una de {', '.join(SEDES[1:])}")
    return s

# Cláusulas de ISO/IEC 27701:2025 que la información documentada del PIMS debe evidenciar (Anexo A y §4-§10)
REQUISITOS_ISO = {
    "4.1": "Contexto de la organización", "4.3": "Alcance del PIMS", "5.2": "Política de privacidad",
    "6.2": "Objetivos y planificación", "7.5.2": "Creación y actualización de información documentada",
    "7.5.3": "Control de la información documentada", "A.1.2.2": "Finalidades y base legal del tratamiento",
    "A.1.2.4": "Consentimiento", "A.1.2.6": "Evaluación de impacto (EIPD)", "A.1.2.7": "Contratos con encargados (DPA)",
    "A.1.3.2": "Obligaciones con los titulares", "A.1.3.9": "Atención de solicitudes de titulares",
    "A.1.4.2": "Limitación de la recolección", "A.1.4.4": "Minimización", "A.1.4.5": "Desidentificación y supresión",
    "A.1.4.7": "Retención", "A.1.5.2": "Transferencias entre jurisdicciones", "A.3.5": "Clasificación de la información",
    "A.3.6": "Etiquetado de la información", "A.3.9": "Uso aceptable de la información", "A.3.10": "Seguridad en acuerdos con proveedores",
    "A.3.11": "Planificación de gestión de incidentes", "A.3.12": "Respuesta a incidentes", "A.3.24": "Continuidad de TIC",
}
HORARIO = {"no_hizo_nada": (8, 0), "a_medias": (10, 0), "por_vencer": (15, 0), "cumplio": (17, 0)}
TURNO = {"no_hizo_nada": 20, "a_medias": 15, "por_vencer": 10, "cumplio": 10}   # minutos por responsable


# ------------------------------------------------------------------------------------------------ base de datos
def conectar():
    try:
        import psycopg2 as pg
    except ImportError:                              # pragma: no cover
        import psycopg as pg
    dsn = os.environ.get("G5_DSN") or (
        f"host={os.environ.get('G5_DB_HOST', 'postgres')} dbname={os.environ.get('G5_DB_NAME', 'gestitel')} "
        f"user={os.environ.get('G5_DB_USER', 'agente_g5_lectura')} password={os.environ.get('G5_DB_PASSWORD', '')} "
        "connect_timeout=10")
    c = pg.connect(dsn)
    c.autocommit = True
    return c


def filas(cx, sql, params=()):
    with cx.cursor() as cur:
        cur.execute(sql, params)
        cols = [d[0] for d in cur.description]
        return [{k: jsonable(v) for k, v in zip(cols, r)} for r in cur.fetchall()]


def jsonable(v):
    if isinstance(v, (date, datetime)):
        return v.isoformat()
    if v.__class__.__name__ == "Decimal":
        return float(v)
    return v


def hay_tabla(cx, nombre):
    return filas(cx, "SELECT to_regclass(%s) IS NOT NULL AS x", (f"demo.{nombre}",))[0]["x"]


# ------------------------------------------------------------------------------------------------ acciones
def vigencias(cx, e):
    sede, proceso, resp = norm_sede(e.get("sede")), e.get("proceso"), e.get("responsable")
    cond, p = ["situacion <> 'obsoleto'"], []
    if sede and sede != "Institucional":
        cond.append("sede IN (%s, 'Institucional')"); p.append(sede)      # lo institucional aplica en todas las sedes
    elif sede:
        cond.append("sede = 'Institucional'")
    if proceso:
        cond.append("proceso_codigo = %s"); p.append(proceso.upper())
    if resp:
        cond.append("responsable_usuario = %s"); p.append(resp)
    if e.get("situacion"):
        cond.append("situacion = %s"); p.append(e["situacion"])
    docs = filas(cx, f"""SELECT 'documento' AS tipo, codigo, nombre, sede, proceso_codigo, version_actual::text AS version,
        fecha_aprobacion AS desde, fecha_proxima_revision AS vence, dias_para_revision AS dias, situacion,
        revision_en_curso AS en_tramite, responsable, responsable_cargo, responsable_correo
        FROM demo.v_g5_vigencia_documentos WHERE {' AND '.join(cond)} AND left(codigo, 15) <> 'DIR.PS1-001-EV-'
        ORDER BY fecha_proxima_revision""", p)
    contratos = []
    if hay_tabla(cx, "v_g5_vigencia_contratos"):
        contratos = filas(cx, f"""SELECT 'contrato_dpa' AS tipo, codigo, nombre || ' — ' || tercero AS nombre, sede, proceso_codigo,
            NULL AS version, start_date AS desde, end_date AS vence, dias_para_vencer AS dias, situacion,
            renovacion_en_tramite AS en_tramite, responsable, responsable_cargo, responsable_correo
            FROM demo.v_g5_vigencia_contratos WHERE {' AND '.join(cond)} ORDER BY end_date""", p)
    # Ciclo de vida del proveedor (extensión §10): la evaluación aprobada se reevalúa a los 36 meses (12 si el riesgo PII
    # es Alto) y cada enmienda exigida al proveedor tiene un plazo. Sus registros DIR.PS1-001-EV-* salen aquí, no arriba.
    reevaluaciones, enmiendas = [], []
    if hay_tabla(cx, "v_g5_reevaluaciones"):
        reevaluaciones = filas(cx, f"""SELECT 'reevaluacion_dpa' AS tipo, documento AS codigo,
            'Reevaluar a ' || tercero || ' (' || contrato || ')' AS nombre, sede, proceso_codigo, NULL AS version,
            NULL AS desde, reevaluar_antes_de AS vence, dias, situacion, en_tramite, responsable, responsable_cargo, responsable_correo
            FROM demo.v_g5_reevaluaciones WHERE {' AND '.join(cond)} ORDER BY reevaluar_antes_de""", p)
    if hay_tabla(cx, "v_g5_remediacion"):
        enmiendas = filas(cx, f"""SELECT 'enmienda_dpa' AS tipo, contrato || ' #' || orden AS codigo,
            control_code || ': ' || left(accion, 140) || ' — ' || tercero AS nombre, sede, proceso_codigo, NULL AS version,
            NULL AS desde, fecha_compromiso AS vence, dias, situacion, (estado = 'en_curso') AS en_tramite,
            responsable, responsable_cargo, responsable_correo
            FROM demo.v_g5_remediacion WHERE {' AND '.join(cond)} AND situacion <> 'cumplida' ORDER BY fecha_compromiso""", p)
    items = docs + contratos + reevaluaciones + enmiendas
    resumen = {s: sum(1 for x in items if x["situacion"] == s) for s in ("vencido", "por_vencer", "al_dia")}
    por_sede = {}
    for x in items:
        por_sede.setdefault(x["sede"], {"vencido": 0, "por_vencer": 0, "al_dia": 0})[x["situacion"]] += 1
    return {"filtro": {"sede": sede, "proceso": proceso, "responsable": resp}, "ventana_dias": VENTANA,
            "resumen": resumen, "por_sede": por_sede, "items": items,
            "por_tipo": {t: sum(1 for x in items if x["tipo"] == t) for t in ("documento", "contrato_dpa", "reevaluacion_dpa", "enmienda_dpa")},
            "regla": "Documentos: revisión ≤ 24 meses (DIR.PE2-001 §7.6), Política y Alcance 12 meses. Contratos DPA: fin "
                     "del contrato menos el preaviso. Reevaluación del proveedor: 36 meses desde la última evaluación "
                     "aprobada (12 si el riesgo PII es Alto). Enmiendas: plazo por prioridad (Alta 30, Media 60, Baja 90 días). "
                     "'Por vencer' = dentro de 60 días."}


def consultar(cx, e):
    cod = (e.get("codigo") or "").strip().upper()
    if not cod:
        raise ValueError("Indique 'codigo' (p. ej. LIN.PS4-001)")
    d = filas(cx, "SELECT * FROM demo.v_g5_vigencia_documentos WHERE codigo = %s", (cod,))
    if not d:
        parecidos = filas(cx, "SELECT codigo, nombre FROM demo.v_g5_vigencia_documentos WHERE nombre ILIKE %s OR codigo ILIKE %s LIMIT 8",
                          (f"%{cod}%", f"%{cod}%"))
        raise ValueError(f"No existe el documento {cod}" + (f". Parecidos: {parecidos}" if parecidos else ""))
    vers = filas(cx, "SELECT version::text AS version, fecha, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por, resumen, archivo "
                     "FROM demo.v_g5_versiones WHERE codigo = %s ORDER BY version", (cod,))
    vigente = max((v for v in vers if v["estado_version"] == "A"), key=lambda v: float(v["version"]), default=None)
    sec = secciones(cx, cod, vigente["version"]) if vigente else []
    return {"documento": d[0], "versiones": vers, "version_vigente": vigente and vigente["version"], "secciones": sec}


def secciones(cx, cod, ver):
    return filas(cx, """SELECT s.numero, s.titulo, s.contenido FROM demo.g5_documentversion_section s
        JOIN demo.v_g5_versiones v ON v.version_id = s.version_id WHERE v.codigo = %s AND v.version = %s
        ORDER BY length(s.numero), s.numero""", (cod, ver))


def _palabras(a, b):
    """Diferencia palabra a palabra: [-borrado-] {+agregado+}."""
    x, y = a.split(), b.split()
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, x, y).get_opcodes():
        if op == "equal":
            out.append(" ".join(x[i1:i2]))
        if op in ("delete", "replace"):
            out.append("[-" + " ".join(x[i1:i2]) + "-]")
        if op in ("insert", "replace"):
            out.append("{+" + " ".join(y[j1:j2]) + "+}")
    return " ".join(out)


def comparar(cx, e):
    cod = (e.get("codigo") or "LIN.PS4-001").upper()
    vers = [v["version"] for v in filas(cx, "SELECT version::text AS version FROM demo.v_g5_versiones v WHERE codigo = %s AND "
                                            "EXISTS (SELECT 1 FROM demo.g5_documentversion_section s WHERE s.version_id = v.version_id) "
                                            "ORDER BY version", (cod,))]
    if len(vers) < 2:
        raise ValueError(f"{cod} no tiene al menos dos versiones con texto registrado")
    desde, hasta = str(e.get("desde") or vers[-2]), str(e.get("hasta") or vers[-1])
    norm = lambda v: f"{float(v):.2f}"  # noqa: E731
    desde, hasta = norm(desde), norm(hasta)
    if desde not in vers or hasta not in vers:
        raise ValueError(f"Versiones con texto de {cod}: {', '.join(vers)}")
    a = {s["numero"]: s for s in secciones(cx, cod, desde)}
    b = {s["numero"]: s for s in secciones(cx, cod, hasta)}
    cambios = []
    for n in sorted(set(a) | set(b), key=lambda k: (len(k), k)):
        sa, sb = a.get(n), b.get(n)
        if sa and not sb:
            cambios.append({"seccion": n, "titulo": sa["titulo"], "cambio": "eliminada", "antes": sa["contenido"]})
        elif sb and not sa:
            cambios.append({"seccion": n, "titulo": sb["titulo"], "cambio": "agregada", "despues": sb["contenido"]})
        elif sa["contenido"] != sb["contenido"] or sa["titulo"] != sb["titulo"]:
            ratio = difflib.SequenceMatcher(None, sa["contenido"], sb["contenido"]).ratio()
            cambios.append({"seccion": n, "titulo": sb["titulo"], "cambio": "modificada", "similitud": round(ratio, 2),
                            "antes": sa["contenido"], "despues": sb["contenido"],
                            "diferencias": _palabras(sa["contenido"], sb["contenido"])})
    resumenes = filas(cx, "SELECT version::text AS version, fecha, documento_aprobacion, resumen FROM demo.v_g5_versiones "
                          "WHERE codigo = %s AND version > %s AND version <= %s ORDER BY version", (cod, desde, hasta))
    return {"codigo": cod, "desde": desde, "hasta": hasta, "versiones_con_texto": vers,
            "secciones_sin_cambio": len([n for n in a if n in b]) - len([c for c in cambios if c["cambio"] == "modificada"]),
            "cambios": cambios, "control_de_cambios": resumenes}


def _dia_habil(d):
    d += timedelta(days=1)
    while d.weekday() >= 5:
        d += timedelta(days=1)
    return d


def _mas_habiles(d, n):
    for _ in range(n):
        d = _dia_habil(d)
    return d


def citaciones(cx, e):
    hoy = date.fromisoformat(e["fecha"]) if e.get("fecha") else date.today()
    items = vigencias(cx, {"sede": e.get("sede")})["items"]
    por = {}
    for x in items:
        k = x["responsable_correo"]
        r = por.setdefault(k, {"responsable": x["responsable"], "cargo": x["responsable_cargo"], "correo": k, "items": []})
        r["items"].append(x)
    dia = _dia_habil(hoy)
    lista = []
    for r in por.values():
        its = r["items"]
        sin_accion = [x for x in its if x["situacion"] == "vencido" and not x["en_tramite"]]
        en_tramite = [x for x in its if x["situacion"] in ("vencido", "por_vencer") and x["en_tramite"]]
        por_vencer = [x for x in its if x["situacion"] == "por_vencer" and not x["en_tramite"]]
        if sin_accion:
            estado, pend = "no_hizo_nada", sin_accion + en_tramite + por_vencer
            accion = ("Citación presencial con copia al Oficial de Datos Personales y al jefe inmediato. Plazo para presentar "
                      "el proyecto de actualización o la renovación: 5 días hábiles.")
            plazo = _mas_habiles(dia, 5)
        elif en_tramite:
            estado, pend = "a_medias", en_tramite + por_vencer
            accion = "Recordatorio: concluir la revisión iniciada y elevarla para aprobación. Plazo: 15 días calendario."
            plazo = dia + timedelta(days=15)
        elif por_vencer:
            estado, pend = "por_vencer", por_vencer
            accion = "Aviso preventivo: iniciar la revisión o la renovación antes del vencimiento."
            plazo = date.fromisoformat(min(x["vence"] for x in por_vencer))
        else:
            estado, pend = "cumplio", []
            accion = "Reconocimiento: toda la información documentada y los contratos DPA a su cargo están vigentes."
            plazo = None
        lista.append(dict(r, estado=estado, pendientes=pend, accion=accion, plazo=plazo and plazo.isoformat(),
                          al_dia=sum(1 for x in its if x["situacion"] == "al_dia"), total=len(its)))
    orden = list(HORARIO)
    lista.sort(key=lambda r: (orden.index(r["estado"]), -len(r["pendientes"]), r["responsable"]))
    libre = datetime(dia.year, dia.month, dia.day, 0, 0)          # agenda secuencial: un bloque no pisa al siguiente
    for r in lista:
        h, m = HORARIO[r["estado"]]
        hora = max(libre, datetime(dia.year, dia.month, dia.day, h, m))
        libre = hora + timedelta(minutes=TURNO[r["estado"]])
        r["cita"] = {"fecha": dia.isoformat(), "hora": hora.strftime("%H:%M"),
                     "modalidad": "presencial (Oficina del Oficial de Datos Personales)" if r["estado"] == "no_hizo_nada" else "virtual"}
        for x in r["items"]:
            x.pop("responsable", None); x.pop("responsable_correo", None); x.pop("responsable_cargo", None)
        r.pop("items")
        r["oficio"] = oficio(r, hoy)
    resumen = {k: sum(1 for r in lista if r["estado"] == k) for k in HORARIO}
    escritos = []
    if e.get("generar"):
        carpeta = RAIZ / "datos" / "citaciones" / hoy.isoformat()
        carpeta.mkdir(parents=True, exist_ok=True)
        for r in lista:
            nombre = re.sub(r"[^a-z0-9]+", "_", r["correo"].split("@")[0].lower()) + f"_{r['estado']}.md"
            (carpeta / nombre).write_text(r["oficio"], encoding="utf-8")
            escritos.append(f"datos/citaciones/{hoy.isoformat()}/{nombre}")
        (carpeta / "resumen.json").write_text(json.dumps({"fecha": hoy.isoformat(), "resumen": resumen, "citaciones": [
            {k: r[k] for k in ("responsable", "cargo", "correo", "estado", "cita", "plazo")} for r in lista]},
            ensure_ascii=False, indent=2), encoding="utf-8")
    return {"fecha_corte": hoy.isoformat(), "dia_citacion": dia.isoformat(), "resumen": resumen, "responsables": lista,
            "archivos": escritos, "envio": "No se envían correos: los oficios quedan como archivos para revisión y firma del DPO.",
            "regla": "no_hizo_nada: algo vencido sin revisión/renovación iniciada → 08:00 presencial, 5 días hábiles · "
                     "a_medias: revisión en trámite → 10:00, 15 días · por_vencer: vence en ≤60 días → 15:00 aviso · "
                     "cumplio: todo vigente → 17:00 reconocimiento."}


def oficio(r, hoy):
    asunto = {"no_hizo_nada": "CITACIÓN — Información documentada / contratos DPA vencidos sin actualización",
              "a_medias": "RECORDATORIO — Concluir la revisión iniciada", "por_vencer": "AVISO PREVENTIVO — Vencimientos próximos",
              "cumplio": "RECONOCIMIENTO — Cumplimiento del control de la información documentada"}[r["estado"]]
    lin = [f"# {asunto}", "", f"**Fecha:** {hoy.isoformat()}  ", f"**Para:** {r['cargo'] or r['responsable']} ({r['correo']})  ",
           "**De:** Oficial de Datos Personales de la UNSA (preparado por el Agente G5, pendiente de firma)  ",
           f"**Cita:** {r['cita']['fecha']} a las {r['cita']['hora']}, {r['cita']['modalidad']}  ",
           f"**Plazo:** {r['plazo'] or '—'}", "", r["accion"], ""]
    if r["pendientes"]:
        lin += ["| Tipo | Código | Nombre | Vence | Situación | En trámite |", "|---|---|---|---|---|---|"]
        lin += [f"| {x['tipo']} | {x['codigo']} | {x['nombre']} | {x['vence']} | {x['situacion']} | {'sí' if x['en_tramite'] else 'no'} |"
                for x in r["pendientes"]]
        lin.append("")
    lin += ["Base: ISO/IEC 27701:2025 §7.5.3 (control de la información documentada) y A.1.2.7 (contratos con encargados); "
            "Directiva N.° 008-2026-UM-OPPM/UNSA §7.6 (revisión de documentos normativos cada 2 años como máximo).", "",
            "_Documento generado con datos sintéticos de demostración._"]
    return "\n".join(lin) + "\n"


def lista_maestra(cx, e):
    filas_ = filas(cx, """SELECT tipo_normativo AS tipo, codigo, version_actual::text AS version, unidad_organizacion,
        documento_aprobacion, fecha_aprobacion, nombre, proceso_codigo, sede, clasificacion, status AS estado,
        fecha_proxima_revision, situacion, responsable, referencias_iso, fuente_real, es_sintetico
        FROM demo.v_g5_vigencia_documentos ORDER BY proceso_codigo, codigo""")
    for f in filas_:
        mods = filas(cx, "SELECT documento_aprobacion, fecha_aprobacion FROM demo.v_g5_versiones WHERE codigo = %s AND "
                         "estado_version = 'A' ORDER BY version", (f["codigo"],))
        f["documento_modificacion"] = mods[-1]["documento_aprobacion"] if len(mods) > 1 else None
        f["fecha_modificacion"] = mods[-1]["fecha_aprobacion"] if len(mods) > 1 else None
        if len(mods) > 1:
            f["documento_aprobacion"], f["fecha_aprobacion"] = mods[0]["documento_aprobacion"], mods[0]["fecha_aprobacion"]
        f["documento_baja"] = None if f["estado"] != "O" else (
            "Contrato DPA terminado" if f["codigo"].startswith("DIR.PS1-001-EV-") else "Sustituido por POL.PS4-001")
    return {"columnas_anexo_ii": ["Tipo", "Código", "Versión", "Unidad de organización", "Documento de aprobación",
                                  "Fecha de aprobación", "Documento de modificación", "Fecha de modificación", "Documento de baja",
                                  "Fecha de derogación"], "total": len(filas_), "documentos": filas_}


def cobertura(cx, e):
    docs = filas(cx, "SELECT codigo, nombre, situacion, referencias_iso FROM demo.v_g5_vigencia_documentos WHERE situacion <> 'obsoleto'")
    mapa = {}
    for d in docs:
        for r in d["referencias_iso"] or []:
            mapa.setdefault(r, []).append({"codigo": d["codigo"], "situacion": d["situacion"]})
    out = []
    for req, nombre in REQUISITOS_ISO.items():
        ev = mapa.get(req, [])
        vig = [x for x in ev if x["situacion"] != "vencido"]
        estado = "cubierto" if vig else ("evidencia_vencida" if ev else "sin_evidencia")
        out.append({"requisito": req, "nombre": nombre, "estado": estado, "documentos": ev})
    res = {k: sum(1 for x in out if x["estado"] == k) for k in ("cubierto", "evidencia_vencida", "sin_evidencia")}
    return {"resumen": res, "requisitos": out}


# ------------------------------------------------------------------------------------------------ asistente
HERRAMIENTAS = {
    "vigencias": ("Documentos y contratos DPA vencidos, por vencer o al día; filtros opcionales sede "
                  "(Central, Camaná, Mollendo, El Pedregal), proceso (E1..S6) y situacion", {"sede": "string", "proceso": "string", "situacion": "string"}),
    "consultar": ("Ficha, versiones y texto vigente de un documento por su código (p. ej. LIN.PS4-001)", {"codigo": "string"}),
    "comparar": ("Qué cambió entre dos versiones de un documento (por defecto el Alcance LIN.PS4-001, últimas dos)",
                 {"codigo": "string", "desde": "string", "hasta": "string"}),
    "citaciones": ("Estado de cada responsable y citación propuesta según cumplimiento", {"sede": "string"}),
    "lista_maestra": ("Lista maestra de documentos (Anexo II de la DIR.PE2-001)", {}),
    "cobertura": ("Qué requisitos de ISO/IEC 27701:2025 tienen documento vigente como evidencia", {}),
}


def enrutar(p):
    t = p.lower()
    cod = re.search(r"\b([a-z]{2,3}\.p[a-z]\d-\d{3}(?:-f\d{2})?)\b", t)
    vers = re.findall(r"\bv?(\d\.\d{1,2})\b", t)
    sede = next((s for s in SEDES[1:] if _sin_tildes(s) in _sin_tildes(t)), None) or ("El Pedregal" if "pedregal" in t else None)
    if any(w in t for w in ("compar", "cambi", "diferencia", "evolu")):
        a = {"codigo": cod.group(1).upper() if cod else "LIN.PS4-001"}
        if len(vers) >= 2:
            a.update(desde=vers[0], hasta=vers[1])
        return "comparar", a
    if any(w in t for w in ("cita", "responsable", "convoc", "no hizo", "a medias", "cumpli")):
        return "citaciones", {"sede": sede}
    if any(w in t for w in ("cobertura", "requisito", "cláusula", "clausula", "evidencia")):
        return "cobertura", {}
    if any(w in t for w in ("lista maestra", "anexo ii", "registro de documentos", "inventario")):
        return "lista_maestra", {}
    if cod:
        return "consultar", {"codigo": cod.group(1).upper()}
    if "alcance" in t:
        return "consultar", {"codigo": "LIN.PS4-001"}
    sit = "vencido" if "vencid" in t else ("por_vencer" if "por vencer" in t or "próxim" in t or "proxim" in t else None)
    return "vigencias", {"sede": sede, "situacion": sit}


def _gateway(mensajes, herramientas=True):
    url = os.environ.get("GATEWAY_V1_URL")
    if not url:
        return None
    cuerpo = {"model": os.environ.get("LLM_MODEL", "gateway"), "messages": mensajes, "temperature": 0}
    if herramientas:
        cuerpo["tools"] = [{"type": "function", "function": {"name": n, "description": d, "parameters": {
            "type": "object", "properties": {k: {"type": v} for k, v in props.items()}}}} for n, (d, props) in HERRAMIENTAS.items()]
    req = urllib.request.Request(url.rstrip("/") + "/chat/completions", data=json.dumps(cuerpo).encode(),
                                 headers={"Content-Type": "application/json", "Authorization": "Bearer gateway-managed"})
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.loads(r.read())["choices"][0]["message"]


def resumen_deterministico(h, r):
    if h == "vigencias":
        s = r["resumen"]
        top = [f"{x['codigo']} ({x['situacion']}, vence {x['vence']}, {x['responsable']})" for x in r["items"] if x["situacion"] != "al_dia"][:8]
        return (f"Vencidos: {s['vencido']} · por vencer (≤{VENTANA} días): {s['por_vencer']} · al día: {s['al_dia']}. "
                + ("Atender primero: " + "; ".join(top) if top else "Todo al día."))
    if h == "comparar":
        return (f"{r['codigo']} v{r['desde']} → v{r['hasta']}: {len(r['cambios'])} secciones con cambios ("
                + ", ".join(f"§{c['seccion']} {c['titulo']} {c['cambio']}" for c in r["cambios"]) + ").")
    if h == "citaciones":
        s = r["resumen"]
        return (f"Para el {r['dia_citacion']}: {s['no_hizo_nada']} citaciones presenciales (08:00), {s['a_medias']} recordatorios "
                f"(10:00), {s['por_vencer']} avisos preventivos (15:00) y {s['cumplio']} reconocimientos (17:00).")
    if h == "consultar":
        d = r["documento"]
        return (f"{d['codigo']} — {d['nombre']}: versión vigente {r['version_vigente']}, aprobada con {d['documento_aprobacion']}; "
                f"próxima revisión {d['fecha_proxima_revision']} ({d['situacion']}); responsable {d['responsable']}.")
    if h == "cobertura":
        s = r["resumen"]
        return f"Requisitos cubiertos: {s['cubierto']}, con evidencia vencida: {s['evidencia_vencida']}, sin evidencia: {s['sin_evidencia']}."
    return f"{r.get('total', '')} documentos en la lista maestra."


def asistente(cx, e):
    p = (e.get("pregunta") or "").strip()
    if not p:
        raise ValueError("Indique 'pregunta'")
    sistema = ("Eres el agente de Gestión Documental del PIMS de la UNSA (ISO/IEC 27701:2025 §7.5). Usa SIEMPRE una herramienta "
               "para responder con datos de la base; no inventes códigos ni fechas. Responde en español, breve.")
    motor, nota, h, args = "gateway", None, None, {}
    try:
        m = _gateway([{"role": "system", "content": sistema}, {"role": "user", "content": p}])
        llamadas = (m or {}).get("tool_calls") or []
        if llamadas:
            h = llamadas[0]["function"]["name"]
            args = json.loads(llamadas[0]["function"].get("arguments") or "{}")
    except Exception as ex:                       # gateway caído: el agente sigue respondiendo con datos
        nota = f"Gateway LLM no disponible ({ex.__class__.__name__})."
    if h not in HERRAMIENTAS:
        h, args = enrutar(p)
        motor = "enrutador por palabras clave (el gateway no devolvió una llamada a herramienta: p. ej. LLM_MODE=mock)"
    args = {k: v for k, v in args.items() if v not in (None, "")}
    r = ACCIONES[h](cx, args)
    texto = resumen_deterministico(h, r)
    if motor == "gateway":
        try:
            m2 = _gateway([{"role": "system", "content": sistema}, {"role": "user", "content": p},
                           {"role": "user", "content": "Datos de la herramienta " + h + ":\n" + json.dumps(r, ensure_ascii=False)[:12000]
                            + "\nResume la respuesta para la pregunta, citando códigos y fechas."}], herramientas=False)
            texto = (m2 or {}).get("content") or texto
        except Exception:
            pass
    return {"pregunta": p, "herramienta": h, "argumentos": args, "motor": motor, "nota": nota, "respuesta": texto, "datos": r}


# ------------------------------------------------------------------------------------------------ receptor G3 -> G5
def hash_sobre(sobre):
    """Misma regla que el productor (G3, src/dsar/storage/handoffs.py, envelope()): SHA-256 del JSON del cuerpo sin
    'sha256', con claves ordenadas y ensure_ascii=False (separadores por defecto)."""
    cuerpo = {k: v for k, v in sobre.items() if k != "sha256"}
    return hashlib.sha256(json.dumps(cuerpo, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def validar_sobre(sobre):
    if not isinstance(sobre, dict):
        raise ValueError("Indique 'sobre': el JSON original que produjo el G3")
    faltan = [k for k in ("from_agent", "to_agent", "case_ref", "action", "payload", "sha256") if k not in sobre]
    if faltan:
        raise ValueError(f"Sobre incompleto, faltan: {', '.join(faltan)}")
    if sobre["to_agent"] != "terceros" or sobre["action"] != "notificar_destinatarios":
        raise ValueError(f"Este receptor solo acepta notificar_destinatarios para 'terceros' (llegó {sobre['action']} "
                         f"para '{sobre['to_agent']}')")
    calculado = hash_sobre(sobre)
    if calculado != sobre["sha256"]:
        raise ValueError(f"SHA-256 no coincide: el sobre fue alterado en el camino (declarado {sobre['sha256'][:12]}…, "
                         f"calculado {calculado[:12]}…). Se rechaza sin registrar.")
    sistemas = (sobre.get("payload") or {}).get("source_systems") or []
    if not isinstance(sistemas, list) or not all(isinstance(x, str) for x in sistemas):
        raise ValueError("payload.source_systems debe ser una lista de nombres de sistema")
    return sistemas


def borrador_comunicacion(sobre, afectados):
    pl = sobre.get("payload") or {}
    derechos = ", ".join(pl.get("rights") or []) or "—"
    campos = ", ".join(pl.get("fields") or []) or "—"
    lin = [f"# Comunicación a encargados — caso {sobre['case_ref']}", "",
           f"**Control:** {sobre.get('control_ref') or 'A.1.3.8'} (obligación de comunicar a terceros la rectificación, "
           "supresión u oposición)  ", f"**Derechos ejercidos:** {derechos}  ", f"**Campos afectados:** {campos}  ",
           "**Estado:** borrador pendiente de aprobación humana (Oficial de Datos Personales). No se ha enviado nada.", ""]
    if afectados:
        lin += ["| Sistema | Encargado | Contrato DPA | Sede | Situación del contrato | Responsable |", "|---|---|---|---|---|---|"]
        lin += [f"| {a['source_system']} | {a['tercero'] or a['tercero_codigo']} | {a['contrato'] or 'sin contrato vigente'} | "
                f"{a['sede'] or '—'} | {a['situacion'] or '—'} | {a['responsable'] or '—'} |" for a in afectados]
        lin.append("")
    lin += ["Se solicita a cada encargado aplicar el derecho ejercido en sus copias y sistemas, y remitir el acuse con la "
            "fecha de ejecución dentro del plazo de su contrato de encargo (DPA).", "",
            "_El sobre del G3 no contiene datos personales: solo derechos, sistemas, nombres de campos y hashes._"]
    return "\n".join(lin) + "\n"


def recibir_handoff(cx, e):
    sobre = e.get("sobre") if "sobre" in e else e
    sistemas = validar_sobre(sobre)
    afectados, sin_tercero = [], []
    if sistemas:
        con_ext = hay_tabla(cx, "core_thirdparty") and hay_tabla(cx, "v_g5_vigencia_contratos")
        sql = ("""SELECT m.source_system, m.tercero_codigo, m.nota, t.name AS tercero, c.codigo AS contrato, c.sede,
                         c.situacion, c.end_date AS vence, c.responsable_cargo AS responsable
                  FROM demo.g5_mapa_sistema_tercero m
                  LEFT JOIN demo.core_thirdparty t ON t.code = m.tercero_codigo
                  LEFT JOIN demo.v_g5_vigencia_contratos c ON c.tercero_codigo = m.tercero_codigo
                  WHERE m.source_system = ANY(%s) ORDER BY m.source_system, m.tercero_codigo, c.end_date DESC""" if con_ext else
               """SELECT source_system, tercero_codigo, nota, NULL AS tercero, NULL AS contrato, NULL AS sede,
                         NULL AS situacion, NULL AS vence, NULL AS responsable
                  FROM demo.g5_mapa_sistema_tercero WHERE source_system = ANY(%s) ORDER BY 1, 2""")
        afectados = filas(cx, sql, (sistemas,))
        con_mapa = {a["source_system"] for a in afectados}
        sin_tercero = [s for s in sistemas if s not in con_mapa]
    borrador = borrador_comunicacion(sobre, afectados)
    try:
        nuevo = filas(cx, """INSERT INTO demo.g5_handoff_recibido (sha256, from_agent, action, case_ref, control_ref, sobre,
                                 terceros_afectados, sistemas_sin_tercero, borrador_md)
                             VALUES (%s, %s, %s, %s, %s, %s::jsonb, %s::jsonb, %s, %s)
                             ON CONFLICT (sha256) DO NOTHING RETURNING id, estado, recibido_at""",
                      (sobre["sha256"], sobre["from_agent"], sobre["action"], sobre["case_ref"], sobre.get("control_ref"),
                       json.dumps(sobre, ensure_ascii=False), json.dumps(afectados, ensure_ascii=False, default=str),
                       sin_tercero, borrador))
    except Exception as ex:
        if "read-only" in str(ex) or "permission denied" in str(ex) or "solo lectura" in str(ex):
            raise ValueError("El agente está en modo solo lectura (G5_DB_USER=agente_g5_lectura): el sobre es válido "
                             "pero no se puede registrar. Use G5_BD_ESCRIBIR=true con el rol agente7.") from ex
        raise
    registro = nuevo[0] if nuevo else filas(cx, "SELECT id, estado, recibido_at FROM demo.g5_handoff_recibido WHERE sha256 = %s",
                                            (sobre["sha256"],))[0]
    return {"registro_id": registro["id"], "estado": registro["estado"], "duplicado": not nuevo, "hash_verificado": True,
            "caso": sobre["case_ref"], "sistemas": sistemas, "terceros_afectados": afectados, "sistemas_sin_tercero": sin_tercero,
            "borrador": borrador, "envio": "No se envía nada: el sobre exige revisión humana (requires_hitl)."}


def handoffs(cx, e):
    estado = e.get("estado")
    cond, p = ("WHERE estado = %s", (estado,)) if estado else ("", ())
    lista = filas(cx, f"""SELECT id, case_ref, action, control_ref, estado, recibido_at, sha256,
                                jsonb_array_length(terceros_afectados) AS terceros, sistemas_sin_tercero
                         FROM demo.g5_handoff_recibido {cond} ORDER BY recibido_at DESC LIMIT 50""", p)
    return {"total": len(lista), "handoffs": lista}


ACCIONES = {"vigencias": vigencias, "consultar": consultar, "comparar": comparar, "citaciones": citaciones,
            "lista_maestra": lista_maestra, "cobertura": cobertura, "asistente": asistente,
            "recibir_handoff": recibir_handoff, "handoffs": handoffs}


def main(argv):
    try:
        if len(argv) < 2 or argv[1] not in ACCIONES:
            raise ValueError(f"Acción no válida. Use: {', '.join(ACCIONES)}")
        entrada = json.loads(urllib.parse.unquote(argv[2])) if len(argv) > 2 and argv[2] else {}
        if not isinstance(entrada, dict):
            raise ValueError("La entrada debe ser un objeto JSON")
        cx = conectar()
        try:
            out = {"ok": True, "accion": argv[1], **ACCIONES[argv[1]](cx, entrada)}
        finally:
            cx.close()
    except Exception as ex:
        out = {"ok": False, "error": f"{ex.__class__.__name__}: {ex}" if not isinstance(ex, ValueError) else str(ex)}
    sys.stdout.write(json.dumps(out, ensure_ascii=False, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
