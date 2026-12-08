#!/usr/bin/env python3
"""Genera el entregable de plantillas del Grupo 5 (issue #6) a partir de la plantilla en blanco del curso.

    uv run --no-project --with python-docx --with openpyxl python docs/entregables/grupo5/generar_entregables.py \
        --plantilla "<ruta>/Plantilla_en_blanco.docx"

Salida (en esta carpeta):
  plantillas/  documentos en blanco adaptados a ISO/IEC 27701:2025 y a la Directiva 008-2026-UM-OPPM/UNSA
  documentos/  UN ejemplar lleno por tipo (datos sintéticos coherentes con la BD)
  registros/   formatos .xlsx con cabecera + 3-4 filas (extracto de la BD; el volumen está en PostgreSQL)

Los datos salen de database/seeds/g5/datos_unsa.py (la misma fuente que los seeds) y, para el registro de
citaciones, de muestras/citaciones.json (salida real de la acción `citaciones` del agente).
"""
import argparse
import copy
import json
import sys
from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parents[2]
sys.path.insert(0, str(REPO / "database" / "seeds" / "g5"))
import datos_unsa as D  # noqa: E402
import generar_seeds as G  # noqa: E402

ORG = "Universidad Nacional de San Agustín de Arequipa (UNSA)"
NOTA = "Ejemplar con datos sintéticos de demostración (responsables como cargos, sin nombres de personas; números de resolución ficticios)."


# ================================================================================================ DOCX
class Doc:
    """Plantilla en blanco del curso: conserva portada, tabla de control e historial; reemplaza el cuerpo."""

    def __init__(self, plantilla, titulo, clasificacion, codigo, version, fecha, autor, historial, aprobado="[cargo / resolución]"):
        self.d = Document(plantilla)
        hdr = self.d.sections[0].header.tables[0]
        hdr.cell(0, 0).paragraphs[0].text = " " + ORG
        hdr.cell(0, 1).paragraphs[0].text = clasificacion
        for p in self.d.paragraphs:
            if p.text == "[logo de la organización]":
                p.text = "UNSA · Sistema de Gestión de Privacidad de la Información (PIMS)"
            elif p.text == "[nombre de la organización]":
                p.text = ORG
            elif p.text == "[TÍTULO DE SU DOCUMENTO]":
                for r in p.runs[1:]:
                    r.text = ""
                p.runs[0].text = titulo.upper()
        t0, t1 = self.d.tables[0], self.d.tables[1]
        # Tabla de control de la plantilla: Código, Versión, Fecha, Creado por, Aprobado por, Nivel de confidencialidad
        for i, v in enumerate((codigo, version, fecha, autor, aprobado, clasificacion)):
            if i < len(t0.rows):
                t0.cell(i, 1).text = v
        while len(t1.rows) - 1 < len(historial):
            t1._tbl.append(copy.deepcopy(t1.rows[-1]._tr))
        for i, fila in enumerate(historial, start=1):
            for j, v in enumerate(fila):
                t1.cell(i, j).text = v
        self.tabla_registros = copy.deepcopy(self.d.tables[2]._tbl)
        # borrar todo lo que sigue a la tabla de contenido (cuerpo genérico de la plantilla)
        body = self.d.element.body
        hijos = list(body)
        toc = next(i for i, e in enumerate(hijos) if e.tag.endswith("}p") and "Tabla de contenido" in "".join(e.itertext()))
        for e in hijos[toc + 2:]:
            if not e.tag.endswith("sectPr"):
                body.remove(e)

    def h1(self, t):
        self.d.add_paragraph(t, style="Heading 1")

    def h2(self, t):
        self.d.add_paragraph(t, style="Heading 2")

    def p(self, t, italic=False, bold_prefix=None):
        par = self.d.add_paragraph()
        if bold_prefix:
            par.add_run(bold_prefix).bold = True
        r = par.add_run(t)
        r.italic = italic
        return par

    def guia(self, t):
        """Texto de instrucción de la plantilla (en gris y entre corchetes)."""
        par = self.d.add_paragraph()
        r = par.add_run(f"[{t}]")
        r.font.color.rgb = RGBColor(0x80, 0x80, 0x80)
        r.italic = True

    def vineta(self, t):
        self.d.add_paragraph(t, style="List Bullet" if "List Bullet" in [s.name for s in self.d.styles] else None)

    def tabla(self, cabecera, filas):
        t = self.d.add_table(rows=1, cols=len(cabecera))
        t.style = self.d.tables[0].style
        for j, c in enumerate(cabecera):
            cell = t.rows[0].cells[j]
            cell.text = c
            for r in cell.paragraphs[0].runs:
                r.bold = True
        for f in filas:
            cells = t.add_row().cells
            for j, v in enumerate(f):
                cells[j].text = str(v)
        for row in t.rows:
            for c in row.cells:
                for par in c.paragraphs:
                    for r in par.runs:
                        r.font.size = Pt(9)
        self.d.add_paragraph()

    def registros(self, filas):
        self.h1("Gestión de registros guardados en base a este documento")
        self.tabla(["Nombre del registro", "Ubicación de archivo", "Persona responsable del archivo",
                    "Controles para la protección del registro", "Tiempo de retención"], filas)

    def validez(self, valido_hasta, cargo, criterios, nombre="[nombre]", meses=12):
        self.h1("Validez y gestión de documentos")
        self.p(f"Este documento es válido hasta el {valido_hasta}.")
        frec = "por lo menos una vez al año" if meses == 12 else f"como máximo cada {meses} meses (Directiva N.° 008-2026-UM-OPPM/UNSA, §7.6)"
        self.p(f"El propietario de este documento es el/la {cargo}, que debe verificar, y si es necesario actualizar, el documento {frec}.")
        self.p("Al evaluar la efectividad y adecuación de este documento, es necesario tener en cuenta los siguientes criterios:")
        for c in criterios:
            self.vineta(c)
        self.d.add_paragraph()
        for t in (cargo, *([nombre] if nombre != cargo else []), "_________________________", "[firma]"):
            par = self.d.add_paragraph(t)
            par.alignment = WD_ALIGN_PARAGRAPH.RIGHT

    def pie(self, codigo, version, clasificacion):
        sec = self.d.sections[0]
        par = sec.footer.paragraphs[0] if sec.footer.paragraphs else sec.footer.add_paragraph()
        par.text = f"{codigo} · v{version} · Clasificación: {clasificacion}"
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER

    def guardar(self, ruta):
        ruta.parent.mkdir(parents=True, exist_ok=True)
        self.d.save(ruta)
        print("  ", ruta.relative_to(AQUI))


