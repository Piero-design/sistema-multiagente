"""Genera `datos_g3_unsa_2024_2026.sql`: datos sintéticos ANONIMIZADOS para las tablas del Grupo 3.

Tablas (esquema demo de Gestitel): core_arcorequest, core_consent, core_consenthistory.
Es determinista (semilla fija) e idempotente (ON CONFLICT DO NOTHING): se puede cargar varias veces.
Nada es real: titulares "Titular NNNN", documentos ficticios, correos @example.test.

Códigos (Django no los guarda en la BD; esta es la convención que usa el agente, ver codes.py):
  right_type  A Acceso · R Rectificación · C Cancelación · O Oposición · P Portabilidad
  channel     V Virtual · P Presencial · C Correo
  priority    A Alta · M Media · B Baja
  status ARCO P Pendiente · T En trámite · A Atendida · D Denegada
  status consent V Vigente · R Revocado · E Expirado

Uso:  python generar_datos_g3.py            (escribe datos_g3_unsa_2024_2026.sql junto a este script)
"""

from __future__ import annotations

import random
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

SEED = 20260601
HOY = date(2026, 12, 6)          # fecha de referencia de los datos históricos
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


def dias_habiles(inicio: date, n: int) -> date:
    d = inicio
    while n > 0:
        d += timedelta(days=1)
        if d.weekday() < 5:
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
            id=n, created_at=f["recep"], updated_at=f["resp"] or f["recep"], is_deleted=False, deleted_at=None,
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
        cols = ", ".join(v)
        vals = ", ".join(sql(x) for x in v.values())
        out.append(f"INSERT INTO :schema.core_arcorequest ({cols}) VALUES ({vals}) ON CONFLICT DO NOTHING;")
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
            id=n, created_at=otorg, updated_at=rev_en or otorg, is_deleted=False, deleted_at=None,
            consent_code=f"G3-CONS-{otorg.year}-{n:04d}", data_subject_id=f"9{n + 5000:07d}",
            data_subject_name=f"Titular C{n:04d}", email=f"titularc{n:04d}@example.test", phone=None,
            purpose=fin_, purpose_category=cat, legal_basis=base, privacy_notice_version="v2.0",
            capture_method=metodo, granted_at=otorg, expires_at=expira, evidence_type="D", evidence_file=None,
            evidence_file_name=None, evidence_hash=None, ip_address=None, evidence_url=None,
            observations=f"Sede: {sede}. Dato sintético de demostración.", status=estado, revoked_at=rev_en,
            revoked_reason=motivo, created_by_id=":g3uid", deleted_by_id=None,
            revoked_by_id=(":g3uid" if rev_en else None), updated_by_id=None,
        )
        cols = ", ".join(vals)
        lits = ", ".join(str(x) if x == ":g3uid" else sql(x) for x in vals.values())
        cons.append(f"INSERT INTO :schema.core_consent ({cols}) VALUES ({lits}) ON CONFLICT DO NOTHING;")
        eventos = [("V", otorg, "Otorgamiento", metodo)]
        if estado == "R":
            eventos.append(("R", rev_en, motivo, metodo))
        elif estado == "E":
            eventos.append(("E", expira, "Vencimiento del plazo de vigencia", None))
        for est, cuando, motivo_h, met in eventos:
            hid += 1
            h = dict(id=hid, status=est, changed_at=cuando, actor="Sistema (datos sintéticos)", reason=motivo_h,
                     capture_method=met, note=None, changed_by_id=None, consent_id=n)
            hist.append(f"INSERT INTO :schema.core_consenthistory ({', '.join(h)}) VALUES "
                        f"({', '.join(sql(x) for x in h.values())}) ON CONFLICT DO NOTHING;")
    return cons, hist


def main() -> Path:
    rng = random.Random(SEED)
    filas = generar_arco(rng)
    arco = sql_arco(filas, rng)
    cons, hist = generar_consentimientos(rng)
    cab = [
        "-- DATOS DE DEMOSTRACIÓN (sintéticos y anonimizados) del Grupo 3, 2024-2026. No contienen datos reales.",
        "-- Generado por generar_datos_g3.py (determinista). Idempotente: ON CONFLICT DO NOTHING.",
        "-- Uso: psql -v schema=demo -f datos_g3_unsa_2024_2026.sql",
        r"\set ON_ERROR_STOP on",
        r"\if :{?schema}", r"\else", r"  \set schema demo", r"\endif",
        "BEGIN;",
        # usuario sintético: created_by_id de consentimientos es NOT NULL con FK a auth_user.
        # El id lo asigna la secuencia (como hacen los demás grupos); nunca MAX(id)+1, que deja la secuencia atrás
        # y hace fallar el siguiente INSERT de cualquier grupo.
        "INSERT INTO :schema.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff,"
        " is_active, date_joined) VALUES ('!sin-acceso', false, 'g3_demo', 'Datos', 'Sintéticos',"
        " 'g3_demo@example.test', false, false, now()) ON CONFLICT (username) DO NOTHING;",
        # Repara bases cargadas con la versión anterior: la secuencia nunca queda por debajo del mayor id (solo sube).
        "SELECT format('SELECT setval(%L, GREATEST((SELECT MAX(id) FROM %s.auth_user), (SELECT last_value FROM %s)))',"
        " s, :'schema', s) FROM pg_get_serial_sequence(format('%s.auth_user', :'schema'), 'id') AS s \\gexec",
        r"SELECT id AS g3uid FROM :schema.auth_user WHERE username = 'g3_demo' \gset",
    ]
    pie = [
        "SELECT setval(pg_get_serial_sequence(format('%s.core_arcorequest', :'schema'), 'id'),"
        " (SELECT MAX(id) FROM :schema.core_arcorequest));",
        "SELECT setval(pg_get_serial_sequence(format('%s.core_consent', :'schema'), 'id'),"
        " (SELECT MAX(id) FROM :schema.core_consent));",
        "SELECT setval(pg_get_serial_sequence(format('%s.core_consenthistory', :'schema'), 'id'),"
        " (SELECT MAX(id) FROM :schema.core_consenthistory));",
        "COMMIT;",
    ]
    destino = Path(__file__).with_name("datos_g3_unsa_2024_2026.sql")
    destino.write_text("\n".join(cab + arco + cons + hist + pie) + "\n", encoding="utf-8")
    print(f"{destino.name}: {len(arco)} solicitudes ARCO, {len(cons)} consentimientos, {len(hist)} eventos de historial")
    return destino


if __name__ == "__main__":
    main()
