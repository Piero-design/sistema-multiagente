"""Genera datos_g2_riesgos_2024_2026.sql: módulo Risks del Grupo 2 con datos SINTÉTICOS (UNSA-DEMO), 2024-2026.

Determinista (semilla fija): volver a generar produce el mismo archivo. Uso:
    python3 generar_datos_g2.py > datos_g2_riesgos_2024_2026.sql

Fuentes del diseño (ver METODOLOGIA y CODIGOS_SUPUESTOS.md):
- Escala: la matriz ACTIVA de Gestitel (core_evaluationmatrix «Matriz 4x4»): probabilidad e impacto 1-4,
  nivel = probabilidad x impacto; rangos de core_riskrange: L 1-3, M 4-7, H 8-11, C 12-16.
- Amenazas y vulnerabilidades: catálogos del «Cuadro de evaluación de riesgos» (plantilla del curso), adaptados a
  datos personales (ISO/IEC 27701:2025, Ley 29733).
- Procesos y activos: códigos publicados por el Grupo 6 (G6-P-<proceso>, G6-A-<proceso>-<sede>). El SQL los busca por
  código al cargarse: si G6 aún no cargó sus activos, los riesgos se cargan igual (con su proceso y sede en
  riesgos_g2.contexto) y los enlaces a activos se completan al volver a ejecutar el script.
Sin personas reales: nombres ficticios y correos @example.invalid.
"""
import random

R = random.Random(2702)
HOY = "2026-12-08"

PROCESOS = {  # código G6 -> (nombre, área)
    "ADM": ("Admisión", "Admisión"), "MAT": ("Matrícula", "Registro académico"), "NOT": ("Notas", "Registro académico"),
    "PAY": ("PayUNSA", "Tesorería"), "CAS": ("Planillas CAS", "Personal"), "DOC": ("Planillas Docentes", "Personal"),
    "BIE": ("Bienestar", "Bienestar"), "MED": ("Centro Médico", "Salud"),
}
SEDES = [("CEN", "Central"), ("CAM", "Camaná"), ("MOL", "Mollendo"), ("PED", "El Pedregal")]
# Disciplina de seguimiento por sede (probabilidad de que una actividad vencida siga abierta): genera owners al día,
# a medias y atrasados de forma coherente, no al azar.
RETRASO = {"Central": 0.15, "Camaná": 0.45, "Mollendo": 0.6, "El Pedregal": 0.35}

NOMBRES = ["Rosa Quispe Mamani", "Jorge Huamaní Ccori", "Lucía Paredes Zegarra", "Martín Apaza Condori",
           "Elena Vilca Choque", "Diego Salas Linares", "Carmen Rivera Talavera", "Raúl Chávez Begazo",
           "Patricia Flores Medina", "Andrés Cornejo Valdivia", "Silvia Mendoza Ramos", "Hugo Pinto Delgado",
           "Gabriela Torres Núñez", "Óscar Llerena Bustamante", "Verónica Alvarez Cáceres", "Iván Herrera Zúñiga",
           "Natalia Bedoya Rodríguez", "Fernando Ticona Mayta", "Claudia Gutiérrez Polar", "Pablo Arce Manrique",
           "Daniela Cuadros Vera", "Renato Yáñez Carpio", "Mónica Oviedo Lazo", "Sergio Del Carpio Montes"]
AREAS = ["Admisión", "Registro académico", "Tesorería", "Personal", "Bienestar", "Salud"]
OWNERS = {}  # (área, sede) -> (nombre, cargo, correo)
for i, (area, (sc, sede)) in enumerate([(a, s) for a in AREAS for s in SEDES]):
    nombre = NOMBRES[i]
    partes = [x for x in nombre.lower().split() if x not in ("de", "del", "la")]
    usuario = ".".join(partes[:2]).translate(str.maketrans("áéíóúñ", "aeioun"))
    OWNERS[(area, sede)] = (nombre, f"Jefe(a) de {area} · sede {sede}", f"{usuario}@example.invalid")
VERIFICADOR = "Oficial de Seguridad de la Información (CISO) · sede Central"

