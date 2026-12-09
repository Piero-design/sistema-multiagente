"""Genera los entregables «Para muestra un botón» del G4 desde el PostgreSQL compartido (datos sintéticos).

Documentos (1 ejemplar lleno por tipo, formato de las plantillas del docente: portada, control del documento,
historial de modificaciones, secciones numeradas, validez y gestión) y registros (cabecera + 3 filas).
Uso: G4_DB_HOST=... G4_DB_PASSWORD=... python docs/entregables/grupo4/generar_entregables.py
"""
from datetime import date
from pathlib import Path
import os
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Cm
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "agents/Agente_evidencia_auditoria-Grupo4"))
import audits_actions as g4  # noqa: E402

ORG = "Universidad Nacional de San Agustín de Arequipa (UNSA) · datos sintéticos"
CORTE = date(2026, 12, 8)
FECHA_CITA = date(2026, 12, 10)
OUT_DOC, OUT_REG = HERE / "documentos", HERE / "registros"
NAVY = RGBColor(0x1F, 0x3A, 0x5F)


# ---------------------------------------------------------------- Word helpers
def shade(cell, color):
    tc = cell._tc.get_or_add_tcPr()
    s = OxmlElement("w:shd")
    s.set(qn("w:val"), "clear")
    s.set(qn("w:color"), "auto")
    s.set(qn("w:fill"), color)
    tc.append(s)


def table(doc, head, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(head))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(head):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(str(h))
        r.bold = True
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        shade(c, "1F3A5F")
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            cells[i].paragraphs[0].add_run("" if v is None else str(v)).font.size = Pt(9)
    if widths:
        t.autofit = False
        for i, gc in enumerate(t._tbl.tblGrid.findall(qn("w:gridCol"))):
            gc.set(qn("w:w"), str(int(widths[i] * 567)))
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    doc.add_paragraph()
    return t


def new_doc(code, title, version, fecha, autor, aprobador, norma_ref):
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = "Arial"
    st.font.size = Pt(11)
    for lvl, size in (("Heading 1", 14), ("Heading 2", 12)):
        hs = doc.styles[lvl]
        hs.font.name = "Arial"
        hs.font.size = Pt(size)
        hs.font.color.rgb = NAVY
        rf = hs.element.rPr.rFonts
        for k in ("w:ascii", "w:hAnsi", "w:cs"):
            rf.set(qn(k), "Arial")
        for k in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme"):
            rf.attrib.pop(qn(k), None)
    sec = doc.sections[0]
    sec.page_height, sec.page_width = Cm(29.7), Cm(21)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, side, Cm(2.2))
    hdr = sec.header.add_table(rows=1, cols=2, width=Cm(16.6))
    hdr.rows[0].cells[0].text = "UNSA · Sistema de Gestión de Privacidad (PIMS)"
    hdr.rows[0].cells[1].text = "Uso interno · DEMO SINTÉTICA"
    hdr.rows[0].cells[1].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for c in hdr.rows[0].cells:
        for r in c.paragraphs[0].runs:
            r.font.size = Pt(8)
    sec.footer.paragraphs[0].text = f"{code} · v{version} · Documento de muestra generado desde el PostgreSQL compartido del Grupo B"
    sec.footer.paragraphs[0].runs[0].font.size = Pt(8)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("[logo UNSA]").italic = True
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run(ORG).font.size = Pt(11)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(title.upper())
    r.bold, r.font.size, r.font.color.rgb = True, Pt(18), NAVY
    table(doc, ["Control del documento", ""], [
        ("Código:", code), ("Versión:", version), ("Fecha de la versión:", fecha),
        ("Creado por:", autor), ("Aprobado por:", aprobador), ("Nivel de confidencialidad:", "Uso interno"),
        ("Referencia normativa:", norma_ref)], [5, 11.6])
    doc.add_heading("Historial de modificaciones", 2)
    table(doc, ["Fecha", "Versión", "Creado por", "Descripción de la modificación"],
          [(fecha, version, autor, "Ejemplar lleno de muestra (datos sintéticos UNSA)")], [3, 2, 4.5, 7.1])
    return doc


def closing(doc, n, owner):
    doc.add_heading(f"{n}. Validez y gestión de documentos", 1)
    doc.add_paragraph(f"Este documento es válido desde la fecha de su aprobación. El propietario es {owner}, que lo "
                      "revisa al menos una vez al año o cuando cambie el programa de auditoría. Las versiones anteriores "
                      "se conservan según el procedimiento de control de la información documentada (ISO/IEC 27701:2025 7.5.3).")


