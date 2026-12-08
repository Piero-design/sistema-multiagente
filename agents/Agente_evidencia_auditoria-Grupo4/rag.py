"""RAG léxico (TF-IDF) sobre la base normativa del G4: catálogo ISO/IEC 27701:2025, criterios de evaluación,
Ley 29733, ISO 19011 y equivalencias 2019→2025. Sin servicios externos: el índice se construye al arrancar."""

from collections import Counter
from functools import lru_cache
from pathlib import Path
import math
import re
import unicodedata

ROOT = Path(__file__).parent
SOURCES = [
    *sorted((ROOT / "auditoria-evidencias-pims/references").glob("*.md")),
    ROOT / "auditoria-evidencias-pims/SKILL.md",
    *sorted((ROOT / "material_apoyo").glob("*.md")),
]
STOP = set("de la el los las y o en a un una para por con del al que se su sus es son como lo le cada sin "
           "segun sobre entre este esta estos estas the of and to in".split())


def norm(text: str) -> list[str]:
    t = unicodedata.normalize("NFKD", text.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return [w for w in re.findall(r"[a-z0-9]+(?:\.[a-z0-9]+)*", t) if w not in STOP and len(w) > 1]


def chunks():
    for path in SOURCES:
        if not path.exists():
            continue
        heading = path.stem
        buf: list[str] = []
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("#"):
                if buf:
                    yield path.name, heading, " ".join(buf)
                    buf = []
                heading = line.lstrip("# ").strip()
            elif line.startswith("|"):
                if set(line.strip()) <= set("|- :"):
                    continue
                if buf:
                    yield path.name, heading, " ".join(buf)
                    buf = []
                yield path.name, heading, line.strip()
            elif line.strip():
                buf.append(line.strip())
                if sum(len(x) for x in buf) > 600:
                    yield path.name, heading, " ".join(buf)
                    buf = []
        if buf:
            yield path.name, heading, " ".join(buf)


@lru_cache(maxsize=1)
def index():
    docs = [(src, head, text, Counter(norm(head + " " + text))) for src, head, text in chunks()]
    df = Counter()
    for *_, tf in docs:
        df.update(tf.keys())
    n = len(docs) or 1
    idf = {w: math.log((n + 1) / (c + 0.5)) for w, c in df.items()}
    return docs, idf


def buscar(consulta: str, k: int = 5) -> list[dict]:
    docs, idf = index()
    terms = norm(consulta)
    scored = []
    for src, head, text, tf in docs:
        length = sum(tf.values()) or 1
        s = sum((tf[t] / length) * idf.get(t, 0) * (3 if "." in t else 1) for t in terms if t in tf)
        if s > 0:
            scored.append((s, src, head, text))
    scored.sort(reverse=True)
    return [{"fuente": src, "seccion": head, "fragmento": text[:500], "puntaje": round(s, 4)}
            for s, src, head, text in scored[:k]]
