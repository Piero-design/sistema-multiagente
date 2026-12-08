"""Pruebas del módulo de Indicadores del PIMS + Brecha (G7), en modo local (sin PostgreSQL).

Ejecutar desde agents/Agente_controles_soa-Grupo7/tif-pims-controles:
    python -m pytest tests -q
"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import pytest

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))

from indicadores import FuenteIndicadores, IndicadoresService, semaforo  # noqa: E402

HOY = date(2026, 12, 8)


@pytest.fixture(scope="module")
def ind() -> IndicadoresService:
    return IndicadoresService(FuenteIndicadores(None), hoy=HOY)


@pytest.fixture()
def cliente(monkeypatch, tmp_path):
    for var in ("G7_DATABASE_URL", "DATABASE_URL", "G7_DB_HOST", "DB_HOST", "PGHOST", "POSTGRES_HOST"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("G7_DATA_SOURCE", "local")
    monkeypatch.setenv("G7_LOCAL_STATE", str(tmp_path / "estado.json"))  # no tocar runtime/ versionado
    import app as modulo

    modulo._servicio = None  # noqa: SLF001
    modulo.app.config["TESTING"] = True
    with modulo.app.test_client() as c:
        yield c
    modulo._servicio = None  # noqa: SLF001


def test_semaforo_ambas_direcciones():
    assert semaforo(85, 80, 60, "up") == "verde"
    assert semaforo(70, 80, 60, "up") == "ambar"
    assert semaforo(50, 80, 60, "up") == "rojo"
    assert semaforo(0, 0, 3, "down") == "verde"
    assert semaforo(2, 0, 3, "down") == "ambar"
    assert semaforo(7, 0, 3, "down") == "rojo"
    assert semaforo(None, 80, 60, "up") == "sin_dato"


def test_datos_demo_cubren_2024_a_2026():
    datos = json.loads((BASE / "knowledge" / "indicadores" / "datos_demo.json").read_text(encoding="utf-8"))
    meses = sorted({s["month"] for s in datos["snapshots"]})
    assert meses[0] == "2024-01-01" and meses[-1] == "2026-11-01" and len(meses) == 35
    assert len(datos["gap_requirements"]) == 69
    assert len(datos["gap_annexa"]) == 142
    assert {r["status"] for r in datos["gap_requirements"]} <= {"P", "E", "C"}


def test_serie_coherente_con_filas_de_brecha(ind):
    """El último cierre de cada cláusula coincide con el promedio de sus requisitos."""
    clausulas = {c["clausula"]: c for c in ind.brecha_clausulas()["clausulas"]}
    for numero, fila in clausulas.items():
        ultimo = ind.serie(f"clause_{numero}_compliance")["serie"][-1]["valor"]
        assert ultimo == pytest.approx(fila["cumplimiento"], abs=0.11)


def test_preguntas_de_la_demo(ind):
    casos = {
        "¿Cómo evolucionó el cumplimiento global del PIMS entre 2024 y 2026?": "serie",
        "¿Qué sede está más rezagada?": "sedes",
        "¿Qué cláusula tiene mayor brecha?": "clausulas",
        "¿Cómo está la madurez del Anexo A?": "anexo",
        "¿Qué KPIs están en rojo?": "fuera_de_meta",
        "¿Quiénes tienen brechas vencidas?": "vencidos",
        "evolución de la capacitación": "serie",
        # Chips de la pantalla (index.html):
        "¿Qué sede está más rezagada y cuál mejoró más desde 2024?": "sedes",
        "¿Qué cláusula de la norma tiene la mayor brecha?": "clausulas",
        "¿Qué KPIs están en rojo en el último cierre?": "fuera_de_meta",
        "¿Quiénes tienen brechas vencidas y cuántas sin avance?": "vencidos",
        "¿Cómo evolucionó la capacitación del personal desde 2024?": "serie",
        "¿Cómo evolucionó la cláusula 9 desde 2024?": "serie",
        "Prepara los correos para los responsables según su avance": "alertas",  # "capacitacion" no debe confundirse con "citacion"
        "Avisa a los responsables: quién no hizo nada, quién va a medias y quién está al día": "alertas",
    }
    for pregunta, intencion in casos.items():
        assert ind.detectar_intencion(pregunta) == intencion, pregunta
    assert ind.detectar_kpi("evolución de la capacitación") == "training_completion_rate"
    assert ind.detectar_kpi("cláusula 9 desde 2024") == "clause_9_compliance"


def test_historia_de_la_demo(ind):
    sedes = ind.sedes()
    assert sedes["mas_rezagada"] == "Mollendo"
    assert sedes["mayor_mejora"] == "El Pedregal"
    assert ind.brecha_clausulas()["mas_debil"] == "9"
    serie = ind.serie("compliance_global")
    assert [a["ano"] for a in serie["anual"]] == [2024, 2025, 2026]
    assert serie["anual"][0]["cierre"] < serie["anual"][1]["cierre"] < serie["anual"][2]["cierre"]
    assert any(c["mes"] == "2025-06" for c in serie["caidas_relevantes"])


def test_alertas_diferenciadas(ind):
    r = ind.preparar_alertas(guardar=False)
    estados = {a["responsable"]: a["estado"] for a in r["alertas"]}
    assert estados["Jefe de la Oficina de Gestión de la Calidad"] == "sin_avance"
    assert estados["Coordinadora de la Filial Mollendo"] == "sin_avance"
    assert estados["Coordinador de la Filial Camaná"] == "a_medias"
    assert estados["Coordinador de la Filial El Pedregal"] == "al_dia"
    assert all(r["conteo"][e] > 0 for e in ("sin_avance", "a_medias", "al_dia"))
    por_estado = {a["estado"]: a["correo"] for a in r["alertas"]}
    assert "CITACIÓN" in por_estado["sin_avance"]["asunto"]
    assert por_estado["sin_avance"]["envio_programado"].endswith("T08:00:00-05:00")
    assert por_estado["a_medias"]["tipo"] == "recordatorio"
    assert por_estado["al_dia"]["tipo"] == "reconocimiento"
    # Los tres tipos de correo son distintos y todos van a direcciones ficticias.
    assert len({c["asunto"] for c in por_estado.values()}) == 3
    assert all(a["correo"]["para"].endswith("@unsa.example") for a in r["alertas"] if a["correo"]["para"])


def test_api_indicadores_y_contrato(cliente):
    r = cliente.get("/api/indicadores/dashboard")
    assert r.status_code == 200 and r.get_json()["datos"]["resumen"]["total"] >= 40

    r = cliente.post("/api/indicadores/preguntar", json={"pregunta": "¿Qué sede está más rezagada?"})
    cuerpo = r.get_json()
    assert r.status_code == 200 and cuerpo["datos"]["intencion"] == "sedes" and "Mollendo" in cuerpo["respuesta"]

    # Por el endpoint del orquestador: el contrato (datos.soa y datos.resumen) se mantiene.
    r = cliente.post("/api/controles/ejecutar", json={"operacion": "preparar_alertas", "guardar": False})
    cuerpo = r.get_json()
    assert r.status_code == 200 and "soa" in cuerpo["datos"] and "resumen" in cuerpo["datos"]
    assert cuerpo["datos"]["conteo"]["sin_avance"] >= 1

    r = cliente.post("/api/controles/ejecutar", json={"operacion": "generar_soa", "perfil": {"rol": "responsable"}})
    cuerpo = r.get_json()
    assert r.status_code == 200 and cuerpo["datos"]["meta"]["catalogo"]["total"] == 142

    r = cliente.get("/api/indicadores/serie/no_existe")
    assert r.status_code == 200 and r.get_json()["estado"] == "rechazada"