def doc_por_codigo(c):
    return next(d for d in D.DOCUMENTOS if d["codigo"] == c)


def historial(codigo):
    d = doc_por_codigo(codigo)
    nom = D.cargo(d["responsable"])
    return [(f, v, nom, f"{r} ({doc})" if doc else f"{r} (en revisión)") for v, f, doc, r, _ in d["versiones"]]


def nombre(u):
    """(quién firma, cargo). Solo cargos: los documentos nunca llevan nombres de personas."""
    return D.cargo(u), D.cargo(u)


def aprobado_por(codigo, version):
    """Quién aprobó la versión, según el documento de aprobación (RCU = Consejo Universitario, RR = Rectorado)."""
    v = next(x for x in doc_por_codigo(codigo)["versiones"] if x[0] == version)
    res = v[2] or "en revisión"
    quien = "Consejo Universitario" if res.startswith("RCU") else "Rector" if res.startswith("RR") else "Secretaría General"
    return f"{quien} ({res})"


# ------------------------------------------------------------------------------------------- Alcance
def alcance(plantilla, lleno):
    cod, ver, fecha = "LIN.PS4-001", "3.10", "2026-05-18"
    nom, cargo = nombre("oficial.datos")
    d = Doc(plantilla, "Alcance del Sistema de Gestión de Privacidad de la Información (PIMS)", "PÚBLICO" if lleno else "[nivel de confidencialidad]",
            cod if lleno else "LIN.P<proceso>-NNN", ver if lleno else "[x.yy]", fecha if lleno else "[fecha]", nom if lleno else "[cargo]",
            historial(cod) if lleno else [("[fecha]", "[x.yy]", "[cargo]", "[resumen del cambio y resolución de aprobación]")],
            aprobado_por(cod, ver) if lleno else "[órgano que aprueba (resolución)]")
    S = {n: (t, c) for n, t, c in D.SECCIONES[(cod, ver)]}
    d.h1("1. Objetivo, alcance y usuarios")
    if lleno:
        d.p(S["1"][1])
        d.p("Este documento se aplica a todo el tratamiento de datos personales que la UNSA realiza como responsable o como encargada dentro de los límites definidos en la sección 3.")
        d.p("Los usuarios de este documento son el Consejo Universitario, el Oficial de Datos Personales, el Comité de Gobierno y Transformación Digital, los jefes de las unidades incluidas y los auditores internos y externos.")
    else:
        d.guia("Definir los límites del PIMS de [organización] conforme a ISO/IEC 27701:2025 §4.3 (norma de sistema de gestión independiente desde 2025, ya no extensión de ISO/IEC 27001)")
        d.guia("A quién se aplica y quiénes son sus usuarios")
    d.h1("2. Documentos de referencia")
    refs = ["ISO/IEC 27701:2025, cláusulas 4.1 a 4.4 y Anexo A (tablas A.1 responsable, A.2 encargado, A.3 seguridad)",
            "Ley N.° 29733, Ley de Protección de Datos Personales, y su Reglamento (D.S. N.° 016-2024-JUS)",
            "Directiva N.° 008-2026-UM-OPPM/UNSA, Documento Normativo Institucional (DIR.PE2-001)",
            "Mapa de Procesos de la UNSA (RCU N.° 0103-2026) — LIN.PE2-002",
            "Política de Protección de Datos Personales — POL.PS4-001", "Lista de requisitos legales, normativos y contractuales del PIMS"]
    for r in refs:
        d.vineta(r) if lleno else d.guia(r)
    d.h1("3. Definición del alcance del PIMS")
    if lleno:
        d.p(S["2"][1], bold_prefix="Marco normativo considerado: ")
    else:
        d.guia("Cuestiones internas y externas (4.1), partes interesadas y sus requisitos de privacidad (4.2), y el marco legal aplicable")
    for n, titulo, guia in (("3", "3.1 Procesos y tratamientos de datos personales", "Procesos del Mapa de Procesos incluidos y tratamientos de PII que comprenden"),
                            ("4", "3.2 Unidades de organización", "Unidades incluidas y cómo se separan de las excluidas"),
                            ("5", "3.3 Ubicaciones (sede central y filiales)", "Sedes y filiales incluidas"),
                            ("6", "3.4 Sistemas, redes e infraestructura de TI", "Sistemas, servicios en la nube y redes que tratan PII"),
                            ("7", "3.5 Rol de la organización frente a los datos personales", "Responsable (A.1), encargado (A.2) o ambos; controles A.3 de seguridad"),
                            ("8", "3.6 Terceros que tratan datos personales por cuenta de la organización", "Encargados y subencargados; exigencia de contrato DPA (A.1.2.7)")):
        d.h2(titulo)
        d.p(S[n][1]) if lleno else d.guia(guia)
    d.h2("3.7 Exclusiones del alcance")
    if lleno:
        d.p(S["9"][1] + " Justificación: en esos proyectos la finalidad y los medios del tratamiento los fija la entidad financiadora; la UNSA evalúa la corresponsabilidad en cada convenio y, si trata datos por su cuenta, el proyecto entra al alcance como encargo (controles A.2). La investigación con fondos institucionales sí está incluida (M3).")
    else:
        d.guia("Elementos excluidos y su justificación; la exclusión no puede afectar la capacidad de cumplir los requisitos de privacidad")
    d.h2("3.8 Interfaces y dependencias")
    if lleno:
        d.p("Servicios centralizados que soportan a las filiales (OTI, Trámite Documentario TRAMITED, Archivo Central); entidades públicas con convenio (RENIEC, SUNEDU, MINEDU, EsSalud) y proveedores registrados en R-03.")
    else:
        d.guia("Interfaces con actividades fuera del alcance o realizadas por terceros (ISO/IEC 27701:2025 §4.3 c)")
    d.registros([("Alcance aprobado y sus versiones", "Gestitel: core_document / core_documentversion (LIN.PS4-001)", "Oficial de Datos Personales",
                  "Solo lectura para usuarios; cambios por resolución", "Permanente (versiones anteriores como obsoletas)"),
                 ("Resoluciones de aprobación", "TRAMITED / Secretaría General", "Secretaria General", "Firma digital", "Permanente")] if lleno else
                [("[nombre]", "[ubicación]", "[cargo]", "[controles]", "[retención]")])
    d.validez("18/05/2027" if lleno else "[fecha]", cargo if lleno else "[cargo]",
              ["Cantidad de tratamientos de datos personales detectados fuera del alcance definido (inventario de G6 vs. alcance)",
               "Hallazgos de auditoría interna relacionados con límites del alcance poco claros",
               "Cambios en el Mapa de Procesos, sedes o sistemas no reflejados en el alcance dentro de 60 días"],
              nom if lleno else "[cargo]")
    if lleno:
        d.p(NOTA, italic=True)
    d.pie(cod if lleno else "LIN.P<proceso>-NNN", ver if lleno else "x.yy", "Público" if lleno else "[clasificación]")
    d.guardar(AQUI / ("documentos/LIN.PS4-001_Alcance_PIMS_v3.10.docx" if lleno else "plantillas/Plantilla_Alcance_PIMS.docx"))


