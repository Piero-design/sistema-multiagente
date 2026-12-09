#!/usr/bin/env python3
"""Análisis de sensibilidad de la fórmula del puntaje del proveedor (criterios_semaforo.md §5).

Los valores de la fórmula (factores 1 · 0,5 · 0,25 · 0; peso 3 de los 9 controles críticos; −5 por alerta Alta con tope
de −20; bandas 80/50) son DECISIONES DE DISEÑO del grupo, no de la norma. Este script responde la pregunta obvia del
docente: «¿y si hubieran elegido otros valores, cambiaría el resultado?». Recalcula con cada variante los mismos casos y
cuenta cuántas bandas y cuántos dictámenes cambian respecto de la fórmula vigente.

Casos: las 29 evaluaciones sintéticas de Gestitel (database/seeds/g5/datos_unsa.py, misma semilla que los seeds) y las
5 referencias UNSA (unsa/esperado/*.json, revisadas control por control).

    uv run --no-project python pims-dpa-auditor_pruebas/sensibilidad_puntaje.py            # tabla en la consola
    uv run --no-project python pims-dpa-auditor_pruebas/sensibilidad_puntaje.py --md out.md  # y en Markdown
"""
import argparse
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parents[2]
sys.path.insert(0, str(REPO / "database" / "seeds" / "g5"))
import datos_unsa as D          # noqa: E402
import generar_seeds as G       # noqa: E402

CODIGO = {"Cumple": "C", "Parcial": "P", "Sin evidencia": "S", "No cumple": "N", "No aplica": "X"}
VIGENTE = {"factor": {"C": 1.0, "P": 0.5, "S": 0.25, "N": 0.0}, "peso_critico": 3, "pen": 5, "tope": 20, "bandas": (80, 50)}
VARIANTES = [
    ("Vigente (1 · 0,5 · 0,25 · 0; peso 3; −5)", {}),
    ("«Sin evidencia» = 0 (como No cumple)", {"factor": {"C": 1.0, "P": 0.5, "S": 0.0, "N": 0.0}}),
    ("«Sin evidencia» = 0,5 (como Parcial)", {"factor": {"C": 1.0, "P": 0.5, "S": 0.5, "N": 0.0}}),
    ("«Parcial» = 0,6", {"factor": {"C": 1.0, "P": 0.6, "S": 0.25, "N": 0.0}}),
    ("«Parcial» = 0,4", {"factor": {"C": 1.0, "P": 0.4, "S": 0.25, "N": 0.0}}),
    ("Peso de críticos = 2", {"peso_critico": 2}),
    ("Sin pesos (todos 1)", {"peso_critico": 1}),
    ("Sin penalización por alertas", {"pen": 0}),
    ("−10 por alerta Alta (tope −30)", {"pen": 10, "tope": 30}),
    ("Bandas 75 / 45", {"bandas": (75, 45)}),
]


def casos():
    """[(id, [(control, estado C/P/S/N/X)], n_alertas_altas, regla_b)]. regla_b: hay alerta Alta o severidad Crítica,
    que fuerza «No recomendable» sin importar el puntaje (criterios §5, regla B); no depende de los factores."""
    out = []
    for ecod, ccod, fecha, aprob in D.EVALUACIONES:
        riesgo = D.TERCEROS[D.CONTRATOS[ccod][0]][5]
        filas, *_ = G.evaluar(ecod, int(fecha[:4]), riesgo, aprob)
        altas = sum(1 for c, e in filas if e == "N" and c in D.CRITICOS)
        critica = any(G.severidad(e, riesgo) == "C" for _, e in filas)
        out.append((ecod, filas, altas, bool(altas or critica)))
    for p in sorted((AQUI / "unsa" / "esperado").glob("esperado_*.json")):
        r = json.loads(p.read_text(encoding="utf-8"))
        filas = [(c["control"], CODIGO[c["estado"]]) for c in r["controles"]]
        altas = round((r["puntaje_proveedor"].get("penalizacion") or 0) / 5)
        regla_b = altas > 0 or any(c.get("severidad") == "Crítica" for c in r["controles"])
        out.append((p.stem.replace("esperado_", ""), filas, altas, regla_b))
    return out


def calcular(filas, altas, regla_b, prm):
    f, pc = prm["factor"], prm["peso_critico"]
    evaluables = [(c, e) for c, e in filas if e != "X"]
    peso = lambda c: pc if c in D.CRITICOS else 1  # noqa: E731
    base = sum(peso(c) * f[e] for c, e in evaluables) / sum(peso(c) for c, _ in evaluables) * 100
    valor = max(0, round(base - min(prm["tope"], prm["pen"] * altas)))
    hi, lo = prm["bandas"]
    banda = "Bajo" if valor >= hi else "Medio" if valor >= lo else "Alto"
    regla_a = "R" if valor >= hi else "C" if valor >= lo else "N"
    dictamen = "N" if regla_b else regla_a                   # el más desfavorable de las dos reglas
    return valor, banda, dictamen


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--md", help="Escribe también la tabla en este archivo Markdown")
    a = ap.parse_args()
    cs = casos()
    ref = {cid: calcular(fl, al, rb, VIGENTE) for cid, fl, al, rb in cs}
    filas_md = ["| Variante | Puntaje medio | Δ medio (puntos) | Bandas que cambian | Dictámenes que cambian | Casos afectados |",
                "|---|---|---|---|---|---|"]
    for nombre, cambio in VARIANTES:
        prm = {**VIGENTE, **cambio}
        res = {cid: calcular(fl, al, rb, prm) for cid, fl, al, rb in cs}
        dif = [abs(res[c][0] - ref[c][0]) for c in res]
        bandas = [c for c in res if res[c][1] != ref[c][1]]
        dict_ = [c for c in res if res[c][2] != ref[c][2]]
        media = sum(r[0] for r in res.values()) / len(res)
        ej = ", ".join(sorted(set(bandas + dict_))[:4]) + (" …" if len(set(bandas + dict_)) > 4 else "")
        filas_md.append(f"| {nombre} | {media:.1f} | {sum(dif) / len(dif):.1f} | {len(bandas)} de {len(res)} | "
                        f"{len(dict_)} de {len(res)} | {ej or '—'} |")
    texto = "\n".join(filas_md)
    print(f"{len(cs)} casos ({len(D.EVALUACIONES)} evaluaciones sintéticas + {len(cs) - len(D.EVALUACIONES)} referencias UNSA)\n")
    print(texto)
    if a.md:
        Path(a.md).write_text(texto + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
