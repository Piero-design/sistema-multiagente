"""Regenera knowledge/catalogo_controles.json (catálogo del motor de reglas heredado) a partir de los
142 controles de knowledge/catalogo_142.json (93 de ISO/IEC 27001:2022 Anexo A + 49 de ISO/IEC 27701:2025).

Antes el catálogo heredado tenía 10 controles "representativos"; el issue #14 pide ampliarlo más allá de 10.
Cada control conserva el formato que espera agents/controles.py (id, nombre, agente_responsable) y añade
rol_aplicable (A = cualquier rol, C = responsable, P = encargado), grupo y equivalencias.

Uso: py -X utf8 agents/Agente_controles_soa-Grupo7/bd/generar_catalogo_controles.py
"""

from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

KNOWLEDGE = Path(__file__).resolve().parents[1] / "tif-pims-controles" / "knowledge"

# Agente del sistema multiagente que aporta la evidencia de cada control (por palabras clave del nombre).
REGLAS = [
    (("incidente", "brecha", "violacion", "eventos de seguridad", "aprender de"), "Agente de Incidentes (G8)"),
    (("proveedor", "encargado", "subcontrat", "terceros", "transferencia", "nube", "cadena de suministro",
      "contrato", "divulgacion"), "Agente de Terceros (G5)"),
    (("titular", "acceso, correccion", "derecho", "consentimiento", "copia de pii", "supresion", "retirar",
      "objecion", "decisiones automatizadas", "informacion a los"), "Agente de Derechos ARCO/DSAR (G3)"),
    (("concienciacion", "formacion", "capacitacion", "educacion"), "Agente de Formación (G1)"),
    (("impacto", "riesgo", "amenaza", "vulnerabilidad"), "Agente de Riesgos (G2)"),
    (("inventario", "registro", "proposito", "finalidad", "base legal", "clasificacion", "etiquetado",
      "minimizacion", "retencion", "identificar", "categorias", "activos"), "Agente de Inventario (G6)"),
    (("auditoria", "revision independiente", "cumplimiento", "registros de eventos", "logs", "monitoreo",
      "evidencia", "pruebas"), "Agente de Evidencia y Auditoría (G4)"),
]
POR_GRUPO = {
    "A.5": "Agente de Controles, SoA e Indicadores (G7)",
    "A.6": "Agente de Formación (G1)",
    "A.7": "Agente de Evidencia y Auditoría (G4)",
    "A.8": "Agente de Evidencia y Auditoría (G4)",
    "A.1": "Agente de Inventario (G6)",
    "A.2": "Agente de Terceros (G5)",
}


def _norm(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", texto.lower()) if unicodedata.category(c) != "Mn")


def agente_para(control: dict) -> str:
    nombre = _norm(control["name"])
    for claves, agente in REGLAS:
        if any(re.search(r"(?<![a-z])" + re.escape(clave), nombre) for clave in claves):
            return agente
    return POR_GRUPO[control["code"][:3]]


def main() -> None:
    fuente = json.loads((KNOWLEDGE / "catalogo_142.json").read_text(encoding="utf-8"))
    salida = [
        {
            "id": c["code"],
            "nombre": c["name"],
            "agente_responsable": agente_para(c),
            "rol_aplicable": c["applicable_role"],
            "grupo": f'{c["group_code"]} {c["group_name"]}',
            "norma": c["source_standard"],
            "equivalencias": [e["code"] for e in c.get("equivalent_controls") or []],
            "ley_29733": bool(c.get("law_29733_applies")),
        }
        for c in sorted(fuente, key=lambda x: x["sort_order"])
    ]
    texto = "[\n" + ",\n".join("  " + json.dumps(f, ensure_ascii=False) for f in salida) + "\n]\n"
    (KNOWLEDGE / "catalogo_controles.json").write_text(texto, encoding="utf-8", newline="\n")
    print(f"catalogo_controles.json: {len(salida)} controles")


if __name__ == "__main__":
    main()