# ----------------------------------------------------------------------- Control de información documentada
def procedimiento(plantilla, lleno):
    cod, ver, fecha = "DIR.PS5-002", "2.00", "2026-11-30"
    nom, cargo = nombre("jefe.um")
    d = Doc(plantilla, "Procedimiento de control de la información documentada del PIMS", "INTERNO" if lleno else "[nivel de confidencialidad]",
            cod if lleno else "DIR.P<proceso>-NNN", ver if lleno else "[x.yy]", fecha if lleno else "[fecha]", nom if lleno else "[cargo]",
            historial(cod) if lleno else [("[fecha]", "[x.yy]", "[cargo]", "[resumen del cambio]")],
            aprobado_por(cod, ver) if lleno else "[órgano que aprueba (resolución)]")
    X = (lambda t, g: d.p(t) if lleno else d.guia(g))
    d.h1("1. Objetivo, alcance y usuarios")
    X("Establecer cómo se crea, aprueba, codifica, distribuye, revisa, conserva y da de baja la información documentada del PIMS de la UNSA, incluidos los registros y los contratos de encargo de tratamiento (DPA).",
      "Objetivo del procedimiento (ISO/IEC 27701:2025 §7.5)")
    X("Aplica a todos los documentos y registros listados en la Lista maestra (DIR.PS5-002-F01) de la sede central y de las filiales de Camaná, Mollendo y El Pedregal. Usuarios: responsables de documentos, Unidad de Modernización, Oficial de Datos Personales, Secretaría General y OTI.",
      "Documentos y sedes a los que aplica; usuarios")
    d.h1("2. Documentos de referencia")
    for r in ("ISO/IEC 27701:2025, cláusula 7.5 (información documentada) y control A.1.2.7",
              "Directiva N.° 008-2026-UM-OPPM/UNSA (DIR.PE2-001): estructura, codificación §8.2.3, revisión §7.6 y Anexo II",
              "Directiva del Sistema de Trámite Documentario TRAMITED (DIR.PS5-001)", "Reglamento de descarte de material documental (RG.PS5-001)"):
        d.vineta(r) if lleno else d.guia(r)
    d.h1("3. Control de documentos")
    d.h2("3.1 Codificación")
    X("Todo documento normativo se codifica TIPO.P<proceso>-NNN (DIR, GT, INS, LIN, MN, PT, RG; además POL y PLN en el PIMS), con el proceso del Mapa de Procesos (RCU N.° 0103-2026). Los formatos llevan el código del documento que los aprueba seguido de -F01, -F02. Versión x.00 para cambios aprobados por resolución y x.10 para ajustes.",
      "Regla de codificación y versionado")
    d.h2("3.2 Elaboración, revisión y aprobación")
    X("1) La unidad proponente elabora el proyecto con la hoja de control de cambios. 2) La Unidad de Modernización emite opinión técnica. 3) El Vicerrectorado competente lo eleva. 4) Secretaría General lo agenda. 5) El Consejo Universitario lo aprueba por resolución. 6) UTDAU notifica y la OTI lo publica. Si el documento trata datos personales, el Oficial de Datos Personales da conformidad antes del paso 2. Mientras no se apruebe, la nueva versión queda «En revisión» y la anterior sigue vigente.",
      "Flujo de aprobación (unidad proponente → UM → Vicerrectorado → SG → CU → UTDAU → OTI)")
    d.h2("3.3 Revisión periódica y vigencia")
    X("Los documentos normativos se revisan como máximo cada 24 meses; la Política y el Alcance del PIMS cada 12 meses; los formatos con su documento padre. El agente G5 calcula la próxima revisión de cada documento y alerta 60 días antes; los responsables con documentos vencidos sin revisión iniciada son citados por el Oficial de Datos Personales.",
      "Periodos de revisión, ventana de alerta y consecuencia del incumplimiento")
    d.h2("3.4 Distribución, acceso y clasificación")
    X("Los documentos se clasifican como Público, Interno o Restringido (INS.PS4-001). Los públicos se publican en el portal de transparencia; los internos en el repositorio documental con acceso por rol; los restringidos solo a los usuarios autorizados.",
      "Clasificación y canales de distribución")
    d.h2("3.5 Documentos obsoletos y de origen externo")
    X("Al aprobarse una nueva versión, la anterior se marca «Obsoleto» en Gestitel y se conserva como histórica. Las normas externas (ISO/IEC 27701:2025, Ley 29733 y su Reglamento) se registran en la lista de requisitos legales con su versión vigente.",
      "Tratamiento de obsoletos y documentos externos")
    d.h1("4. Control de registros")
    X("Los registros del PIMS se conservan en Gestitel (PostgreSQL) o en el repositorio indicado en cada documento, protegidos contra modificación (las aprobaciones DPO y Legal de los contratos DPA son inmutables) y se eliminan al vencer su retención conforme al RG.PS5-001.",
      "Protección, retención y disposición de registros")
    d.registros([("Lista maestra de documentos (R-01)", "Gestitel: v_g5_vigencia_documentos", nombre("jefe.um")[1], "Rol de solo lectura para consultas", "Permanente"),
                 ("Control de cambios (R-02)", "Gestitel: core_documentversion", "Responsable de cada documento", "Historial sin borrado", "Permanente"),
                 ("Citaciones por vencimiento (R-05)", "datos/citaciones/<fecha>/ del agente G5", nombre("oficial.datos")[1], "Acceso solo DPO", "3 años")] if lleno else
                [("[nombre]", "[ubicación]", "[cargo]", "[controles]", "[retención]")])
    d.validez("30/11/2028" if lleno else "[fecha]", cargo if lleno else "[cargo]",
              ["Porcentaje de documentos vencidos sobre el total de la lista maestra", "Tiempo medio de aprobación de una nueva versión",
               "Número de no conformidades de auditoría sobre información documentada"], nom if lleno else "[cargo]", meses=24)
    if lleno:
        d.p(NOTA, italic=True)
    d.pie(cod if lleno else "DIR.P<proceso>-NNN", ver if lleno else "x.yy", "Interno" if lleno else "[clasificación]")
    d.guardar(AQUI / ("documentos/DIR.PS5-002_Control_Informacion_Documentada_v2.00.docx" if lleno else "plantillas/Plantilla_Procedimiento_Control_Documentos.docx"))


