"""Genera database/seeds/g4_audits_actions.sql (datos SINTÉTICOS UNSA 2024–2026 para G4).

Diseño guiado por las preguntas de la demo (enfoque SDD):
  1. ¿Cuántas no conformidades se acumulan desde 2024 y cómo evolucionan por año y sede?
  2. ¿Qué temas reinciden en la misma sede y con el mismo responsable?
  3. ¿Qué responsables no hicieron nada, van a medias o cumplieron, y quiénes están atrasados?
  4. ¿Qué hallazgos de 2024–2025 (ISO/IEC 27701:2019) siguen abiertos bajo la edición 2025?
  5. ¿Qué cerró la auditoría de seguimiento de septiembre de 2026?
Uso: python database/seeds/generar_g4_seed.py > database/seeds/g4_audits_actions.sql
Todos los nombres, correos y expedientes son ficticios (dominio .invalid).
"""
from datetime import date, timedelta

D = date.fromisoformat

# ---------------------------------------------------------------- programas (ISO 19011:2018 cláusula 5)
PROGRAMS = [
    ("PAI-PIMS-2024", 2024, "1.0", "Verificar la implementación inicial del PIMS en sede central y filiales.",
     "ISO/IEC 27701:2019 (con ISO/IEC 27001:2013), Ley 29733 y su reglamento",
     "Filiales sin oficial de datos local; expedientes de admisión en papel; proveedores sin contrato de encargo",
     "Oficina de Gestión de Calidad", "Vicerrectorado Académico (ficticio)", D("2024-02-26")),
    ("PAI-PIMS-2025", 2025, "1.1", "Comprobar la eficacia de las acciones de 2024 y ampliar la muestra a proveedores.",
     "ISO/IEC 27701:2019, Ley 29733 y D.S. 016-2024-JUS (vigente desde 2025)",
     "Reincidencia en filiales; adecuación al nuevo reglamento; rotación del personal administrativo",
     "Oficina de Gestión de Calidad", "Vicerrectorado Académico (ficticio)", D("2025-02-24")),
    ("PAI-PIMS-2026", 2026, "2.0", "Transición a ISO/IEC 27701:2025 y cierre de no conformidades acumuladas desde 2024.",
     "ISO/IEC 27701:2025, Ley 29733 y D.S. 016-2024-JUS",
     "Cambio de edición de la norma; no conformidades abiertas desde 2024; nuevos sistemas académicos",
     "Oficina de Gestión de Calidad", "Vicerrectorado Académico (ficticio)", D("2026-02-23")),
]

# ---------------------------------------------------------------- responsables (ficticios)
RESP = {
    "R01": ("Rosa Quispe Mamani", "Jefa de unidad", "Oficina Universitaria de Informática y Sistemas", "Central", "rquispe", "Dirección General de Administración", "dga"),
    "R02": ("Carlos Valdivia Torres", "Secretario técnico", "Secretaría General", "Central", "cvaldivia", "Rectorado", "rectorado"),
    "R03": ("Mariela Chávez Paredes", "Subdirectora", "Subdirección de Recursos Humanos", "Central", "mchavez", "Dirección General de Administración", "dga"),
    "R04": ("Jorge Huamaní Ccori", "Jefe de oficina", "Dirección de Admisión", "Central", "jhuamani", "Vicerrectorado Académico", "vracad"),
    "R05": ("Lucía Benavente Salas", "Oficial de datos personales", "Oficina de Protección de Datos Personales", "Central", "lbenavente", "Rectorado", "rectorado"),
    "R06": ("Pedro Zegarra Rivera", "Coordinador de filial", "Coordinación Filial Camaná", "Camaná", "pzegarra", "Vicerrectorado Académico", "vracad"),
    "R07": ("Ana Cornejo Llerena", "Coordinadora de filial", "Coordinación Filial Mollendo", "Mollendo", "acornejo", "Vicerrectorado Académico", "vracad"),
    "R08": ("Hugo Apaza Condori", "Coordinador de filial", "Coordinación Filial El Pedregal", "El Pedregal", "hapaza", "Vicerrectorado Académico", "vracad"),
    "R09": ("Sofía Medina Rojas", "Jefa de servicio", "Bienestar Universitario · Servicio Médico", "Central", "smedina", "Vicerrectorado Académico", "vracad"),
    "R10": ("Raúl Linares Begazo", "Jefe de unidad", "Unidad de Logística y Contrataciones", "Central", "rlinares", "Dirección General de Administración", "dga"),
    "R11": ("Gabriela Torres Delgado", "Coordinadora", "Oficina de Gestión de Calidad", "Central", "gtorres", "Vicerrectorado Académico", "vracad"),
    "R12": ("Miguel Ramos Vilca", "Técnico de soporte", "Soporte TI de filiales", "Camaná", "mramos", "Oficina Universitaria de Informática y Sistemas", "ouis"),
}
JEFE_NOMBRE = {"dga": "Director General de Administración (ficticio)", "rectorado": "Despacho Rectoral (ficticio)",
               "vracad": "Vicerrector Académico (ficticio)", "ouis": "Rosa Quispe Mamani · Jefa OUIS (ficticio)"}