def bullets(doc, items):
    for it in items:
        doc.add_paragraph(it, style="List Bullet")


# ---------------------------------------------------------------- data
def load():
    with g4.connection() as conn:
        progs = {p["code"]: p for p in conn.execute("SELECT * FROM demo.g4_audit_program").fetchall()}
        audits = {a["audit_code"]: a for a in conn.execute(
            """SELECT a.*, ac.sede, ac.tipo, ac.norma_edicion, ac.plan_version, ac.plan_ref, ac.informe_ref,
                      ac.conclusion, pg.code AS programa FROM demo.core_audit a
               JOIN demo.g4_audit_context ac ON ac.audit_id=a.id LEFT JOIN demo.g4_audit_program pg ON pg.id=ac.program_id
               ORDER BY a.start_date""").fetchall()}
        checklist = conn.execute(
            """SELECT a.audit_code, c.* FROM demo.core_auditchecklistitem c JOIN demo.core_audit a ON a.id=c.audit_id
               ORDER BY a.start_date, c.position""").fetchall()
        hist = conn.execute(
            """SELECT h.*, p.action_plan FROM demo.g4_action_history h JOIN demo.core_auditactionplan p ON p.id=h.action_id
               ORDER BY h.action_id, h.created_at""").fetchall()
        rows = g4.rows_for(conn, g4.Filters(corte=CORTE))
    return progs, audits, checklist, hist, rows