# ----------------------------------------------------------------------------------- Modelo de cláusulas DPA
CLAUSULAS = [
    ("1", "Objeto y finalidad del encargo", "A.2.2.2, A.2.3.2", "El ENCARGADO trata los datos personales solo para prestar el servicio descrito en el Anexo 1 y siguiendo las instrucciones documentadas de la UNSA."),
    ("2", "Instrucciones y legalidad", "A.2.2.3, A.2.2.4", "El ENCARGADO informará de inmediato si una instrucción infringe la Ley N.° 29733 o su Reglamento."),
    ("3", "Confidencialidad del personal", "A.3.9", "Toda persona autorizada a tratar los datos firma un compromiso de confidencialidad."),
    ("4", "Medidas de seguridad", "A.3.10, A.3.13, A.3.18", "Cifrado en tránsito y en reposo, control de acceso por rol, registro de accesos y copias de respaldo probadas."),
    ("5", "Notificación de incidentes", "A.3.12, A.2.4.3", "El ENCARGADO notifica a la UNSA cualquier incidente que afecte datos personales en un plazo máximo de 24 horas, para que la UNSA cumpla el plazo de 48 horas ante la ANPD."),
    ("6", "Subencargados", "A.2.5.7, A.2.5.8, A.2.5.9", "No se contrata subencargados sin autorización previa y escrita; los cambios se comunican con 30 días de anticipación y la UNSA puede oponerse."),
    ("7", "Transferencias internacionales", "A.2.5.2, A.2.5.3", "Solo a los países del Anexo 2 y con garantías contractuales; se informa la ubicación de los centros de datos."),
    ("8", "Derechos de los titulares", "A.2.3.2", "El ENCARGADO asiste a la UNSA para atender solicitudes ARCO dentro de los plazos legales."),
    ("9", "Devolución y supresión", "A.2.4.4", "Al terminar el contrato, devuelve o suprime los datos en 30 días y entrega constancia de supresión."),
    ("10", "Auditoría", "A.2.2.5, A.3.11", "La UNSA puede auditar o solicitar evidencias de cumplimiento una vez al año o tras un incidente."),
]