# ---------------------------------------------------------------- temas y numeración por edición
# (tema, requisito ISO/IEC 27701:2019, requisito ISO/IEC 27701:2025)
TEMA = {
    "CONS": ("Registro del consentimiento", "A.7.2.4", "A.1.2.5"),
    "AVISO": ("Información a los titulares (aviso de privacidad)", "A.7.3.3", "A.1.3.4"),
    "ARCO": ("Atención de solicitudes de titulares (ARCO)", "A.7.3.9", "A.1.3.10"),
    "INV": ("Registro de actividades de tratamiento", "A.7.2.8", "A.1.2.9"),
    "DPA": ("Contratos con encargados del tratamiento", "A.7.2.6", "A.1.2.7"),
    "RET": ("Retención y eliminación de datos personales", "A.7.4.7", "A.1.4.8"),
    "DOC": ("Control de la información documentada", "5.5.5", "7.5.3"),
    "CAP": ("Competencia y concienciación en privacidad", "6.4.2.2", "7.2"),
    "LOG": ("Registro de accesos a datos personales", "6.9.4.1", "8.1"),
    "EIPD": ("Evaluación de impacto en la privacidad", "A.7.2.5", "A.1.2.6"),
    "NC": ("Tratamiento de no conformidades", "5.8.1", "10.2"),
}

SEDE_CODE = {"Central": "CEN", "Camaná": "CAM", "Mollendo": "MOL", "El Pedregal": "PED"}

# ---------------------------------------------------------------- auditorías
# (code, programa, sede, tipo, inicio, fin, auditor líder, equipo, áreas, edición, conclusión)
AUD = [
    ("AUD-2024-CEN-01", "PAI-PIMS-2024", "Central", "interna", "2024-04-08", "2024-04-19", "Mg. Elena Paz Ugarte", "E. Paz, F. Rivas", "OUIS, Secretaría General, RR.HH., Admisión, Servicio Médico", "2019", "PIMS implementado parcialmente; controles de titulares inmaduros."),
    ("AUD-2024-CAM-01", "PAI-PIMS-2024", "Camaná", "interna", "2024-05-06", "2024-05-10", "Mg. Elena Paz Ugarte", "E. Paz, J. Soto", "Coordinación de filial, Soporte TI", "2019", "Filial sin procedimientos propios; depende de la sede central."),
    ("AUD-2024-MOL-01", "PAI-PIMS-2024", "Mollendo", "interna", "2024-05-20", "2024-05-24", "Ing. Fernando Rivas Arce", "F. Rivas, J. Soto", "Coordinación de filial", "2019", "Atención de titulares sin registro ni plazos."),
    ("AUD-2024-PED-01", "PAI-PIMS-2024", "El Pedregal", "interna", "2024-06-03", "2024-06-07", "Ing. Fernando Rivas Arce", "F. Rivas, E. Paz", "Coordinación de filial", "2019", "Inventario de tratamientos inexistente en la filial."),
    ("AUD-2025-CEN-01", "PAI-PIMS-2025", "Central", "interna", "2025-04-07", "2025-04-17", "Mg. Elena Paz Ugarte", "E. Paz, F. Rivas, J. Soto", "OUIS, Logística, RR.HH., Calidad, ODP", "2019", "Mejora en avisos de privacidad; nuevas NC en proveedores."),
    ("AUD-2025-CAM-01", "PAI-PIMS-2025", "Camaná", "interna", "2025-05-05", "2025-05-09", "Ing. Fernando Rivas Arce", "F. Rivas, J. Soto", "Coordinación de filial, Soporte TI", "2019", "Reincidencia en consentimiento y registros de acceso."),
    ("AUD-2025-MOL-01", "PAI-PIMS-2025", "Mollendo", "interna", "2025-05-19", "2025-05-23", "Mg. Elena Paz Ugarte", "E. Paz, J. Soto", "Coordinación de filial", "2019", "Solicitudes ARCO aún fuera de plazo."),
    ("AUD-2025-PED-01", "PAI-PIMS-2025", "El Pedregal", "interna", "2025-06-02", "2025-06-06", "Ing. Fernando Rivas Arce", "F. Rivas, E. Paz", "Coordinación de filial", "2019", "Inventario iniciado; retención sin definir."),
    ("AUD-2025-CEN-02", "PAI-PIMS-2025", "Central", "seguimiento", "2025-10-13", "2025-10-17", "Mg. Elena Paz Ugarte", "E. Paz, F. Rivas", "Seguimiento de acciones 2024", "2019", "Seguimiento: 2 NC de 2024 sin evidencia de eficacia."),
    ("AUD-2026-CEN-01", "PAI-PIMS-2026", "Central", "interna", "2026-03-09", "2026-03-20", "Mg. Elena Paz Ugarte", "E. Paz, F. Rivas, J. Soto", "OUIS, Logística, Admisión, Servicio Médico, Calidad", "2025", "Primera auditoría con ISO/IEC 27701:2025; brechas en EIPD."),
    ("AUD-2026-CAM-01", "PAI-PIMS-2026", "Camaná", "interna", "2026-04-06", "2026-04-10", "Ing. Fernando Rivas Arce", "F. Rivas, J. Soto", "Coordinación de filial, Soporte TI", "2025", "Tercer año consecutivo con NC de consentimiento: se escala."),
    ("AUD-2026-MOL-01", "PAI-PIMS-2026", "Mollendo", "interna", "2026-04-20", "2026-04-24", "Mg. Elena Paz Ugarte", "E. Paz, J. Soto", "Coordinación de filial", "2025", "ARCO mejora en plazos, falla verificación de identidad."),
    ("AUD-2026-PED-01", "PAI-PIMS-2026", "El Pedregal", "interna", "2026-05-04", "2026-05-08", "Ing. Fernando Rivas Arce", "F. Rivas, E. Paz", "Coordinación de filial", "2025", "Inventario completo; retención todavía sin aplicar."),
    ("AUD-2026-CEN-02", "PAI-PIMS-2026", "Central", "seguimiento", "2026-09-14", "2026-09-18", "Mg. Elena Paz Ugarte", "E. Paz, F. Rivas", "Seguimiento de NC acumuladas 2024–2026", "2025", "Seguimiento: 4 NC acumuladas siguen sin avance."),
]

