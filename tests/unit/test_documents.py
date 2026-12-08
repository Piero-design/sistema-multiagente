"""Files shown/downloaded from an execution are derived from its stored output (no agent involved)."""
from backend.services import documents as d


def test_g8_expediente_gives_one_markdown_per_document():
    out = {"id": "INC-1", "docs": {"00-informe.md": "# Informe", "01-ficha-incidente.md": "# Ficha"}}
    docs = d.extract("incidentes", "expediente", out)
    assert [x["nombre"] for x in docs] == ["00-informe.md", "01-ficha-incidente.md"] and {x["tipo"] for x in docs} == {"md"}


def test_g5_gives_report_and_result_json():
    out = {"trabajo": "T1", "expediente": {"informe": "# Informe G5", "resultado": {"controles": [1], "_registro": {"id_registro": "DPA-9"}}}}
    docs = d.extract("terceros", "auditar", out)
    assert [x["nombre"] for x in docs] == ["informe-DPA-9.md", "resultado-DPA-9.json"]


def test_g4_g1_g2_markdown_and_empty_outputs():
    assert d.extract("auditoria", "auditar", {"dictamen_markdown": "# Dictamen", "nombre_archivo": "x.json"})[0]["nombre"] == "dictamen-g4-x.json.md"
    assert d.extract("formacion", "chat", {"text": "hola"})[0]["nombre"] == "recomendacion-g1.md"
    assert d.extract("riesgos", "chat", {"answer": "ok"})[0]["nombre"] == "evaluacion-g2.md"
    assert d.extract("formacion", "chat", {"text": "  "}) == [] and d.extract("agente-raro", "x", None) == []


def test_names_are_safe_and_listing_has_sizes():
    docs = d.extract("incidentes", "expediente", {"docs": {"../../etc/passwd": "x"}})
    assert "/" not in docs[0]["nombre"] and d.listing(docs)[0]["bytes"] == 1