# Escenarios: amenaza y vulnerabilidad del catálogo, procesos donde aplica, probabilidad e impacto base (1-4),
# control existente, control de tratamiento (Anexo A de Gestitel), opciones de tratamiento y actividades
# (descripción, requiere inversión, rango de costo S/).
ESC = {
    "FUGA_PII": dict(t="Fuga o revelación de información", tc="AM-28", v="Información disponible para personas no autorizadas", vc="VU-21",
                     procs="ADM MAT NOT PAY CAS DOC BIE MED", p=3, i=4, existente=("A.5.15", "P", "Perfiles de acceso por rol en el sistema"),
                     ctrl="A.8.12", acts=[("Implementar reglas de prevención de fuga de datos (DLP) en correo y unidades compartidas", True, (18000, 42000)),
                                          ("Clasificar y etiquetar los reportes con datos personales", False, (0, 1200))]),
    "ACCESO": dict(t="Acceso no autorizado al sistema de información", tc="AM-42", v="Inadecuados derechos de usuario", vc="VU-20",
                   procs="ADM MAT NOT PAY CAS DOC", p=3, i=3, existente=("A.5.15", "P", "Control de acceso con usuario y contraseña"),
                   ctrl="A.5.18", acts=[("Revisión trimestral de derechos de acceso y baja de cuentas inactivas", False, (0, 800)),
                                        ("Adquirir herramienta de gestión de identidades y accesos (IAM)", True, (25000, 60000))]),
    "CLAVES": dict(t="Revelación de contraseñas", tc="AM-17", v="Autenticación de un solo factor en cuentas con privilegios", vc="VU-09",
                   procs="PAY CAS DOC MAT NOT", p=3, i=3, existente=("A.5.17", "P", "Política de contraseñas con cambio periódico"),
                   ctrl="A.8.5", acts=[("Activar doble factor de autenticación (2FA) para cuentas privilegiadas", True, (6000, 15000))]),
    "ERROR_USUARIO": dict(t="Error de usuario", tc="AM-50", v="Inadecuado nivel de conocimiento y/o concienciación de empleados", vc="VU-14",
                          procs="ADM MAT NOT PAY CAS DOC BIE MED", p=3, i=2, existente=("A.6.3", "P", "Inducción general al personal nuevo"),
                          ctrl="A.6.3", acts=[("Capacitación en protección de datos personales (Ley 29733) para el personal del proceso", False, (0, 1500)),
                                              ("Campaña de concienciación con simulacro de phishing", True, (2500, 6000))]),
    "MODIF_REG": dict(t="Modificación no autorizada de registros", tc="AM-43", v="Inadecuado control de cambios", vc="VU-13",
                      procs="NOT MAT PAY", p=2, i=4, existente=("A.8.15", "D", "Registro de eventos sin revisión periódica"),
                      ctrl="A.8.15", acts=[("Centralizar y revisar mensualmente los registros de auditoría de cambios de notas y pagos", True, (9000, 22000)),
                                           ("Doble validación para modificaciones de calificaciones cerradas", False, (0, 900))]),
    "MALWARE": dict(t="Código malicioso", tc="AM-31", v="Mantenimiento inadecuado", vc="VU-15",
                    procs="ADM MAT PAY CAS DOC BIE MED", p=2, i=3, existente=("A.8.7", "P", "Antivirus con actualización manual"),
                    ctrl="A.8.7", acts=[("Desplegar antivirus/EDR con consola central y actualización automática", True, (12000, 30000))]),
    "PROVEEDOR": dict(t="Incumplimiento de relaciones contractuales", tc="AM-09", v="Inadecuada supervisión de proveedores externos", vc="VU-18",
                      procs="PAY ADM MED", p=2, i=4, existente=("A.5.19", "P", "Contrato con cláusula general de confidencialidad"),
                      ctrl="A.1.2.7", transferible=True,
                      acts=[("Firmar adenda de encargo de tratamiento (DPA) con el proveedor", False, (0, 2000)),
                            ("Auditoría anual de seguridad al proveedor de la plataforma", True, (8000, 16000))]),
    "RETENCION": dict(t="Incumplimiento de leyes", tc="AM-10", v="Conservación de datos personales más allá del plazo definido", vc="VU-31",
                      procs="ADM MAT CAS DOC BIE MED", p=3, i=2, existente=None,
                      ctrl="A.1.4.8", acts=[("Definir tabla de plazos de conservación por tipo de dato", False, (0, 1000)),
                                            ("Depurar expedientes vencidos con acta de eliminación", False, (0, 1500))]),
    "RESPALDO": dict(t="Fallas en equipos", tc="AM-20", v="Copias de respaldo sin pruebas de restauración", vc="VU-32",
                     procs="MAT NOT PAY CAS DOC MED", p=2, i=3, existente=("A.8.13", "C", "Copia semanal en disco local"),
                     ctrl="A.8.13", acts=[("Respaldo automático cifrado fuera de la sede con prueba trimestral de restauración", True, (7000, 20000))]),
    "SALUD_TRANSMISION": dict(t="Interceptación de información", tc="AM-26", v="Envío de datos de salud por canales sin cifrar", vc="VU-33",
                              procs="MED BIE", p=3, i=4, existente=None,
                              ctrl="A.8.24", acts=[("Cifrar la transmisión de historias clínicas entre sedes (VPN/TLS)", True, (10000, 25000)),
                                                   ("Prohibir el envío de diagnósticos por mensajería personal", False, (0, 500))]),
    "CONSENTIMIENTO": dict(t="Incumplimiento de leyes", tc="AM-10", v="Ausencia de registro del consentimiento del titular", vc="VU-34",
                           procs="ADM BIE MED", p=3, i=3, existente=None,
                           ctrl="A.1.2.5", acts=[("Formulario de consentimiento con registro de fecha y finalidad", False, (0, 1800))]),
    "PAPEL": dict(t="Acceso físico no autorizado", tc="AM-46", v="Archivos en papel con datos personales sin custodia", vc="VU-35",
                  procs="CAS DOC MED ADM", p=2, i=3, existente=("A.5.33", "P", "Archivadores sin llave en oficina"),
                  ctrl="A.5.33", evitable=True, acts=[("Archivadores con llave y registro de préstamo de expedientes", True, (1500, 4500)),
                                                      ("Digitalizar expedientes y destruir el papel con acta", True, (6000, 14000))]),
    "BORRADO": dict(t="Fuga o revelación de información", tc="AM-28", v="Eliminación de soportes de almacenamiento sin borrado de datos", vc="VU-10",
                    procs="PAY CAS DOC MAT", p=2, i=3, existente=None,
                    ctrl="A.8.10", acts=[("Procedimiento de borrado seguro y certificado de destrucción de discos", False, (0, 1200))]),
}

