"""G8: a job that ends with status 'error' must fail the execution (it used to be reported as 'succeeded')."""
import asyncio

import pytest

from backend.adapters import agents


class _Resp:
    def __init__(self, data):
        self._d = data

    def json(self):
        return self._d


def _run(monkeypatch, estados):
    it = iter(estados)

    async def fake_get(url, timeout=15):
        return _Resp(next(it))

    async def no_sleep(_):
        return None

    monkeypatch.setattr(agents, "_get", fake_get)
    monkeypatch.setattr(agents.asyncio, "sleep", no_sleep)
    return asyncio.run(agents.G8()._wait_job("job1"))


def test_job_con_error_falla_la_ejecucion(monkeypatch):
    with pytest.raises(RuntimeError, match="Request timed out"):
        _run(monkeypatch, [{"status": "running", "eventos": []},
                           {"status": "error", "error": "Request timed out.", "eventos": [{"t": 0, "texto": "Iniciando"}]}])


def test_job_con_error_sin_detalle_tambien_falla(monkeypatch):
    with pytest.raises(RuntimeError, match="sin detalle"):
        _run(monkeypatch, [{"status": "error", "eventos": []}])


def test_job_terminado_sigue_siendo_exitoso(monkeypatch):
    r = _run(monkeypatch, [{"status": "running", "eventos": []},
                           {"status": "done", "incidente": "INC-1", "resultado": "ok", "error": None, "eventos": []}])
    assert r["output"]["incidente"] == "INC-1" and r["native_status"] == 200
