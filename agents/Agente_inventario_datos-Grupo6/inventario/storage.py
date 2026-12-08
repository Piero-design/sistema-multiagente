"""Inventario y revisiones de metadatos en el PostgreSQL compartido."""

from collections import Counter
import os
import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from .domain import analizar_fuentes, normalizar
from .models import Fuente


class Repository:
    def __init__(self, dsn=None):
        self.dsn = dsn

    def connect(self):
        # libpq reads PGHOST, PGPORT, PGDATABASE, PGUSER and PGPASSWORD.
        return psycopg.connect(self.dsn or "", connect_timeout=5, row_factory=dict_row)

    def guardar(self, assets):
        stats = {"creados": 0, "actualizados": 0, "sin_cambios": 0}
        with self.connect() as db:
            for asset in sorted(assets, key=lambda item: item["id"]):
                key = asset["id"]
                db.execute(
                    "SELECT pg_advisory_xact_lock(hashtextextended(%s,0))", (key,)
                )
                old = db.execute(
                    "SELECT asset_id,documento FROM demo.g6_inventory WHERE asset_key=%s",
                    (key,),
                ).fetchone()
                if (
                    old
                    and old["documento"]["revision_sha256"] == asset["revision_sha256"]
                ):
                    stats["sin_cambios"] += 1
                    continue
                context = asset["contexto"]
                categories = Jsonb(
                    sorted({field["categoria"] for field in asset["campos"]})
                )
                name = asset["fuente"]["nombre"][:150]
                owner = str(context["responsable"]["valor"])[:150]
                purpose = context["finalidad"]["valor"]
                if old:
                    asset_id = old["asset_id"]
                    db.execute(
                        """UPDATE demo.core_asset SET updated_at=now(),name=%s,owner=%s,purpose=%s,
                                  data_categories=%s WHERE id=%s""",
                        (name, owner, purpose, categories, asset_id),
                    )
                else:
                    row = db.execute(
                        """INSERT INTO demo.core_asset(created_at,updated_at,is_deleted,code,name,owner,purpose,
                        is_data_asset,weight_confidentiality,weight_integrity,weight_availability,data_categories,pii_controls,
                        third_party_transfer,national_transfers,cross_border_flow,international_flows,cid_method,created_by_id)
                        VALUES(now(),now(),false,%s,%s,%s,%s,true,0,0,0,%s,'[]',false,'[]',false,'[]','M',
                        (SELECT id FROM demo.g6_author)) RETURNING id""",
                        (key, name, owner, purpose, categories),
                    ).fetchone()
                    asset_id = row["id"]
                db.execute(
                    """INSERT INTO demo.g6_inventory(asset_key,asset_id,organizacion,sistema,documento)
                    VALUES(%s,%s,%s,%s,%s) ON CONFLICT(asset_key) DO UPDATE SET documento=excluded.documento""",
                    (
                        key,
                        asset_id,
                        asset["organizacion"],
                        normalizar(asset["sistema"]),
                        Jsonb(asset),
                    ),
                )
                db.execute(
                    "INSERT INTO demo.g6_revision(asset_key,sha256,documento) VALUES(%s,%s,%s) ON CONFLICT DO NOTHING",
                    (key, asset["revision_sha256"], Jsonb(asset)),
                )
                stats["actualizados" if old else "creados"] += 1
        return stats

    def consultar(self, organizacion, sistema=None):
        with self.connect() as db:
            docs = [
                r["documento"]
                for r in db.execute(
                    """SELECT documento FROM demo.g6_inventory
                 WHERE organizacion=%s AND (%s='' OR sistema=%s) ORDER BY asset_key""",
                    (
                        organizacion,
                        normalizar(sistema or ""),
                        normalizar(sistema or ""),
                    ),
                )
            ]
            if organizacion == "UNSA-DEMO":
                for r in db.execute(
                    "SELECT * FROM demo.g6_catalogo ORDER BY activo_codigo"
                ):
                    if sistema and normalizar(r["proceso"]) != normalizar(sistema):
                        continue
                    source = Fuente(
                        id=r["activo_codigo"],
                        nombre=r["activo"],
                        sistema=r["proceso"],
                        formato="campos",
                        campos=r["campos"],
                        contexto={
                            "finalidad": r["finalidad"],
                            "responsable": r["responsable"],
                        },
                    )
                    asset = analizar_fuentes(organizacion, [source])["activos"][0]
                    docs.append(
                        {
                            **asset,
                            "gestitel": {
                                "activo_id": r["activo_id"],
                                "activo_codigo": r["activo_codigo"],
                                "proceso_id": r["proceso_id"],
                                "proceso_codigo": r["proceso_codigo"],
                                "sede": r["sede"],
                            },
                        }
                    )
        return docs

    def historico(self, req):
        with self.connect() as db:
            rows = db.execute(
                """SELECT c.proceso_id,c.proceso_codigo,c.activo_id,c.activo_codigo,c.proceso,
                r.sede,r.anio,r.operation_id,o.description AS registro,o.responsible AS responsable,r.correo,
                CASE WHEN r.entrega_completa<=%(corte)s THEN 'al_dia'
                     WHEN r.entrega_parcial<=%(corte)s THEN 'a_medias'
                     WHEN r.vence<%(corte)s THEN 'atrasado' ELSE 'en_plazo' END AS estado
                FROM demo.g6_review r JOIN demo.core_personaldataoperation o ON o.id=r.operation_id
                JOIN demo.core_personaldataimpactassessment i ON i.id=o.assessment_id
                JOIN demo.g6_catalogo c ON c.activo_id=i.asset_id
                WHERE %(org)s='UNSA-DEMO' AND r.anio BETWEEN %(desde)s AND %(hasta)s
                 AND o.occurred_at < ((%(corte)s::date+1)::timestamp AT TIME ZONE 'America/Lima')
                 AND (%(sede)s='' OR c.sede=%(sede)s) ORDER BY r.anio,c.activo_codigo""",
                {
                    "org": req.organizacion,
                    "desde": req.desde,
                    "hasta": req.hasta,
                    "sede": req.sede,
                    "corte": req.corte,
                },
            ).fetchall()
        rows = [r for r in rows if req.estado == "todos" or r["estado"] == req.estado]
        years = {}
        for r in rows:
            years.setdefault(r["anio"], Counter())[r["estado"]] += 1
        return {
            "fuente": "Gestitel · demo.core_personaldataoperation",
            "sintetico": True,
            "total": len(rows),
            "por_anio": years,
            "registros": rows,
            "corte": req.corte.isoformat(),
        }
