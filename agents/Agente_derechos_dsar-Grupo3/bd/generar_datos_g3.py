"""Genera `database/seeds/g3_01_arco_consentimientos.sql`: datos sintéticos ANONIMIZADOS del Grupo 3 (issue #5).

Tablas (esquema demo de Gestitel): core_arcorequest, core_consent, core_consenthistory.
Es determinista (semilla fija) e idempotente: se puede cargar varias veces. Las filas del G3 se identifican por su
código (G3-ARCO-*, G3-CONS-*) y se actualizan si ya existen, así una base vieja queda igual que una nueva.
Nada es real: titulares "Titular NNNN", documentos ficticios, correos @example.test.

Convenciones comunes del Grupo B (issue #5):
  ids        rango propio del G3, 3001-3999 en las tres tablas (G1 usa 1001-1999): ningún grupo pisa al otro
  usuario    g3.demo (prefijo del grupo, como g1.* y g5.*), inactivo y sin contraseña utilizable
  plazos     días hábiles sin los feriados del perfil PE-LEY29733 (config/perfiles-jurisdiccion.json), la misma
             fuente que usa el agente al leer el histórico (dsar.bd.analysis)

Códigos (Django no los guarda en la BD; esta es la convención que usa el agente, ver codes.py):
  right_type  A Acceso · R Rectificación · C Cancelación · O Oposición · P Portabilidad
  channel     V Virtual · P Presencial · C Correo
  priority    A Alta · M Media · B Baja
  status ARCO P Pendiente · T En trámite · A Atendida · D Denegada
  status consent V Vigente · R Revocado · E Expirado

Uso:  python generar_datos_g3.py            (escribe database/seeds/g3_01_arco_consentimientos.sql)
"""

from __future__ import annotations

import json
import random
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

SEED = 20260601
HOY = date(2026, 12, 6)          # fecha de referencia de los datos históricos
ID_BASE = 3000                   # rango de ids del G3: 3001-3999 (issue #5)
ID_MAX = 3999
USUARIO = "g3.demo"
USUARIO_ANTERIOR = "g3_demo"     # nombre de la versión anterior: se renombra al cargar
AGENTE = Path(__file__).resolve().parents[1]
PERFILES = AGENTE / "config" / "perfiles-jurisdiccion.json"
DESTINO = AGENTE.parents[1] / "database" / "seeds" / "g3_01_arco_consentimientos.sql"
FERIADOS = frozenset(d for dias in json.loads(PERFILES.read_text(encoding="utf-8"))["PE-LEY29733"]["holidays"].values()
                     for d in dias)
LIMA = timezone(timedelta(hours=-5))
SLA = {"A": 20, "R": 10, "C": 10, "O": 10, "P": 20}   # días hábiles por derecho

SEDES = {  # distrito, peso
    "Arequipa": 0.50, "Camaná": 0.20, "Mollendo": 0.15, "El Pedregal": 0.15,
}
RESPONSABLES = [
    "Oficial de Datos - Sede Central", "Asesoría Legal", "Mesa de Partes", "Soporte TI",  # transversales
]
RESP_SEDE = {"Camaná": "Responsable Sede Camaná", "Mollendo": "Responsable Sede Mollendo",
             "El Pedregal": "Responsable Sede El Pedregal", "Arequipa": "Oficial de Datos - Sede Central"}
TRATAMIENTOS = ["Matrícula y registro académico", "Historias clínicas del tópico", "Videovigilancia",
                "Boletines y comunicaciones", "Postulación a admisión", "Gestión de personal",
                "Biblioteca y préstamos", "Becas y bienestar"]
FINALIDADES = [  # finalidad, categoría, base legal
    ("Envío de comunicaciones institucionales", "Comunicaciones", "Consentimiento"),
    ("Uso de imagen en actividades académicas", "Imagen", "Consentimiento"),
    ("Tratamiento de datos de salud en tópico", "Salud", "Consentimiento expreso"),
    ("Encuestas de satisfacción", "Mejora del servicio", "Consentimiento"),
    ("Registro en bolsa de empleo", "Empleabilidad", "Consentimiento"),
    ("Contacto por eventos y charlas", "Marketing institucional", "Consentimiento"),
]


def sql(v) -> str:
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, datetime):
        return f"'{v.isoformat(sep=' ')}'"
    return "'" + str(v).replace("'", "''") + "'"


