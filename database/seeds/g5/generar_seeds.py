#!/usr/bin/env python3
"""Genera los seeds SQL del Grupo 5 a partir de datos_unsa.py (solo biblioteca estándar).

    python database/seeds/g5/generar_seeds.py

Escribe en database/seeds/:
  g5_00_usuarios_provisional.sql  responsables UNSA como cargos g5.* (provisional hasta el seed común de usuarios, #5)
  g5_01_documentos.sql             Gestión Documental: core_document, core_documentversion y tablas g5_* (migración 007)
  g5_02_terceros.sql               Terceros/DPA sobre la extensión del Agente 7 (se omite si no está instalada) y el
                                   mapa sistema -> tercero del receptor G3 -> G5

Las tablas las crea database/migrations/007_g5_gestion_documental.sql (y la extensión del grupo); los permisos,
database/roles/05_g5_documental.sql. Aquí solo hay datos.

Todos son idempotentes (se pueden ejecutar varias veces sin duplicar) y usan códigos de negocio, nunca ids fijos.
La matriz de controles de cada evaluación sale de una semilla fija: el resultado es siempre el mismo.
"""
import json
import random
import sys
from datetime import date, timedelta
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import datos_unsa as D  # noqa: E402

SALIDA = AQUI.parent


def q(v):
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    return "'" + str(v).replace("'", "''") + "'"


def uid(clave):
    """Id del usuario g5.<clave>: siempre por nombre de usuario, nunca un id fijo (otros grupos también insertan)."""
    return f"(SELECT id FROM demo.auth_user WHERE username = {q(D.usuario(clave))})"


def mas_meses(d, meses):
    y, m = divmod(d.month - 1 + meses, 12)
    dia = min(d.day, [31, 29 if (d.year + y) % 4 == 0 else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m])
    return date(d.year + y, m + 1, dia)


def f(s):
    return date.fromisoformat(s)


CABECERA = """-- =============================================================================
-- {titulo}
-- GENERADO por database/seeds/g5/generar_seeds.py a partir de datos_unsa.py: no editar a mano.
-- Datos SINTÉTICOS (responsables como cargos, sin nombres de personas; empresas y números de resolución ficticios;
-- correos en el dominio reservado .example). Fechas históricas fijas (nunca now()). Idempotente.
-- =============================================================================
\\set ON_ERROR_STOP on
"""


# ------------------------------------------------------------------------------------------ 00 usuarios
def seed_usuarios():
    out = [CABECERA.format(titulo="G5 · 00 · Responsables UNSA (PROVISIONAL hasta el seed común de usuarios, issue #5)"),
           "BEGIN;"]
    # password '!' = sin contraseña utilizable e is_active = false: identidades de trazabilidad, no cuentas para entrar.
    # first_name = cargo (sin nombres de personas). date_joined fijo: el inicio del PIMS (2019), no la fecha de carga.
    for u, (cargo, unidad, sede) in D.USUARIOS.items():
        out.append(f"""INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, {q(D.usuario(u))}, {q(cargo[:150])}, '', {q(D.correo(u))}, false, false, '2019-10-01 08:00-05'
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = {q(D.usuario(u))});""")
        out.append(f"""INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT {uid(u)}, {q(unidad[:100])}, {q(cargo[:100])}, false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = {uid(u)});""")
    out.append("COMMIT;")
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------------------------------ 01 documentos
def responsable_texto(u):
    return D.cargo(u)[:100]


