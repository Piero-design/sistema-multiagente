"""Datos sintéticos del Grupo 5 (Gestión Documental + Terceros/DPA) para la UNSA, 2019-2026.

Fuente única: de aquí salen los seeds SQL (generar_seeds.py) y las muestras de los entregables
(docs/entregables/grupo5/generar_entregables.py), así las filas del entregable son un extracto de la BD.

Reglas que siguen los datos (ver docs/entregables/grupo5/00_definiciones.md):
  * Códigos: Directiva N.° 008-2026-UM-OPPM/UNSA (DIR.PE2-001) §8.2.3 -> TIPO.P<proceso>-NNN, con los
    procesos del Mapa de Procesos (RCU N.° 0103-2026). Formatos: código del documento padre + -F01.
  * Revisión: §7.6 de esa directiva (máximo 2 años); Política y Alcance del PIMS cada 12 meses.
  * Responsables: solo cargos (usuarios g5.<clave>, sin nombres de personas). Empresas, números de resolución
    sintéticos y correos son FICTICIOS (dominio reservado .example).
    Los documentos marcados con `fuente` existen de verdad y están en documentos-proyecto/unsa-documentos/.
"""
from datetime import date

FECHA_CORTE = date(2026, 12, 8)          # fecha en que se generaron los datos (los estados se calculan en la consulta)

SEDES = ("Institucional", "Central", "Camaná", "Mollendo", "El Pedregal")
# Etiquetas comunes del Grupo B (las mismas de G2, G4 y G6 en core_asset.location): Central | Camaná | Mollendo |
# El Pedregal. "Institucional" = el documento o contrato aplica en todas las sedes.
SEDE_NOMBRE = {"Institucional": "Todas las sedes", "Central": "Sede central (Arequipa)", "Camaná": "Filial Camaná",
               "Mollendo": "Filial Mollendo", "El Pedregal": "Filial El Pedregal"}
SEDE_CODIGO = {"Central": "CEN", "Camaná": "CAM", "Mollendo": "MOL", "El Pedregal": "PED"}   # códigos del G6

# Procesos nivel 0 (RCU N.° 0103-2026)
PROCESOS = {
    "E1": "Gestión Estratégica", "E2": "Gestión de la Modernización", "E3": "Gestión de la Calidad",
    "E5": "Cooperación y Relaciones Interinstitucionales", "M1": "Gestión de la Formación Profesional",
    "M2": "Gestión del Bienestar Universitario", "M3": "Gestión de la Investigación",
    "S1": "Gestión del Abastecimiento", "S2": "Administración Financiera", "S3": "Gestión de Recursos Humanos",
    "S4": "Gestión de Tecnologías de la Información", "S5": "Atención al Ciudadano y Gestión Documental",
}
# Tipos de documento normativo (Directiva 008-2026 §4 y §8.2.3) + tipos de gestión que usa el PIMS
TIPOS = {"DIR": "Directiva", "GT": "Guía técnica", "INS": "Instructivo", "LIN": "Lineamiento", "MN": "Manual",
         "PT": "Protocolo", "RG": "Reglamento", "POL": "Política", "PLN": "Plan", "FOR": "Formato"}
# Catálogo DOCUMENT_CATEGORY que ya trae el script del profesor (PO, PR, IN, FO, RE)
CATEGORIA = {"POL": "PO", "DIR": "PR", "RG": "PR", "LIN": "PR", "MN": "PR", "PT": "PR", "GT": "PR", "PLN": "PR",
             "INS": "IN", "FOR": "FO"}

# ---------------------------------------------------------------------------------------------- personas
# clave: (cargo, unidad de organización, sede). Solo CARGOS, nunca nombres de personas (los documentos oficiales del
# repo traen nombres reales: no se copian). En la BD el usuario es "g5.<clave>" (prefijo del grupo, para no chocar con
# los usuarios de otros grupos), inactivo y sin contraseña utilizable: sirve para la trazabilidad, no para entrar.
USUARIOS = {
    "agente": ("Agente de Gestión Documental y Terceros (G5)", "Sistema", "Institucional"),
    "oficial.datos": ("Oficial de Datos Personales (DPO)", "Comité de Gobierno y Transformación Digital", "Central"),
    "oficial.seguridad": ("Oficial de Seguridad y Confianza Digital", "Oficina de Tecnologías de la Información", "Central"),
    "jefe.oti": ("Jefe de la OTI y Líder de Gobierno y Transformación Digital", "Oficina de Tecnologías de la Información", "Central"),
    "coord.gtd": ("Coordinadora del Comité de Gobierno y Transformación Digital", "Comité de Gobierno y Transformación Digital", "Central"),
    "oficial.ia": ("Oficial de Inteligencia Artificial", "Oficina de Tecnologías de la Información", "Central"),
    "jefe.um": ("Jefe de la Unidad de Modernización", "Oficina de Planeamiento, Presupuesto y Modernización", "Central"),
    "jefe.oppm": ("Jefa de la Oficina de Planeamiento, Presupuesto y Modernización", "Oficina de Planeamiento, Presupuesto y Modernización", "Central"),
    "jefe.oaj": ("Jefe de la Oficina de Asesoría Jurídica (Legal)", "Oficina de Asesoría Jurídica", "Central"),
    "secretaria.general": ("Secretaria General", "Secretaría General", "Central"),
    "jefe.utdau": ("Jefe de la Unidad de Trámite Documentario y Atención al Usuario", "Secretaría General", "Central"),
    "jefe.archivo": ("Jefa del Archivo Central", "Secretaría General", "Central"),
    "jefe.abastecimiento": ("Jefe de la Unidad de Abastecimiento", "Dirección General de Administración", "Central"),
    "jefe.rrhh": ("Jefa de la Subdirección de Recursos Humanos", "Dirección General de Administración", "Central"),
    "jefe.servicios": ("Jefe de la Unidad de Servicios Generales", "Dirección General de Administración", "Central"),
    "dir.admision": ("Director Universitario de Admisión", "Dirección Universitaria de Admisión", "Central"),
    "dir.academico": ("Directora Universitaria de Formación Académica", "Vicerrectorado Académico", "Central"),
    "dir.bienestar": ("Director de Bienestar Universitario", "Dirección de Bienestar Universitario", "Central"),
    "coord.camana": ("Coordinador de la Filial Camaná", "Filial Camaná", "Camaná"),
    "coord.mollendo": ("Coordinadora de la Filial Mollendo", "Filial Mollendo", "Mollendo"),
    "coord.pedregal": ("Coordinador de la Filial El Pedregal", "Filial El Pedregal", "El Pedregal"),
}
DOMINIO_CORREO = "unsa.example"          # reservado (RFC 2606): ningún correo sale a una persona real


PREFIJO = "g5."


def usuario(clave):
    """Nombre de usuario en demo.auth_user (los demás grupos usan g1., g3_demo, seed_g8...: el prefijo evita choques)."""
    return PREFIJO + clave


