"""Importación explícita desde un inventario G6 anterior, con origen de solo lectura."""

import argparse
import json
import sqlite3
from pathlib import Path

from .storage import Repository


def importar(origen: Path, repo: Repository) -> int:
    from contextlib import closing

    with closing(
        sqlite3.connect(origen.resolve().as_uri() + "?mode=ro", uri=True)
    ) as legacy:
        legacy.execute("BEGIN")
        count = 0
        for key, current in legacy.execute(
            "SELECT id,documento FROM inv6_assets ORDER BY id"
        ):
            versions = [
                json.loads(row[0])
                for row in legacy.execute(
                    "SELECT documento FROM inv6_revisions WHERE activo_id=? ORDER BY creado_en",
                    (key,),
                )
            ]
            # Commit each asset and its entire history together, preserving its current revision.
            versions.append(json.loads(current))
            repo.guardar(versions)
            count += 1
        return count


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origen", type=Path)
    print(f"Activos procesados: {importar(parser.parse_args().origen, Repository())}")
