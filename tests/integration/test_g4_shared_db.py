"""Run against a disposable seeded database only: G4_TEST_DB=1 pytest ... . No VPS mutation."""

import importlib.util
import os
from pathlib import Path
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import uuid
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

if os.getenv("G4_TEST_DB") != "1":
    pytest.skip(
        "Requires an explicitly selected, disposable seeded PostgreSQL database",
        allow_module_level=True,
    )

p = (
    Path(__file__).resolve().parents[2]
    / "agents/Agente_evidencia_auditoria-Grupo4/audits_actions.py"
)
spec = importlib.util.spec_from_file_location("native_audits_actions", p)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
app = FastAPI()
app.include_router(m.router)
c = TestClient(app)
filters = {
    "desde": 2024,
    "hasta": 2026,
    "corte": "2026-12-06",
    "sede": "",
    "estado": "todos",
}
headers = {"X-G4-Token": "local-test-bridge", "X-G4-Actor": "auditor-test"}


def test_counts_and_no_duplicate_findings():
    r = c.post("/api/audits/consultar", json=filters)
    assert r.status_code == 200, r.text
    s = r.json()["resumen"]
    assert (s["auditorias"], s["hallazgos"], s["acciones"]) == (12, 36, 72)
    assert sum(s["por_avance"].values()) == 72
    assert len(s["temas_recurrentes"]) == 3
    assert all(x["sintetico"] for x in r.json()["filas"])


def test_filters_and_parameterized_site():
    o = c.post(
        "/api/audits/consultar",
        json={**filters, "sede": "Camaná", "desde": 2025, "estado": "no_hizo_nada"},
    ).json()
    assert o["filas"] and all(
        x["sede"] == "Camaná" and x["progress"] == 0 and x["start_date"] >= "2025-01-01"
        for x in o["filas"]
    )
    assert (
        c.post("/api/audits/consultar", json={**filters, "sede": "' OR 1=1 --"}).json()[
            "resumen"
        ]["acciones"]
        == 0
    )
    assert (
        c.post("/api/audits/consultar", json={**filters, "desde": 2027}).status_code
        == 422
    )


def test_historical_cutoff_does_not_show_later_progress():
    o = c.post("/api/audits/consultar", json={**filters, "corte": "2024-03-05"}).json()
    assert o["filas"] and all(x["progress"] is None for x in o["filas"])
    assert all(not x["atrasada"] for x in o["filas"])


def test_write_requires_bridge_auth():
    assert (
        c.post(
            "/api/audits/acciones/1/avance",
            json={"avance": 50, "evidencia": "Acta ficticia de prueba"},
        ).status_code
        == 403
    )


def test_progress_has_history_and_cannot_silently_reopen():
    o = c.post(
        "/api/audits/consultar", json={**filters, "estado": "no_hizo_nada"}
    ).json()
    action = o["filas"][0]["action_id"]
    r = c.post(
        f"/api/audits/acciones/{action}/avance",
        headers=headers,
        json={"avance": 100, "evidencia": "Acta sintética de ejecución de prueba"},
    )
    assert r.status_code == 200, r.text
    with m.connection() as conn:
        hist = conn.execute(
            "SELECT actor,progress FROM demo.g4_action_history WHERE action_id=%s ORDER BY id DESC LIMIT 1",
            (action,),
        ).fetchone()
        assert hist == {"actor": "auditor-test", "progress": 100}
    assert (
        c.post(
            f"/api/audits/acciones/{action}/avance",
            headers=headers,
            json={"avance": 30, "evidencia": "Quiero reabrir este caso"},
        ).status_code
        == 409
    )
    assert (
        c.post(
            f"/api/audits/acciones/{action}/avance",
            headers=headers,
            json={"avance": 101, "evidencia": "Acta sintética de prueba"},
        ).status_code
        == 422
    )