def correo(clave):
    return f"{usuario(clave)}@{DOMINIO_CORREO}"


def cargo(clave):
    return USUARIOS[clave][0]


# ---------------------------------------------------------------------------------------------- documentos
# Cada versión: (versión, fecha, documento de aprobación, resumen del cambio, estado)
#   estado: "A" aprobada (vigente o histórica) · "R" en revisión (borrador cargado, aún sin aprobar)
# revision: meses entre revisiones (None = fecha fija en `proxima`, p. ej. planes con periodo propio)
def doc(codigo, nombre, tipo, proceso, responsable, versiones, revision=24, sede="Institucional", iso=(),
        clasificacion="INTERNO", fuente=None, padre=None, obsoleto=False, proxima=None):
    return dict(codigo=codigo, nombre=nombre, tipo=tipo, proceso=proceso, responsable=responsable,
                versiones=versiones, revision=revision, sede=sede, iso=list(iso), clasificacion=clasificacion,
                fuente=fuente, padre=padre, obsoleto=obsoleto, proxima=proxima)


DOCUMENTOS = [
    # ---- núcleo del PIMS (responsable: DPO) ------------------------------------------------- al día
    doc("LIN.PS4-001", "Alcance del Sistema de Gestión de Privacidad (PIMS) de la UNSA", "LIN", "S4", "oficial.datos", [
        ("1.00", "2019-12-16", "RR N.° 1874-2019", "Versión inicial: alcance limitado a admisión, matrícula y registro académico de la sede central (ISO/IEC 27701:2019).", "A"),
        ("2.00", "2022-08-22", "RR N.° 0912-2022", "Incorpora educación virtual, pagos en línea, bienestar y planillas; filiales Camaná y Mollendo; nueva OTI (ROF 2022); servicios en nube.", "A"),
        ("3.00", "2025-10-27", "RCU N.° 0688-2025", "Adecuación a ISO/IEC 27701:2025 y al D.S. N.° 016-2024-JUS; Oficial de Datos Personales (RR 0987-2025); rol de encargado; terceros con DPA obligatorio.", "A"),
        ("3.10", "2026-05-18", "RCU N.° 0331-2026", "Ajuste al Mapa de Procesos 2026 (RCU 0103-2026); incluye la filial El Pedregal, la Escuela de Posgrado, M3 Gestión de la Investigación (fondos institucionales) y el uso de IA con datos personales.", "A"),
    ], revision=12, iso=("4.3",), clasificacion="PUBLICO"),
    doc("POL.PS4-001", "Política de Protección de Datos Personales de la UNSA", "POL", "S4", "oficial.datos", [
        ("1.00", "2020-03-09", "RCU N.° 0154-2020", "Primera política de protección de datos personales (Ley 29733 y D.S. 003-2013-JUS).", "A"),
        ("2.00", "2023-02-13", "RCU N.° 0098-2023", "Agrega tratamiento en entornos virtuales, transferencias internacionales a proveedores en nube y canal ARCO digital.", "A"),
        ("2.10", "2026-03-16", "RCU N.° 0187-2026", "Adecuación al D.S. N.° 016-2024-JUS (notificación de incidentes en 48 h) y a ISO/IEC 27701:2025 §5.2.", "A"),
    ], revision=12, iso=("5.2", "A.1.2.2"), clasificacion="PUBLICO"),
    doc("DIR.PS4-002", "Directiva de atención de solicitudes de derechos ARCO", "DIR", "S4", "oficial.datos", [
        ("1.00", "2021-07-12", "RCU N.° 0402-2021", "Procedimiento inicial de atención de derechos de acceso, rectificación, cancelación y oposición.", "A"),
        ("2.00", "2025-07-21", "RCU N.° 0512-2025", "Plazos del art. 69 del nuevo reglamento y atención por mesa de partes digital.", "A"),
    ], iso=("A.1.3.2", "A.1.3.9")),
    doc("DIR.PS4-002-F01", "Formulario de solicitud de derechos ARCO", "FOR", "S4", "oficial.datos", [
        ("1.00", "2025-07-21", "RCU N.° 0512-2025", "Formato anexo a la DIR.PS4-002 v2.00.", "A"),
    ], padre="DIR.PS4-002", iso=("A.1.3.9",), clasificacion="PUBLICO"),
    # ---- gestión documental y modernización (al día) ---------------------------------------
    doc("DIR.PE2-001", "Directiva Documento Normativo Institucional", "DIR", "E2", "jefe.um", [
        ("1.00", "2026-11-18", "RCU N.° 0592-2026", "Aprobación: estructura, codificación, revisión (máx. 2 años) y difusión de documentos normativos.", "A"),
    ], iso=("7.5.2", "7.5.3"), clasificacion="PUBLICO", fuente="UNSA_B_RCU-0592-2026_Directiva-008-2026-Documento-Normativo-Institucional.pdf"),
    doc("DIR.PS5-002", "Procedimiento de control de la información documentada del PIMS", "DIR", "S5", "jefe.um", [
        ("1.00", "2024-08-19", "RCU N.° 0577-2024", "Control de documentos y registros del PIMS: aprobación, versiones, retención.", "A"),
        ("2.00", "2026-11-30", "RCU N.° 0619-2026", "Alineado con la DIR.PE2-001: codificación TIPO.P<proceso>-NNN, revisión máxima de 2 años y registro Anexo II.", "A"),
    ], iso=("7.5.2", "7.5.3")),
    doc("DIR.PS5-002-F01", "Lista maestra de documentos del PIMS", "FOR", "S5", "jefe.um", [
        ("1.00", "2026-11-30", "RCU N.° 0619-2026", "Formato anexo (estructura del Anexo II de la DIR.PE2-001 más campos del PIMS).", "A"),
    ], padre="DIR.PS5-002", iso=("7.5.3",)),
    doc("LIN.PE2-002", "Mapa de Procesos Institucional de la UNSA", "LIN", "E2", "jefe.um", [
        ("1.00", "2019-10-14", "RCU N.° 0679-2019", "Mapa de procesos nivel 0 (ROF 2016).", "A"),
        ("2.00", "2026-03-11", "RCU N.° 0103-2026", "Actualización al ROF 2022 y al PEI 2025-2030 (Norma Técnica 002-2025-PCM/SGP).", "A"),
    ], iso=("4.1",), clasificacion="PUBLICO", fuente="UNSA_C_RCU-0103-2026_Mapa-de-Procesos.pdf"),
    # ---- planeamiento (OPPM, al día: su revisión la fija el periodo del plan) ---------------
    doc("PLN.PE1-001", "Plan Estratégico Institucional (PEI)", "PLN", "E1", "jefe.oppm", [
        ("1.00", "2017-12-11", "RCU N.° 874-2017", "PEI 2018-2020.", "A"),
        ("2.00", "2021-04-26", "RR N.° 0387-2021", "PEI ampliado 2018-2024.", "A"),
        ("3.00", "2022-03-07", "RCU N.° 0105-2022", "PEI 2022-2025.", "A"),
        ("4.00", "2023-06-20", "RCU N.° 0277-2023", "PEI 2022-2026 ampliado.", "A"),
        ("5.00", "2024-05-13", "RR N.° 0536-2024", "Ampliación del PEI al periodo 2022-2027.", "A"),
        ("6.00", "2024-12-02", "RCU N.° 0551-2024", "PEI 2025-2030 (verificado por CEPLAN).", "A"),
    ], revision=None, proxima="2027-06-30", iso=("4.1", "6.2"), clasificacion="PUBLICO", fuente="UNSA_C_RCU-0551-2024_PEI-2025-2030.pdf"),
    doc("PLN.PE1-002", "Plan Operativo Institucional Multianual 2026-2028", "PLN", "E1", "jefe.oppm", [
        ("1.00", "2025-06-30", "RR N.° 0617-2025", "Aprobación del POI multianual 2026-2028.", "A"),
        ("2.00", "2026-04-27", "RR N.° 0790-2026", "POI multianual 2026-2028 consistente con el presupuesto.", "A"),
    ], revision=12, iso=("6.2",), clasificacion="PUBLICO", fuente="UNSA_C_RR-0790-2026_POI-Multianual-2026-2028.pdf"),
    # ---- académicos (al día) -------------------------------------------------------------------
    doc("RG.PM1-001", "Reglamento de Admisión de Pregrado", "RG", "M1", "dir.admision", [
        ("1.00", "2026-02-16", "RCU N.° 0085-2026", "Reglamento vigente de admisión (tratamiento de datos de postulantes).", "A"),
    ], iso=("A.1.2.2", "A.1.4.2"), clasificacion="PUBLICO", fuente="UNSA_C_RCU-0085-2026_Reglamento-Admision-Pregrado.pdf"),
    doc("RG.PM1-002", "Reglamento de Matrícula", "RG", "M1", "dir.academico", [
        ("1.00", "2020-02-24", "RCU N.° 0127-2020", "Reglamento de matrícula.", "A"),
        ("2.00", "2026-01-12", "RCU N.° 0009-2026", "Modificación: matrícula virtual y validación de identidad.", "A"),
    ], iso=("A.1.2.2",), clasificacion="PUBLICO", fuente="UNSA_C_RCU-0009-2026_Reglamento-Matricula-modificacion.pdf"),
    doc("RG.PM1-003", "Reglamento de Grados y Títulos", "RG", "M1", "dir.academico", [
        ("1.00", "2026-07-06", "RCU N.° 0450-2026", "Reglamento vigente (registro en SUNEDU).", "A"),
    ], iso=("A.1.5.2",), clasificacion="PUBLICO", fuente="UNSA_C_RCU-0450-2026_Reglamento-Grados-Titulos.pdf"),
    # ---- terceros (Abastecimiento, al día) ----------------------------------------------------
    doc("DIR.PS1-001", "Directiva de contratación de proveedores que tratan datos personales", "DIR", "S1", "jefe.abastecimiento", [
        ("1.00", "2023-06-05", "RCU N.° 0361-2023", "Exige cláusulas de encargo de tratamiento en contratos con proveedores.", "A"),
        ("2.00", "2025-09-22", "RCU N.° 0640-2025", "Cláusulas DPA mínimas según ISO/IEC 27701:2025 (A.1.2.7, A.2.5.7-A.2.5.9) y aviso de incidentes en 48 h.", "A"),
    ], iso=("A.1.2.7", "A.1.5.2", "A.3.10")),
    doc("DIR.PS1-001-F01", "Modelo de cláusulas de encargo de tratamiento (DPA)", "FOR", "S1", "jefe.abastecimiento", [
        ("1.00", "2025-09-22", "RCU N.° 0640-2025", "Formato anexo a la DIR.PS1-001 v2.00.", "A"),
    ], padre="DIR.PS1-001", iso=("A.1.2.7",)),
    # ---- IA (al día) -----------------------------------------------------------------------------
    doc("DIR.PS4-005", "Directiva de uso responsable de inteligencia artificial con datos personales", "DIR", "S4", "oficial.ia", [
        ("1.00", "2026-08-24", "RCU N.° 0520-2026", "Reglas para usar IA con datos personales (evaluación previa, minimización, revisión humana).", "A"),
    ], iso=("A.1.4.2", "A.1.2.6")),
    doc("PT.PM1-003", "Protocolo de custodia de expedientes de admisión - Filial Mollendo", "PT", "M1", "coord.mollendo", [
        ("1.00", "2025-03-17", "RD N.° 012-2025-FM", "Custodia física y digital de expedientes de postulantes en la filial.", "A"),
    ], sede="Mollendo", iso=("A.3.6",)),
    # ---- a medias: revisión iniciada, aún sin aprobar ------------------------------------------
    doc("DIR.PS4-003", "Directiva de gestión de incidentes de seguridad y brechas de datos personales", "DIR", "S4", "oficial.seguridad", [
        ("1.00", "2022-05-23", "RCU N.° 0298-2022", "Gestión de incidentes de seguridad de la información.", "A"),
        ("2.00", "2026-10-19", None, "Borrador: notificación a la ANPD en 48 h (art. 34 del D.S. 016-2024-JUS) y registro de brechas.", "R"),
    ], iso=("A.3.11", "A.3.12")),
    doc("INS.PS4-001", "Instructivo de clasificación y etiquetado de la información", "INS", "S4", "oficial.seguridad", [
        ("1.00", "2025-01-27", "RD N.° 004-2025-OTI", "Niveles Público / Interno / Restringido y etiquetado de documentos y correos.", "A"),
    ], iso=("A.3.5", "A.3.6")),
    doc("GT.PS4-001", "Guía técnica de anonimización y seudonimización", "GT", "S4", "oficial.seguridad", [
        ("1.00", "2023-04-10", "RD N.° 021-2023-OTI", "Técnicas para publicar estadísticas y compartir datos de investigación sin identificar personas.", "A"),
        ("1.10", "2025-06-16", "RD N.° 018-2025-OTI", "Agrega seudonimización de conjuntos de datos usados para entrenar o probar modelos de IA.", "A"),
    ], iso=("A.1.4.4", "A.1.4.5")),
    doc("PLN.PE2-003", "Plan de Gobierno Digital de la UNSA", "PLN", "E2", "coord.gtd", [
        ("1.00", "2023-03-20", "RCU N.° 0152-2023", "Plan de Gobierno Digital.", "A"),
        ("2.00", "2026-11-09", None, "Borrador de actualización: transformación digital 2026-2028, IA y datos.", "R"),
    ], revision=24, iso=("6.2",), fuente="UNSA_A_RCU-0152-2023_Plan-Gobierno-Digital.pdf"),
    doc("DIR.PS5-001", "Directiva del Sistema de Trámite Documentario TRAMITED", "DIR", "S5", "jefe.utdau", [
        ("1.00", "2023-01-30", "RCU N.° 0046-2023", "Uso obligatorio del sistema de trámite documentario TRAMITED.", "A"),
        ("2.00", "2026-09-28", None, "Borrador: firma digital y notificación electrónica de documentos normativos (DIR.PE2-001 §8.4).", "R"),
    ], iso=("7.5.3",), fuente="UNSA_B_RCU-0046-2023_Sistema-Tramite-Documentario-TRAMITED.pdf"),
    doc("INS.PM1-001", "Instructivo de matrícula presencial - Filial El Pedregal", "INS", "M1", "coord.pedregal", [
        ("1.00", "2024-12-23", "RD N.° 031-2024-FEP", "Verificación de identidad y archivo de fichas de matrícula en la filial.", "A"),
        ("2.00", "2026-11-23", None, "Borrador: matrícula con validación RENIEC y fichas digitales.", "R"),
    ], sede="El Pedregal", iso=("A.1.2.2",)),
    doc("PT.PM2-001", "Protocolo de tratamiento de datos de salud en el Centro Médico", "PT", "M2", "dir.bienestar", [
        ("1.00", "2024-03-11", "RD N.° 009-2024-DBU", "Historias clínicas y datos sensibles de estudiantes.", "A"),
        ("2.00", "2026-10-05", None, "Borrador: consentimiento expreso y acceso restringido a historias clínicas digitales.", "R"),
    ], sede="Central", clasificacion="RESTRINGIDO", iso=("A.1.2.4", "A.3.9")),
    # ---- sin acción: vencidos sin revisión iniciada -------------------------------------------
    doc("RG.PM2-001", "Reglamento de Salud Mental", "RG", "M2", "dir.bienestar", [
        ("1.00", "2020-10-12", "RCU N.° 0559-2020", "Atención de salud mental de estudiantes.", "A"),
        ("2.00", "2026-11-02", None, "Borrador: teleorientación psicológica por terceros y consentimiento para datos sensibles.", "R"),
    ], iso=("A.1.2.4",), fuente="UNSA_C_RCU-0559-2020_Reglamento-Salud-Mental.pdf"),
    doc("RG.PS4-001", "Reglamento de uso de internet, correo electrónico y recursos informáticos", "RG", "S4", "jefe.oti", [
        ("1.00", "2016-11-28", "RCU N.° 0875-2016", "Uso aceptable de internet, correo y equipos.", "A"),
    ], iso=("A.3.9",), fuente="UNSA_A_RCU-0875-2016_Reglamento-Uso-Internet-Correo-Recursos.pdf"),
    doc("PLN.PS4-001", "Plan de contingencias de tecnologías de la información", "PLN", "S4", "jefe.oti", [
        ("1.00", "2021-06-14", "RCU N.° 0350-2021", "Continuidad de servicios de TI.", "A"),
    ], iso=("A.3.24",), fuente="UNSA_A_RCU-0350-2021_Plan-Contingencias-TI.pdf"),
    doc("DIR.PS4-004", "Directiva de almacenamiento de las aulas virtuales", "DIR", "S4", "jefe.oti", [
        ("1.00", "2025-03-24", "RCU N.° 0153-2025", "Retención y depuración de contenidos y grabaciones de aulas virtuales.", "A"),
    ], iso=("A.1.4.7",), fuente="UNSA_A_RCU-0153-2025_Directiva-003-2025-Almacenamiento-Aulas-Virtuales.pdf"),
    doc("POL.PS4-000", "Política de seguridad de la información (2018)", "POL", "S4", "jefe.oti", [
        ("1.00", "2018-05-14", "RR N.° 0702-2018", "Política de seguridad de la información anterior al PIMS.", "A"),
    ], obsoleto=True, iso=("5.2",)),
    doc("DIR.PE5-001", "Directiva de transparencia y acceso a la información pública", "DIR", "E5", "secretaria.general", [
        ("1.00", "2019-08-26", "RCU N.° 0748-2019", "Atención de solicitudes de acceso a la información pública.", "A"),
    ], iso=("A.1.5.2",), clasificacion="PUBLICO", fuente="UNSA_A_RCU-0748-2019_Directiva-Transparencia-Acceso-Info.pdf"),
    doc("RG.PS5-001", "Reglamento de descarte de material documental", "RG", "S5", "jefe.archivo", [
        ("1.00", "2017-10-23", "RCU N.° 575-2017", "Eliminación de documentos con plazo de retención vencido.", "A"),
    ], iso=("A.1.4.7", "7.5.3"), fuente="UNSA_B_RCU-575-2017_Reglamento-Descarte-Material-Documental.pdf"),
    doc("PLN.PS5-002", "Plan Anual de Trabajo Archivístico (PATA)", "PLN", "S5", "jefe.archivo", [
        ("1.00", "2024-12-16", "RR N.° 1458-2024", "PATA 2025.", "A"),
        ("2.00", "2025-12-15", "RR N.° 1373-2025", "PATA 2026.", "A"),
    ], revision=12, iso=("7.5.3",), fuente="UNSA_B_RR-1373-2025_PATA-2026.pdf"),
    doc("LIN.PS3-001", "Lineamientos de tratamiento de datos personales del personal (planillas CAS y docentes)", "LIN", "S3", "jefe.rrhh", [
        ("1.00", "2022-11-21", "RCU N.° 0745-2022", "Datos del personal en planillas, legajos y boletas electrónicas.", "A"),
    ], iso=("A.1.2.2", "A.1.4.7")),
    doc("PT.PM1-002", "Protocolo de custodia de expedientes de admisión - Filial Camaná", "PT", "M1", "coord.camana", [
        ("1.00", "2024-04-15", "RD N.° 007-2024-FC", "Custodia física y digital de expedientes de postulantes en la filial.", "A"),
    ], sede="Camaná", iso=("A.3.6",)),
    # ---- por vencer, sin acción todavía ------------------------------------------------------------
    doc("PT.PS4-002", "Protocolo de videovigilancia y tratamiento de imágenes", "PT", "S4", "jefe.servicios", [
        ("1.00", "2025-01-20", "RD N.° 002-2025-DIGA", "Cámaras en campus y filiales: avisos, conservación de 30 días y acceso a grabaciones.", "A"),
    ], iso=("A.1.2.2", "A.1.4.7")),
]