# ---------------------------------------------------------------- hallazgos y acciones
# hallazgo: (auditoría, tema, severidad, responsable, descripción, evidencia, causa raíz, [acciones])
# acción: (texto, vencimiento, [(fecha, avance %, sustento)])
F = [
    # ---- 2024 Central
    ("AUD-2024-CEN-01", "AVISO", "mayor", "R04", "El formulario de postulación en línea recoge datos sin aviso de privacidad visible.", "Captura del formulario 2024-I; entrevista a Admisión", "El sistema de admisión se contrató sin requisitos de privacidad.",
     [("Publicar aviso de privacidad en el formulario de admisión", "2024-07-31", [("2024-05-15", 40, "Borrador del aviso revisado por la ODP"), ("2024-07-20", 100, "Aviso publicado en el portal de admisión")]),
      ("Capacitar al personal de Admisión en el aviso", "2024-08-31", [("2024-08-28", 100, "Lista de asistencia y evaluación")])]),
    ("AUD-2024-CEN-01", "DOC", "menor", "R02", "Tres procedimientos del PIMS circulan sin versión ni aprobación.", "Lista maestra incompleta", "No existía responsable de la lista maestra.",
     [("Implementar lista maestra de documentos del PIMS", "2024-09-30", [("2024-06-10", 30, "Plantilla de lista maestra"), ("2024-09-25", 100, "Lista maestra aprobada")])]),
    ("AUD-2024-CEN-01", "LOG", "menor", "R01", "El sistema académico no conserva registros de consulta a fichas de estudiantes.", "Configuración del servidor de aplicaciones", "Registros desactivados por rendimiento.",
     [("Activar y proteger registros de acceso del sistema académico", "2024-10-31", [("2024-07-01", 50, "Registros activos en módulo de matrícula"), ("2024-10-30", 100, "Registros activos en todos los módulos")]),
      ("Revisar mensualmente los registros de acceso", "2024-12-31", [("2024-12-15", 60, "Dos revisiones mensuales documentadas")])]),
    ("AUD-2024-CEN-01", "RET", "menor", "R03", "Los legajos de exdocentes se conservan sin plazo de retención definido.", "Muestra de 15 legajos", "Sin tabla de retención aprobada.",
     [("Aprobar tabla de retención de legajos", "2024-12-20", [("2024-09-01", 30, "Propuesta de tabla"), ("2025-03-10", 70, "Tabla revisada por Asesoría Legal")])]),
    ("AUD-2024-CEN-01", "CONS", "menor", "R09", "El servicio médico registra datos de salud sin consentimiento escrito en 4 de 10 historias.", "Muestra de 10 historias clínicas", "Formato de consentimiento no difundido.",
     [("Implementar formato de consentimiento para atenciones médicas", "2024-08-30", [("2024-08-20", 100, "Formato en uso; muestra de 10 historias conforme")])]),
    # ---- 2024 Camaná
    ("AUD-2024-CAM-01", "CONS", "mayor", "R06", "Las fichas de inscripción a talleres no registran consentimiento para fotografías.", "12 fichas sin cláusula", "La filial usa formatos propios no revisados.",
     [("Reemplazar fichas por el formato institucional con consentimiento", "2024-08-31", [("2024-06-20", 0, "Sin avance reportado"), ("2024-11-05", 20, "Formato recibido, sin difusión")])]),
    ("AUD-2024-CAM-01", "LOG", "menor", "R12", "Las cuentas genéricas del laboratorio impiden atribuir accesos a datos de estudiantes.", "Listado de cuentas del dominio", "Cuentas compartidas heredadas.",
     [("Eliminar cuentas genéricas y asignar cuentas nominales", "2024-09-30", [("2024-06-15", 0, "Sin avance reportado")])]),
    ("AUD-2024-CAM-01", "DOC", "menor", "R06", "La filial no recibe actualizaciones de los procedimientos del PIMS.", "Versiones obsoletas en la filial", "Sin canal formal de distribución.",
     [("Suscribir a la filial a la lista maestra de documentos", "2024-10-31", [("2024-10-20", 100, "Correo de distribución y acuse")])]),
    # ---- 2024 Mollendo
    ("AUD-2024-MOL-01", "ARCO", "mayor", "R07", "Dos solicitudes de acceso se respondieron después de 30 días hábiles y sin registro.", "Cuaderno de mesa de partes", "No existe procedimiento ARCO en la filial.",
     [("Adoptar el procedimiento ARCO institucional en la filial", "2024-09-30", [("2024-07-01", 30, "Procedimiento recibido"), ("2025-01-15", 60, "Registro de solicitudes en uso")])]),
    ("AUD-2024-MOL-01", "CAP", "menor", "R07", "El personal de mesa de partes no recibió capacitación en protección de datos.", "Registro de capacitaciones vacío", "Capacitación solo en sede central.",
     [("Capacitar al personal de mesa de partes", "2024-08-31", [("2024-08-30", 100, "Lista de asistencia 6/6")])]),
    # ---- 2024 El Pedregal
    ("AUD-2024-PED-01", "INV", "mayor", "R08", "La filial no tiene registro de actividades de tratamiento.", "Solicitud de inventario sin respuesta", "Desconocimiento del requisito.",
     [("Levantar el registro de actividades de tratamiento de la filial", "2024-10-31", [("2024-07-15", 20, "Entrevistas iniciadas"), ("2025-02-28", 50, "Borrador con 4 de 8 procesos")])]),
    ("AUD-2024-PED-01", "RET", "menor", "R08", "Expedientes de postulantes no admitidos se conservan indefinidamente.", "Archivo físico 2019–2023", "Sin regla de eliminación.",
     [("Definir y aplicar eliminación de expedientes de no admitidos", "2024-12-31", [("2024-06-20", 0, "Sin avance reportado")])]),
    # ---- 2025 Central
    ("AUD-2025-CEN-01", "DPA", "mayor", "R10", "Dos proveedores (plataforma de pagos y call center) tratan datos sin contrato de encargo.", "Contratos 2024-117 y 2024-142", "Las bases de contratación omiten cláusulas de privacidad.",
     [("Suscribir adendas de encargo de tratamiento con ambos proveedores", "2025-08-31", [("2025-06-10", 50, "Adenda firmada con plataforma de pagos"), ("2025-12-01", 50, "Call center sin firmar")]),
      ("Incluir cláusulas de privacidad en las bases estándar", "2025-09-30", [("2025-09-25", 100, "Bases estándar actualizadas")])]),
    ("AUD-2025-CEN-01", "LOG", "menor", "R01", "Los registros de acceso existen pero no se revisan desde enero.", "Bitácora de revisiones", "Personal reasignado.",
     [("Automatizar alertas sobre accesos masivos a fichas", "2025-09-30", [("2025-07-01", 40, "Reglas de alerta en pruebas"), ("2025-11-20", 80, "Alertas activas en producción")])]),
    ("AUD-2025-CEN-01", "RET", "menor", "R03", "La tabla de retención sigue sin aprobación formal (reincide de 2024).", "Expediente de la tabla", "Pendiente de opinión legal.",
     [("Obtener resolución de aprobación de la tabla de retención", "2025-08-29", [("2025-05-02", 20, "Expediente remitido a Asesoría Legal")])]),
    ("AUD-2025-CEN-01", "NC", "menor", "R11", "Las acciones correctivas de 2024 se cierran sin verificar eficacia.", "Registro de NC 2024", "El formato no tenía campo de eficacia.",
     [("Agregar verificación de eficacia al registro de no conformidades", "2025-07-31", [("2025-07-28", 100, "Formato v2 con campo de eficacia")])]),
    ("AUD-2025-CEN-01", "CAP", "menor", "R03", "El 40 % del personal administrativo nuevo no recibió inducción en privacidad.", "Listas de inducción 2024-II", "Inducción no obligatoria.",
     [("Incorporar módulo de privacidad en la inducción obligatoria", "2025-10-31", [("2025-08-15", 50, "Módulo diseñado"), ("2025-10-30", 100, "Módulo en la inducción")])]),
    # ---- 2025 Camaná (reincidencia)
    ("AUD-2025-CAM-01", "CONS", "mayor", "R06", "Persisten fichas sin consentimiento para fotografías (reincide de 2024).", "9 fichas de 2025 sin cláusula", "La acción de 2024 no se implementó.",
     [("Retirar formatos propios y usar exclusivamente el institucional", "2025-07-31", [("2025-05-20", 0, "Sin avance reportado")])]),
    ("AUD-2025-CAM-01", "LOG", "mayor", "R12", "Siguen activas 5 cuentas genéricas con acceso a datos de estudiantes (reincide de 2024).", "Listado de cuentas 2025", "Falta de licencias nominales.",
     [("Deshabilitar cuentas genéricas y documentar excepciones", "2025-08-31", [("2025-06-01", 0, "Sin avance reportado")])]),
    ("AUD-2025-CAM-01", "ARCO", "menor", "R06", "No se registra la fecha de recepción de solicitudes de titulares.", "Cuaderno de mesa de partes", "Formato de registro incompleto.",
     [("Usar el registro ARCO institucional con fecha de recepción", "2025-08-31", [("2025-08-10", 50, "Registro en uso parcial")])]),
    # ---- 2025 Mollendo
    ("AUD-2025-MOL-01", "ARCO", "mayor", "R07", "Una solicitud de cancelación se atendió en 45 días hábiles (reincide de 2024).", "Expediente de solicitud 2025-03", "Sin control de plazos.",
     [("Implementar alerta de vencimiento de solicitudes ARCO", "2025-09-30", [("2025-07-01", 30, "Hoja de control de plazos"), ("2025-12-10", 60, "Alerta en correo institucional")])]),
    ("AUD-2025-MOL-01", "AVISO", "menor", "R07", "El aviso de privacidad de la filial cita la norma derogada D.S. 003-2013-JUS.", "Aviso impreso en mesa de partes", "No se actualizó tras el nuevo reglamento.",
     [("Actualizar el aviso al D.S. 016-2024-JUS", "2025-07-31", [("2025-07-15", 100, "Aviso actualizado y publicado")])]),
    # ---- 2025 El Pedregal
    ("AUD-2025-PED-01", "INV", "menor", "R08", "El registro de tratamientos omite 4 de 8 procesos (reincide de 2024).", "Borrador de registro", "Levantamiento incompleto.",
     [("Completar el registro con los 8 procesos de la filial", "2025-10-31", [("2025-08-01", 60, "6 de 8 procesos"), ("2025-10-29", 100, "Registro completo validado por la ODP")])]),
    ("AUD-2025-PED-01", "RET", "menor", "R08", "Siguen sin eliminarse expedientes de no admitidos de 2019–2023 (reincide de 2024).", "Archivo físico", "Sin acta de eliminación aprobada.",
     [("Aprobar acta de eliminación y ejecutarla", "2025-11-30", [("2025-06-10", 0, "Sin avance reportado")])]),
    # ---- 2025 seguimiento Central
    ("AUD-2025-CEN-02", "RET", "mayor", "R03", "Seguimiento: la tabla de retención de 2024 sigue sin aprobarse tras 14 meses.", "Expediente sin resolución", "Falta de priorización.",
     [("Emitir resolución de la tabla de retención", "2025-12-31", [("2025-11-15", 40, "Proyecto de resolución")])]),
    ("AUD-2025-CEN-02", "NC", "menor", "R06", "Seguimiento: la filial Camaná no reportó avance de sus acciones de 2024.", "Registro de NC", "Sin seguimiento local.",
     [("Reportar mensualmente el avance de acciones a Calidad", "2025-12-15", [("2025-10-20", 0, "Sin avance reportado")])]),
    # ---- 2026 Central (ISO/IEC 27701:2025)
    ("AUD-2026-CEN-01", "EIPD", "mayor", "R01", "El nuevo sistema de matrícula con reconocimiento facial se implantó sin evaluación de impacto.", "Acta de puesta en producción 2026-01", "La EIPD no figura en el ciclo de desarrollo.",
     [("Realizar la EIPD del sistema de matrícula", "2026-06-30", [("2026-04-10", 30, "Metodología aprobada"), ("2026-08-20", 70, "Borrador de EIPD")]),
      ("Incluir la EIPD como puerta en el ciclo de desarrollo", "2026-07-31", [("2026-07-30", 100, "Procedimiento de desarrollo v3")])]),
    ("AUD-2026-CEN-01", "DPA", "menor", "R10", "El contrato con el call center sigue sin cláusula de encargo (reincide de 2025).", "Contrato 2024-142", "El proveedor rechaza la adenda.",
     [("Renegociar o reemplazar el servicio de call center", "2026-08-31", [("2026-05-15", 30, "Carta notarial al proveedor"), ("2026-10-01", 50, "Convocatoria de reemplazo")])]),
    ("AUD-2026-CEN-01", "CONS", "menor", "R04", "El consentimiento para uso de imagen en admisión 2026 no permite retirarlo en línea.", "Formulario 2026-I", "Requisito nuevo no incorporado.",
     [("Agregar opción de retiro del consentimiento en el portal", "2026-07-31", [("2026-06-30", 100, "Opción publicada")])]),
    ("AUD-2026-CEN-01", "RET", "mayor", "R03", "La tabla de retención no se aprueba desde 2024 (tercer año).", "Expediente sin resolución", "Falta de priorización de la alta dirección.",
     [("Aprobar la tabla de retención por resolución rectoral", "2026-06-30", [("2026-03-25", 0, "Sin avance reportado")])]),
    ("AUD-2026-CEN-01", "CAP", "menor", "R09", "El personal del servicio médico no fue evaluado tras la capacitación.", "Registro sin evaluaciones", "Capacitación sin evaluación.",
     [("Evaluar la eficacia de la capacitación del servicio médico", "2026-09-30", [("2026-09-15", 100, "Evaluaciones con nota ≥ 14")])]),
    # ---- 2026 Camaná (tercer año: escalamiento)
    ("AUD-2026-CAM-01", "CONS", "mayor", "R06", "Tercer año consecutivo con fichas sin consentimiento para fotografías.", "11 fichas de 2026", "Resistencia al cambio en la coordinación.",
     [("Implantar el formato institucional y retirar formatos propios", "2026-06-30", [("2026-04-20", 0, "Sin avance reportado")]),
      ("Capacitar al personal de la filial en consentimiento", "2026-07-31", [("2026-05-10", 0, "Sin avance reportado")])]),
    ("AUD-2026-CAM-01", "LOG", "mayor", "R12", "Las cuentas genéricas siguen activas (tercer año).", "Listado de cuentas 2026", "Sin presupuesto de licencias.",
     [("Deshabilitar cuentas genéricas", "2026-06-30", [("2026-05-30", 20, "2 de 5 cuentas deshabilitadas")])]),
    ("AUD-2026-CAM-01", "ARCO", "menor", "R06", "El registro ARCO se usa en papel y no se consolida con la sede central.", "Cuaderno 2026", "Sin acceso al sistema central.",
     [("Migrar el registro ARCO al sistema central", "2026-08-31", [("2026-08-30", 40, "Usuario creado, migración parcial")])]),
    # ---- 2026 Mollendo
    ("AUD-2026-MOL-01", "ARCO", "menor", "R07", "No se verifica la identidad del solicitante antes de entregar copias.", "2 expedientes 2026", "El procedimiento no exige verificación.",
     [("Incorporar verificación de identidad al procedimiento ARCO", "2026-07-31", [("2026-07-20", 100, "Procedimiento v2 aplicado")])]),
    ("AUD-2026-MOL-01", "RET", "menor", "R07", "Fichas de atención de bienestar se guardan en carpetas compartidas sin plazo.", "Carpeta compartida de la filial", "Sin regla de retención digital.",
     [("Mover fichas a repositorio con retención automática", "2026-09-30", [("2026-08-01", 30, "Repositorio creado"), ("2026-11-10", 60, "60 % migrado")])]),
    # ---- 2026 El Pedregal
    ("AUD-2026-PED-01", "RET", "mayor", "R08", "Siguen sin eliminarse expedientes de no admitidos (tercer año).", "Archivo físico 2019–2025", "Sin acta de eliminación.",
     [("Ejecutar la eliminación con acta y testigos", "2026-07-31", [("2026-05-15", 0, "Sin avance reportado")])]),
    ("AUD-2026-PED-01", "CAP", "menor", "R08", "El nuevo personal de la filial no recibió inducción en privacidad.", "Listas 2026-I", "Rotación de personal.",
     [("Aplicar el módulo de inducción en privacidad", "2026-06-30", [("2026-06-25", 100, "Lista de asistencia 8/8 y evaluación")])]),
    # ---- 2026 seguimiento Central (septiembre)
    ("AUD-2026-CEN-02", "NC", "mayor", "R06", "Seguimiento: Camaná acumula 5 acciones sin avance desde 2024.", "Registro de NC 2024–2026", "Falta de compromiso de la coordinación.",
     [("Presentar plan de recuperación aprobado por el Vicerrectorado", "2026-10-31", [("2026-09-30", 0, "Sin avance reportado")])]),
    ("AUD-2026-CEN-02", "DOC", "menor", "R02", "La lista maestra no incorpora los procedimientos actualizados a la edición 2025.", "Lista maestra v4", "Transición de norma en curso.",
     [("Actualizar la lista maestra a ISO/IEC 27701:2025", "2026-11-30", [("2026-10-15", 50, "12 de 24 documentos migrados")])]),
    ("AUD-2026-CEN-02", "LOG", "menor", "R01", "Las alertas de accesos masivos no cubren el nuevo sistema de matrícula.", "Configuración del SIEM", "Sistema nuevo fuera del alcance de las alertas.",
     [("Extender alertas al sistema de matrícula", "2027-01-31", [("2026-11-20", 40, "Reglas definidas")])]),
]