def modelo_dpa(plantilla):
    cod, ver, fecha = "DIR.PS1-001-F01", "1.00", "2025-09-22"
    nom, cargo = nombre("jefe.abastecimiento")
    d = Doc(plantilla, "Modelo de cláusulas de encargo de tratamiento de datos personales (DPA)", "INTERNO", cod, ver, fecha, nom, historial(cod),
            aprobado_por(cod, ver))
    d.h1("1. Objetivo, alcance y usuarios")
    d.p("Cláusulas mínimas que debe incluir todo contrato u orden de servicio en que un proveedor trate datos personales por cuenta de la UNSA (DIR.PS1-001 v2.00). El agente G5 audita cada contrato contra estas cláusulas y los 26 controles de ISO/IEC 27701:2025; el DPO y la Oficina de Asesoría Jurídica aprueban en ese orden.")
    d.h1("2. Documentos de referencia")
    for r in ("ISO/IEC 27701:2025, controles A.1.2.7, A.2.2 a A.2.5 y A.3.10", "Ley N.° 29733 y D.S. N.° 016-2024-JUS (arts. de encargo de tratamiento)",
              "Directiva de contratación de proveedores que tratan datos personales (DIR.PS1-001)"):
        d.vineta(r)
    d.h1("3. Cláusulas mínimas")
    d.tabla(["N.°", "Cláusula", "Controles ISO/IEC 27701:2025", "Texto mínimo"], [(n, t, c, x) for n, t, c, x in CLAUSULAS])
    d.p("Los controles críticos (A.2.2.2, A.2.2.3, A.2.4.3, A.2.5.3, A.2.5.7, A.2.5.8, A.2.5.9, A.3.10, A.3.12) pesan 3 en el puntaje; si alguno no se cumple el dictamen es «No recomendable» hasta que el proveedor firme la enmienda.", italic=True)
    d.registros([("Contratos DPA y su vigencia (R-03)", "Gestitel: core_dpacontract", nombre("jefe.abastecimiento")[1], "Copia del contrato en el expediente", "Vigencia + 5 años"),
                 ("Evaluaciones y aprobaciones (R-04)", "Gestitel: core_dpaassessment / core_dpaapproval", nombre("oficial.datos")[1], "Aprobaciones inmutables (trigger)", "Vigencia + 5 años")])
    d.validez("22/09/2027", cargo, ["Porcentaje de contratos con todas las cláusulas críticas", "Contratos que iniciaron sin DPA aprobado"], nom, meses=24)
    d.p(NOTA, italic=True)
    d.pie(cod, ver, "Interno")
    d.guardar(AQUI / "documentos/DIR.PS1-001-F01_Modelo_Clausulas_DPA_v1.00.docx")