RANGOS = [("L", 1, 3), ("M", 4, 7), ("H", 8, 11), ("C", 12, 16)]  # core_riskrange de la Matriz 4x4 (activa)
def sev(score):
    return next(lv for lv, lo, hi in RANGOS if lo <= score <= hi)

def q(v):
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    return "'" + str(v).replace("'", "''") + "'"

def d(y, m, day):
    return f"{y:04d}-{m:02d}-{day:02d}"

def add_days(date, n):
    import datetime as dt
    return (dt.date.fromisoformat(date) + dt.timedelta(days=n)).isoformat()

# ---------------------------------------------------------------- construcción
combos = [(p, s, e) for e, x in ESC.items() for p in x["procs"].split() for s in SEDES]
R.shuffle(combos)
riesgos = []      # dicts por evaluación
por_anio = {2024: 36, 2025: 15, 2026: 17}   # nuevos por año; además se arrastran los no cerrados
usados = set()
seq = {2024: 0, 2025: 0, 2026: 0}

def nuevo(anio, combo, previo=None):
    p, (sc, sede), e = combo
    x = ESC[e]
    seq[anio] += 1
    code = f"G2-R{anio}-{seq[anio]:03d}"
    prob = min(4, max(1, x["p"] + (1 if sede != "Central" and R.random() < 0.5 else 0) + R.choice([-1, 0, 0, 0, 1])))
    imp = min(4, max(1, x["i"] + (1 if p in ("MED", "PAY") and R.random() < 0.5 else 0)))
    if previo:  # riesgo recurrente: parte del residual del año anterior, sube si el tratamiento no fue eficaz
        prob = min(4, previo["rp"] + (1 if previo["eficaz"] == "N" else 0))
        imp = previo["ci"]
    area = PROCESOS[p][1]
    owner = OWNERS[(area, sede)]
    r = dict(code=code, anio=anio, proc=p, sc=sc, sede=sede, esc=e, cp=prob, ci=imp, owner=owner, previo=previo)
    riesgos.append(r)
    return r

