#!/usr/bin/env python3
"""Genera database/seeds/g8_incidentes.sql (datos sintéticos del Grupo 8, UNSA 2024-2026).

Enfoque SDD: primero las preguntas que se haran al agente en la demo (ver database/seeds/README.md),
despues el escenario que las hace contestables. Todo es ficticio: personas, correos (.example) y cifras.

Uso:  python database/seeds/generadores/g8_incidentes.py > database/seeds/g8_incidentes.sql
Es determinista (semilla fija): regenerar no cambia el resultado.
"""
import json
import random
from datetime import date, datetime, time, timedelta

rng = random.Random(8)
HOY = date(2026, 12, 6)  # fecha de referencia del escenario (pendientes vencidas / por vencer)
TZ = "-05"

# ---------------------------------------------------------------- catalogos
SEDES = {
    "central": ("UNSA - Sede Central", "Arequipa", "Arequipa", "Arequipa"),
    "camana": ("UNSA - Filial Camaná", "Arequipa", "Camaná", "Camaná"),
    "mollendo": ("UNSA - Filial Mollendo", "Arequipa", "Islay", "Mollendo"),
    "pedregal": ("UNSA - Filial El Pedregal", "Arequipa", "Caylloma", "Majes"),
}

# Personas ficticias. (nombre, correo)
P = {
    "huanca": ("Ing. Marcos Huanca (OUIS - Seguridad de la Información)", "marcos.huanca@unsa.example"),
    "condori": ("Ing. Lucía Condori (OUIS - Infraestructura)", "lucia.condori@unsa.example"),
    "odp": ("Abg. Carmen Ccori (Oficial de Datos Personales)", "odp@unsa.example"),
    "mamani": ("Lic. Jorge Mamani (Bienestar Universitario)", "jorge.mamani@unsa.example"),
    "paredes": ("CPC. Elena Paredes (Recursos Humanos)", "elena.paredes@unsa.example"),
    "admisión": ("Mg. Inés Flores (Dirección de Admisión)", "ines.flores@unsa.example"),
    "camana": ("Mg. Ana Cutipa (Coordinación Filial Camaná)", "ana.cutipa@unsa.example"),
    "mollendo": ("Lic. Pedro Chura (Coordinación Filial Mollendo)", "pedro.chura@unsa.example"),
    "pedregal": ("Ing. Rosa Apaza (Coordinación Filial El Pedregal)", "rosa.apaza@unsa.example"),
}
COORD = {"central": "huanca", "camana": "camana", "mollendo": "mollendo", "pedregal": "pedregal"}