def build_docs(progs, audits, checklist, rows):
    OUT_DOC.mkdir(exist_ok=True)
    resp = g4.by_responsible(rows)
    # 1. Programa de auditoría
    p = progs["PAI-PIMS-2026"]
    d = new_doc("G4-DOC-01", "Programa de auditoría interna del PIMS 2026", p["version"], str(p["aprobado_en"]),
                p["responsable"], p["aprobado_por"], "ISO 19011:2018 5.2–5.7 · ISO/IEC 27701:2025 9.2")
    d.add_heading("1. Objetivo, alcance y usuarios", 1)
    d.add_paragraph(p["objetivo"] + " Alcance: sede central y filiales de Camaná, Mollendo y El Pedregal. "
                    "Usuarios: equipo auditor interno, Oficina de Protección de Datos Personales y dueños de procesos.")
    d.add_heading("2. Documentos de referencia", 1)
    bullets(d, ["ISO/IEC 27701:2025, cláusula 9.2", "ISO 19011:2018, cláusula 5", "Ley 29733 y D.S. 016-2024-JUS",
                "Informes de auditoría 2024 y 2025 (PAI-PIMS-2024, PAI-PIMS-2025)"])
    d.add_heading("3. Criterios, riesgos y oportunidades del programa (ISO 19011 5.3)", 1)
    d.add_paragraph("Criterios: " + p["criterios"] + ".")
    d.add_paragraph("Riesgos identificados: " + p["riesgos"] + ".")
    d.add_heading("4. Calendario de auditorías (ISO 19011 5.4)", 1)
    table(d, ["Código", "Sede", "Tipo", "Fechas", "Auditor líder", "Áreas"],
          [(a["audit_code"], a["sede"], a["tipo"], f"{a['start_date']} → {a['end_date']}", a["lead_auditor"], a["involved_areas"])
           for a in audits.values() if a["programa"] == "PAI-PIMS-2026"], [3.2, 2, 2, 3.4, 2.8, 3.2])
    d.add_heading("5. Seguimiento y revisión del programa (ISO 19011 5.6–5.7)", 1)
    d.add_paragraph("El agente G4 consulta el PostgreSQL compartido para medir el avance del programa y de las acciones "
                    "correctivas acumuladas desde 2024. La auditoría de seguimiento de septiembre verifica la eficacia de "
                    "las acciones (ISO 19011 6.7). Los resultados alimentan la revisión por la dirección (ISO/IEC 27701:2025 9.3).")
    closing(d, 6, p["responsable"])
    d.save(OUT_DOC / "G4-DOC-01_Programa_auditoria_2026.docx")

    # 2. Plan de auditoría (Camaná 2026)
    a = audits["AUD-2026-CAM-01"]
    d = new_doc("G4-DOC-02", f"Plan de auditoría {a['audit_code']}", a["plan_version"], str(a["start_date"]),
                a["lead_auditor"], "Oficina de Gestión de Calidad", "ISO 19011:2018 6.3.2 · ISO/IEC 27701:2025")
    d.add_heading("1. Objetivo, alcance y criterios", 1)
    d.add_paragraph(f"Objetivo: {a['objective']}. Alcance: {a['scope']} (sede {a['sede']}). Criterios: {a['norma_edicion']}, "
                    "Ley 29733 y D.S. 016-2024-JUS. Equipo auditor: " + a["audit_team"] + ".")
    d.add_heading("2. Agenda", 1)
    table(d, ["Fecha", "Actividad", "Participantes"], [
        (str(a["start_date"]), "Reunión de apertura y confirmación de la muestra", "Coordinación de filial, equipo auditor"),
        ("2026-04-07 a 2026-04-09", "Revisión de evidencias y entrevistas", "Coordinación, Soporte TI, mesa de partes"),
        (str(a["end_date"]), "Reunión de cierre y comunicación de hallazgos", "Coordinación de filial, ODP")], [4, 7.6, 5])
    d.add_heading("3. Lista de verificación (criterios del plan)", 1)
    table(d, ["N.º", "Requisito", "Proceso / tema", "Evidencia a solicitar"],
          [(c["position"], c["source_requirement_code"], c["process"], c["textual_evidence"])
           for c in checklist if c["audit_code"] == a["audit_code"]], [1.2, 2.6, 6, 6.8])
    d.add_heading("4. Recursos y confidencialidad", 1)
    d.add_paragraph("El equipo auditor solo revisa muestras anonimizadas cuando contienen datos sensibles. Las evidencias se "
                    "registran con su hash SHA-256 en el agente G4 para asegurar su trazabilidad.")
    closing(d, 5, "Oficina de Gestión de Calidad")
    d.save(OUT_DOC / "G4-DOC-02_Plan_auditoria_AUD-2026-CAM-01.docx")

    # 3. Informe de auditoría (Camaná 2026)
    f = {}
    for r in rows:
        if r["audit_code"] == a["audit_code"]:
            f.setdefault(r["finding_id"], r)
    d = new_doc("G4-DOC-03", f"Informe de auditoría {a['audit_code']}", "1.0", str(a["end_date"]), a["lead_auditor"],
                "Oficina de Gestión de Calidad", "ISO 19011:2018 6.4.7, 6.4.8 y 6.5")
    d.add_heading("1. Datos de la auditoría", 1)
    d.add_paragraph(f"{a['name']}, del {a['start_date']} al {a['end_date']}. Programa {a['programa']}. "
                    f"Criterios: {a['norma_edicion']}. Equipo: {a['audit_team']}.")
    d.add_heading("2. Hallazgos (ISO 19011 6.4.7)", 1)
    table(d, ["ID", "Requisito", "Severidad", "Descripción", "Evidencia", "Causa raíz"],
          [(x["finding_id"], f"{x['norma']} {x['requisito']}", x["severidad"], x["description"], x["evidence"], x["causa_raiz"])
           for x in f.values()], [1.1, 2.8, 1.8, 4.6, 3, 3.3])
    d.add_heading("3. Acciones correctivas acordadas", 1)
    table(d, ["Acción", "Responsable", "Vence", "Avance al corte"],
          [(f"#{r['action_id']} {r['action_plan']}", r["responsable_nombre"], r["due_date"], f"{r['progress']} %")
           for r in rows if r["audit_code"] == a["audit_code"] and r["action_id"]], [7, 4, 2.6, 3])
    d.add_heading("4. Conclusión (ISO 19011 6.4.8)", 1)
    d.add_paragraph(a["conclusion"] + " Se recomienda escalar al Vicerrectorado Académico por la reincidencia desde 2024.")
    closing(d, 5, "Oficina de Gestión de Calidad")
    d.save(OUT_DOC / "G4-DOC-03_Informe_auditoria_AUD-2026-CAM-01.docx")

    # 4. Informe de seguimiento de acciones correctivas (septiembre 2026)
    s = audits["AUD-2026-CEN-02"]
    d = new_doc("G4-DOC-04", "Informe de seguimiento de acciones correctivas", "1.0", str(s["end_date"]), s["lead_auditor"],
                "Oficina de Gestión de Calidad", "ISO 19011:2018 6.7 · ISO/IEC 27701:2025 10.2")
    d.add_heading("1. Objetivo", 1)
    d.add_paragraph("Verificar el estado y la eficacia de las acciones correctivas abiertas desde 2024 en todas las sedes, "
                    f"con corte al {CORTE.isoformat()}.")
    d.add_heading("2. Estado por responsable", 1)
    table(d, ["Responsable", "Sin avance", "A medias", "Cumplió", "Atrasadas", "Reincide en", "Citación"],
          [(f"{x['codigo']} {x['nombre']}", x["no_hizo_nada"], x["a_medias"], x["cumplio"], x["atrasadas"],
            "; ".join(x["reincide_en"]) or "—", x["estado_citacion"]) for x in resp], [4, 1.6, 1.6, 1.6, 1.7, 4, 2.1])
    d.add_heading("3. Decisiones", 1)
    bullets(d, ["Citar a cada responsable a una hora según su estado: escalado 08:00 con copia a la jefatura, sin avance "
                "09:00, a medias 11:00, cumplió 15:00 (verificación de eficacia).",
                "Las acciones con 100 % declarado se cierran solo después de verificar su eficacia.",
                s["conclusion"]])
    closing(d, 4, "Oficina de Gestión de Calidad")
    d.save(OUT_DOC / "G4-DOC-04_Informe_seguimiento_acciones.docx")

    # 5. Citación (escalada) — mismo texto que genera el agente
    z = next(x for x in resp if x["codigo"] == "R06")
    mine = [r for r in rows if r["responsable_codigo"] == "R06" and r["action_id"]]
    at = g4.datetime.combine(FECHA_CITA, g4.time(g4.HORA[z["estado_citacion"]]), g4.LIMA)
    subject, body = g4.compose(z, mine, at)
    d = new_doc("G4-DOC-05", "Citación de seguimiento de acciones correctivas", "1.0", CORTE.isoformat(),
                "Equipo auditor PIMS · Grupo 4", "Oficina de Gestión de Calidad", "ISO 19011:2018 6.7")
    table(d, ["Campo", "Valor"], [("Para", mine[0]["email"]), ("Copia", mine[0]["jefe_email"]), ("Asunto", subject),
                                  ("Estado", z["estado_citacion"]), ("Fecha y hora", at.strftime("%d/%m/%Y %H:%M") + " (Lima)")], [4, 12.6])
    for line in body.split("\n"):
        d.add_paragraph(line)
    d.save(OUT_DOC / "G4-DOC-05_Citacion_escalada_R06.docx")


