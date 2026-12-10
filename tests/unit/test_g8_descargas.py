"""G8: la plataforma reenvía solo las descargas Word del expediente y valida lo que recibe."""
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.api import incidentes_ui as g8


class _R:
    def __init__(self, status=200, content=b"PK-docx"):
        self.status_code, self.content = status, content


def _cliente(monkeypatch, respuesta=None, vistas=None):
    async def falso(ruta):
        if vistas is not None:
            vistas.append(ruta)
        return respuesta or _R()
    monkeypatch.setattr(g8, "_pedir", falso)
    app = FastAPI(); app.include_router(g8.router)
    return TestClient(app)


@pytest.mark.parametrize("valor,ok", [("INC-20261209-fuga-correo-admision", True), ("INC-1.2_a", True),
                                      ("../etc/passwd", False), ("a..b", False), ("INC 1", False), ("", False)])
def test_id_valido(valor, ok):
    assert g8.id_valido(valor) is ok


@pytest.mark.parametrize("valor,ok", [("01-ficha-incidente.docx", True), ("03-notificacion-anpd.docx", True),
                                      ("ficha.docx", False), ("01-ficha.md", False), ("01-../x.docx", False)])
def test_nombre_valido(valor, ok):
    assert g8.nombre_valido(valor) is ok


def test_descarga_docx_reenvia_y_pone_cabeceras(monkeypatch):
    vistas = []
    r = _cliente(monkeypatch, vistas=vistas).get("/api/g8/expediente/INC-1/docx/01-ficha-incidente.docx")
    assert r.status_code == 200 and r.content == b"PK-docx"
    assert r.headers["content-type"].startswith("application/vnd.openxmlformats")
    assert 'filename="01-ficha-incidente.docx"' in r.headers["content-disposition"]
    assert vistas == ["/api/expediente/INC-1/docx/01-ficha-incidente.docx"]


def test_descarga_zip(monkeypatch):
    r = _cliente(monkeypatch).get("/api/g8/expediente/INC-1/docx.zip")
    assert r.status_code == 200 and r.headers["content-type"] == "application/zip"
    assert 'filename="INC-1-docx.zip"' in r.headers["content-disposition"]


def test_rechaza_nombres_no_validos_sin_llamar_al_agente(monkeypatch):
    vistas = []
    c = _cliente(monkeypatch, vistas=vistas)
    assert c.get("/api/g8/expediente/INC-1/docx/passwd").status_code == 400
    assert c.get("/api/g8/expediente/INC-1/docx/01-x.md").status_code == 400
    assert vistas == []


def test_errores_del_agente_no_se_ocultan(monkeypatch):
    assert _cliente(monkeypatch, _R(404)).get("/api/g8/expediente/INC-9/docx.zip").status_code == 404
    assert _cliente(monkeypatch, _R(500)).get("/api/g8/expediente/INC-9/docx.zip").status_code == 502
