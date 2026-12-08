"""Consultas históricas a PostgreSQL: análisis puro y herramientas MCP con un almacén simulado (sin BD)."""

from __future__ import annotations

from datetime import date, datetime, timezone

import pytest
from mcp.server.mcpserver.exceptions import ToolError

from dsar.bd import analysis
from dsar.mcp import tools


def dt(y, m, d):
    return datetime(y, m, d, 10, 0, tzinfo=timezone.utc)


def arco(code, derecho, sede, estado, recep, resp=None, responsable="Asesoría Legal", sla=10):
    return dict(case_code=code, right_type=derecho, channel="V", sede=sede, responsible=responsable, priority="M",
                status=estado, reception_datetime=recep, sla_days=sla, response_datetime=resp)


ROWS = [
    arco("C1", "A", "Arequipa", "A", dt(2025, 3, 3), dt(2025, 3, 10)),            # a tiempo
    arco("C2", "R", "Camaná", "A", dt(2025, 3, 3), dt(2025, 4, 10)),              # fuera de plazo
    arco("C3", "A", "Camaná", "T", dt(2026, 11, 2), None),                        # abierto atrasado (vence 16/11)
    arco("C4", "C", "Mollendo", "P", dt(2026, 12, 1), None, "Soporte TI"),        # abierto, vence 15/12 (al día)
    arco("C5", "O", "Arequipa", "T", dt(2026, 11, 26), None, "Soporte TI"),       # vence 10/12: por vencer
]
CONS = [
    dict(consent_code="K1", categoria="Imagen", capture_method="W", status="V", granted_at=dt(2025, 1, 6),
         expires_at=dt(2027, 1, 6), revoked_at=None, sede="Arequipa"),
    dict(consent_code="K2", categoria="Imagen", capture_method="W", status="R", granted_at=dt(2025, 1, 6),
         expires_at=dt(2027, 1, 6), revoked_at=dt(2025, 2, 5), sede="Camaná"),
]
HOY = date(2026, 12, 7)


class FakeStore:
    def arco(self):
        return ROWS

    def consentimientos(self):
        return CONS


@pytest.fixture
def pg_ctx(service_ctx):
    service_ctx.pg_store_factory = FakeStore
    service_ctx.clock = lambda: datetime(2026, 12, 7, 15, 0, tzinfo=timezone.utc)
    return service_ctx


def test_dias_habiles():
    assert analysis.sumar_dias_habiles(date(2025, 3, 3), 5) == date(2025, 3, 10)
    assert analysis.dias_habiles_entre(date(2026, 12, 7), date(2026, 12, 4)) == -1


def test_resumen_solicitudes_cumplimiento():
    r = analysis.resumen_solicitudes(ROWS)
    assert r["total"] == 5 and r["atendidas_o_cerradas"] == 2 and r["fuera_de_plazo"] == 1
    assert r["cumplimiento_plazo_pct"] == 50.0
    assert r["por_sede"]["Camaná"] == {"total": 2, "fuera_de_plazo": 1, "abiertas_vencidas": 0}
    assert analysis.resumen_solicitudes(ROWS, sede="Camaná", derecho="R")["total"] == 1


def test_alertas_clasifica_por_responsable():
    a = analysis.alertas_plazos(ROWS, HOY, 5)
    assert (a["atrasados"], a["por_vencer"], a["al_dia"]) == (1, 1, 1)
    ti = a["por_responsable"]["Soporte TI"]
    assert [x["caso"] for x in ti["por_vencer"]] == ["C5"] and [x["caso"] for x in ti["al_dia"]] == ["C4"]
    assert a["por_responsable"]["Asesoría Legal"]["atrasado"][0]["caso"] == "C3"


def test_consentimientos_revocacion():
    r = analysis.resumen_consentimientos(CONS, hoy=HOY)
    assert r["tasa_revocacion_pct"] == 50.0 and r["dias_promedio_hasta_revocar"] == 30.0
    assert r["por_categoria"]["Imagen"]["revocados"] == 1