# El estado depende del tratamiento: se resuelve año por año.
def resolver(anio):
    for r in [x for x in riesgos if x["anio"] == anio and "estado" not in x]:
        x = ESC[r["esc"]]
        score = r["cp"] * r["ci"]
        r["cs"], r["csev"] = score, sev(score)
        if r["csev"] == "L":
            estrategia = "A"
        elif x.get("transferible") and R.random() < 0.4:
            estrategia = "T"
        elif x.get("evitable") and R.random() < 0.3:
            estrategia = "E"
        elif r["csev"] == "M" and R.random() < 0.25:
            estrategia = "A"
        else:
            estrategia = "M"
        r["estrategia"] = estrategia
        r["acts"] = []
        if estrategia != "A":
            plantilla = x["acts"] if estrategia != "E" else x["acts"][-1:]
            k = len(plantilla) if R.random() < 0.6 else 1
            for j, (desc, inv, (lo, hi)) in enumerate(plantilla[:k]):
                ini_mes = R.randint(2, 8) if anio < 2026 else R.randint(4, 11)
                ini = d(anio, ini_mes, R.randint(1, 25))
                fin = add_days(ini, R.choice([60, 90, 120, 150, 180]))
                costo = round(R.uniform(lo, hi) / 50) * 50 if inv else round(R.uniform(lo, hi) / 50) * 50 * (1 if R.random() < 0.5 else 0)
                # avance al día de hoy
                vencida = fin < HOY
                atrasa = R.random() < RETRASO[r["sede"]]
                if vencida and not atrasa:
                    avance, cierre = 100, add_days(fin, R.randint(-20, 25))
                elif vencida:
                    avance, cierre = R.choice([0, 20, 35, 50, 60, 75, 85]), None
                else:  # en plazo
                    avance, cierre = (R.choice([0, 0, 10, 25, 40, 55, 70, 90]) if not atrasa else R.choice([0, 0, 10, 20])), None
                if cierre and cierre > HOY:
                    cierre = HOY
                real = round(costo * R.uniform(0.85, 1.35) / 10) * 10 if avance == 100 else None
                r["acts"].append(dict(desc=desc, inv=inv, ini=ini, fin=fin, avance=avance, cierre=cierre,
                                      costo=float(costo), real=real, area=r["owner"][1].split(" · ")[0].replace("Jefe(a) de ", ""),
                                      resp=r["owner"][0] if j == 0 else f"Analista de {PROCESOS[r['proc']][1]} · sede {r['sede']}",
                                      tiempo=f"{(int(fin[5:7]) - int(ini[5:7])) % 12 or 12} meses"))
        completas = all(a["avance"] == 100 for a in r["acts"]) if r["acts"] else True
        if estrategia == "A":
            r.update(estado="C", eficaz=None, rp=r["cp"], ri=r["ci"])
        elif completas:
            eficaz = "S" if R.random() < 0.75 else "P"
            baja = 2 if eficaz == "S" else 1
            rp = max(1, r["cp"] - baja) if estrategia != "T" else r["cp"]
            ri = r["ci"] if estrategia != "T" else max(1, r["ci"] - 1)
            if estrategia == "E":
                rp = 1
            r.update(estado="C" if eficaz == "S" else "T", eficaz=eficaz, rp=rp, ri=ri)
        else:
            parcial = any(a["avance"] > 0 for a in r["acts"])
            r.update(estado="T" if parcial or anio < 2026 else ("O" if R.random() < 0.4 else "T"),
                     eficaz=("N" if anio < 2026 and not parcial else ("P" if parcial and anio < 2026 else None)),
                     rp=r["cp"] if not parcial else max(1, r["cp"] - 1), ri=r["ci"])
        r["rs"] = r["rp"] * r["ri"]
        r["rsev"] = sev(r["rs"])
        r["reduccion"] = round((r["cs"] - r["rs"]) * 100 / r["cs"], 2)
        ultima = max((a["cierre"] or a["fin"] for a in r["acts"]), default=d(anio, 11, 30))
        r["verif"] = add_days(ultima, 10) if r["estado"] == "C" and r["eficaz"] else None
        if r["verif"] and r["verif"] > HOY:
            r["verif"] = HOY

# Regenerar en orden: 2024 completo -> 2025 (arrastres) -> 2026, resolviendo estados entre años.
for c in combos[:por_anio[2024]]:
    nuevo(2024, c); usados.add(c)
resolver(2024)
for anio in (2025, 2026):
    for r0 in [r for r in riesgos if r["anio"] == anio - 1 and r["estado"] != "C"]:
        nuevo(anio, (r0["proc"], (r0["sc"], r0["sede"]), r0["esc"]), previo=r0)
    for c in [c for c in combos if c not in usados][:por_anio[anio]]:
        nuevo(anio, c); usados.add(c)
    resolver(anio)