# Texto por secciones (para comparar versiones). Alcance: el caso que pidió el docente.
SECCIONES = {
    ("LIN.PS4-001", "1.00"): [
        ("1", "Objetivo", "Definir los límites del sistema de gestión de la información de privacidad de la UNSA conforme a ISO/IEC 27701:2019, como extensión del SGSI basado en ISO/IEC 27001:2013."),
        ("2", "Marco normativo", "Ley N.° 29733; Reglamento aprobado por D.S. N.° 003-2013-JUS; ISO/IEC 27001:2013; ISO/IEC 27701:2019."),
        ("3", "Procesos incluidos", "Admisión de pregrado; matrícula; registro académico y emisión de notas."),
        ("4", "Unidades orgánicas", "Dirección Universitaria de Admisión; Dirección Universitaria de Formación Académica; Oficina Universitaria de Informática y Sistemas (OUIS); Secretaría General."),
        ("5", "Ubicaciones", "Sede central de Arequipa (Cercado, áreas de Ingenierías, Biomédicas y Sociales)."),
        ("6", "Sistemas e infraestructura", "Sistema académico y centro de datos propio de la OUIS; red institucional cableada."),
        ("7", "Rol frente a los datos personales", "La UNSA actúa como responsable del tratamiento de los bancos de datos de postulantes y estudiantes."),
        ("8", "Terceros", "No se incluyen proveedores ni encargados en esta versión."),
        ("9", "Exclusiones", "Filiales; Escuela de Posgrado; investigación; Centro Médico; planillas del personal; servicios en la nube."),
    ],
    ("LIN.PS4-001", "2.00"): [
        ("1", "Objetivo", "Definir los límites del sistema de gestión de la información de privacidad de la UNSA conforme a ISO/IEC 27701:2019, como extensión del SGSI basado en ISO/IEC 27001:2013."),
        ("2", "Marco normativo", "Ley N.° 29733; Reglamento aprobado por D.S. N.° 003-2013-JUS; D.U. N.° 006-2020 (Sistema Nacional de Transformación Digital); ISO/IEC 27001:2013; ISO/IEC 27701:2019."),
        ("3", "Procesos incluidos", "Admisión de pregrado; matrícula; registro académico y emisión de notas; educación virtual (aulas virtuales); pagos en línea; bienestar universitario y Centro Médico; planillas CAS y docentes."),
        ("4", "Unidades orgánicas", "Dirección Universitaria de Admisión; Dirección Universitaria de Formación Académica; Oficina de Tecnologías de la Información (OTI, ROF 2022); Secretaría General; Dirección de Bienestar Universitario; Subdirección de Recursos Humanos."),
        ("5", "Ubicaciones", "Sede central de Arequipa; filiales de Camaná y Mollendo."),
        ("6", "Sistemas e infraestructura", "Sistema académico; plataforma de aulas virtuales; pasarela de pagos; correo y colaboración en la nube; centro de datos de la OTI."),
        ("7", "Rol frente a los datos personales", "La UNSA actúa como responsable del tratamiento; en convenios específicos con entidades públicas trata datos por encargo."),
        ("8", "Terceros", "Proveedores de nube, pasarela de pagos y laboratorio clínico que tratan datos por cuenta de la UNSA."),
        ("9", "Exclusiones", "Escuela de Posgrado; investigación; filial El Pedregal; videovigilancia."),
    ],
    ("LIN.PS4-001", "3.00"): [
        ("1", "Objetivo", "Definir los límites del sistema de gestión de la información de privacidad (PIMS) de la UNSA conforme a ISO/IEC 27701:2025, norma de sistema de gestión independiente."),
        ("2", "Marco normativo", "Ley N.° 29733; Reglamento aprobado por D.S. N.° 016-2024-JUS (vigente desde el 30/03/2025); D.U. N.° 006-2020; ISO/IEC 27701:2025; ISO/IEC 27002:2022."),
        ("3", "Procesos incluidos", "Admisión de pregrado; matrícula; registro académico y emisión de notas; educación virtual (aulas virtuales); pagos en línea; bienestar universitario y Centro Médico; planillas CAS y docentes; grados y títulos; videovigilancia; atención de derechos ARCO."),
        ("4", "Unidades orgánicas", "Dirección Universitaria de Admisión; Dirección Universitaria de Formación Académica; Oficina de Tecnologías de la Información (OTI); Secretaría General; Dirección de Bienestar Universitario; Subdirección de Recursos Humanos; Oficial de Datos Personales (RR N.° 0987-2025); Comité de Gobierno y Transformación Digital."),
        ("5", "Ubicaciones", "Sede central de Arequipa; filiales de Camaná y Mollendo."),
        ("6", "Sistemas e infraestructura", "Sistema académico; plataforma de aulas virtuales; pasarela de pagos; correo y colaboración en la nube; centro de datos de la OTI; respaldo en la nube; sistema de trámite documentario TRAMITED."),
        ("7", "Rol frente a los datos personales", "La UNSA actúa como responsable del tratamiento (controles A.1) y como encargada cuando trata datos por cuenta de MINEDU o SUNEDU (controles A.2); aplica los controles de seguridad A.3."),
        ("8", "Terceros", "Todo proveedor que trate datos personales por cuenta de la UNSA debe tener un contrato de encargo (DPA) evaluado y aprobado por el DPO y Legal antes del inicio del servicio (A.1.2.7)."),
        ("9", "Exclusiones", "Escuela de Posgrado; investigación con datos anonimizados; filial El Pedregal."),
    ],
}
SECCIONES[("LIN.PS4-001", "3.10")] = [
    s if s[0] not in ("3", "4", "5", "9") else {
        "3": ("3", "Procesos incluidos", "Procesos M1 Formación Profesional (pregrado y Escuela de Posgrado: admisión, matrícula y registro académico), M2 Bienestar Universitario y M3 Gestión de la Investigación (registro de investigadores y proyectos con fondos institucionales); S3 Recursos Humanos; S4 Tecnologías de la Información; S5 Atención al Ciudadano y Gestión Documental (Mapa de Procesos, RCU N.° 0103-2026); incluye el uso de inteligencia artificial con datos personales."),
        "4": ("4", "Unidades orgánicas", "Dirección Universitaria de Admisión; Dirección Universitaria de Formación Académica; Escuela de Posgrado; Vicerrectorado de Investigación; Oficina de Tecnologías de la Información (OTI); Secretaría General; Dirección de Bienestar Universitario; Subdirección de Recursos Humanos; Oficial de Datos Personales (RR N.° 0987-2025); Comité de Gobierno y Transformación Digital."),
        "5": ("5", "Ubicaciones", "Sede central de Arequipa; filiales de Camaná, Mollendo y El Pedregal."),
        "9": ("9", "Exclusiones", "Repositorios de proyectos de investigación con financiamiento externo cuyo tratamiento determina la entidad financiadora (corresponsabilidad evaluada caso por caso, A.1.2.8)."),
    }[s[0]] for s in SECCIONES[("LIN.PS4-001", "3.00")]]