# ================================================================================================ XLSX
AZUL = PatternFill("solid", fgColor="1F3864")
BORDE = Border(*(Side(style="thin", color="999999"),) * 4)


def hoja(ruta, titulo, codigo, cabecera, filas, notas=()):
    wb = Workbook()
    ws = wb.active
    ws.title = codigo.replace(".", "_")[:31]
    ws["A1"] = f"{ORG} — PIMS"
    ws["A1"].font = Font(bold=True, size=12)
    ws["A2"] = f"{titulo}   ·   Formato {codigo}   ·   Clasificación: Interno"
    ws["A3"] = "Extracto de PostgreSQL (Gestitel, esquema demo) — datos sintéticos; el registro completo está en la BD."
    ws["A3"].font = Font(italic=True, color="666666")
    for j, c in enumerate(cabecera, start=1):
        cell = ws.cell(row=5, column=j, value=c)
        cell.font, cell.fill, cell.border = Font(bold=True, color="FFFFFF"), AZUL, BORDE
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    for i, f in enumerate(filas, start=6):
        for j, v in enumerate(f, start=1):
            cell = ws.cell(row=i, column=j, value=v)
            cell.border, cell.alignment = BORDE, Alignment(wrap_text=True, vertical="top")
    for j, c in enumerate(cabecera, start=1):
        ancho = max([len(str(c))] + [len(str(f[j - 1])) for f in filas])
        ws.column_dimensions[get_column_letter(j)].width = min(45, max(10, ancho * 0.9))
    for k, n in enumerate(notas, start=7 + len(filas)):
        ws.cell(row=k, column=1, value=n).font = Font(italic=True, color="666666")
    ws.freeze_panes = "A6"
    ruta.parent.mkdir(parents=True, exist_ok=True)
    wb.save(ruta)
    print("  ", ruta.relative_to(AQUI))