# Escenarios. kind: B = evento bloqueado (sin incidente), I = incidente sin datos personales, D = brecha de datos personales.
# acciones: (tipo, descripcion, responsable, dias desde la deteccion).
# tipo de accion: C contención, E erradicación, R recuperación, N notificación, P prevención.
SC = {
    "phish_bloq": dict(tipo="FR", kind="B", sev="B", imp="B", titulo="Phishing masivo bloqueado por el filtro de correo",
                       sist="Correo institucional", tratamiento="Cuentas de correo institucional", datos=[],
                       cid=(False, False, False), resp="huanca",
                       desc="Campaña de correos que suplantan a la Oficina de Admisión. El filtro los retuvo; ningún usuario hizo clic.",
                       acciones=[("C", "Bloquear dominio y remitentes del correo malicioso", "huanca", 0)]),
    "mfa_bloq": dict(tipo="IN", kind="B", sev="B", imp="B", titulo="Intentos de acceso a VPN/SISACAD bloqueados",
                     sist="VPN / SISACAD", tratamiento="Cuentas de docentes", datos=[],
                     cid=(False, False, False), resp="huanca",
                     desc="Intentos repetidos de inicio de sesión desde IP extranjeras; el bloqueo por intentos fallidos los detuvo.",
                     acciones=[("C", "Bloquear rango de IP en el firewall perimetral", "huanca", 0)]),
    "av_bloq": dict(tipo="MA", kind="B", sev="B", imp="B", titulo="Archivo malicioso eliminado por el antivirus",
                    sist="Estaciones de trabajo", tratamiento="Equipos administrativos", datos=[],
                    cid=(False, False, False), resp="condori",
                    desc="El antivirus eliminó un adjunto con macro maliciosa antes de su ejecución.",
                    acciones=[("E", "Verificar que el equipo no tenga rastros del archivo", "condori", 1)]),
    "phish_cred": dict(tipo="FR", kind="D", sev="M", imp="M", titulo="Docentes entregan credenciales en phishing",
                       sist="SISACAD", tratamiento="Estudiantes y egresados (notas)", datos=["nombres", "dni", "notas"],
                       cid=(True, False, False), resp="huanca", sujetos=(150, 900),
                       desc="Docentes introdujeron su usuario y clave en un sitio falso; con una cuenta se consultaron libretas de notas.",
                       medidas=["restablecimiento de credenciales", "cierre de sesiones activas"],
                       acciones=[("C", "Restablecer credenciales y cerrar sesiones de las cuentas afectadas", "huanca", 0),
                                 ("N", "Notificar a la ANPD (art. 34 del Reglamento)", "odp", 2),
                                 ("P", "Activar MFA para cuentas docentes del SISACAD", "condori", 21),
                                 ("P", "Taller de concientización sobre phishing para docentes", "odp", 30)]),
    "correo_cc": dict(tipo="FU", kind="D", sev="M", imp="M", titulo="Correo masivo con destinatarios visibles / lista enviada por error",
                      sist="Correo institucional", tratamiento="Estudiantes y egresados", datos=["nombres", "dni", "correo"],
                      cid=(True, False, False), resp="coord", sujetos=(80, 1200),
                      desc="Se envió un correo con copia visible (CC en lugar de CCO) o con una lista de alumnos adjunta al destinatario equivocado.",
                      medidas=["solicitud de eliminación al destinatario"],
                      acciones=[("C", "Solicitar por escrito la eliminación del correo a los destinatarios", "coord", 1),
                                ("N", "Notificar a la ANPD (art. 34 del Reglamento)", "odp", 2),
                                ("N", "Comunicar a los titulares afectados", "coord", 5),
                                ("P", "Capacitar al personal en el uso de CCO y listas de distribucion", "odp", 30)]),
    "laptop": dict(tipo="FI", kind="D", sev="A", imp="A", titulo="Robo de laptop con fichas de apoyo psicopedagógico",
                   sist="Laptops institucionales", tratamiento="Apoyo psicopedagógico y servicio social",
                   datos=["nombres", "dni", "salud", "situación económica"], cid=(True, False, True), resp="mamani",
                   sujetos=(40, 160), sensibles=True,
                   desc="Robo de una laptop de Bienestar con fichas y notas de sesión en carpeta local, sin cifrado de disco.",
                   medidas=["denuncia policial", "intento de borrado remoto"],
                   acciones=[("C", "Intentar borrado remoto y cambiar credenciales del equipo", "mamani", 0),
                             ("N", "Notificar a la ANPD (datos sensibles)", "odp", 2),
                             ("N", "Comunicar a los titulares afectados", "mamani", 7),
                             ("P", "Cifrar discos de laptops con datos personales", "condori", 45)]),
    "drive": dict(tipo="FU", kind="D", sev="M", imp="M", titulo="Carpeta en la nube con enlace público (planilla CAS)",
                  sist="Almacenamiento en la nube", tratamiento="Personal docente y administrativo",
                  datos=["nombres", "dni", "cuenta bancaria", "remuneración"], cid=(True, False, False), resp="paredes",
                  sujetos=(120, 330),
                  desc="Una carpeta con planillas del personal CAS quedó accesible con enlace público durante varios días.",
                  medidas=["retiro del enlace público"],
                  acciones=[("C", "Retirar el enlace público y revisar accesos registrados", "paredes", 0),
                            ("N", "Notificar a la ANPD (art. 34 del Reglamento)", "odp", 2),
                            ("P", "Aprobar y difundir la política de compartición de archivos", "paredes", 40)]),
    "notas": dict(tipo="AL", kind="D", sev="A", imp="A", titulo="Cambio indebido de notas desde cuenta de docente",
                  sist="SISACAD", tratamiento="Estudiantes y egresados (notas)", datos=["nombres", "dni", "notas"],
                  cid=(False, True, False), resp="huanca", sujetos=(10, 60),
                  desc="El registro de auditoría del SISACAD muestra modificaciones de notas fuera del período, con la cuenta de un docente jubilado.",
                  medidas=["baja de la cuenta", "restauración de notas desde respaldo"],
                  acciones=[("C", "Dar de baja la cuenta y bloquear modificaciones fuera de período", "huanca", 0),
                            ("R", "Restaurar las notas originales desde el respaldo", "condori", 3),
                            ("N", "Notificar a la ANPD (art. 34 del Reglamento)", "odp", 2),
                            ("P", "Baja periodica de cuentas de docentes jubilados", "condori", 30)]),
    "ransom": dict(tipo="MA", kind="D", sev="V", imp="A", titulo="Ransomware en servidor del Registro Académico",
                   sist="SRV-SISACAD-DB", tratamiento="Estudiantes y egresados", datos=["nombres", "dni", "notas", "domicilio"],
                   cid=(True, False, True), resp="huanca", sujetos=(8000, 24000),
                   desc="Cifrado de archivos en servidores del Registro Académico con nota de rescate y posible exfiltracion previa.",
                   medidas=["aislamiento de red", "restauración desde respaldo"],
                   acciones=[("C", "Aislar los servidores afectados de la red", "huanca", 0),
                             ("E", "Erradicar el malware y rotar credenciales privilegiadas", "huanca", 3),
                             ("N", "Notificar a la ANPD (art. 34 del Reglamento)", "odp", 2),
                             ("R", "Restaurar servicios desde respaldo verificado", "condori", 14),
                             ("P", "Segmentar la red y probar la restauración del respaldo", "condori", 60)]),
    "ddos": dict(tipo="DI", kind="I", sev="M", imp="M", titulo="Denegación de servicio en el portal de matrícula",
                 sist="Matrícula en línea", tratamiento="Matrícula", datos=[], cid=(False, False, True), resp="huanca",
                 desc="Tráfico anómalo saturó el portal de matrícula durante el período de inscripcion. No hubo acceso a datos.",
                 medidas=["filtrado de tráfico con el proveedor de internet"],
                 acciones=[("C", "Filtrar tráfico con el proveedor de internet", "huanca", 0),
                           ("P", "Contratar mitigación de DDoS para el período de matrícula", "condori", 30),
                           ("E", "Ajustar reglas de límite de peticiones en el balanceador", "huanca", 5)]),
    "sqli": dict(tipo="IN", kind="D", sev="A", imp="A", titulo="Inyección SQL en el portal de admisión",
                 sist="Portal de admisión", tratamiento="Postulantes a admisión", datos=["nombres", "dni", "correo", "discapacidad"],
                 cid=(True, False, False), resp="huanca", sujetos=(300, 2500), sensibles=True,
                 desc="Explotación de un parámetro sin validar en el portal de admisión; consulta de datos de postulantes.",
                 medidas=["parche de la consulta vulnerable", "bloqueo de IP atacante"],
                 acciones=[("C", "Bloquear la IP atacante y deshabilitar el formulario vulnerable", "huanca", 0),
                           ("E", "Corregir la validación de parametros y publicar el parche", "condori", 4),
                           ("N", "Notificar a la ANPD (datos sensibles)", "odp", 2),
                           ("P", "Instalar un firewall de aplicaciones web (WAF)", "condori", 45)]),
    "proveedor": dict(tipo="PR", kind="D", sev="M", imp="M", titulo="Aviso de brecha del proveedor de Aulas Virtuales",
                      sist="Aulas Virtuales (proveedor)", tratamiento="Aulas Virtuales", datos=["nombres", "correo", "calificaciones"],
                      cid=(True, False, False), resp="odp", sujetos=(2000, 25000),
                      desc="El proveedor avisó de acceso no autorizado a su plataforma que aloja las Aulas Virtuales de la UNSA.",
                      medidas=["exigir informe forense al proveedor"],
                      acciones=[("C", "Exigir al proveedor el informe de contención segun el DPA", "odp", 1),
                                ("N", "Notificar a la ANPD (art. 34 del Reglamento)", "odp", 2),
                                ("P", "Revisar y reforzar la clausula de notificación de brechas del DPA", "odp", 30)]),
    "falla_resp": dict(tipo="DI", kind="I", sev="M", imp="M", titulo="Caída de servidor sin respaldo restaurable",
                       sist="Servidores de archivos", tratamiento="Documentos administrativos", datos=[], cid=(False, False, True),
                       resp="condori",
                       desc="Falla de disco en un servidor de archivos; el último respaldo no pudo restaurarse completo.",
                       medidas=["recuperación parcial desde respaldo"],
                       acciones=[("R", "Recuperar archivos desde el respaldo disponible", "condori", 3),
                                 ("P", "Programar pruebas trimestrales de restauración", "condori", 30)]),
    "insider": dict(tipo="IS", kind="D", sev="M", imp="M", titulo="Consulta indebida de datos de matrícula por personal",
                    sist="Matrícula en línea", tratamiento="Estudiantes y egresados", datos=["nombres", "dni", "domicilio"],
                    cid=(True, False, False), resp="coord", sujetos=(5, 40),
                    desc="Un trabajador consultó y extrajo datos de estudiantes sin necesidad funcional.",
                    medidas=["retiro de permisos", "proceso disciplinario"],
                    acciones=[("C", "Retirar permisos de acceso al trabajador", "huanca", 0),
                              ("N", "Notificar a la ANPD (art. 34 del Reglamento)", "odp", 2),
                              ("P", "Revisar perfiles de acceso por funcion", "huanca", 30)]),
    "usb": dict(tipo="FI", kind="D", sev="M", imp="M", titulo="Pérdida de USB con actas escaneadas",
                sist="Medios removibles", tratamiento="Estudiantes y egresados (actas)", datos=["nombres", "dni", "notas"],
                cid=(True, False, True), resp="coord", sujetos=(60, 300),
                desc="Se extravio un USB con actas escaneadas, sin cifrado.",
                medidas=["búsqueda del dispositivo"],
                acciones=[("C", "Buscar el dispositivo y registrar la perdida", "coord", 1),
                          ("N", "Notificar a la ANPD (art. 34 del Reglamento)", "odp", 2),
                          ("P", "Prohibir USB sin cifrar para datos personales", "huanca", 30)]),
}

