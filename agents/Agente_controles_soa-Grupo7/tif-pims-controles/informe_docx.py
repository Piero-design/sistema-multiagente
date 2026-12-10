"""Informe de indicadores del PIMS (DOC-G7-02, cláusula 9.1 de ISO/IEC 27701:2025) en Word.

Se arma sobre la plantilla docente en blanco (templates/Informe_indicadores_plantilla_ES.docx) con los datos
que el agente lee en ese momento del PostgreSQL (rol de solo lectura agente_g7) o, si la base no está, del
respaldo JSON. Los globos de ayuda de la plantilla se quitan antes de guardar.
"""

from __future__ import annotations

import copy
import os
import tempfile
from datetime import date
from pathlib import Path
from typing import Any, Callable, Iterable, Sequence

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

from docx_builder import quitar_comentarios, reemplazar_en_xml

PLANTILLA_INFORME = Path(__file__).resolve().parent / "templates" / "Informe_indicadores_plantilla_ES.docx"
NOMBRE_DESCARGA = "Informe_de_indicadores_del_PIMS_UNSA.docx"

ORG = "Universidad Nacional de San Agustín de Arequipa (UNSA)"
CONF = "Uso interno"
SEMAFORO = {"verde": "En meta", "ambar": "En alerta", "rojo": "Bajo umbral", "sin_meta": "Sin meta", "sin_dato": "Sin dato"}
COLOR_SEMAFORO = {"verde": "D9F2DC", "ambar": "FEF0CC", "rojo": "F8D7D7"}
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
         "noviembre", "diciembre"]
REGISTROS = [
    ("REG-G7-01 Brecha de requisitos (cláusulas 4 a 10)", "demo.core_gaprequirement", "Jefe de la Oficina de Gestión de la Calidad"),
    ("REG-G7-02 Brecha y aplicabilidad del Anexo A (SoA)", "demo.core_gapannexaassessment", "Oficial de Datos Personales (DPO)"),
    ("REG-G7-03 Metas de los KPIs del PIMS", "demo.core_dashboardtarget", "Oficial de Datos Personales (DPO)"),
    ("REG-G7-04 Cierres mensuales de KPIs", "demo.core_dashboardsnapshot", "Oficial de Seguridad y Confianza Digital"),
    ("REG-G7-05 Alertas a responsables (borradores .eml)", "runtime/alertas/ del agente G7", "Oficial de Datos Personales (DPO)"),
]


class InformeError(RuntimeError):
    pass


# ---------------------------------------------------------------------------
# Formato
# ---------------------------------------------------------------------------

def num(v: Any, dec: int = 1, unidad: str = "") -> str:
    if v is None:
        return "-"
    texto = f"{float(v):,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{texto} {unidad}".strip() if unidad else texto


def _mes_texto(iso: str | None) -> str:
    """'2026-11-01' -> 'noviembre de 2026'."""
    if not iso:
        return "-"
    a, m = str(iso)[:7].split("-")
    return f"{MESES[int(m) - 1]} de {a}"


def _mes_corto(iso: str | None) -> str:
    if not iso:
        return "-"
    a, m = str(iso)[:7].split("-")
    return f"{MESES[int(m) - 1][:3].capitalize()}-{a}"


# ---------------------------------------------------------------------------
# Utilidades python-docx
# ---------------------------------------------------------------------------

def _poner_texto(parrafo: Any, texto: str) -> None:
    runs = parrafo.runs
    if not runs:
        parrafo.add_run(texto)
        return
    runs[0].text = texto
    for r in runs[1:]:
        r._r.getparent().remove(r._r)


def _reemplazar_en(contenedor: Any, mapa: dict[str, str]) -> None:
    def en_parrafo(p: Any) -> None:
        t = p.text
        if any(k in t for k in mapa):
            for k, v in mapa.items():
                t = t.replace(k, v)
            _poner_texto(p, t)

    for p in contenedor.paragraphs:
        en_parrafo(p)
    for tabla in contenedor.tables:
        for fila in tabla.rows:
            for celda in fila.cells:
                for p in celda.paragraphs:
                    en_parrafo(p)


def _bordes(tabla: Any) -> None:
    b = OxmlElement("w:tblBorders")
    for lado in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{lado}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "4")
        e.set(qn("w:color"), "A6A6A6")
        b.append(e)
    tabla._tbl.tblPr.append(b)


def _sombrear(celda: Any, color: str) -> None:
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    celda._tc.get_or_add_tcPr().append(shd)