def mas_meses(f, m):
    return G.mas_meses(date.fromisoformat(f), m).isoformat()


def r01():
    filas = []
    for c in ("LIN.PS4-001", "DIR.PS5-002", "DIR.PS4-003", "RG.PS4-001"):
        d = doc_por_codigo(c)
        apr = [v for v in d["versiones"] if v[4] == "A"]
        ult = d["versiones"][-1]
        prox = mas_meses(apr[-1][1], d["revision"])
        filas.append((D.TIPOS[d["tipo"]], c, apr[-1][0], D.USUARIOS[d["responsable"]][1], apr[0][2], apr[0][1],
                      apr[-1][2] if len(apr) > 1 else "", apr[-1][1] if len(apr) > 1 else "", "", "",
                      d["nombre"], d["proceso"], D.SEDE_NOMBRE[d["sede"]], d["clasificacion"].capitalize(), prox,
                      "En revisión (v" + ult[0] + ")" if ult[4] == "R" else "Vigente", " ".join(nombre(d["responsable"])[0:1])))
    hoja(AQUI / "registros/R01_Lista_maestra.xlsx", "Lista maestra de documentos del PIMS", "DIR.PS5-002-F01",
         ["Tipo", "Código", "Versión", "Unidad de organización", "Documento de aprobación", "Fecha de aprobación",
          "Documento de modificación", "Fecha de modificación", "Documento de baja", "Fecha de derogación",
          "Nombre", "Proceso", "Sede", "Clasificación", "Próxima revisión", "Estado", "Responsable"], filas,
         ["Columnas 1-10: Anexo II de la Directiva N.° 008-2026-UM-OPPM/UNSA. Columnas 11-17: campos del PIMS (tabla g5_document_control).",
          "La situación (vencido / por vencer / al día) no se guarda: la calcula la vista v_g5_vigencia_documentos con la fecha actual."])


def r02():
    cambios = [("3. Procesos", "Se agregan grados y títulos, videovigilancia y atención de derechos ARCO", "3.00", "2025-10-27"),
               ("7. Rol frente a los datos", "La UNSA también actúa como encargada (MINEDU, SUNEDU): aplica controles A.2", "3.00", "2025-10-27"),
               ("3. Procesos / 5. Ubicaciones", "Procesos según Mapa de Procesos 2026; se incluye la filial El Pedregal", "3.10", "2026-05-18"),
               ("3. Procesos / 4. Unidades", "Se incluyen la Escuela de Posgrado y M3 Gestión de la Investigación (fondos institucionales)", "3.10", "2026-05-18"),
               ("9. Exclusiones", "Se retiran El Pedregal y la Escuela de Posgrado; queda solo la investigación con financiamiento externo", "3.10", "2026-05-18")]
    resp = nombre("oficial.datos")[0]
    hoja(AQUI / "registros/R02_Control_de_cambios.xlsx", "Hoja de control de cambios — LIN.PS4-001 Alcance del PIMS", "DIR.PS5-002-F02",
         ["Sección", "Descripción del cambio", "Versión", "Fecha", "Responsable"], [c + (resp,) for c in cambios],
         ["Formato de la hoja de control de cambios de la Directiva N.° 008-2026 (Sección / Descripción / Versión / Fecha / Responsable).",
          "El agente G5 genera el detalle palabra por palabra con la acción «comparar»."])