def seed_documentos():
    out = [CABECERA.format(titulo="G5 · 01 · Gestión Documental del PIMS (core_document, core_documentversion y g5_*)"),
           "-- Requiere la migración 007 y g5_00_usuarios_provisional.sql (o el seed común de usuarios con los mismos username).", "BEGIN;"]
    por_codigo = {d["codigo"]: d for d in D.DOCUMENTOS}
    for d in D.DOCUMENTOS:
        vers = d["versiones"]
        aprobadas = [v for v in vers if v[4] == "A"]
        ult_apr = aprobadas[-1]
        ultima = vers[-1]
        estado = "O" if d["obsoleto"] else ("R" if ultima[4] == "R" else "V")
        resp = d["responsable"]
        aprobador = "secretaria.general"
        out.append(f"""
-- {d['codigo']} · {d['nombre']}
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ({q(vers[0][1] + ' 09:00-05')}, {q(ultima[1] + ' 09:00-05')}, false, {q(d['codigo'])}, {ultima[0]}, {q(d['nombre'][:100])},
        {q(D.CATEGORIA[d['tipo']])}, {q(estado)}, {q(responsable_texto(resp))}, {uid(resp)}, {q(ult_apr[1] + ' 12:00-05')}, {uid(aprobador)})
ON CONFLICT (code) DO NOTHING;""")
        for (ver, fecha, docapr, resumen, est) in vers:
            out.append(f"""INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT {q(fecha + ' 09:00-05')}, {q(fecha + ' 09:00-05')}, false, {ver}, {q(f"pims/documentos/{d['codigo']}/v{ver}.pdf")}, {q(resumen)}, {uid(resp)}, d.id
FROM demo.core_document d WHERE d.code = {q(d['codigo'])}
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, {q(est)}, {q(fecha if est == 'A' else None)}, {q(docapr)}, {uid(aprobador) if est == 'A' else 'NULL'}
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = {q(d['codigo'])} AND v.version = {ver}
ON CONFLICT (version_id) DO NOTHING;""")
            for (num, tit, txt) in D.SECCIONES.get((d["codigo"], ver), []):
                out.append(f"""INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, {q(num)}, {q(tit)}, {q(txt)} FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = {q(d['codigo'])} AND v.version = {ver}
ON CONFLICT (version_id, numero) DO NOTHING;""")
        proxima = f(d["proxima"]) if d["proxima"] else mas_meses(f(ult_apr[1]), d["revision"])
        if d["padre"]:      # un formato se revisa con su documento padre
            p = por_codigo[d["padre"]]
            pa = [v for v in p["versiones"] if v[4] == "A"][-1]
            proxima = mas_meses(f(pa[1]), p["revision"])
        unidad = D.USUARIOS[resp][1]
        out.append(f"""INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, {q(d['tipo'])}, {q(d['proceso'])}, {q(unidad)}, {q(d['sede'])}, {uid(resp)}, {q(d['clasificacion'])}, {q(ult_apr[2])},
       {q(d['revision'])}, {q(proxima.isoformat())}, {f"(SELECT id FROM demo.core_document WHERE code = {q(d['padre'])})" if d['padre'] else 'NULL'},
       ARRAY[{', '.join(q(x) for x in d['iso'])}]::text[], {q(d['fuente'])}, {q(d['fuente'] is None)}
FROM demo.core_document d WHERE d.code = {q(d['codigo'])}
ON CONFLICT (document_id) DO NOTHING;""")
    out.append("COMMIT;")
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------------------------------ 02 terceros
FACTOR = {"C": 1.0, "P": 0.5, "S": 0.25, "N": 0.0}
PROB = {2024: (0.45, 0.25, 0.10, 0.20), 2025: (0.60, 0.22, 0.08, 0.10), 2026: (0.74, 0.17, 0.05, 0.04)}
SECCION = lambda c: ".".join(c.split(".")[:3]) if c.startswith("A.2") else "A.3"  # noqa: E731


def severidad(estado, riesgo):
    if estado == "N":
        return {"A": "C", "M": "A", "B": "M"}[riesgo]
    if estado in ("P", "S"):
        return {"A": "M", "M": "B", "B": "B"}[riesgo]
    return None


def evaluar(codigo, anio, riesgo, aprobacion):
    """aprobacion A/L/D/R. Coherencia con la doble puerta: lo que el DPO y Legal aprobaron no puede tener un
    hallazgo que obligue a 'No recomendable' (se aprobó tras enmendar): sus críticos y, con riesgo PII alto,
    cualquier 'No cumple' quedan en 'Parcial'. Lo rechazado conserva sus incumplimientos."""
    rnd = random.Random(codigo)
    pc, pp, ps, _ = PROB[anio]
    if aprobacion == "R":
        pc, pp, ps = 0.30, 0.25, 0.10
    filas = []
    for c in D.CONTROLES:
        x = rnd.random()
        est = "C" if x < pc else "P" if x < pc + pp else "S" if x < pc + pp + ps else "N"
        if c in D.CRITICOS and est == "S":
            est = "N"                                         # crítico ausente = No cumple (criterios §2)
        if aprobacion in ("A", "L") and est == "N" and (c in D.CRITICOS or riesgo == "A"):
            est = "P"
        filas.append((c, est))
    pesos = {c: 3 if c in D.CRITICOS else 1 for c in D.CONTROLES}
    base = sum(pesos[c] * FACTOR[e] for c, e in filas) / sum(pesos.values()) * 100
    altas = [c for c, e in filas if e == "N" and c in D.CRITICOS]
    puntaje = max(0, round(base - min(20, 5 * len(altas))))
    banda = "B" if puntaje >= 80 else "M" if puntaje >= 50 else "A"
    critica = any(severidad(e, riesgo) == "C" for _, e in filas)
    veredicto = "N" if (altas or critica or puntaje < 50) else ("R" if puntaje >= 80 else "C")
    secciones = {}
    for c, e in filas:
        s = SECCION(c)
        secciones.setdefault(s, []).append((pesos[c], FACTOR[e]))
    sec = {s: round(sum(p * v for p, v in xs) / sum(p for p, _ in xs) * 100) for s, xs in secciones.items()}
    alertas = [{"nivel": "Alta", "control": c, "descripcion": f"Control crítico {c} sin cláusula que lo cumpla"} for c in altas[:4]]
    return filas, round(base, 2), puntaje, banda, veredicto, sec, alertas