# ---------------------------------------------------------------- SQL
out = []
w = out.append
w("-- Grupo 2 · módulo Risks en el esquema compartido demo: datos SINTÉTICOS 2024-2026 (UNSA-DEMO). Idempotente.")
w("-- Generado por generar_datos_g2.py (no editar a mano). Escala: Matriz 4x4 activa de Gestitel.")
w("-- Códigos de una letra deducidos: ver CODIGOS_SUPUESTOS.md. Requiere rol_esquema_g2.sql (esquema riesgos_g2).")
w("\\set ON_ERROR_STOP on")
w("BEGIN;")
w("SET LOCAL TIME ZONE 'America/Lima';")
w("DO $$ BEGIN PERFORM pg_advisory_xact_lock(hashtext('g2.seed')); END $$;")
w("INSERT INTO demo.auth_user(password,is_superuser,username,first_name,last_name,email,is_staff,is_active,date_joined)")
w("VALUES ('!',false,'g2_riesgos_tecnico','Riesgos','G2','',false,false,now()) ON CONFLICT (username) DO NOTHING;")
w("CREATE TEMP TABLE g2_autor ON COMMIT DROP AS SELECT id FROM demo.auth_user WHERE username='g2_riesgos_tecnico';")

rangos_json = '[{"level":"L","min_value":1,"max_value":3},{"level":"M","min_value":4,"max_value":7},{"level":"H","min_value":8,"max_value":11},{"level":"C","min_value":12,"max_value":16}]'
w("\n-- Periodos de evaluación (2024 y 2025 cerrados; 2026 abierto). No se activan: Gestitel admite un solo periodo activo.")
for y in (2024, 2025, 2026):
    st, closed = ("C", f"'{y}-12-31 18:00-05'") if y < 2026 else ("O", "NULL")
    w(f"INSERT INTO demo.core_riskperiod(created_at,updated_at,is_deleted,name,start_date,end_date,status,is_active,description,closed_at,"
      f"snapshot_matrix_name,snapshot_dimension,snapshot_risk_ranges,created_by_id) SELECT '{y}-01-02','{y}-01-02',false,'G2 · Periodo {y}',"
      f"'{y}-01-01','{y}-12-31','{st}',false,'Periodo de evaluación de riesgos {y} (datos sintéticos del Grupo 2).',{closed},'Matriz 4x4',4,"
      f"'{rangos_json}'::jsonb,id FROM g2_autor ON CONFLICT (name) DO NOTHING;")

w("\n-- Risk Owners (nombres ficticios; el correo vive en el esquema privado de G2).")
w("INSERT INTO riesgos_g2.owners(nombre,cargo,area,sede,correo) VALUES")
w(",\n".join(f"({q(n)},{q(c)},{q(a)},{q(s)},{q(m)})" for (a, s), (n, c, m) in OWNERS.items()) + "\nON CONFLICT (nombre) DO NOTHING;")

for y in (2024, 2025, 2026):
    rows = [r for r in riesgos if r["anio"] == y]
    w(f"\n-- Evaluaciones {y} ({len(rows)}). carried_from_id enlaza el mismo riesgo con el año anterior (riesgo recurrente).")
    vals = []
    for r in rows:
        x = ESC[r["esc"]]
        pn = PROCESOS[r["proc"]][0]
        desc = f"{x['t']} en el proceso {pn} (sede {r['sede']}) por {x['v'].lower()}."
        evid = f"Informe de verificación G2-VER-{r['code'][4:]}" if r["verif"] else None
        obs = None
        if r["previo"]:
            obs = f"Riesgo recurrente: continúa de {r['previo']['code']}."
        if r["estrategia"] == "A":
            obs = (obs + " " if obs else "") + "Riesgo aceptado: nivel dentro del criterio de aceptación (L)."
        vals.append(f"({q(r['code'])},{q(r['owner'][0])},{q(x['t'])},{q(x['v'])},{q(desc)},{r['cp']},{r['cs']},{q(r['csev'])},"
                    f"{r['rp']},{r['rs']},{q(r['rsev'])},{r['reduccion']},{q(r['eficaz'])},{q(r['verif'])},"
                    f"{q(VERIFICADOR if r['verif'] else None)},{q(evid)},{q(obs)},{q(r['estado'])},{q(x['tc'])},{q(x['vc'])},"
                    f"{r['ci']},{r['ri']},{q(r['estrategia'])},{q(r['previo']['code'] if r['previo'] else None)},'{y}-{3 if not r['previo'] else 1:02d}-15')")
    w("INSERT INTO demo.core_riskevaluation(created_at,updated_at,is_deleted,risk_code,risk_owner,threat,vulnerability,description,"
      "controlled_probability,controlled_score,controlled_severity,residual_probability,residual_score,residual_severity,reduction,"
      "is_effective,verification_date,verified_by,evidence,observations,status,created_by_id,threat_code,vulnerability_code,"
      "controlled_impact,residual_impact,response_strategy,carried_from_id,period_id)")
    w("SELECT v.creado::timestamptz,v.creado::timestamptz,false,v.code,v.owner,v.t,v.v,v.descr,v.cp,v.cs,v.csev,v.rp,v.rs,v.rsev,v.red,"
      "v.ef,v.verif::date,v.verificador,v.evid,v.obs,v.st,(SELECT id FROM g2_autor),v.tc,v.vc,v.ci,v.ri,v.estr,"
      "(SELECT id FROM demo.core_riskevaluation p WHERE p.risk_code=v.previo AND NOT p.is_deleted),"
      f"(SELECT id FROM demo.core_riskperiod WHERE name='G2 · Periodo {y}')")
    w("FROM (VALUES\n" + ",\n".join(vals) + "\n) v(code,owner,t,v,descr,cp,cs,csev,rp,rs,rsev,red,ef,verif,verificador,evid,obs,st,tc,vc,ci,ri,estr,previo,creado)")
    w("WHERE NOT EXISTS (SELECT 1 FROM demo.core_riskevaluation e WHERE e.risk_code=v.code);")