def upsert(tabla: str, valores: dict, clave: str, literales: str | None = None) -> str:
    """INSERT idempotente que deja la fila igual a la generada: si el código (o el id) ya existe, la actualiza."""
    cols = ", ".join(valores)
    lits = literales if literales is not None else ", ".join(sql(x) for x in valores.values())
    cambios = ", ".join(f"{c} = EXCLUDED.{c}" for c in valores if c not in ("id", clave))
    return (f"INSERT INTO :schema.{tabla} ({cols}) VALUES ({lits}) "
            f"ON CONFLICT ({clave}) DO UPDATE SET {cambios};")


def dias_habiles(inicio: date, n: int) -> date:
    d = inicio
    while n > 0:
        d += timedelta(days=1)
        if d.weekday() < 5 and d.isoformat() not in FERIADOS:
            n -= 1
    return d


def elegir_sede(rng: random.Random) -> str:
    return rng.choices(list(SEDES), weights=list(SEDES.values()))[0]


def hora(rng: random.Random, d: date) -> datetime:
    return datetime(d.year, d.month, d.day, rng.randint(8, 17), rng.randint(0, 59), tzinfo=LIMA)


def dia_habil_aleatorio(rng: random.Random, desde: date, hasta: date) -> date:
    while True:
        d = desde + timedelta(days=rng.randint(0, (hasta - desde).days))
        if d.weekday() < 5:
            return d


def generar_arco(rng: random.Random) -> list[dict]:
    filas = []
    n = 0
    # (inicio, fin, cantidad): más volumen en 2026 (campaña de adecuación)
    tramos = [(date(2024, 3, 1), date(2024, 12, 20), 48), (date(2025, 1, 6), date(2025, 12, 19), 70),
              (date(2026, 1, 5), date(2026, 10, 30), 60)]
    for ini, fin, cant in tramos:
        for _ in range(cant):
            n += 1
            sede = elegir_sede(rng)
            derecho = rng.choices("ARCOP", weights=[40, 20, 18, 12, 10])[0]
            recep = hora(rng, dia_habil_aleatorio(rng, ini, fin))
            limite = dias_habiles(recep.date(), SLA[derecho])
            # 12 % de las atendidas fuera de plazo, 8 % denegadas
            r = rng.random()
            estado = "D" if r < 0.08 else "A"
            tarde = rng.random() < 0.12
            dur = SLA[derecho] + rng.randint(2, 12) if tarde else rng.randint(2, SLA[derecho] - 1)
            resp = hora(rng, dias_habiles(recep.date(), dur))
            filas.append(dict(n=n, recep=recep, derecho=derecho, sede=sede, estado=estado, resp=resp,
                              limite=limite, abierta=False))
    # Casos abiertos "vivos" (relativos a hoy): unos a medias, unos atrasados, unos al día
    abiertos = [  # días corridos desde la recepción, estado
        (3, "P"), (5, "T"), (8, "T"), (12, "P"), (15, "T"), (21, "T"), (26, "P"),
        (30, "T"), (38, "T"), (45, "P"), (52, "T"), (60, "P"),
    ]
    for dias, estado in abiertos:
        n += 1
        sede = elegir_sede(rng)
        derecho = rng.choices("ARCOP", weights=[40, 20, 18, 12, 10])[0]
        d = HOY - timedelta(days=dias)
        while d.weekday() >= 5:
            d -= timedelta(days=1)
        recep = hora(rng, d)
        filas.append(dict(n=n, recep=recep, derecho=derecho, sede=sede, estado=estado, resp=None,
                          limite=dias_habiles(recep.date(), SLA[derecho]), abierta=True))
    return filas