def r03():
    filas = []
    for c in ("C-2024-003", "C-2024-002", "C-2026-031", "C-2025-015"):
        ter, tit, tipo, firma, ini, fin, pre, auto, intl, paises, est = D.CONTRATOS[c]
        nom_t, ruc, pais, serv, rol, riesgo, ia, sede, proc, resp = D.TERCEROS[ter]
        filas.append((ter, nom_t, ruc or f"Extranjero ({pais})", serv, {"E": "Encargado", "R": "Responsable"}[rol], {"A": "Alto", "M": "Medio", "B": "Bajo"}[riesgo],
                      "Sí" if ia else "No", c, ini, fin, pre, ", ".join(paises) or "No", {"V": "Vigente", "B": "Borrador (renovación)", "T": "Terminado"}[est],
                      D.SEDE_NOMBRE[sede], nombre(resp)[1]))
    hoja(AQUI / "registros/R03_Terceros_contratos_DPA.xlsx", "Registro de terceros y contratos de encargo de tratamiento", "DIR.PS1-001-F02",
         ["Código tercero", "Razón social", "RUC", "Servicio", "Rol PIMS", "Riesgo PII", "Usa IA", "Contrato", "Inicio", "Fin",
          "Preaviso (días)", "Transferencia internacional", "Estado", "Sede", "Área responsable"], filas,
         ["Empresas ficticias (RUC de prueba 206000000xx). Tablas core_thirdparty, core_dpacontract y g5_contract_control."])


def r04():
    filas = []
    for ecod, ccod, fecha, aprob in [e for e in D.EVALUACIONES if e[0] in ("G5-2024-0005", "G5-2025-0011", "G5-2026-0002", "G5-2026-0005")]:
        ter = D.CONTRATOS[ccod][0]
        _, _, punt, banda, ver, _, _ = G.evaluar(ecod, int(fecha[:4]), D.TERCEROS[ter][5], aprob)
        filas.append((ecod, ccod, D.TERCEROS[ter][0], fecha, punt, {"B": "Bajo", "M": "Medio", "A": "Alto"}[banda],
                      {"R": "Recomendable", "C": "Recomendable con condiciones", "N": "No recomendable"}[ver],
                      {"A": "Aprobado", "R": "Rechazado", "L": "Aprobado", "D": "Pendiente"}[aprob],
                      {"A": "Aprobado", "L": "Pendiente", "R": "—", "D": "—"}[aprob],
                      {"A": "Aprobado (DPO y Legal)", "L": "Pendiente de Legal", "D": "Pendiente del DPO", "R": "Rechazado por el DPO"}[aprob]))
    hoja(AQUI / "registros/R04_Evaluaciones_aprobaciones_DPA.xlsx", "Registro de evaluaciones de contratos DPA y aprobaciones", "DIR.PS1-001-F03",
         ["Evaluación", "Contrato", "Tercero", "Fecha", "Puntaje", "Riesgo", "Dictamen", "Decisión DPO", "Decisión Legal", "Estado"], filas,
         ["Puntaje: 26 controles ISO/IEC 27701:2025 (críticos peso 3), −5 por alerta alta; ≥80 Bajo, 50-79 Medio, <50 Alto (criterios_semaforo.md).",
          "Legal solo decide después del DPO y las decisiones no se pueden modificar (triggers de la extensión del Agente 7)."])


def r05():
    m = json.loads((AQUI / "muestras" / "citaciones.json").read_text(encoding="utf-8"))
    por_estado = {}
    for r in m["responsables"]:
        por_estado.setdefault(r["estado"], r)
    filas = [(r["cargo"], r["correo"], {"no_hizo_nada": "No hizo nada", "a_medias": "A medias", "por_vencer": "Por vencer", "cumplio": "Cumplió"}[r["estado"]],
              ", ".join(p["codigo"] for p in r["pendientes"]) or "—", r["cita"]["fecha"], r["cita"]["hora"], r["cita"]["modalidad"], r["plazo"] or "—", r["accion"])
             for r in por_estado.values()]
    hoja(AQUI / "registros/R05_Citaciones.xlsx", f"Registro de citaciones por vencimiento — corte {m['fecha_corte']}", "DIR.PS5-002-F03",
         ["Responsable (cargo)", "Usuario", "Estado", "Pendientes", "Fecha", "Hora", "Modalidad", "Plazo", "Acción"], filas,
         [f"Un responsable por estado. Resumen del día: {m['resumen']}. Salida real de la acción «citaciones» del agente G5; no se envían correos."])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plantilla", required=True, help="Plantilla_en_blanco.docx del curso")
    a = ap.parse_args()
    print("plantillas/ y documentos/")
    for lleno in (False, True):
        alcance(a.plantilla, lleno)
        procedimiento(a.plantilla, lleno)
    modelo_dpa(a.plantilla)
    print("registros/")
    r01(); r02(); r03(); r04()
    if (AQUI / "muestras" / "citaciones.json").exists():
        r05()


if __name__ == "__main__":
    main()