w("\n-- Contexto propio de G2 (proceso, sede y escenario de cada riesgo).")
w("INSERT INTO riesgos_g2.contexto(evaluation_id,anio,proceso_codigo,proceso,activo_codigo,sede,escenario)")
w("SELECT e.id,v.anio,v.pc,v.pn,v.ac,v.sede,v.esc FROM (VALUES\n" + ",\n".join(
    f"({q(r['code'])},{r['anio']},{q('G6-P-' + r['proc'])},{q(PROCESOS[r['proc']][0])},{q('G6-A-' + r['proc'] + '-' + r['sc'])},{q(r['sede'])},{q(r['esc'])})"
    for r in riesgos) + "\n) v(code,anio,pc,pn,ac,sede,esc) JOIN demo.core_riskevaluation e ON e.risk_code=v.code ON CONFLICT (evaluation_id) DO NOTHING;")

w("\n-- Enlace riesgo -> activo de G6 (solo si G6 ya cargó el activo; al re-ejecutar se completan los que falten).")
w("INSERT INTO demo.core_riskevaluationasset(asset_id,evaluation_id)")
w("SELECT a.id,c.evaluation_id FROM riesgos_g2.contexto c JOIN demo.core_asset a ON a.code=c.activo_codigo AND NOT a.is_deleted")
w("WHERE NOT EXISTS (SELECT 1 FROM demo.core_riskevaluationasset x WHERE x.evaluation_id=c.evaluation_id AND x.asset_id=a.id);")

w("\n-- Controles existentes por línea riesgo-activo (los lee G7 para la SoA) y su control del Anexo A.")
w("INSERT INTO demo.core_riskcontrol(control_type,description,security_measures,line_id)")
w("SELECT v.tipo,v.descr,v.medidas::jsonb,l.id FROM (VALUES\n" + ",\n".join(
    f"({q(r['code'])},{q(ESC[r['esc']]['existente'][1])},{q(ESC[r['esc']]['existente'][2])},{q('[' + chr(34) + ESC[r['esc']]['existente'][2] + chr(34) + ']')},{q(ESC[r['esc']]['existente'][0])})"
    for r in riesgos if ESC[r["esc"]]["existente"]) + "\n) v(code,tipo,descr,medidas,ctrl)")
w("JOIN demo.core_riskevaluation e ON e.risk_code=v.code JOIN demo.core_riskevaluationasset l ON l.evaluation_id=e.id")
w("ON CONFLICT (line_id) DO NOTHING;")
w("INSERT INTO demo.core_riskcontrol_annex_a_controls(riskcontrol_id,annexacontrol_id)")
w("SELECT rc.id,ac.id FROM demo.core_riskcontrol rc JOIN demo.core_riskevaluationasset l ON l.id=rc.line_id")
w("JOIN riesgos_g2.contexto c ON c.evaluation_id=l.evaluation_id JOIN (VALUES\n" + ",\n".join(
    f"({q(e)},{q(x['existente'][0])})" for e, x in ESC.items() if x["existente"]) + "\n) m(esc,code) ON m.esc=c.escenario")