SECCIONES.update({
    ("POL.PS4-001", "1.00"): [
        ("1", "Compromiso", "La UNSA trata los datos personales de su comunidad conforme a la Ley N.° 29733."),
        ("2", "Principios", "Legalidad, consentimiento, finalidad, proporcionalidad, calidad y seguridad."),
        ("3", "Derechos de los titulares", "Acceso, rectificación, cancelación y oposición ante Secretaría General."),
        ("4", "Seguridad", "Medidas de seguridad según la Directiva de Seguridad de la ANPD."),
        ("5", "Responsable", "Secretaría General."),
    ],
    ("POL.PS4-001", "2.00"): [
        ("1", "Compromiso", "La UNSA trata los datos personales de su comunidad conforme a la Ley N.° 29733, también en entornos virtuales."),
        ("2", "Principios", "Legalidad, consentimiento, finalidad, proporcionalidad, calidad y seguridad."),
        ("3", "Derechos de los titulares", "Acceso, rectificación, cancelación y oposición por mesa de partes virtual."),
        ("4", "Seguridad", "Medidas de seguridad según la Directiva de Seguridad de la ANPD; cifrado en servicios en la nube."),
        ("5", "Responsable", "Secretaría General con apoyo de la OTI."),
        ("6", "Transferencias", "Transferencias internacionales solo a proveedores con garantías contractuales."),
    ],
    ("POL.PS4-001", "2.10"): [
        ("1", "Compromiso", "La UNSA trata los datos personales de su comunidad conforme a la Ley N.° 29733 y su Reglamento (D.S. N.° 016-2024-JUS), también en entornos virtuales."),
        ("2", "Principios", "Legalidad, consentimiento, finalidad, proporcionalidad, calidad, seguridad y responsabilidad proactiva."),
        ("3", "Derechos de los titulares", "Acceso, rectificación, cancelación, oposición y portabilidad por mesa de partes virtual, en los plazos del art. 69 del Reglamento."),
        ("4", "Seguridad", "Controles A.3 de ISO/IEC 27701:2025; notificación de incidentes a la ANPD en 48 horas."),
        ("5", "Responsable", "Oficial de Datos Personales (RR N.° 0987-2025), con el Comité de Gobierno y Transformación Digital."),
        ("6", "Transferencias", "Transferencias internacionales solo a proveedores con contrato de encargo (DPA) aprobado."),
    ],
})