def test_notices_are_drafts_idempotent_and_differentiated():
    tomorrow = (
        (datetime.now(ZoneInfo("America/Lima")) + timedelta(days=2)).date().isoformat()
    )
    b = {**filters, "fecha_citacion": tomorrow, "request_key": str(uuid.uuid4())}
    first = c.post("/api/audits/citaciones", headers=headers, json=b)
    assert first.status_code == 200, first.text
    second = c.post("/api/audits/citaciones", headers=headers, json=b)
    o = first.json()
    assert o == second.json()
    assert o["enviados"] == 0 and o["total"] == 72
    assert {
        datetime.fromisoformat(x["scheduled_at"])
        .astimezone(ZoneInfo("America/Lima"))
        .hour
        for x in o["borradores"]
    } == {9, 11, 15}
    assert all(
        x["status"] == "borrador" and x["recipient"].endswith("@example.invalid")
        for x in o["borradores"]
    )
    assert (
        c.post(
            "/api/audits/citaciones", headers=headers, json={**b, "sede": "Central"}
        ).status_code
        == 409
    )
    assert (
        c.post(
            "/api/audits/citaciones",
            headers=headers,
            json={
                **b,
                "fecha_citacion": "2024-01-01",
                "request_key": str(uuid.uuid4()),
            },
        ).status_code
        == 422
    )


def test_role_cannot_delete_or_read_credentials():
    import psycopg

    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        with m.connection() as conn:
            conn.execute("DELETE FROM demo.core_audit WHERE false")
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        with m.connection() as conn:
            conn.execute("SELECT password FROM demo.auth_user")


def test_model_must_execute_read_tool(monkeypatch):
    from types import SimpleNamespace as NS

    calls = []

    class Msg:
        tool_calls = [
            NS(id="tool-test", function=NS(name="consultar_auditorias", arguments="{}"))
        ]

        def model_dump(self, **kwargs):
            return {
                "role": "assistant",
                "tool_calls": [
                    {
                        "id": "tool-test",
                        "type": "function",
                        "function": {"name": "consultar_auditorias", "arguments": "{}"},
                    }
                ],
            }

    def create(**kwargs):
        calls.append(kwargs)
        return NS(
            choices=[
                NS(
                    message=Msg()
                    if len(calls) == 1
                    else NS(content="Resumen basado en PostgreSQL con IDs")
                )
            ]
        )

    monkeypatch.setattr(
        "openai.OpenAI", lambda **kw: NS(chat=NS(completions=NS(create=create)))
    )
    r = c.post(
        "/api/audits/asistente",
        json={"pregunta": "Compara los hallazgos 2024 a 2026", "filtros": filters},
    )
    assert r.status_code == 200, r.text
    assert r.json()["herramientas_ejecutadas"] == ["consultar_auditorias"]
    assert len(calls) == 2 and any(
        x["role"] == "tool" and "G4-SYN-" in x["content"] for x in calls[1]["messages"]
    )


def test_agent_notice_requires_tool_and_persists_only_authorized_selection(monkeypatch):
    from types import SimpleNamespace as NS

    calls = []
    monkeypatch.setattr(
        m,
        "model_client",
        lambda: NS(
            chat=NS(
                completions=NS(
                    create=lambda **kw: NS(choices=[NS(message=NS(tool_calls=calls))])
                )
            )
        ),
    )
    body = {
        **filters,
        "sede": "Mollendo",
        "estado": "a_medias",
        "fecha_citacion": (datetime.now(m.LIMA).date() + timedelta(days=2)).isoformat(),
        "request_key": str(uuid.uuid4()),
    }
    path = "/api/audits/citaciones/asistente"
    assert c.post(path, json=body).status_code == 403
    assert c.post(path, headers=headers, json=body).status_code == 502
    with m.connection() as conn:
        assert not conn.execute(
            "SELECT id FROM demo.g4_notice_batch WHERE request_key=%s",
            (body["request_key"],),
        ).fetchone()
    calls.append(NS(function=NS(name="preparar_citaciones", arguments="{}")))
    result = c.post(path, headers=headers, json=body)
    assert result.status_code == 200, result.text
    data = result.json()
    assert data["herramientas_ejecutadas"] == ["preparar_citaciones"]
    assert data["total"] and all(
        "Mollendo" in draft["body"] and "50%" in draft["body"]
        for draft in data["borradores"]
    )
