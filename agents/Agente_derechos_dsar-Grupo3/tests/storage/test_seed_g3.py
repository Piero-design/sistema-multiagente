"""Seed del Grupo 3 en database/seeds (issue #5): al día con su generador, rango de ids propio y sin datos reales."""

import importlib.util
import re
from datetime import date
from pathlib import Path

from dsar.bd import analysis

AGENTE = Path(__file__).resolve().parents[2]
SEED = AGENTE.parents[1] / "database" / "seeds" / "g3_01_arco_consentimientos.sql"


def _generador():
    spec = importlib.util.spec_from_file_location("generar_datos_g3", AGENTE / "bd" / "generar_datos_g3.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_seed_versionado_coincide_con_el_generador(tmp_path: Path, monkeypatch) -> None:
    gen = _generador()
    monkeypatch.setattr(gen, "DESTINO", tmp_path / SEED.name)
    gen.main()
    assert (tmp_path / SEED.name).read_bytes() == SEED.read_bytes().replace(b"\r\n", b"\n"), (
        "El seed no está al día: ejecuta python bd/generar_datos_g3.py")


def test_ids_en_el_rango_del_grupo_3() -> None:
    texto = SEED.read_text(encoding="utf-8")
    for tabla in ("core_arcorequest", "core_consent", "core_consenthistory"):
        ids = [int(i) for i in re.findall(rf"INSERT INTO :schema\.{tabla} \([^)]*\) VALUES \((\d+),", texto)]
        assert ids, tabla
        assert min(ids) >= 3001 and max(ids) <= 3999, tabla
        assert len(ids) == len(set(ids)), tabla
    consent_ids = re.findall(r"core_consenthistory \([^)]*\) VALUES \(.*, (\d+)\) ON CONFLICT", texto)
    assert consent_ids and all(3001 <= int(i) <= 3999 for i in consent_ids)


def test_usuario_con_prefijo_y_sin_datos_reales() -> None:
    texto = SEED.read_text(encoding="utf-8")
    assert "'g3.demo'" in texto
    correos = set(re.findall(r"[\w.]+@([\w.]+)", texto))
    assert correos <= {"example.test", "unsa.example"}, correos
    assert all(doc.startswith("9") for doc in re.findall(r"'DNI', '(\d+)'", texto))


def test_generador_y_agente_cuentan_igual_los_feriados() -> None:
    gen = _generador()
    # 2026-12-07 (lunes) + 2 días hábiles: 8 y 9 de diciembre son feriados -> viernes 11
    assert gen.dias_habiles(date(2026, 12, 7), 2) == date(2026, 12, 11)
    assert analysis.sumar_dias_habiles(date(2026, 12, 7), 2) == date(2026, 12, 11)
    for inicio in (date(2024, 3, 27), date(2025, 7, 22), date(2026, 12, 4)):
        for n in (8, 10, 20):
            assert gen.dias_habiles(inicio, n) == analysis.sumar_dias_habiles(inicio, n)