def seed_terceros():
    out = [CABECERA.format(titulo="G5 · 02 · Terceros y contratos de encargo (DPA) 2022-2026"),
           "-- Requiere la extensión del Agente 7 (G5_BD_EXTENSION=true: agents/Agente_terceros_dpa-Grupo5/bd/agente7_terceros_dpa.sql).",
           "SELECT to_regclass('demo.core_thirdparty') IS NOT NULL AS g5_ext \\gset",
           "\\if :g5_ext", "BEGIN;"]
    for cod, (nom, ruc, pais, serv, rol, riesgo, ia, sede, proc, resp) in D.TERCEROS.items():
        out.append(f"""INSERT INTO demo.core_thirdparty (code, name, tax_id, country, service_description, contact_email, pims_role, pii_risk_level,
       uses_ai_on_data, status, source, created_by_id)
VALUES ({q(cod)}, {q(nom)}, {q(ruc)}, {q(pais)}, {q(serv)}, {q('privacidad@' + cod.lower() + '.example')}, {q(rol)}, {q(riesgo)}, {q(ia)}, 'A', 'M', {uid('agente')})
ON CONFLICT (code) DO NOTHING;""")
    for cod, (ter, tit, tipo, firma, ini, fin, pre, auto, intl, paises, est) in D.CONTRATOS.items():
        _, _, _, _, _, _, _, sede, proc, resp = D.TERCEROS[ter]
        creado = firma or ini
        out.append(f"""INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT {q(creado + ' 10:00-05')}, {q(creado + ' 10:00-05')}, {q(cod)}, t.id, {q(tit)}, {q(tipo)}, {q(firma)}, {q(ini)}, {q(fin)}, {pre}, {q(auto)}, {q(intl)},
       {q(json.dumps(paises, ensure_ascii=False))}::jsonb, {q(f'pims/contratos/{cod}.pdf')}, {q(est)}, {uid('agente')}
FROM demo.core_thirdparty t WHERE t.code = {q(ter)}
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, {uid(resp)}, {q(sede)}, {q(proc)} FROM demo.core_dpacontract c WHERE c.contract_code = {q(cod)}
ON CONFLICT (contract_id) DO NOTHING;""")
    for (ecod, ccod, fecha, aprob) in D.EVALUACIONES:
        ter = D.CONTRATOS[ccod][0]
        riesgo = D.TERCEROS[ter][5]
        filas, base, punt, banda, ver, sec, alertas = evaluar(ecod, int(fecha[:4]), riesgo, aprob)
        out.append(f"""
INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT {q(fecha + ' 11:00-05')}, {q(fecha + ' 11:00-05')}, {q(ecod)}, c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       {q(riesgo)}, {base}, {punt}, {q(banda)}, {q(ver)}, {q(json.dumps(sec))}::jsonb, {q(json.dumps(alertas, ensure_ascii=False))}::jsonb,
       {q(f'Evaluación sintética {ecod} del contrato {ccod} (datos de demostración del Grupo 5).')}, true, 'D', {uid('agente')}
FROM demo.core_dpacontract c WHERE c.contract_code = {q(ccod)}
ON CONFLICT (assessment_code) DO NOTHING;""")
        valores = ",\n       ".join(
            f"({q(c)}, {q(c in D.CRITICOS)}, {3 if c in D.CRITICOS else 1}, {q(e)}, {q(severidad(e, riesgo))}, 'N')" for c, e in filas)
        out.append(f"""INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES {valores}) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = {q(ecod)}
ON CONFLICT (assessment_id, control_code) DO NOTHING;""")
        pasos = {"A": [("D", "A", 2), ("L", "A", 6)], "L": [("D", "A", 3)], "R": [("D", "R", 4)], "D": []}[aprob]
        for paso, dec, dias in pasos:
            quien = "oficial.datos" if paso == "D" else "jefe.oaj"
            cargo = D.cargo(quien)
            cuando = (f(fecha) + timedelta(days=dias)).isoformat()
            com = {"A": "Conforme con el expediente y el plan de remediación.",
                   "R": "Rechazado: faltan cláusulas críticas (A.3.10, A.3.12). Solicitar enmienda al proveedor."}[dec]
            out.append(f"""INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, {q(paso)}, {q(dec)}, {uid(quien)}, {q(cargo[:150])}, {q(cargo)}, {q(com)}, {q(cuando + ' 16:00-05')}
FROM demo.core_dpaassessment a WHERE a.assessment_code = {q(ecod)}
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = {q(paso)});""")
    out.append("-- Receptor G3 -> G5: qué encargado trata cada sistema que reporta el G3 (source_systems del sobre)")
    for sistema, filas_m in D.MAPA_SISTEMAS.items():
        for ter, nota in filas_m:
            out.append(f"""INSERT INTO demo.g5_mapa_sistema_tercero (source_system, tercero_codigo, nota)
VALUES ({q(sistema)}, {q(ter)}, {q(nota)}) ON CONFLICT (source_system, tercero_codigo) DO NOTHING;""")
    out.append("""
-- Ciclo de vida del proveedor (extensión §10): subencargados declarados, riesgo propuesto y enmiendas derivados de
-- cada evaluación (g5_derivar_ciclo es idempotente). Los expedientes aprobados ya pasaron a la lista maestra con el
-- disparador de la aprobación de Legal.""")
    for ccod, subs in D.SUBENCARGADOS.items():
        for nom, pais, serv, gar, ecod, nuevo in subs:
            out.append(f"""INSERT INTO demo.g5_subencargado (contract_id, nombre, pais, servicio, garantias_transferencia, primera_evaluacion_id,
       ultima_evaluacion_id, nuevo_en_reevaluacion, aviso_garantizado)
SELECT c.id, {q(nom)}, {q(pais)}, {q(serv)}, {q(gar)}, a.id, a.id, {q(nuevo)},
       EXISTS (SELECT 1 FROM demo.core_dpacontrolresult r WHERE r.assessment_id = a.id AND r.control_code = 'A.2.5.9' AND r.result_status = 'C')
FROM demo.core_dpacontract c JOIN demo.core_dpaassessment a ON a.assessment_code = {q(ecod)}
WHERE c.contract_code = {q(ccod)}
ON CONFLICT (contract_id, nombre) DO NOTHING;""")
    out.append("""SELECT count(*) AS g5_derivadas FROM (SELECT demo.g5_derivar_ciclo(id) FROM demo.core_dpaassessment
  WHERE model_provider = 'sintetico' ORDER BY created_at) x;
-- Seguimiento sintético de las enmiendas: las de evaluaciones aprobadas con plazo anterior a octubre de 2026 se
-- cumplieron en su mayoría; una de cada ocho sigue pendiente y otra de cada ocho está en curso (regla fija, md5).
UPDATE demo.g5_remediacion m
   SET estado = CASE WHEN substr(md5(a.assessment_code || m.orden), 1, 1) IN ('0', '1') THEN 'P'
                     WHEN substr(md5(a.assessment_code || m.orden), 1, 1) IN ('2', '3') THEN 'E' ELSE 'C' END,
       actualizado_por = 'g5.oficial.datos', actualizado_at = (m.fecha_compromiso - 3)::timestamptz,
       nota = 'Seguimiento sintético (datos de demostración)'
  FROM demo.core_dpaassessment a
 WHERE a.id = m.assessment_id AND a.model_provider = 'sintetico' AND a.approval_status = 'A'
   AND m.estado = 'P' AND m.actualizado_por IS NULL AND m.fecha_compromiso < '2026-10-01';""")
    out += ["COMMIT;", "\\else", "\\echo '[g5_02] Extensión del Agente 7 no instalada (G5_BD_EXTENSION=false): se omiten terceros y DPA.'",
            "\\endif"]
    return "\n".join(out) + "\n"


def main():
    for nombre, fn in (("g5_00_usuarios_provisional.sql", seed_usuarios), ("g5_01_documentos.sql", seed_documentos),
                       ("g5_02_terceros.sql", seed_terceros)):
        (SALIDA / nombre).write_text(fn(), encoding="utf-8", newline="\n")
        print("escrito", SALIDA / nombre)


if __name__ == "__main__":
    main()