# Plan por anio: (clave de escenario, sede, marca). Marcas: L = notificación fuera de 48 h; O = sigue abierto (pendientes).
PLAN = {
    2024: [("phish_bloq", "central", ""), ("phish_bloq", "central", ""), ("mfa_bloq", "central", ""),
           ("av_bloq", "central", ""), ("mfa_bloq", "mollendo", ""),
           ("phish_cred", "central", "L"), ("correo_cc", "camana", "L"), ("correo_cc", "pedregal", ""),
           ("laptop", "mollendo", ""), ("ddos", "central", ""), ("falla_resp", "central", ""),
           ("insider", "camana", ""), ("usb", "pedregal", ""), ("phish_cred", "central", "")],
    2025: [("phish_bloq", "central", ""), ("mfa_bloq", "central", ""), ("av_bloq", "mollendo", ""),
           ("phish_bloq", "camana", ""), ("av_bloq", "central", ""), ("mfa_bloq", "pedregal", ""),
           ("phish_cred", "central", ""), ("correo_cc", "camana", ""), ("correo_cc", "pedregal", ""),
           ("notas", "central", ""), ("drive", "central", "O"), ("sqli", "central", "O"),
           ("ddos", "central", ""), ("falla_resp", "mollendo", ""), ("laptop", "mollendo", "L"),
           ("proveedor", "central", ""), ("usb", "camana", "")],
    2026: [("phish_bloq", "central", ""), ("mfa_bloq", "central", ""), ("av_bloq", "central", ""),
           ("phish_bloq", "mollendo", ""), ("mfa_bloq", "camana", ""), ("av_bloq", "pedregal", ""),
           ("phish_bloq", "central", ""),
           ("phish_cred", "central", ""), ("correo_cc", "camana", ""), ("notas", "central", ""),
           ("drive", "pedregal", "L"), ("insider", "central", ""), ("falla_resp", "central", ""),
           ("ransom", "central", "O"), ("laptop", "central", "O"), ("correo_cc", "camana", "O"),
           ("phish_cred", "central", "O"), ("proveedor", "central", "O"), ("ddos", "mollendo", "O")],
}
# Fechas fijas para los casos abiertos (ver README: son los de la demo de acciones pendientes).
FECHAS_ABIERTOS = {
    ("ransom", 2026): date(2026, 10, 3), ("laptop", 2026): date(2026, 10, 22),
    ("correo_cc", 2026, "O"): date(2026, 11, 10), ("phish_cred", 2026, "O"): date(2026, 11, 18),
    ("proveedor", 2026): date(2026, 11, 27), ("ddos", 2026): date(2026, 12, 3),
    ("drive", 2025): date(2025, 11, 12), ("sqli", 2025): date(2025, 8, 19),
}
# Acciones que quedan pendientes en los casos abiertos: (clave, anio, posicion 1-based) -> se omite la evidencia.
PENDIENTES = {
    ("ransom", 2026): {5}, ("laptop", 2026): {1, 3, 4}, ("correo_cc", 2026): {3, 4},
    ("phish_cred", 2026): {3, 4}, ("proveedor", 2026): {1, 3}, ("ddos", 2026): {2, 3},
    ("drive", 2025): {3}, ("sqli", 2025): {4},
}