class _Insertador:
    """Inserta párrafos y tablas justo después de un ancla, en orden."""

    def __init__(self, doc: Any, ancla: Any):
        self.doc = doc
        self.ancla = ancla._p if hasattr(ancla, "_p") else ancla

    def _mover(self, elemento: Any) -> None:
        self.ancla.addnext(elemento)
        self.ancla = elemento

    def parrafo(self, texto: str = "", estilo: str | None = None, negrita: bool = False,
                tam: float | None = None, cursiva: bool = False) -> Any:
        p = self.doc.add_paragraph(style=estilo) if estilo else self.doc.add_paragraph()
        if texto:
            r = p.add_run(texto)
            r.bold = negrita
            r.italic = cursiva
            if tam:
                r.font.size = Pt(tam)
        self._mover(p._p)
        return p

    def vinetas(self, items: Iterable[str]) -> None:
        for it in items:
            try:
                self.parrafo(it, estilo="List Bullet")
            except KeyError:
                self.parrafo(f"• {it}")

    def tabla(self, cabecera: Sequence[str], filas: Sequence[Sequence[Any]], anchos: Sequence[float] | None = None,
              tam: float = 8, color_fila: Callable[[Sequence[Any]], str | None] | None = None) -> Any:
        t = self.doc.add_table(rows=1, cols=len(cabecera))
        _bordes(t)
        for i, c in enumerate(cabecera):
            celda = t.rows[0].cells[i]
            celda.text = ""
            r = celda.paragraphs[0].add_run(str(c))
            r.bold = True
            r.font.size = Pt(tam)
            _sombrear(celda, "D9E2F3")
        for fila in filas:
            celdas = t.add_row().cells
            for i, v in enumerate(fila):
                celdas[i].text = ""
                r = celdas[i].paragraphs[0].add_run(str(v))
                r.font.size = Pt(tam)
            color = color_fila(fila) if color_fila else None
            if color:
                for c in celdas:
                    _sombrear(c, color)
        if anchos:
            for fila in t.rows:
                for i, a in enumerate(anchos):
                    fila.cells[i].width = Cm(a)
        self._mover(t._tbl)
        self.parrafo("")
        return t


def _llenar_tabla(tabla: Any, filas: Sequence[Sequence[Any]], tam: float = 8) -> None:
    while len(tabla.rows) - 1 < len(filas):
        tabla._tbl.append(copy.deepcopy(tabla.rows[-1]._tr))
    for i, fila in enumerate(filas, start=1):
        for j, v in enumerate(fila):
            p = tabla.rows[i].cells[j].paragraphs[0]
            _poner_texto(p, str(v))
            for r in p.runs:
                r.font.size = Pt(tam)
    for tr in list(tabla.rows)[len(filas) + 1:]:
        tabla._tbl.remove(tr._tr)


def _parrafo_con(doc: Any, texto: str) -> Any:
    for p in doc.paragraphs:
        if p.text.strip() == texto:
            return p
    raise InformeError(f"la plantilla no tiene el párrafo «{texto}»")


# ---------------------------------------------------------------------------
# API pública
# ---------------------------------------------------------------------------