def sql_arco(filas: list[dict], rng: random.Random) -> list[str]:
    out = []
    for f in filas:
        n, sede = f["n"], f["sede"]
        cod = f"G3-ARCO-{f['recep'].year}-{n:04d}"
        responsable = RESP_SEDE[sede] if rng.random() < 0.7 else rng.choice(RESPONSABLES)
        canal = rng.choices("VPC", weights=[60, 30, 10])[0]
        prioridad = rng.choices("AMB", weights=[20, 50, 30])[0]
        nombre = f"Titular {n:04d}"
        doc = f"9{n:07d}"
        notas = None
        if not f["abierta"]:
            notas = ("Solicitud atendida; se notificó al titular." if f["estado"] == "A"
                     else "Solicitud denegada por falta de acreditación de identidad.")
        v = dict(
            id=ID_BASE + n, created_at=f["recep"], updated_at=f["resp"] or f["recep"], is_deleted=False, deleted_at=None,
            case_code=cod, channel=canal, applicant_first_names=nombre, applicant_last_names="Anónimo",
            applicant_doc_type="DNI", applicant_doc_number=doc, applicant_address=None,
            applicant_district=sede, applicant_province="Arequipa", applicant_department="Arequipa",
            applicant_phone=None, applicant_mobile=None, applicant_email=f"titular{n:04d}@example.test",
            applicant_portability_email=None, has_representative=False, rep_first_names=None,
            rep_last_names=None, rep_doc_type=None, rep_doc_number=None, rep_address=None, rep_district=None,
            rep_province=None, rep_department=None, rep_phone=None, rep_mobile=None, rep_email=None,
            right_type=f["derecho"], treatment=rng.choice(TRATAMIENTOS),
            description="Solicitud sintética de demostración (sin datos reales).", responsible=responsable,
            priority=prioridad, status=f["estado"], reception_datetime=f["recep"], sla_days=SLA[f["derecho"]],
            response_datetime=f["resp"], response_notes=notas, created_by_id=None, deleted_by_id=None,
            updated_by_id=None,
        )
        out.append(upsert("core_arcorequest", v, "case_code"))
    return out


def generar_consentimientos(rng: random.Random) -> tuple[list[str], list[str]]:
    cons, hist = [], []
    hid = 0
    for n in range(1, 121):
        sede = elegir_sede(rng)
        fin, ffin = rng.choice([(date(2024, 2, 1), date(2024, 12, 20)), (date(2025, 1, 6), date(2025, 12, 19)),
                                (date(2026, 1, 5), date(2026, 10, 30))])
        otorg = hora(rng, dia_habil_aleatorio(rng, fin, ffin))
        fin_, cat, base = rng.choice(FINALIDADES)
        metodo = rng.choices("WPEA", weights=[50, 25, 15, 10])[0]
        expira = otorg + timedelta(days=365 * 2)
        r = rng.random()
        estado, rev_en, motivo = "V", None, None
        if r < 0.22:
            estado = "R"
            rev_en = otorg + timedelta(days=rng.randint(20, 400))
            if rev_en.date() > HOY:
                rev_en = otorg + timedelta(days=15)
            motivo = rng.choice(["El titular ya no desea recibir comunicaciones", "Retiro del consentimiento por el titular",
                                 "Cambio de situación académica"])
        elif expira.date() < HOY:
            estado = "E"
        vals = dict(
            id=ID_BASE + n, created_at=otorg, updated_at=rev_en or otorg, is_deleted=False, deleted_at=None,
            consent_code=f"G3-CONS-{otorg.year}-{n:04d}", data_subject_id=f"9{n + 5000:07d}",
            data_subject_name=f"Titular C{n:04d}", email=f"titularc{n:04d}@example.test", phone=None,
            purpose=fin_, purpose_category=cat, legal_basis=base, privacy_notice_version="v2.0",
            capture_method=metodo, granted_at=otorg, expires_at=expira, evidence_type="D", evidence_file=None,
            evidence_file_name=None, evidence_hash=None, ip_address=None, evidence_url=None,
            observations=f"Sede: {sede}. Dato sintético de demostración.", status=estado, revoked_at=rev_en,
            revoked_reason=motivo, created_by_id=":g3uid", deleted_by_id=None,
            revoked_by_id=(":g3uid" if rev_en else None), updated_by_id=None,
        )
        lits = ", ".join(str(x) if x == ":g3uid" else sql(x) for x in vals.values())
        cons.append(upsert("core_consent", vals, "consent_code", lits))
        eventos = [("V", otorg, "Otorgamiento", metodo)]
        if estado == "R":
            eventos.append(("R", rev_en, motivo, metodo))
        elif estado == "E":
            eventos.append(("E", expira, "Vencimiento del plazo de vigencia", None))
        for est, cuando, motivo_h, met in eventos:
            hid += 1
            h = dict(id=ID_BASE + hid, status=est, changed_at=cuando, actor="Sistema (datos sintéticos)", reason=motivo_h,
                     capture_method=met, note=None, changed_by_id=None, consent_id=ID_BASE + n)
            hist.append(upsert("core_consenthistory", h, "id"))
    return cons, hist