def test_herramientas_aceptan_nombres_y_no_filtran_datos_personales(pg_ctx):
    r = tools.hist_solicitudes(pg_ctx, derecho="Acceso", estado="Atendida")
    assert r["total"] == 1
    texto = str(tools.alertas_plazos(pg_ctx)) + str(tools.hist_consentimientos(pg_ctx))
    assert "@" not in texto and "applicant" not in texto
    with pytest.raises(ToolError):
        tools.hist_solicitudes(pg_ctx, derecho="Inventado")
    with pytest.raises(ToolError):
        tools.alertas_plazos(pg_ctx, dias_aviso=99)


def test_sin_dsn_da_error_claro(service_ctx):
    with pytest.raises(ToolError, match="DSAR_PG_DSN"):
        tools.alertas_plazos(service_ctx)


def test_recordatorios_diferenciados_y_con_aprobacion(pg_ctx):
    from dsar.core.errors import TransitionError
    from dsar.services import recordatorios

    r = tools.preparar_recordatorios(pg_ctx)
    sits = {(b["responsable"], b["situacion"]) for b in r["borradores_creados"]}
    assert sits == {("Asesoría Legal", "atrasado"), ("Soporte TI", "por_vencer"), ("Soporte TI", "al_dia")}
    # idempotente: no duplica borradores pendientes
    assert tools.preparar_recordatorios(pg_ctx)["borradores_creados"] == []
    items = {(i["responsible"], i["situation"]): i for i in recordatorios.listar(pg_ctx)}
    urgente = items[("Asesoría Legal", "atrasado")]
    assert "URGENTE" in urgente["subject"] and "C3" in urgente["body"]
    assert "URGENTE" not in items[("Soporte TI", "al_dia")]["subject"]
    assert "@" not in urgente["body"]
    # no se puede enviar sin aprobar, y aun aprobado el envío está desactivado por defecto
    with pytest.raises(TransitionError, match="aprobarse"):
        recordatorios.enviar(pg_ctx, urgente["id"], "dpo")
    recordatorios.aprobar(pg_ctx, urgente["id"], "dpo")
    with pytest.raises(TransitionError, match="desactivado"):
        recordatorios.enviar(pg_ctx, urgente["id"], "dpo")


def test_vencido_en_fin_de_semana_cuenta_como_atrasado():
    fila = arco("W1", "A", "Arequipa", "T", dt(2026, 11, 6), None, sla=20)   # vence el viernes 4/12
    a = analysis.alertas_plazos([fila], date(2026, 12, 6), 5)               # hoy es domingo
    assert (a["atrasados"], a["por_vencer"]) == (1, 0)


def test_vencidas_abiertas_y_revocaciones_por_fecha_de_revocacion():
    r = analysis.resumen_solicitudes(ROWS, hoy=HOY)
    assert r["abiertas_vencidas"] == 1 and r["por_sede"]["Camaná"]["abiertas_vencidas"] == 1
    c = analysis.resumen_consentimientos(CONS, desde=date(2025, 2, 1), hasta=date(2025, 2, 28), hoy=HOY)
    assert c["total"] == 0 and c["revocaciones_en_periodo"]["por_categoria"] == {"Imagen": 1}



def test_alerta_automatica_al_dpo_sin_repetirse(pg_ctx):
    from dsar.services import alertas, recordatorios

    r = alertas.revisar(pg_ctx)
    assert r["estado"] == "alerta_nueva" and r["atrasados"] == 1 and r["por_vencer"] == 1 and r["borradores"] == 2
    a = alertas.listar(pg_ctx, "nueva")[0]
    assert a["detail"]["Asesoría Legal"]["atrasado"] == ["C3"] and "@" not in str(a)
    # los borradores quedaron preparados, pero nada se envió
    assert {i["status"] for i in recordatorios.listar(pg_ctx)} == {"borrador"}
    assert alertas.revisar(pg_ctx)["estado"] == "ya_avisada" and len(alertas.listar(pg_ctx)) == 1
    assert alertas.marcar_leida(pg_ctx, a["id"], "dpo")["status"] == "leida"