# ---------------------------------------------------------------------------------------------- terceros
# código: (razón social, RUC, país, servicio, rol PIMS, riesgo PII, usa IA, sede, proceso, área responsable)
TERCEROS = {
    "TER-001": ("Nubecampus Perú S.A.C.", "20600000011", "PE", "Alojamiento y soporte de la plataforma de aulas virtuales", "E", "A", False, "Institucional", "M1", "jefe.oti"),
    "TER-002": ("Colabora Cloud Ltd.", None, "US", "Correo institucional y suite de colaboración en la nube", "E", "A", True, "Institucional", "S4", "jefe.oti"),
    "TER-003": ("PagoSeguro Andino S.A.", "20600000029", "PE", "Pasarela de pagos en línea (PayUNSA)", "E", "A", False, "Institucional", "S2", "jefe.abastecimiento"),
    "TER-004": ("Labsur Diagnóstico S.A.C.", "20600000037", "PE", "Análisis de laboratorio clínico para el Centro Médico", "E", "A", False, "Central", "M2", "dir.bienestar"),
    "TER-005": ("Vigilancia Integral del Sur S.R.L.", "20600000045", "PE", "Videovigilancia y monitoreo de cámaras", "E", "M", False, "Institucional", "S1", "jefe.servicios"),
    "TER-006": ("Andes Software Factory S.A.C.", "20600000053", "PE", "Mantenimiento y soporte del sistema académico", "E", "A", False, "Institucional", "S4", "jefe.oti"),
    "TER-007": ("Evalúa Perú S.A.C.", "20600000061", "PE", "Impresión y lectura óptica de exámenes de admisión", "E", "M", False, "Institucional", "M1", "dir.admision"),
    "TER-008": ("Contacto Total S.A.C.", "20600000079", "PE", "Centro de contacto para postulantes", "E", "M", True, "Institucional", "M1", "dir.admision"),
    "TER-009": ("Mensajes Andinos S.A.C.", "20600000087", "PE", "Envío de SMS y notificaciones a estudiantes", "E", "B", False, "Institucional", "S4", "jefe.oti"),
    "TER-010": ("Seguros del Pacífico Sur S.A.", "20600000095", "PE", "Seguro de accidentes para estudiantes", "R", "M", False, "Institucional", "M2", "dir.bienestar"),
    "TER-011": ("BiblioNube Internacional Inc.", None, "US", "Biblioteca digital y bases de datos académicas", "E", "B", False, "Institucional", "M1", "dir.academico"),
    "TER-012": ("Planilla Fácil S.A.C.", "20600000108", "PE", "Procesamiento de planillas y boletas electrónicas", "E", "A", False, "Institucional", "S3", "jefe.rrhh"),
    "TER-013": ("Courier Arequipa Express S.R.L.", "20600000116", "PE", "Envío de diplomas y documentos a filiales", "E", "B", False, "Camaná", "S5", "coord.camana"),
    "TER-014": ("Respaldo Seguro Latam S.A.", None, "CL", "Copias de respaldo en la nube", "E", "A", False, "Institucional", "S4", "jefe.oti"),
    "TER-015": ("Certifica Perú S.A.C.", "20600000124", "PE", "Certificados y firma digital", "E", "M", False, "Institucional", "S5", "jefe.utdau"),
    "TER-016": ("Mente Sana Online S.A.C.", "20600000132", "PE", "Teleorientación psicológica a estudiantes", "E", "A", False, "Institucional", "M2", "dir.bienestar"),
    "TER-017": ("Carnetiza Perú S.A.C.", "20600000141", "PE", "Emisión de carnés universitarios", "E", "M", False, "Institucional", "M1", "dir.academico"),
    "TER-018": ("EmpleaU S.A.C.", "20600000159", "PE", "Plataforma de bolsa de trabajo para egresados", "E", "M", False, "Institucional", "M1", "dir.academico"),
    "TER-019": ("Asistentes Inteligentes S.A.C.", "20600000167", "PE", "Chatbot de orientación a postulantes con IA", "E", "M", True, "Institucional", "M1", "dir.admision"),
    "TER-020": ("Transportes Costa Sur E.I.R.L.", "20600000175", "PE", "Transporte de estudiantes a prácticas (filial Mollendo)", "E", "B", False, "Mollendo", "M2", "coord.mollendo"),
    "TER-021": ("Integra Plagio Check LLC", None, "SE", "Servicio de detección de similitud (antiplagio) de tesis", "E", "M", True, "Institucional", "M3", "dir.academico"),
    "TER-022": ("Registro Nacional de Identificación y Estado Civil (RENIEC)", "20295613620", "PE", "Validación de identidad de postulantes (convenio)", "R", "M", False, "Institucional", "M1", "dir.admision"),
    "TER-023": ("Superintendencia Nacional de Educación Superior Universitaria (SUNEDU)", "20600044975", "PE", "Registro de grados y títulos (convenio)", "R", "M", False, "Institucional", "M1", "dir.academico"),
    "TER-024": ("Seguro Social de Salud (EsSalud)", "20131257750", "PE", "Atención de salud del personal (convenio)", "R", "A", False, "Institucional", "S3", "jefe.rrhh"),
    "TER-025": ("Banco de la Nación", "20100030595", "PE", "Recaudación de tasas educativas", "E", "M", False, "Institucional", "S2", "jefe.abastecimiento"),
    "TER-026": ("Ministerio de Educación (MINEDU)", "20131370998", "PE", "Becas y reporte de estudiantes (convenio)", "R", "M", False, "Institucional", "E5", "secretaria.general"),
}