w("JOIN demo.core_annexacontrol ac ON ac.code=m.code ON CONFLICT DO NOTHING;")

trat = [r for r in riesgos if r["acts"]]
w(f"\n-- Planes de tratamiento ({len(trat)}) con su control del Anexo A.")
w("INSERT INTO demo.core_risktreatment(plan_code,description,annex_a_control_id,evaluation_id)")
w("SELECT v.plan,v.descr,(SELECT id FROM demo.core_annexacontrol WHERE code=v.ctrl),e.id FROM (VALUES\n" + ",\n".join(
    f"({q('G2-PT' + r['code'][4:])},{q({'M': 'Mitigar', 'T': 'Transferir', 'E': 'Evitar'}[r['estrategia']] + ': ' + ESC[r['esc']]['acts'][0][0] if r['estrategia'] != 'E' else 'Evitar: ' + ESC[r['esc']]['acts'][-1][0])},{q(ESC[r['esc']]['ctrl'])},{q(r['code'])})"
    for r in trat) + "\n) v(plan,descr,ctrl,code) JOIN demo.core_riskevaluation e ON e.risk_code=v.code")
w("WHERE NOT EXISTS (SELECT 1 FROM demo.core_risktreatment t WHERE t.plan_code=v.plan);")

acts = [(r, a) for r in trat for a in r["acts"]]
w(f"\n-- Actividades de tratamiento ({len(acts)}).")
w("INSERT INTO demo.core_risktreatmentactivity(description,responsible_area,responsible,requires_investment,estimated_time,start_date,end_date,treatment_id)")
w("SELECT v.descr,v.area,v.resp,v.inv,v.tiempo,v.ini::date,v.fin::date,t.id FROM (VALUES\n" + ",\n".join(
    f"({q('G2-PT' + r['code'][4:])},{q(a['desc'])},{q(a['area'])},{q(a['resp'])},{q(a['inv'])},{q(a['tiempo'])},{q(a['ini'])},{q(a['fin'])})"
    for r, a in acts) + "\n) v(plan,descr,area,resp,inv,tiempo,ini,fin) JOIN demo.core_risktreatment t ON t.plan_code=v.plan")
w("WHERE NOT EXISTS (SELECT 1 FROM demo.core_risktreatmentactivity x WHERE x.treatment_id=t.id AND x.description=v.descr);")

w("\n-- Seguimiento propio de G2: avance y costos (S/) de cada actividad.")
w("INSERT INTO riesgos_g2.seguimiento(activity_id,avance,fecha_cierre,costo_estimado,costo_real,actualizado)")
w("SELECT x.id,v.avance,v.cierre::date,v.costo,v.real,v.act::date FROM (VALUES\n" + ",\n".join(
    f"({q('G2-PT' + r['code'][4:])},{q(a['desc'])},{a['avance']},{q(a['cierre'])},{a['costo']},{q(a['real'])},{q(min(HOY, a['cierre'] or HOY))})"
    for r, a in acts) + "\n) v(plan,descr,avance,cierre,costo,real,act) JOIN demo.core_risktreatment t ON t.plan_code=v.plan")
w("JOIN demo.core_risktreatmentactivity x ON x.treatment_id=t.id AND x.description=v.descr ON CONFLICT (activity_id) DO NOTHING;")