def test_revisar_de_nuevo_no_recrea_lo_que_el_dpo_ya_decidio(pg_ctx):
    from dsar.services import alertas, recordatorios

    assert alertas.revisar(pg_ctx)["borradores"] == 2
    atrasado, por_vencer = sorted(recordatorios.listar(pg_ctx, "borrador"), key=lambda i: i["situation"])
    recordatorios.aprobar(pg_ctx, atrasado["id"], "dpo")
    recordatorios.descartar(pg_ctx, por_vencer["id"], "dpo", "Ya se avisó por teléfono")
    # La misma situación, otra vuelta del worker: ni alerta nueva ni borradores nuevos
    r = alertas.revisar(pg_ctx)
    assert r["estado"] == "ya_avisada" and r["borradores"] == 0
    assert recordatorios.listar(pg_ctx, "borrador") == []
    assert alertas.listar(pg_ctx)[0]["drafts"] == 2
    # Preparar a mano sigue funcionando (p. ej. para repetir la demo)
    assert tools.preparar_recordatorios(pg_ctx, situacion="por_vencer")["borradores_creados"]


def test_alertas_sin_postgres_se_omite(service_ctx):
    from dsar.services import alertas

    assert alertas.revisar(service_ctx)["estado"] == "omitido"


# Demo 2 del issue #12: responsables filtrados por estatus «atrasados / a medias / al día».
ROWS_ESTATUS = ROWS + [arco("C6", "A", "Mollendo", "P", dt(2026, 12, 3), None, "Mesa de Partes", sla=20)]


def test_estatus_de_cada_responsable():
    a = analysis.alertas_plazos(ROWS_ESTATUS, HOY, 5)
    # Asesoría Legal tiene un vencido; Soporte TI, uno por vencer (y otro al día); Mesa de Partes, todo con holgura
    assert a["estatus_responsable"] == {"Asesoría Legal": "atrasado", "Mesa de Partes": "al_dia", "Soporte TI": "a_medias"}
    assert a["responsables_por_estatus"] == {"atrasado": ["Asesoría Legal"], "a_medias": ["Soporte TI"],
                                             "al_dia": ["Mesa de Partes"]}
    assert set(analysis.ESTATUS_ETIQUETA) == set(analysis.ESTATUS)


def test_filtrar_responsables_por_estatus():
    a = analysis.alertas_plazos(ROWS_ESTATUS, HOY, 5, "a_medias")
    assert list(a["por_responsable"]) == ["Soporte TI"] and a["estatus_filtrado"] == "a_medias"
    assert (a["abiertos"], a["por_vencer"], a["al_dia"]) == (2, 1, 1)
    with pytest.raises(ValueError, match="estatus"):
        analysis.alertas_plazos(ROWS_ESTATUS, HOY, 5, "por_vencer")


def test_recordatorios_solo_para_un_estatus(pg_ctx):
    from dsar.core.errors import CaseInputError

    pg_ctx.pg_store_factory = lambda: type("S", (), {"arco": lambda self: ROWS_ESTATUS})()
    r = tools.preparar_recordatorios(pg_ctx, estatus="atrasado")
    assert [(b["responsable"], b["estatus"], b["situacion"]) for b in r["borradores_creados"]] == [
        ("Asesoría Legal", "atrasado", "atrasado")]
    assert tools.alertas_plazos(pg_ctx, estatus="al_dia")["responsables_por_estatus"]["al_dia"] == ["Mesa de Partes"]
    with pytest.raises((CaseInputError, ToolError)):
        tools.preparar_recordatorios(pg_ctx, estatus="pendiente")