def generar_informe_indicadores(ind: Any, output_path: str | os.PathLike[str], *,
                                plantilla: str | os.PathLike[str] | None = None,
                                hoy: date | None = None) -> str:
    """Genera el DOC-G7-02 con los datos actuales de ``ind`` (IndicadoresService) y devuelve la ruta."""
    plantilla = Path(plantilla or os.getenv("G7_INFORME_TEMPLATE") or PLANTILLA_INFORME)
    if not plantilla.is_file():
        raise InformeError(f"no existe la plantilla {plantilla}")
    hoy = hoy or date.today()
    hoy_txt = hoy.strftime("%d/%m/%Y")

    d, sedes = ind.dashboard(), ind.sedes()
    cl, ax, venc = ind.brecha_clausulas(), ind.brecha_anexo(), ind.vencidos()
    serie = ind.serie("compliance_global")
    personas = {p["label"]: p for p in ind.fuente.responsables()}

    def persona(label: str) -> str:
        p = personas.get(label)
        if not p:
            return label
        return p["cargo"] if p["nombre"] == p["cargo"] else f"{p['nombre']} ({p['cargo']})"

    r = d["resumen"]
    corte = d.get("corte")
    corte_txt, corte_corto = _mes_texto(corte), _mes_corto(corte)
    anual = serie.get("anual") or []
    primer_ano = anual[0]["ano"] if anual else hoy.year
    codigo = f"INF-PIMS-IND-{str(corte or hoy.isoformat())[:7]}"

    doc = Document(str(plantilla))
    quitar_comentarios(doc)
    titulo = f"Informe de seguimiento y medición del PIMS (Indicadores {primer_ano}-{hoy.year})"
    reemplazar_en_xml(doc, {
        "[firma]": "Firma", "[nombre de la organización]": ORG, "[nivel de confidencialidad]": CONF,
        "[logo de la organización]": "UNSA", "[TÍTULO DE SU DOCUMENTO]": titulo.upper(),
        "[título de su documento]": titulo, "[versión]": "1.0",
    })
    for s in doc.sections:  # en el pie, [fecha] es la de la versión; en el cuerpo, la de vigencia
        _reemplazar_en(s.footer, {"[fecha]": hoy_txt})
    meta, historial, tabla_registros = doc.tables[0], doc.tables[1], doc.tables[2]
    for fila, valor in zip(meta.rows, [codigo, "1.0", hoy_txt,
                                       "Agente G7 · Indicadores y Brechas (borrador) para el Oficial de Datos Personales (DPO)",
                                       "Coordinadora del Comité de Gobierno y Transformación Digital", CONF]):
        _poner_texto(fila.cells[1].paragraphs[0], valor)
    _llenar_tabla(historial, [(hoy_txt, "1.0", "Agente G7 · Indicadores y Brechas",
                               f"Informe generado con los datos al cierre de {corte_txt}")], tam=9)

    ins = _Insertador(doc, _parrafo_con(doc, "Objetivo, alcance y usuarios"))
    ins.parrafo("Este informe presenta los resultados del seguimiento, medición, análisis y evaluación del Sistema de "
                "Gestión de Información de Privacidad (PIMS) de la UNSA, conforme a la cláusula 9.1 de ISO/IEC 27701:2025. "
                f"Cubre desde enero de {primer_ano} hasta {corte_txt}, en la sede central (Arequipa) y en las filiales. "
                "Sus usuarios son el Comité de Seguridad y Privacidad, la Oficialía de Protección de Datos y los "
                "responsables de cada indicador.")
    origenes = [v for k, v in (d.get("fuente") or {}).items() if k != "error"]
    fuente = ("PostgreSQL compartido, esquema demo, rol de solo lectura agente_g7"
              if origenes and all(v == "postgres" for v in origenes) else "respaldo local del agente")
    ins.parrafo(f"Generado por el agente G7 el {hoy_txt} con los datos leídos de la base del PIMS ({fuente}). "
                "Todos los datos, personas y correos son sintéticos (ejemplo académico).", cursiva=True, tam=9)
    ref = _parrafo_con(doc, "Documentos de referencia")
    vacio = ref._p.getnext()
    if vacio is not None and vacio.tag == qn("w:p") and not "".join(vacio.itertext()).strip():
        vacio.getparent().remove(vacio)  # viñeta vacía de la plantilla
    _Insertador(doc, ref).vinetas([
        "ISO/IEC 27701:2025, cláusulas 6.1.3, 9.1, 9.3 y 10.2", "ISO/IEC 27001:2022, Anexo A",
        "Ley N.° 29733 de Protección de Datos Personales y su Reglamento (D.S. N.° 016-2024-JUS)",
        "Lista de requisitos legales, normativos y contractuales (DOC-G7-01)",
        "Declaración de Aplicabilidad (DOC-G7-04)", "Minutas de revisión por la dirección (DOC-G7-03)",
    ])

    principal = _parrafo_con(doc, "[sección principal]")
    _poner_texto(principal, "Resultados de la medición (cláusula 9.1)")
    ins = _Insertador(doc, principal)
    cierres = ", ".join(f"{num(a['cierre'])} % en {a['ano']}" for a in anual)
    resumen = (f"Al cierre de {corte_txt} hay {r['verdes']} KPIs en meta, {r['ambar']} en alerta y {r['rojos']} "
               f"bajo umbral, de un total de {r['total']}.")
    if cierres:
        resumen += f" El cumplimiento global del PIMS (cierre de cada año) fue: {cierres}; la meta es {num(serie['kpi']['meta'], 0)} %."
    for caida in (serie.get("caidas_relevantes") or [])[:2]:
        resumen += f" En {_mes_texto(caida['mes'] + '-01')} cayó de {num(caida['de'])} % a {num(caida['a'])} %."
    ins.parrafo(resumen)

    ins.parrafo("Indicadores por responsable", negrita=True)
    orden = {"rojo": 0, "ambar": 1, "verde": 2}
    inverso = {v: k for k, v in SEMAFORO.items()}
    kpis = sorted(d["kpis"], key=lambda k: (orden.get(k["semaforo"], 3), k["nombre"]))
    ins.tabla(["Indicador", "Responsable", corte_corto, "Meta", "Estado", "Var. anual"],
              [(k["nombre"], k["responsable"], num(k["valor"], 1, k["unidad"]), num(k["meta"], 1, k["unidad"]),
                SEMAFORO.get(k["semaforo"], k["semaforo"]), num(k.get("variacion_anual"), 1)) for k in kpis],
              anchos=[5.6, 4.2, 1.9, 1.9, 1.9, 1.5], tam=7,
              color_fila=lambda f: COLOR_SEMAFORO.get(inverso.get(f[4], "")))

    ins.parrafo("Cumplimiento por sede", negrita=True)
    anos = sorted({a for s in sedes["sedes"] for a in (s.get("cierres") or {})})
    ins.tabla(["Sede", f"Ene-{primer_ano}", *[f"Cierre {a}" for a in anos], corte_corto, "Mejora", "Estado"],
              [(s["sede"], num(s["inicio_2024"]), *[num((s.get("cierres") or {}).get(a)) for a in anos],
                num(s["actual"]), f'+{num(s["mejora_total"])}', SEMAFORO.get(s["semaforo"], s["semaforo"]))
               for s in sedes["sedes"]], tam=8)
    ins.parrafo(f"La sede más rezagada es {sedes['mas_rezagada']} y la que más mejoró es {sedes['mayor_mejora']}.")

    ins.parrafo("Brecha de las cláusulas 4 a 10", negrita=True)
    ins.tabla(["Cláusula", "Requisitos", "Cumplimiento", "Brechas abiertas", "Vencidas", "Sin avance"],
              [(c["clausula"], c["requisitos"], f'{num(c["cumplimiento"])} %', c["brechas_abiertas"], c["vencidas"],
                c["sin_avance"]) for c in cl["clausulas"]], tam=8)

    ins.parrafo("Madurez CMMI del Anexo A (0 a 5; meta 3,5)", negrita=True)
    ins.tabla(["Grupo", "Controles", "Madurez", "Implementados", "En proceso", "Vencidos"],
              [(g["nombre"], g["controles"], num(g["madurez_promedio"], 2), g["implementados"], g["en_proceso"],
                g["vencidos"]) for g in ax["grupos"]], tam=8)

    ins.parrafo(f"Acciones vencidas por responsable (al {hoy_txt})", negrita=True)
    ins.tabla(["Responsable", "Vencidas", "Sin avance", "Por vencer (15 d)", "Máx. días de atraso"],
              [(v["responsable"], v["vencidas"], v["vencidas_sin_avance"], v["por_vencer_15d"], v["max_dias_vencido"])
               for v in venc["responsables"] if v["vencidas"] or v["por_vencer_15d"]], tam=8)

    ins.parrafo("Conclusiones y acciones propuestas", negrita=True)
    ins.vinetas([
        f"La cláusula {cl['mas_debil']} es la más débil: priorizar sus requisitos abiertos y vencidos.",
        f"El grupo {ax['mas_debil']} del Anexo A tiene la menor madurez: priorizar sus controles.",
        f"{sedes['mas_rezagada']} es la sede más rezagada: plan de regularización con fecha y seguimiento quincenal.",
        "Citar a los responsables sin avance y enviar recordatorios a quienes van a medias (borradores preparados por "
        "el agente, pendientes de revisión del DPO; el agente no envía correos).",
    ])

    _llenar_tabla(tabla_registros, [(n, u, persona(p), "Solo lectura para el agente (rol agente_g7)", "3 años")
                                    for n, u, p in REGISTROS], tam=8)
    dpo = personas.get("Oficial de Datos Personales (DPO)", {}).get("nombre", "Oficial de Datos Personales (DPO)")
    _reemplazar_en(doc, {
        "[fecha]": date(hoy.year + 1, hoy.month, min(hoy.day, 28)).strftime("%d/%m/%Y"),
        "[cargo]": "Oficial de Protección de Datos Personales",
        "[nombre]": dpo,
        "[Ingrese uno o varios criterios]": "Porcentaje de KPIs con dato mensual completo; número de KPIs en rojo dos "
                                             "meses seguidos sin acción correctiva; acciones vencidas sin responsable.",
    })
    quitar_comentarios(doc)

    destino = Path(output_path)
    destino.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=destino.stem + ".", suffix=".docx", dir=str(destino.parent))
    os.close(fd)
    try:
        doc.save(tmp)
        os.replace(tmp, destino)
    except Exception:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    return str(destino.resolve())