# Contratos: código: (tercero, título, tipo, firma, inicio, fin, preaviso, renovación automática, transf. internacional,
#                      países, estado contrato B/V/T)
CONTRATOS = {
    "C-2024-001": ("TER-001", "Servicio de alojamiento de aulas virtuales 2024-2026", "C", "2024-02-05", "2024-03-01", "2027-02-28", 60, False, False, [], "V"),
    "C-2024-002": ("TER-002", "Suscripción de correo y colaboración 2024-2026", "C", "2024-01-15", "2024-02-01", "2026-11-30", 30, False, True, ["Estados Unidos"], "V"),
    "C-2026-031": ("TER-002", "Renovación de correo y colaboración 2026-2029", "C", None, "2026-12-01", "2029-11-30", 30, False, True, ["Estados Unidos", "Irlanda"], "B"),
    "C-2024-003": ("TER-003", "Pasarela de pagos PayUNSA", "C", "2024-04-08", "2024-05-01", "2027-04-30", 60, True, False, [], "V"),
    "C-2024-004": ("TER-004", "Laboratorio clínico para el Centro Médico", "C", "2024-03-18", "2024-04-01", "2026-03-31", 30, False, False, [], "V"),
    "C-2026-032": ("TER-004", "Renovación del laboratorio clínico 2026-2028", "C", None, "2026-04-01", "2028-03-31", 30, False, False, [], "B"),
    "C-2024-005": ("TER-005", "Servicio de videovigilancia", "O", "2024-06-03", "2024-07-01", "2026-12-31", 30, False, False, [], "V"),
    "C-2025-006": ("TER-006", "Mantenimiento del sistema académico 2025-2027", "C", "2025-01-20", "2025-02-01", "2027-01-31", 60, False, False, [], "V"),
    "C-2024-007": ("TER-007", "Exámenes de admisión 2024", "O", "2024-02-12", "2024-02-15", "2024-12-31", 0, False, False, [], "T"),
    "C-2025-008": ("TER-007", "Exámenes de admisión 2025-2026", "O", "2025-01-27", "2025-02-01", "2026-12-31", 30, False, False, [], "V"),
    "C-2025-009": ("TER-008", "Centro de contacto de admisión", "O", "2025-03-03", "2025-03-15", "2026-09-30", 30, False, False, [], "T"),
    "C-2024-010": ("TER-009", "Envío de SMS a estudiantes", "O", "2024-05-06", "2024-06-01", "2027-05-31", 30, True, False, [], "V"),
    "C-2024-011": ("TER-010", "Seguro de accidentes estudiantil 2024-2025", "C", "2024-03-25", "2024-04-01", "2025-03-31", 30, False, False, [], "T"),
    "C-2025-012": ("TER-010", "Seguro de accidentes estudiantil 2025-2027", "C", "2025-03-24", "2025-04-01", "2027-03-31", 60, False, False, [], "V"),
    "C-2024-013": ("TER-011", "Biblioteca digital 2024-2027", "C", "2024-07-15", "2024-08-01", "2027-07-31", 90, True, True, ["Estados Unidos"], "V"),
    "C-2023-014": ("TER-012", "Procesamiento de planillas 2023-2026", "C", "2023-09-11", "2023-10-01", "2026-09-30", 60, False, False, [], "V"),
    "C-2025-015": ("TER-013", "Courier filial Camaná", "O", "2025-02-17", "2025-03-01", "2026-02-28", 15, False, False, [], "V"),
    "C-2024-016": ("TER-014", "Respaldo en la nube 2024-2027", "C", "2024-09-09", "2024-10-01", "2027-09-30", 90, True, True, ["Chile"], "V"),
    "C-2025-017": ("TER-015", "Certificados y firma digital", "C", "2025-05-12", "2025-06-01", "2027-01-15", 30, False, False, [], "V"),
    "C-2025-018": ("TER-016", "Teleorientación psicológica 2025-2026", "C", "2025-04-07", "2025-04-15", "2026-10-31", 30, False, False, [], "V"),
    "C-2026-033": ("TER-016", "Renovación de teleorientación psicológica 2026-2027", "C", None, "2026-11-01", "2027-10-31", 30, False, False, [], "B"),
    "C-2024-019": ("TER-017", "Emisión de carnés universitarios", "O", "2024-03-04", "2024-03-15", "2027-03-14", 30, False, False, [], "V"),
    "C-2025-020": ("TER-018", "Bolsa de trabajo para egresados", "C", "2025-08-18", "2025-09-01", "2028-08-31", 60, True, False, [], "V"),
    "C-2026-021": ("TER-019", "Chatbot de orientación a postulantes", "C", "2026-01-19", "2026-02-01", "2027-01-31", 30, False, True, ["Estados Unidos"], "V"),
    "C-2025-022": ("TER-020", "Transporte de estudiantes filial Mollendo", "O", "2025-03-10", "2025-03-15", "2027-12-31", 30, False, False, [], "V"),
    "C-2024-023": ("TER-021", "Servicio antiplagio de tesis 2024-2026", "C", "2024-05-20", "2024-06-01", "2026-05-31", 60, False, True, ["Suecia"], "T"),
    "C-2026-034": ("TER-021", "Servicio antiplagio de tesis 2026-2028", "C", "2026-05-25", "2026-06-01", "2028-05-31", 60, False, True, ["Suecia"], "V"),
    "C-2023-024": ("TER-022", "Convenio de validación de identidad RENIEC", "A", "2023-11-06", "2023-12-01", "2027-11-30", 90, False, False, [], "V"),
    "C-2024-025": ("TER-023", "Convenio de registro de grados SUNEDU", "A", "2024-01-22", "2024-02-01", "2028-01-31", 90, False, False, [], "V"),
    "C-2022-026": ("TER-024", "Convenio de atención de salud EsSalud", "A", "2022-06-13", "2022-07-01", "2026-06-30", 90, False, False, [], "V"),
    "C-2025-027": ("TER-025", "Recaudación de tasas educativas", "C", "2025-01-06", "2025-01-15", "2028-01-14", 90, True, False, [], "V"),
    "C-2024-028": ("TER-026", "Convenio de becas y reporte de estudiantes", "A", "2024-08-05", "2024-08-15", "2027-08-14", 90, False, False, [], "V"),
}