def build_registers(audits, checklist, hist, rows):
    OUT_REG.mkdir(exist_ok=True)
    wb = Workbook()
    wb.remove(wb.active)
    thin = Side(style="thin", color="999999")
    head_fill = PatternFill("solid", fgColor="1F3A5F")

    def sheet(code, title, ref, head, data):
        ws = wb.create_sheet(code)
        ws["A1"], ws["A2"], ws["A3"], ws["A4"] = (f"UNSA · PIMS · {title}", f"Código: {code} · Versión 1.0 · Uso interno",
                                                  f"Referencia: {ref}", "Muestra: 3 filas; el volumen completo está en PostgreSQL (esquema demo).")
        ws["A1"].font = Font(bold=True, size=13, color="1F3A5F")
        for i, h in enumerate(head, 1):
            c = ws.cell(row=6, column=i, value=h)
            c.font, c.fill = Font(bold=True, color="FFFFFF"), head_fill
            c.alignment = Alignment(wrap_text=True, vertical="center")
            c.border = Border(top=thin, bottom=thin, left=thin, right=thin)
            ws.column_dimensions[c.column_letter].width = max(14, min(48, len(h) + 10))
        for r, row in enumerate(data[:3], 7):
            for i, v in enumerate(row, 1):
                c = ws.cell(row=r, column=i, value=None if v is None else str(v))
                c.alignment = Alignment(wrap_text=True, vertical="top")
                c.border = Border(top=thin, bottom=thin, left=thin, right=thin)
        ws.freeze_panes = "A7"

    aud = list(audits.values())
    sheet("G4-REG-01", "Registro de auditorías", "ISO 19011:2018 5.5 · demo.core_audit",
          ["Código", "Programa", "Sede", "Tipo", "Inicio", "Fin", "Auditor líder", "Norma", "Conclusión"],
          [(a["audit_code"], a["programa"], a["sede"], a["tipo"], a["start_date"], a["end_date"], a["lead_auditor"],
            a["norma_edicion"], a["conclusion"]) for a in (aud[0], aud[5], aud[10])])
    sheet("G4-REG-02", "Lista de verificación de auditoría", "ISO 19011:2018 6.3.2 · demo.core_auditchecklistitem",
          ["Auditoría", "N.º", "Requisito", "Norma", "Proceso / tema", "Criterio a verificar", "Evidencia a solicitar"],
          [(c["audit_code"], c["position"], c["source_requirement_code"], c["standard"], c["process"], c["requirement"],
            c["textual_evidence"]) for c in checklist if c["audit_code"] == "AUD-2026-CAM-01"])
    seen, nc = set(), []
    for r in rows:
        if r["finding_id"] not in seen and r["tema"] == "Registro del consentimiento" and r["sede"] == "Camaná":
            seen.add(r["finding_id"])
            nc.append(r)
    sheet("G4-REG-03", "Registro de no conformidades", "ISO/IEC 27701:2025 10.2 · ISO 19011 6.4.7 · demo.core_auditfinding",
          ["ID", "Auditoría", "Sede", "Norma", "Requisito", "Severidad", "Descripción", "Evidencia", "Causa raíz"],
          [(r["finding_id"], r["audit_code"], r["sede"], r["norma"], r["requisito"], r["severidad"], r["description"],
            r["evidence"], r["causa_raiz"]) for r in nc])
    pick = []
    for state in ("no_hizo_nada", "a_medias", "cumplio"):
        pick.append(next(r for r in rows if r["action_id"] and r["estado_avance"] == state and r["anio"] == 2026))
    sheet("G4-REG-04", "Registro de acciones correctivas y seguimiento", "ISO/IEC 27701:2025 10.2 · ISO 19011 6.7 · demo.core_auditactionplan",
          ["ID", "NC", "Acción", "Responsable", "Vence", f"Avance al {CORTE}", "Estado", "Atrasada", "Reincide"],
          [(r["action_id"], r["finding_id"], r["action_plan"], r["responsable_nombre"], r["due_date"], f"{r['progress']} %",
            r["estado_avance"], "Sí" if r["atrasada"] else "No", "Sí" if r["reincidente"] else "No") for r in pick])
    aid = next(h["action_id"] for h in hist if sum(x["action_id"] == h["action_id"] for x in hist) >= 2)
    sheet("G4-REG-05", "Historial de avance de acciones", "ISO 19011:2018 6.7 · demo.g4_action_history",
          ["Acción", "Descripción", "Fecha", "Avance", "Sustento", "Registrado por"],
          [(h["action_id"], h["action_plan"], h["created_at"].date(), f"{h['progress']} %", h["evidence"], h["actor"])
           for h in hist if h["action_id"] == aid] + [(h["action_id"], h["action_plan"], h["created_at"].date(),
            f"{h['progress']} %", h["evidence"], h["actor"]) for h in hist if h["action_id"] != aid][:1])
    resp = g4.by_responsible(rows)
    cit = []
    for state in ("escalado", "a_medias", "cumplio"):
        x = next(r for r in resp if r["estado_citacion"] == state)
        mine = [r for r in rows if r["responsable_codigo"] == x["codigo"] and r["action_id"]]
        cit.append((x["codigo"], x["nombre"], mine[0]["email"], mine[0]["jefe_email"] if state == "escalado" else "—",
                    state, f"{FECHA_CITA} {g4.HORA[state]:02d}:00", len(mine), "borrador → enviado (Mailpit)"))
    sheet("G4-REG-06", "Registro de citaciones", "ISO 19011:2018 6.7 · demo.g4_notice",
          ["Responsable", "Nombre", "Correo", "Copia a jefatura", "Estado", "Fecha y hora (Lima)", "Acciones", "Envío"], cit)
    wb.save(OUT_REG / "G4_Registros_muestra.xlsx")


if __name__ == "__main__":
    progs, audits, checklist, hist, rows = load()
    build_docs(progs, audits, checklist, rows)
    build_registers(audits, checklist, hist, rows)
    print("Entregables generados en", HERE)