def q(v):
    return "'" + str(v).replace("'", "''") + "'"


def lit(v, t):
    if v is None:
        return f"NULL::{t}"
    if t == "jsonb":
        return q(json.dumps(v, ensure_ascii=False)) + "::jsonb"
    if t in ("boolean", "integer"):
        return f"{str(v).lower() if t == 'boolean' else int(v)}::{t}"
    return f"{q(v)}::{t}"


def ts(d: datetime):
    return d.strftime("%Y-%m-%d %H:%M:%S") + TZ


def fecha_para(anio, idx, n, clave, marca):
    if marca == "O":
        for k in ((clave, anio, marca), (clave, anio)):
            if k in FECHAS_ABIERTOS:
                return FECHAS_ABIERTOS[k]
    base = date(anio, 1, 8)
    span = (date(anio, 9, 30) if anio == 2026 else date(anio, 12, 20)) - base
    return base + timedelta(days=int(span.days * idx / max(n - 1, 1)) + rng.randint(0, 3))


def build():
    incidentes, acciones, historial, destinatarios = [], [], [], {}
    for anio, plan in PLAN.items():
        n = len(plan)
        # fechas: los casos con fecha fija se respetan; el resto se reparte por el anio
        for idx, (clave, sede, marca) in enumerate(plan):
            sc = SC[clave]
            code = f"INC-{anio}-{idx + 1:03d}"
            f = fecha_para(anio, idx, n, clave, marca)
            h = rng.randint(7, 20)
            det = datetime.combine(f, time(h, rng.choice([0, 10, 15, 30, 45])))
            ocurrio = det - timedelta(hours=rng.choice([1, 2, 6, 20]) if sc["kind"] != "B" else 0, minutes=0)
            con_pendientes = marca == "O"                 # tiene acciones sin cumplir
            abierto = con_pendientes and anio == 2026     # el expediente sigue abierto
            pend = PENDIENTES.get((clave, anio), set()) if con_pendientes else set()
            kind, pd = sc["kind"], sc["kind"] == "D"
            if kind == "B":
                status = "B"
            elif abierto:
                status = "A" if clave in ("ddos", "proveedor") else "C"
            elif con_pendientes:                          # resuelto, pero con una accion preventiva vencida
                status = "R"
            else:
                status = "X"
            coord = COORD[sede]
            resp_key = lambda r: coord if r == "coord" else r
            asignado = P[resp_key(sc["resp"])][0]
            sujetos = None
            if pd:
                lo, hi = sc["sujetos"]
                sujetos = rng.randint(lo, hi)
            entidad, dpto, prov, dist = SEDES[sede]
            resolved = None
            if status in ("R", "X"):
                resolved = det.date() + timedelta(days=rng.randint(4, 25))
                if resolved > HOY:
                    resolved = HOY - timedelta(days=1)
            desc = sc["desc"] + f" Sede: {entidad.replace('UNSA - ', '')}."
            incidentes.append(dict(
                code=code, det=det, ocurrio=ocurrio, sede=sede, sc=sc, clave=clave, status=status, pd=pd, kind=kind,
                asignado=asignado, sujetos=sujetos, resolved=resolved, desc=desc, entidad=entidad, dpto=dpto, prov=prov, dist=dist))

            # --- acciones
            quedan = pend
            for pos, (tipo, texto, r, dias) in enumerate(sc["acciones"], start=1):
                rk = resp_key(r)
                fecha_a = det.date() + timedelta(days=dias)
                hecha = pos not in quedan
                if sc["kind"] == "B":
                    hecha = True
                evid = None
                if hecha:
                    evid = f"Registro {code}-A{pos}.pdf"
                else:
                    pass
                acciones.append(dict(code=code, tipo=tipo, resp=P[rk][0], fecha=fecha_a, texto=texto, evid=evid, pos=pos))
                destinatarios[P[rk][0]] = P[rk][1]

            # --- historial
            def ev(tipo, momento, actor, texto):
                historial.append(dict(code=code, tipo=tipo, cuando=momento, actor=actor, texto=texto))
            t0 = det + timedelta(minutes=rng.randint(5, 25))
            ev("CREADO", t0, "Agente de incidentes (G8)", f"Registro del evento: {sc['titulo']}.")
            ev("CLASIFICADO", t0 + timedelta(minutes=20), P["huanca"][0],
               {"B": "Clasificado como evento bloqueado; sin incidente.",
                "I": "Clasificado como incidente de seguridad sin datos personales.",
                "D": "Clasificado como brecha de datos personales; corre el plazo de 48 horas."}[kind])
            if kind != "B":
                ev("CONTENCION", t0 + timedelta(hours=rng.randint(1, 5)), asignado, "Se aplicaron medidas de contención.")
            if pd:
                tarde = marca == "L"
                horas = rng.randint(52, 80) if tarde else rng.randint(6, 44)
                if abierto and clave in ("proveedor",):
                    horas = rng.randint(20, 40)
                ev("NOTIFICADO_ANPD", det + timedelta(hours=horas), P["odp"][0],
                   "Notificación a la ANPD " + ("fuera del plazo de 48 horas." if tarde else "dentro del plazo de 48 horas."))
                if sc.get("sensibles") or sc["sev"] in ("A", "V"):
                    ev("NOTIFICADO_TITULARES", det + timedelta(hours=horas + 24), P["odp"][0], "Comunicación a los titulares afectados.")
            if status in ("R", "X"):
                ev("RESUELTO", datetime.combine(resolved, time(17, 0)), asignado, "Incidente resuelto; medidas de contención y recuperación completas.")
            if status == "X":
                ev("CERRADO", datetime.combine(resolved + timedelta(days=2), time(12, 0)), P["odp"][0], "Cierre del expediente con lecciones aprendidas.")
            if kind == "B":
                ev("CERRADO", t0 + timedelta(hours=3), P["huanca"][0], "Evento registrado y cerrado: el control bloqueo el intento.")
    return incidentes, acciones, historial, destinatarios