# Evaluaciones DPA hechas por el agente (año de la evaluación, aprobación). La matriz de 26 controles la genera
# generar_seeds.py con una semilla fija: el cumplimiento mejora de 2024 a 2026 (efecto de la DIR.PS1-001 v2.00).
# aprobacion: A aprobado (DPO y Legal) · L pendiente Legal · D pendiente DPO · R rechazado por el DPO
EVALUACIONES = [
    ("G5-2024-0001", "C-2024-001", "2024-02-20", "A"), ("G5-2024-0002", "C-2024-002", "2024-01-25", "A"),
    ("G5-2024-0003", "C-2024-003", "2024-04-15", "A"), ("G5-2024-0004", "C-2024-004", "2024-03-22", "A"),
    ("G5-2024-0005", "C-2024-005", "2024-06-10", "R"), ("G5-2024-0006", "C-2024-007", "2024-02-13", "A"),
    ("G5-2024-0007", "C-2024-010", "2024-05-13", "A"), ("G5-2024-0008", "C-2024-011", "2024-03-27", "A"),
    ("G5-2024-0009", "C-2024-013", "2024-07-22", "A"), ("G5-2024-0010", "C-2024-016", "2024-09-16", "A"),
    ("G5-2024-0011", "C-2024-019", "2024-03-08", "A"), ("G5-2024-0012", "C-2024-023", "2024-05-27", "A"),
    ("G5-2025-0001", "C-2025-006", "2025-01-24", "A"), ("G5-2025-0002", "C-2025-008", "2025-01-29", "A"),
    ("G5-2025-0003", "C-2025-009", "2025-03-05", "A"), ("G5-2025-0004", "C-2025-012", "2025-03-26", "A"),
    ("G5-2025-0005", "C-2025-015", "2025-02-20", "A"), ("G5-2025-0006", "C-2025-017", "2025-05-16", "A"),
    ("G5-2025-0007", "C-2025-018", "2025-04-09", "A"), ("G5-2025-0008", "C-2025-020", "2025-08-25", "A"),
    ("G5-2025-0009", "C-2025-022", "2025-03-12", "A"), ("G5-2025-0010", "C-2025-027", "2025-01-09", "A"),
    ("G5-2025-0011", "C-2024-005", "2025-10-06", "A"),          # reevaluación tras el rechazo de 2024
    ("G5-2026-0001", "C-2026-021", "2026-01-23", "A"), ("G5-2026-0002", "C-2026-031", "2026-11-16", "L"),
    ("G5-2026-0003", "C-2026-032", "2026-03-23", "D"), ("G5-2026-0004", "C-2026-033", "2026-10-26", "D"),
    ("G5-2026-0005", "C-2024-003", "2026-04-20", "A"),          # reevaluación anual por riesgo alto
    ("G5-2026-0006", "C-2026-034", "2026-05-20", "A"),
]

