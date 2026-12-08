"""Servidor MCP del Grupo 4 (Audits + Actions). Expone SOLO herramientas de lectura sobre el PostgreSQL
compartido y la base normativa (RAG). Las escrituras (avance, citaciones, envío) quedan fuera de MCP: requieren
una decisión humana autenticada en el backend.

Uso: python mcp_server.py --http --port 8014   (streamable HTTP en /mcp)   ·   python mcp_server.py   (stdio)
"""
from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

import audits_actions as g4

ROOT = Path(__file__).parent
READ = ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=False)


def _filters(**kw) -> g4.Filters:
    return g4.Filters(**{k: v for k, v in kw.items() if v is not None})


def create_server(host: str = "127.0.0.1", port: int = 8014) -> FastMCP:
    mcp = FastMCP("g4-audits-actions", host=host, port=port,
                  instructions=(ROOT / "auditoria-evidencias-pims/SKILL.md").read_text(encoding="utf-8"))

    @mcp.resource("g4://skill")
    def skill() -> str:
        """Skill de auditoría PIMS (ISO/IEC 27701:2025, ISO 19011, Ley 29733)."""
        return (ROOT / "auditoria-evidencias-pims/SKILL.md").read_text(encoding="utf-8")

    @mcp.resource("g4://equivalencias")
    def equivalencias() -> str:
        """Cláusulas ISO 19011 usadas y equivalencias ISO/IEC 27701:2019 → 2025."""
        return (ROOT / "auditoria-evidencias-pims/references/iso19011_y_equivalencias.md").read_text(encoding="utf-8")

    @mcp.tool(annotations=READ)
    def consultar_auditorias(desde: int = 2024, hasta: int = 2026, sede: str = "", estado: str = "todos",
                             responsable: str = "", tema: str = "", solo_atrasadas: bool = False,
                             solo_reincidentes: bool = False, tipo: str = "todas", corte: str | None = None) -> dict[str, Any]:
        """Auditorías, no conformidades y acciones correctivas (2024–2026) con resumen por año, sede y norma."""
        return g4.tool_consultar(_filters(desde=desde, hasta=hasta, sede=sede, estado=estado, responsable=responsable,
                                          tema=tema, solo_atrasadas=solo_atrasadas, solo_reincidentes=solo_reincidentes,
                                          tipo=tipo, corte=corte))

    @mcp.tool(annotations=READ)
    def resumen_responsables(desde: int = 2024, hasta: int = 2026, sede: str = "", estado: str = "todos",
                             responsable: str = "", solo_atrasadas: bool = False, solo_reincidentes: bool = False,
                             corte: str | None = None) -> dict[str, Any]:
        """Responsables con acciones sin avance / a medias / cumplidas, atrasos, reincidencia y si se escalan."""
        return g4.tool_responsables(_filters(desde=desde, hasta=hasta, sede=sede, estado=estado, responsable=responsable,
                                             solo_atrasadas=solo_atrasadas, solo_reincidentes=solo_reincidentes, corte=corte))

    @mcp.tool(annotations=READ)
    def comparar_periodos(agrupar_por: str = "anio", desde: int = 2024, hasta: int = 2026, sede: str = "",
                          corte: str | None = None) -> dict[str, Any]:
        """Compara años, sedes, temas, norma, severidad o responsables con % de cumplimiento."""
        return g4.tool_comparar(_filters(desde=desde, hasta=hasta, sede=sede, corte=corte), agrupar_por)

    @mcp.tool(annotations=READ)
    def buscar_norma(consulta: str) -> dict[str, Any]:
        """RAG sobre la base normativa del G4 (ISO/IEC 27701 2019/2025, ISO 19011, Ley 29733)."""
        return g4.tool_norma(consulta)

    return mcp


def main(argv=None):
    p = argparse.ArgumentParser(description="MCP Grupo 4 · Audits + Actions")
    p.add_argument("--http", action="store_true")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8014)
    a = p.parse_args(argv)
    create_server(a.host, a.port).run(transport="streamable-http" if a.http else "stdio")


if __name__ == "__main__":
    main()
