"""La firma del corpus no depende de los fines de línea del checkout (Windows con core.autocrlf)."""

from pathlib import Path

from dsar.paths import RAG_STORE_DIR
from dsar.rag.corpus import DEFAULT_CORPUS, corpus_signature
from dsar.rag.store import is_current, load_index


def _write(folder: Path, text: str, newline: str) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "norma.md").write_bytes(text.replace("\n", newline).encode("utf-8"))


def test_firma_igual_con_lf_y_crlf(tmp_path: Path) -> None:
    text = "# Ley 29733\n\nArt. 69: plazos de respuesta.\n"
    _write(tmp_path / "lf", text, "\n")
    _write(tmp_path / "crlf", text, "\r\n")
    assert corpus_signature(tmp_path / "lf") == corpus_signature(tmp_path / "crlf")


def test_indice_versionado_coincide_con_el_corpus() -> None:
    """El chunks.json del repositorio es válido tal cual: cargarlo no debe regenerarlo ni borrar vectors.npy."""
    import json

    stored = json.loads((RAG_STORE_DIR / "chunks.json").read_text(encoding="utf-8"))
    assert is_current(stored, DEFAULT_CORPUS)


def test_load_index_no_reescribe_un_almacen_vigente(tmp_path: Path) -> None:
    corpus = tmp_path / "corpus"
    _write(corpus, "# Norma\n\nTexto.\n", "\r\n")
    store = tmp_path / "store"
    load_index(corpus, store)
    chunks = store / "chunks.json"
    before = chunks.stat().st_mtime_ns
    load_index(corpus, store)
    assert chunks.stat().st_mtime_ns == before