def migrar_version_anterior() -> list[str]:
    """Bases cargadas con la versión anterior (ids 1..N, usuario g3_demo): se llevan a las convenciones del issue #5.

    Solo toca filas del G3, reconocibles por su código. La FK historial -> consentimiento es DEFERRABLE INITIALLY
    DEFERRED, así que mover los dos ids dentro de la misma transacción es válido."""
    return [
        "UPDATE :schema.core_consenthistory h SET id = h.id + 3000, consent_id = h.consent_id + 3000"
        " FROM :schema.core_consent c WHERE c.id = h.consent_id AND c.consent_code LIKE 'G3-CONS-%' AND c.id < 3001;",
        "UPDATE :schema.core_consent SET id = id + 3000 WHERE consent_code LIKE 'G3-CONS-%' AND id < 3001;",
        "UPDATE :schema.core_arcorequest SET id = id + 3000 WHERE case_code LIKE 'G3-ARCO-%' AND id < 3001;",
        f"UPDATE :schema.auth_user SET username = '{USUARIO}', email = '{USUARIO}@unsa.example'"
        f" WHERE username = '{USUARIO_ANTERIOR}'"
        f" AND NOT EXISTS (SELECT 1 FROM :schema.auth_user WHERE username = '{USUARIO}');",
    ]


def subir_secuencia(tabla: str) -> str:
    """La secuencia nunca queda por debajo del mayor id (solo sube): el siguiente INSERT de cualquier grupo no choca."""
    return (f"SELECT format('SELECT setval(%L, GREATEST((SELECT MAX(id) FROM %s.{tabla}), (SELECT last_value FROM %s)))',"
            f" s, :'schema', s) FROM pg_get_serial_sequence(format('%s.{tabla}', :'schema'), 'id') AS s \\gexec")


def main() -> Path:
    rng = random.Random(SEED)
    filas = generar_arco(rng)
    arco = sql_arco(filas, rng)
    cons, hist = generar_consentimientos(rng)
    for nombre, n in (("solicitudes", len(arco)), ("consentimientos", len(cons)), ("eventos", len(hist))):
        if ID_BASE + n > ID_MAX:
            raise SystemExit(f"{n} {nombre} no caben en el rango de ids del G3 ({ID_BASE + 1}-{ID_MAX})")
    cab = [
        "-- =============================================================================",
        "-- G3 · 01 · Solicitudes ARCO-P y consentimientos 2024-2026 (issue #5: un script por grupo)",
        "-- GENERADO por agents/Agente_derechos_dsar-Grupo3/bd/generar_datos_g3.py: no editar a mano.",
        "-- Datos SINTÉTICOS y anonimizados (Titular NNNN, DNI 9xxxxxxx, correos @example.test). Determinista e",
        "-- idempotente: las filas del G3 se reconocen por su código y se actualizan si ya existen.",
        "-- Rango de ids del Grupo 3: 3001-3999 en core_arcorequest, core_consent y core_consenthistory.",
        "-- Uso: psql -f g3_01_arco_consentimientos.sql   (esquema demo; otro con -v schema=...)",
        "-- =============================================================================",
        r"\set ON_ERROR_STOP on",
        r"\if :{?schema}", r"\else", r"  \set schema demo", r"\endif",
        "BEGIN;",
        *migrar_version_anterior(),
        # usuario sintético: created_by_id de consentimientos es NOT NULL con FK a auth_user.
        # El id lo asigna la secuencia (como hacen los demás grupos); nunca MAX(id)+1, que deja la secuencia atrás.
        # WHERE NOT EXISTS y no ON CONFLICT: así una recarga no consume valores de la secuencia.
        "INSERT INTO :schema.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff,"
        f" is_active, date_joined) SELECT '!sin-acceso', false, '{USUARIO}', 'Agente de Derechos ARCO-P (G3)',"
        f" 'Datos sintéticos', '{USUARIO}@unsa.example', false, false, '2024-01-02 08:00-05'"
        f" WHERE NOT EXISTS (SELECT 1 FROM :schema.auth_user WHERE username = '{USUARIO}');",
        subir_secuencia("auth_user"),
        f"SELECT id AS g3uid FROM :schema.auth_user WHERE username = '{USUARIO}' \\gset",
    ]
    pie = [subir_secuencia(t) for t in ("core_arcorequest", "core_consent", "core_consenthistory")] + ["COMMIT;"]
    DESTINO.write_text("\n".join(cab + arco + cons + hist + pie) + "\n", encoding="utf-8", newline="\n")
    print(f"{DESTINO.name}: {len(arco)} solicitudes ARCO, {len(cons)} consentimientos, {len(hist)} eventos de historial")
    return DESTINO


if __name__ == "__main__":
    main()