def emitir():
    inc, acc, his, dest = build()
    out = []
    w = out.append
    w("-- Seed del Grupo 8 (Incidentes y Brechas de Datos Personales, 48 h): UNSA 2024-2026.")
    w("-- GENERADO por database/seeds/generadores/g8_incidentes.py. No editar a mano: regenerar.")
    w("-- Datos 100% sintéticos (personas, correos .example y cifras ficticias). Idempotente: se puede ejecutar varias veces.")
    w("-- Convencion de codigos y preguntas de la demo: database/seeds/README.md")
    w("BEGIN;")
    w("")
    w("-- Usuario técnico para las columnas created_by_id/updated_by_id (NOT NULL). Clave inutilizable.")
    w("INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)")
    w("VALUES ('!', false, 'seed_g8', 'Seed', 'Grupo 8', 'seed.g8@unsa.example', false, false, '2024-01-01 00:00:00-05')")
    w("ON CONFLICT (username) DO NOTHING;")
    w("")
    w("-- Responsables que reciben avisos (core_incidentrecipient.label = nombre exacto usado en core_incidentaction.responsible).")
    w("INSERT INTO demo.core_incidentrecipient (email, label, is_active, created_at) VALUES")
    w(",\n".join(f"  ({q(email)}, {q(nombre)}, true, '2024-01-01 00:00:00-05')" for nombre, email in sorted(dest.items())))
    w("ON CONFLICT (email) DO NOTHING;")
    w("")
    cols = ("incident_code,created_at,updated_at,entity_type,entity_name,entity_department,entity_province,entity_district,"
            "involves_personal_data,incident_date,incident_time,detection_date,detection_time,incident_type,status,severity,impact,"
            "title,description,reported_by,assigned_to,affected_treatment,dpo_contact_name,dpo_contact_email,dpo_contact_phone,"
            "affected_data_types,num_affected_subjects,compromised_system,evidence_refs,"
            "measure_updated_registry,measure_new_security,measure_improved_policies,measure_considered_resolved,measure_reported_authorities,"
            "security_measures_adopted,resolved_date,affected_cid")
    tipos = ("varchar,timestamptz,timestamptz,varchar,varchar,varchar,varchar,varchar,boolean,date,time,date,time,varchar,varchar,varchar,varchar,"
             "varchar,text,varchar,varchar,varchar,varchar,varchar,varchar,jsonb,integer,varchar,text,varchar,varchar,varchar,varchar,varchar,jsonb,date,jsonb").split(",")
    filas = []
    for i in inc:
        sc, det = i["sc"], i["det"]
        sd = sc.get("sensibles", False)
        cid = dict(zip(("confidencialidad", "integridad", "disponibilidad"), sc["cid"]))
        medidas = sc.get("medidas", [])
        cerrado = i["status"] in ("R", "X")
        vals = [i["code"], ts(det), ts(det), "P", i["entidad"], i["dpto"], i["prov"], i["dist"],
                i["pd"], i["ocurrio"].date().isoformat(), i["ocurrio"].time().isoformat(), det.date().isoformat(), det.time().isoformat(),
                sc["tipo"], i["status"], sc["sev"] if i["kind"] != "B" else "B", sc["imp"], sc["titulo"], i["desc"],
                "Mesa de ayuda / reporte de usuario", i["asignado"], sc["tratamiento"], P["odp"][0], P["odp"][1], "054-555-0301",
                sc["datos"] + (["datos sensibles"] if sd else []), i["sujetos"], sc["sist"], f"salidas/{i['code']}/evidencia.md",
                "S" if i["pd"] else "N", "S" if medidas else "N", "S" if cerrado else "N", "S" if cerrado else "N",
                "S" if i["pd"] else "N", medidas, i["resolved"].isoformat() if i["resolved"] else None, cid]
        filas.append("  (" + ", ".join(lit(v, t) for v, t in zip(vals, tipos)) + ")")
    w("INSERT INTO demo.core_incident (" + cols + ", is_deleted, created_by_id, updated_by_id)")
    w("SELECT v.*, false, u.id, u.id FROM (VALUES")
    w(",\n".join(filas))
    w(") AS v(" + cols + ")")
    w("CROSS JOIN (SELECT id FROM demo.auth_user WHERE username = 'seed_g8') u")
    w("ON CONFLICT (incident_code) DO NOTHING;")
    w("")
    af = [f"  ({lit(a['code'], 'varchar')}, {lit(a['tipo'], 'varchar')}, {lit(a['resp'], 'varchar')}, {lit(a['fecha'].isoformat(), 'date')}, "
          f"{lit(a['texto'], 'text')}, {lit(a['evid'], 'text')}, {lit(a['pos'], 'integer')})" for a in acc]
    w("-- Convencion: una accion SIN evidencia esta pendiente; su action_date es la fecha compromiso.")
    w("INSERT INTO demo.core_incidentaction (action_type, responsible, action_date, description, evidence, \"position\", incident_id)")
    w("SELECT v.action_type, v.responsible, v.action_date, v.description, v.evidence, v.pos, i.id FROM (VALUES")
    w(",\n".join(af))
    w(") AS v(code, action_type, responsible, action_date, description, evidence, pos)")
    w("JOIN demo.core_incident i ON i.incident_code = v.code")
    w("WHERE NOT EXISTS (SELECT 1 FROM demo.core_incidentaction a WHERE a.incident_id = i.id AND a.\"position\" = v.pos);")
    w("")
    hf = [f"  ({lit(h['code'], 'varchar')}, {lit(h['tipo'], 'varchar')}, {lit(ts(h['cuando']), 'timestamptz')}, {lit(h['actor'], 'varchar')}, {lit(h['texto'], 'text')})" for h in his]
    w("INSERT INTO demo.core_incidenthistory (event_type, changed_at, actor, description, incident_id)")
    w("SELECT v.event_type, v.changed_at, v.actor, v.description, i.id FROM (VALUES")
    w(",\n".join(hf))
    w(") AS v(code, event_type, changed_at, actor, description)")
    w("JOIN demo.core_incident i ON i.incident_code = v.code")
    w("WHERE NOT EXISTS (SELECT 1 FROM demo.core_incidenthistory h WHERE h.incident_id = i.id AND h.event_type = v.event_type AND h.changed_at = v.changed_at);")
    w("")
    w("COMMIT;")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    sys.stdout.write(emitir())
