"""Files an execution produced (Markdown reports, JSON data) so the web can show and download them.
Derived on demand from the stored output of the execution: nothing is copied or duplicated, and no agent is modified."""
from __future__ import annotations

import json
import re
from typing import Any


def _slug(text: Any, default: str = "documento") -> str:
    s = re.sub(r"[^A-Za-z0-9._-]+", "-", str(text or "")).strip("-")
    return s[:80] or default


def extract(agent: str, action: str, out: Any) -> list[dict]:
    """[{nombre, tipo: 'md'|'json', contenido}] for one execution output; [] when the output has nothing to download."""
    docs: list[dict] = []

    def md(nombre: str, texto: Any) -> None:
        if isinstance(texto, str) and texto.strip():
            docs.append({"nombre": nombre, "tipo": "md", "contenido": texto})

    def js(nombre: str, obj: Any) -> None:
        if obj not in (None, [], {}, ""):
            docs.append({"nombre": nombre, "tipo": "json", "contenido": json.dumps(obj, ensure_ascii=False, indent=2, default=str)})

    o = out if isinstance(out, dict) else {}
    data = o.get("data") if isinstance(o.get("data"), dict) else {}
    try:
        if agent == "incidentes" and action in ("analizar", "analizar_queja"):
            md(f"informe-{_slug(o.get('incidente'), 'incidente')}.md", o.get("resultado"))
            js("actividad-del-agente.json", o.get("eventos"))
        elif agent == "incidentes" and action == "expediente":
            for name, body in sorted((o.get("docs") or {}).items()):
                md(_slug(name, "documento.md"), body)
        elif agent == "terceros" and action == "auditar":
            ex = o.get("expediente") or {}
            rid = ((ex.get("resultado") or {}).get("_registro") or {}).get("id_registro") or o.get("trabajo") or "expediente"
            md(f"informe-{_slug(rid)}.md", ex.get("informe"))
            js(f"resultado-{_slug(rid)}.json", ex.get("resultado"))
        elif agent == "formacion" and action == "chat":
            md("recomendacion-g1.md", o.get("text"))
        elif agent == "riesgos" and action == "chat":
            md("evaluacion-g2.md", o.get("answer"))
        elif agent == "auditoria" and action == "auditar":
            md(f"dictamen-g4-{_slug(o.get('nombre_archivo'), 'documento')}.md", o.get("dictamen_markdown"))
        elif agent == "controles" and action == "ejecutar":
            d = o.get("datos") or {}
            js("soa-g7.json", {"resumen": d.get("resumen"), "kpis": d.get("kpis"), "soa": d.get("soa")} if d else None)
        elif agent == "inventario" and action == "exportar_evidencia":
            if data.get("contenido"):
                docs.append({"nombre": _slug(data.get("nombre_archivo"), "inventario.json"), "tipo": "json", "contenido": str(data["contenido"])})
        elif agent == "inventario" and action == "consultar_inventario":
            js("inventario-g6.json", data or None)
        elif agent == "inventario" and action == "recibir_handoff":
            js("cobertura-g6.json", data or None)
        elif agent == "dsar" and action == "dsar_crear_caso":
            js(f"caso-{_slug(o.get('case_id'), 'dsar')}.json", o or None)
        elif agent == "dsar" and action == "dsar_handoffs":
            js("handoffs-g3.json", out if isinstance(out, list) else None)
    except Exception:  # noqa: BLE001  a malformed output must never break the page
        return docs
    return docs


def listing(docs: list[dict]) -> list[dict]:
    return [{"n": i, "nombre": d["nombre"], "tipo": d["tipo"], "bytes": len(d["contenido"].encode("utf-8"))} for i, d in enumerate(docs)]