# DPIA (EIPD): activos con datos sensibles o financieros. Gestitel admite UNA por activo (asset_id UNIQUE).
DPIA = {
    "MED": ("Datos de salud (categoría sensible, art. 2.5 Ley 29733) necesarios para la atención médica de estudiantes y personal.",
            "Se tratan solo diagnóstico, tratamiento y alergias; no se usan para fines académicos ni administrativos.",
            "Discriminación o daño reputacional del titular si se revela un diagnóstico; envío de historias por canales sin cifrar.",
            "Cifrado de la transmisión entre sedes, acceso por rol médico, registro de accesos y conservación limitada.", True),
    "BIE": ("Datos socioeconómicos y de domicilio necesarios para otorgar apoyos estudiantiles.",
            "Se solicitan solo los datos exigidos por el reglamento de becas y apoyos.",
            "Exposición de la situación económica del estudiante; uso para fines distintos al apoyo.",
            "Consentimiento registrado, acceso restringido al comité evaluador y eliminación al concluir el apoyo.", False),
    "PAY": ("DNI y cuenta bancaria necesarios para conciliar pagos de pensiones y trámites.",
            "No se almacena el número completo de tarjeta; la pasarela la gestiona un encargado de tratamiento.",
            "Fraude o suplantación si se filtran datos bancarios; incumplimiento del encargado.",
            "Contrato de encargo (DPA), 2FA en cuentas de Tesorería, DLP y auditoría al proveedor.", False),
    "CAS": ("DNI y cuenta bancaria necesarios para el pago de remuneraciones del personal CAS.",
            "Acceso limitado a Personal y Tesorería; no se comparten con terceros salvo obligación legal.",
            "Fraude en planillas o revelación de remuneraciones.",
            "Revisión de derechos de acceso, registro de cambios y borrado seguro de soportes.", False),
    "DOC": ("DNI y cuenta bancaria necesarios para el pago de remuneraciones docentes.",
            "Acceso limitado a Personal y Tesorería; no se comparten con terceros salvo obligación legal.",
            "Fraude en planillas o revelación de remuneraciones.",
            "Revisión de derechos de acceso, registro de cambios y borrado seguro de soportes.", False),
}
w("\n-- Evaluaciones de impacto en la privacidad (EIPD/DPIA) de los activos con datos sensibles o financieros (ISO/IEC 27701 A.1.2.6).")
w("-- Gestitel admite una por activo: si el activo ya tiene una, no se sobrescribe (ver el aviso al final).")
dp = []
for p, (nec, prop, riesgos_t, medidas, consulta) in DPIA.items():
    for sc, sede in SEDES:
        y = R.choice([2024, 2025, 2026])
        fecha = d(y, R.randint(3, 10), R.randint(1, 28))
        area = PROCESOS[p][1]
        aceptable = not (sede in ("Mollendo", "Camaná") and p in ("MED", "PAY"))
        concl = ("Riesgo residual aceptable con las medidas indicadas; revisar en un año." if aceptable else
                 "Riesgo residual NO aceptable hasta completar las medidas pendientes; se requiere seguimiento del Risk Owner.")
        dp.append(f"({q('G6-A-' + p + '-' + sc)},{q(fecha)},{q(OWNERS[(area, sede)][0])},{q(nec)},{q(prop)},{q(riesgos_t)},{q(medidas)},"
                  f"{q(aceptable)},{q(consulta and sede == 'Central')},{q(concl)},{q(add_days(fecha, 365))})")
w("INSERT INTO demo.core_personaldataimpactassessment(created_at,updated_at,is_deleted,assessment_date,responsible,necessity_justification,")
w(" proportionality_justification,data_subject_risks,mitigation_measures,residual_risk_acceptable,prior_consultation_required,conclusion,")
w(" next_review_date,asset_id,created_by_id)")
w("SELECT v.fecha::timestamptz,v.fecha::timestamptz,false,v.fecha::date,v.resp,v.nec,v.prop,v.rt,v.med,v.ok,v.consulta,v.concl,v.rev::date,a.id,(SELECT id FROM g2_autor)")
w("FROM (VALUES\n" + ",\n".join(dp) + "\n) v(activo,fecha,resp,nec,prop,rt,med,ok,consulta,concl,rev)")
w("JOIN demo.core_asset a ON a.code=v.activo AND NOT a.is_deleted ON CONFLICT (asset_id) DO NOTHING;")

w("""
DO $$ DECLARE n_eval int; n_link int; n_dpia int; n_ajenas int; BEGIN
  SELECT count(*) INTO n_eval FROM riesgos_g2.contexto;
  SELECT count(*) INTO n_link FROM demo.core_riskevaluationasset l JOIN riesgos_g2.contexto c ON c.evaluation_id=l.evaluation_id;
  SELECT count(*) INTO n_dpia FROM demo.core_personaldataimpactassessment WHERE created_by_id=(SELECT id FROM g2_autor);
  SELECT count(*) INTO n_ajenas FROM demo.core_personaldataimpactassessment i JOIN demo.core_asset a ON a.id=i.asset_id
   WHERE a.code ~ '^G6-A-(MED|BIE|PAY|CAS|DOC)-' AND i.created_by_id IS DISTINCT FROM (SELECT id FROM g2_autor);
  RAISE NOTICE 'G2: % evaluaciones, % enlazadas a activos de G6, % DPIA de G2, % DPIA de otro grupo no modificadas', n_eval, n_link, n_dpia, n_ajenas;
  IF n_link = 0 THEN RAISE NOTICE 'G2: los activos de G6 aún no están cargados; re-ejecutar este script después del seed de G6.'; END IF;
END $$;
COMMIT;""")
print("\n".join(out))