# Subencargados declarados en los contratos (empresas ficticias). nuevo = apareció en una REEVALUACIÓN (cambio de
# subencargado, A.2.5.9): con las evaluaciones del agente esto lo detecta g5_derivar_ciclo(); aquí se siembra.
# contrato: [(nombre, país, servicio, garantías de transferencia, evaluación que lo detectó, nuevo)]
SUBENCARGADOS = {
    "C-2024-002": [("Centro de Datos Norteamérica LLC", "Estados Unidos", "Alojamiento del correo y los archivos", True, "G5-2024-0002", False)],
    "C-2024-003": [("Verifica Tarjetas S.A.C.", "Perú", "Validación de tarjetas y prevención de fraude", None, "G5-2024-0003", False),
                   ("Antifraude Digital Global Ltd.", "Reino Unido", "Puntuación de riesgo de transacciones", False, "G5-2026-0005", True)],
    "C-2024-013": [("Hosting Académico Global Inc.", "Estados Unidos", "Alojamiento de la biblioteca digital", True, "G5-2024-0009", False)],
    "C-2024-016": [("Almacenamiento Austral SpA", "Chile", "Centro de datos de respaldo", True, "G5-2024-0010", False)],
    "C-2026-021": [("Modelos de Lenguaje Cloud Inc.", "Estados Unidos", "Inferencia del modelo de IA del chatbot", False, "G5-2026-0001", False)],
    "C-2026-034": [("Nordic Cloud AB", "Suecia", "Alojamiento del repositorio de tesis", True, "G5-2026-0006", False)],
}

CONTROLES = ["A.2.2.2", "A.2.2.3", "A.2.2.4", "A.2.2.5", "A.2.2.6", "A.2.2.7", "A.2.3.2", "A.2.4.2", "A.2.4.3",
             "A.2.4.4", "A.2.5.2", "A.2.5.3", "A.2.5.4", "A.2.5.5", "A.2.5.6", "A.2.5.7", "A.2.5.8", "A.2.5.9",
             "A.3.9", "A.3.10", "A.3.11", "A.3.12", "A.3.13", "A.3.15", "A.3.18", "A.3.24"]
CRITICOS = {"A.2.2.2", "A.2.2.3", "A.2.4.3", "A.2.5.3", "A.2.5.7", "A.2.5.8", "A.2.5.9", "A.3.10", "A.3.12"}

# Receptor del handoff G3 -> G5 (notificar_destinatarios, control A.1.3.8). El sobre de G3 solo trae los sistemas
# donde encontró los datos del titular (source_systems); este mapa dice qué encargado trata cada sistema, para saber
# a quién comunicar la rectificación, supresión u oposición. Los tres primeros son los sistemas que consulta el G3
# (agents/Agente_derechos_dsar-Grupo3/config/politica-organizacion.json, systems_to_query).
# source_system: [(tercero, nota)]
MAPA_SISTEMAS = {
    "crm-demo": [("TER-008", "Centro de contacto de admisión: atiende el CRM de postulantes"),
                 ("TER-002", "Correo y colaboración: copias del CRM en buzones institucionales")],
    "benefits-demo": [("TER-016", "Teleorientación psicológica: historial de bienestar"),
                      ("TER-010", "Seguro de accidentes estudiantil: asegurados")],
    "hris-demo": [("TER-012", "Procesamiento de planillas y boletas"), ("TER-024", "EsSalud: atención de salud del personal")],
    "sistema-academico": [("TER-006", "Mantenimiento y soporte del sistema académico")],
    "aula-virtual": [("TER-001", "Alojamiento de la plataforma de aulas virtuales")],
    "payunsa": [("TER-003", "Pasarela de pagos en línea"), ("TER-025", "Recaudación de tasas educativas")],
}
