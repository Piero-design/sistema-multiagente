#!/bin/sh
# Integration wrapper for Group 5 (n8n). Does what the group's install guide does by hand, at container start:
# regenerate path-dependent flows for this folder, import/publish them, then start n8n.
set -e
cd /app/g5
[ -f datos/.seeded ] || { cp -a /app/seed/datos/. datos/; touch datos/.seeded; }
[ -f organizaciones/.seeded ] || { cp -a /app/seed/organizaciones/. organizaciones/; touch organizaciones/.seeded; }

# Model: the group's own config file, pointed at the shared gateway (OpenAI-compatible branch).
python3 - <<'PY'
import json, os
p = "datos/config_modelo.json"
c = json.load(open(p, encoding="utf-8"))
c.update({"proveedor": "openai", "url_openai": os.environ["GATEWAY_V1_URL"],
          "modelo": os.environ.get("LLM_MODEL", "gateway"), "api_key": "gateway-managed"})
json.dump(c, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
PY

# Gestitel: what n8n/configurar_bd.py does by hand (credential "PIMS Postgres"), non-interactively.
# Default (docker-compose.yml): role agente7 and G5_BD_ESCRIBIR=true, so audits are stored in PostgreSQL
# (core_dpaassessment...) signed by the user G5_AUTHOR_USERNAME, whose id is looked up by name (other groups also
# insert users, so a fixed id such as 1 may belong to someone else). G5_AUTHOR_ID still forces an id if set.
python3 - <<'PY'
import json, os, subprocess, sys
sys.path.insert(0, "n8n")
from construir_flujos import CREDENCIAL_BD
cred = [{"id": CREDENCIAL_BD["id"], "name": CREDENCIAL_BD["name"], "type": "postgres",
         "data": {"host": os.environ["G5_DB_HOST"], "database": os.environ["G5_DB_NAME"], "user": os.environ["G5_DB_USER"],
                  "password": os.environ["G5_DB_PASSWORD"], "port": 5432, "ssl": "disable",
                  "allowUnauthorizedCerts": False, "sshTunnel": False}}]
open("/tmp/g5cred.json", "w").write(json.dumps(cred))
subprocess.run(["n8n", "import:credentials", "--input=/tmp/g5cred.json"], check=True)
os.remove("/tmp/g5cred.json")
escribir = os.environ.get("G5_BD_ESCRIBIR", "false").lower() == "true"
autor = os.environ.get("G5_AUTHOR_ID")
if not autor:
    import psycopg2
    nombre = os.environ.get("G5_AUTHOR_USERNAME", "agente7")
    try:
        cx = psycopg2.connect(host=os.environ["G5_DB_HOST"], dbname=os.environ["G5_DB_NAME"], user=os.environ["G5_DB_USER"],
                              password=os.environ["G5_DB_PASSWORD"], connect_timeout=10)
        with cx, cx.cursor() as cur:
            cur.execute("SELECT id FROM demo.auth_user WHERE username = %s", (nombre,))
            fila = cur.fetchone()
        cx.close()
        autor = fila and fila[0]
    except Exception as ex:   # without the database the agent still works with files
        print(f"[g5] could not read the author id from PostgreSQL: {ex}", file=sys.stderr)
    if not autor and escribir:
        print(f"[g5] user '{nombre}' not found in demo.auth_user: audits stay in files (G5_BD_ESCRIBIR ignored)", file=sys.stderr)
        escribir = False
p = "datos/config_bd.json"
c = json.load(open(p, encoding="utf-8"))
c.update({"activo": escribir, "esquema": "demo",
          "usuario_autor_id": int(autor or 1),
          "contexto_bd": {"activo": True, "esquema": "demo"}})
json.dump(c, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
PY

export N8N_RESTRICT_FILE_ACCESS_TO=/app/g5 GENERIC_TIMEZONE=America/Lima N8N_PORT=5678 \
       N8N_LISTEN_ADDRESS=0.0.0.0 N8N_DIAGNOSTICS_ENABLED=false N8N_PERSONALIZATION_ENABLED=false NODES_EXCLUDE="[]"
python3 n8n/instalar_flujos.py --importar
exec n8n start