def q(v):
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    return "'" + str(v).replace("'", "''") + "'"


def status_of(p):
    return "C" if p == 100 else "E" if p > 0 else "P"


def main():
    out = []
    w = out.append
    w("-- GENERADO por database/seeds/generar_g4_seed.py · NO editar a mano.")
    w("-- Datos SINTÉTICOS de la UNSA 2024–2026 para G4 (Audits + Actions). Nombres y correos ficticios (.invalid).")
    w("-- Aplicar como administrador después de 003/004 y de los grants (04_g4_write.sql). Idempotente.")
    w("BEGIN;")
    w("SET LOCAL TIME ZONE 'America/Lima';")
    w("SELECT pg_advisory_xact_lock(hashtext('pims.g4.seed'));")
    w("")
    w("INSERT INTO demo.auth_user(password,is_superuser,username,first_name,last_name,email,is_staff,is_active,date_joined)")
    w("VALUES ('!',false,'g4_seed_sintetico','Auditor','Sintético','auditor@pims-demo.invalid',false,false,now())")
    w("ON CONFLICT (username) DO NOTHING;")
    w("")
    w("-- Retira la semilla anterior (G4-SYN-*), que solo tenía 3 hallazgos repetidos por auditoría.")
    w("""DO $$
DECLARE ids bigint[];
BEGIN
  SELECT array_agg(p.id) INTO ids FROM demo.core_auditactionplan p
    JOIN demo.core_auditfinding f ON f.id=p.finding_id JOIN demo.core_audit a ON a.id=f.audit_id
    WHERE a.audit_code LIKE 'G4-SYN-%';
  IF ids IS NOT NULL THEN
    DELETE FROM demo.g4_notice WHERE action_id = ANY(ids);
    DELETE FROM demo.g4_action_history WHERE action_id = ANY(ids);
    DELETE FROM demo.g4_action_context WHERE action_id = ANY(ids);
    DELETE FROM demo.core_auditactionplan WHERE id = ANY(ids);
  END IF;
  DELETE FROM demo.g4_finding_context WHERE finding_id IN (SELECT f.id FROM demo.core_auditfinding f
    JOIN demo.core_audit a ON a.id=f.audit_id WHERE a.audit_code LIKE 'G4-SYN-%');
  DELETE FROM demo.core_auditfinding WHERE audit_id IN (SELECT id FROM demo.core_audit WHERE audit_code LIKE 'G4-SYN-%');
  DELETE FROM demo.g4_audit_context WHERE audit_id IN (SELECT id FROM demo.core_audit WHERE audit_code LIKE 'G4-SYN-%');
  DELETE FROM demo.core_audit WHERE audit_code LIKE 'G4-SYN-%';
END $$;""")
    w("")
    w("-- Programas de auditoría (ISO 19011:2018 5.4)")
    for code, anio, ver, obj, crit, ries, resp, apr, fecha in PROGRAMS:
        w("INSERT INTO demo.g4_audit_program(code,anio,version,objetivo,criterios,riesgos,responsable,aprobado_por,aprobado_en) VALUES "
          f"({q(code)},{anio},{q(ver)},{q(obj)},{q(crit)},{q(ries)},{q(resp)},{q(apr)},{q(fecha.isoformat())}) ON CONFLICT (code) DO NOTHING;")
    w("")
    w("-- Responsables ficticios")
    for code, (nom, cargo, unidad, sede, mail, jefe_u, jefe_mail) in RESP.items():
        w("INSERT INTO demo.g4_responsible(code,nombre,cargo,unidad,sede,email,jefe_nombre,jefe_email) VALUES "
          f"({q(code)},{q(nom)},{q(cargo)},{q(unidad)},{q(sede)},{q(mail + '@pims-demo.invalid')},"
          f"{q(JEFE_NOMBRE[jefe_mail])},{q(jefe_mail + '@pims-demo.invalid')}) ON CONFLICT (code) DO NOTHING;")
    w("")
    w("-- Auditorías (core_audit) + contexto G4 (plan ISO 19011 6.3.2, informe 6.5)")
    for code, prog, sede, tipo, ini, fin, lider, equipo, areas, ed, concl in AUD:
        name = ("Auditoría de seguimiento" if tipo == "seguimiento" else "Auditoría interna PIMS") + f" · {sede} {ini[:4]}"
        scope = f"Tratamientos de datos personales de {areas}" if tipo == "interna" else areas
        objective = ("Verificar la eficacia de las acciones correctivas (ISO 19011:2018 6.7)" if tipo == "seguimiento"
                     else f"Evaluar la conformidad con ISO/IEC 27701:{ed} y la Ley 29733")
        w("INSERT INTO demo.core_audit(created_at,updated_at,is_deleted,audit_code,audit_type,name,scope,objective,"
          "start_date,end_date,lead_auditor,audit_team,involved_areas,status,progress,created_by_id) "
          f"SELECT {q(ini + ' 08:00')},{q(fin + ' 18:00')},false,{q(code)},'I',{q(name)},{q(scope)},{q(objective)},"
          f"{q(ini)},{q(fin)},{q(lider)},{q(equipo)},{q(areas)},'C',100,u.id FROM demo.auth_user u "
          "WHERE u.username='g4_seed_sintetico' ON CONFLICT (audit_code) DO NOTHING;")
        w("INSERT INTO demo.g4_audit_context(audit_id,sede,sintetico,program_id,tipo,norma_edicion,plan_version,conclusion) "
          f"SELECT a.id,{q(sede)},true,p.id,{q(tipo)},{q('ISO/IEC 27701:' + ed)},'1.0',{q(concl)} "
          f"FROM demo.core_audit a, demo.g4_audit_program p WHERE a.audit_code={q(code)} AND p.code={q(prog)} "
          "ON CONFLICT (audit_id) DO NOTHING;")
    w("")
    edition = {a[0]: a[9] for a in AUD}
    start = {a[0]: a[4] for a in AUD}
    pos = {}
    plan_items = {}
    w("-- Hallazgos (core_auditfinding) y acciones (core_auditactionplan) con historial de avance")
    for audit, tema, sev, resp, desc, evid, causa, actions in F:
        pos[audit] = pos.get(audit, 0) + 1
        n = pos[audit]
        ed = edition[audit]
        titulo, r19, r25 = TEMA[tema]
        req = r25 if ed == "2025" else r19
        norma = f"ISO/IEC 27701:{ed}"
        if tema == "LOG" and ed == "2025":
            desc_full = desc + " (control de seguridad ISO/IEC 27002:2022 8.15)"
        else:
            desc_full = desc
        plan_items.setdefault(audit, []).append((req, titulo, norma))
        sel_f = (f"(SELECT f.id FROM demo.core_auditfinding f JOIN demo.core_audit a ON a.id=f.audit_id "
                 f"WHERE a.audit_code={q(audit)} AND f.position={n})")
        w("INSERT INTO demo.core_auditfinding(classification,description,evidence,position,audit_id) "
          f"SELECT 'N',{q(desc_full)},{q(evid)},{n},a.id FROM demo.core_audit a WHERE a.audit_code={q(audit)} "
          f"AND NOT EXISTS (SELECT 1 FROM demo.core_auditfinding f WHERE f.audit_id=a.id AND f.position={n});")
        w("INSERT INTO demo.g4_finding_context(finding_id,norma,requisito,severidad,tema,causa_raiz) "
          f"SELECT {sel_f},{q(norma)},{q(req)},{q(sev)},{q(titulo)},{q(causa)} ON CONFLICT (finding_id) DO NOTHING;")
        for k, (texto, due, hist) in enumerate(actions, 1):
            last = hist[-1][1]
            closed = next((d for d, p, _ in hist if p == 100), None)
            sel_a = f"(SELECT p.id FROM demo.core_auditactionplan p WHERE p.finding_id={sel_f} AND p.position={k})"
            w("INSERT INTO demo.core_auditactionplan(action_plan,responsible,due_date,status,progress,closed_at,position,finding_id) "
              f"SELECT {q(texto)},{q(RESP[resp][0] + ' · ' + RESP[resp][2])},{q(due)},{q(status_of(last))},{last},"
              f"{q(closed)},{k},{sel_f} WHERE NOT EXISTS (SELECT 1 FROM demo.core_auditactionplan p "
              f"WHERE p.finding_id={sel_f} AND p.position={k});")
            w("INSERT INTO demo.g4_action_context(action_id,email,responsible_id) "
              f"SELECT {sel_a},r.email,r.id FROM demo.g4_responsible r WHERE r.code={q(resp)} ON CONFLICT (action_id) DO NOTHING;")
            for d, p, ev in hist:
                w("INSERT INTO demo.g4_action_history(action_id,progress,evidence,actor,created_at) "
                  f"SELECT {sel_a},{p},{q('[SINTÉTICO] ' + ev)},'g4_seed_sintetico',{q(d + ' 10:00')} "
                  f"WHERE NOT EXISTS (SELECT 1 FROM demo.g4_action_history h WHERE h.action_id={sel_a} "
                  f"AND h.created_at={q(d + ' 10:00')}::timestamptz);")
    w("")
    w("-- Plan de auditoría: criterios de la lista de verificación (core_auditchecklistitem)")
    for audit, items in plan_items.items():
        seen = []
        for req, titulo, norma in items:
            if (req, titulo) not in seen:
                seen.append((req, titulo))
        for i, (req, titulo) in enumerate(seen, 1):
            norma = f"ISO/IEC 27701:{edition[audit]}"
            w("INSERT INTO demo.core_auditchecklistitem(source_requirement_code,process,standard,requirement,textual_evidence,position,audit_id) "
              f"SELECT {q(req)},{q(titulo)},{q(norma)},{q('Verificar ' + titulo.lower() + ' según ' + norma + ' ' + req)},"
              f"{q('Muestra definida en el plan (ISO 19011:2018 6.3.2)')},{i},a.id FROM demo.core_audit a "
              f"WHERE a.audit_code={q(audit)} AND NOT EXISTS (SELECT 1 FROM demo.core_auditchecklistitem c "
              f"WHERE c.audit_id=a.id AND c.position={i});")
    w("COMMIT;")
    print("\n".join(out))


if __name__ == "__main__":
    main()
