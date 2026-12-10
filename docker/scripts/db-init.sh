#!/bin/sh
# One-shot, idempotent database init. Uses psql (the professor's dump has \set / \restrict meta-commands).
set -eu
export PGHOST="${PGHOST:-postgres}" PGUSER="${POSTGRES_USER}" PGPASSWORD="${POSTGRES_PASSWORD}" PGDATABASE="${POSTGRES_DB}"

until pg_isready -q; do sleep 1; done

HAS_DEMO=$(psql -tAc "SELECT 1 FROM information_schema.schemata WHERE schema_name='demo'")
if [ "$HAS_DEMO" = "1" ]; then
  echo "[db-init] schema demo already present: skipping professor's script"
else
  echo "[db-init] loading gestitel_base_de_datos.sql"
  psql -v ON_ERROR_STOP=1 -q -f /database/gestitel_base_de_datos.sql
fi

for f in /database/migrations/*.sql; do
  echo "[db-init] migration $f"
  psql -v ON_ERROR_STOP=1 -q -f "$f"
done

for f in /database/extensions/*.sql; do
  [ -e "$f" ] || continue
  echo "[db-init] extension $f"
  psql -v ON_ERROR_STOP=1 -q -v schema=demo -f "$f"
done

psql -v ON_ERROR_STOP=1 -q -f /database/roles/06_g6_inventory.sql
if [ -n "${G6_DB_PASSWORD:-}" ]; then
  psql -v ON_ERROR_STOP=1 -q -v pw="$G6_DB_PASSWORD" <<'G6SQL'
SELECT format('ALTER ROLE agente_g6 LOGIN PASSWORD %L', :'pw') \gexec
G6SQL
fi

echo "[db-init] roles"
psql -v ON_ERROR_STOP=1 -q -v schema=demo -f /database/roles/00_agent_roles.sql
psql -v ON_ERROR_STOP=1 -q -v pw="$ORCHESTRATOR_DB_PASSWORD" <<'SQL'
SELECT format('ALTER ROLE orchestrator_rw LOGIN PASSWORD %L', :'pw') \gexec
SQL

# Group 1: private schema formacion_g1 (migration 004) + login role agente_g1 with least privilege.
if [ -f /database/roles/01_g1_formacion.sql ]; then
  echo "[db-init] Group 1: role agente_g1 (formacion_g1 only; demo read-only; no orchestrator)"
  psql -v ON_ERROR_STOP=1 -q -v schema=demo -v pw="${AGENTE_G1_DB_PASSWORD:-agente_g1_dev_pw}" -f /database/roles/01_g1_formacion.sql
fi

# Group 8 (incidents): its historical-metrics connector logs in as agente_g8 (SELECT only, see 00_agent_roles.sql).
psql -v ON_ERROR_STOP=1 -q -v pw="${AGENTE_G8_DB_PASSWORD:-agente_g8_dev_pw}" <<'SQL'
SELECT format('ALTER ROLE agente_g8 LOGIN PASSWORD %L', :'pw') \gexec
ALTER ROLE agente_g8 SET default_transaction_read_only = on;
SQL

# Group 5 (Gestión Documental + Terceros/DPA, issue #9). Tables of migration 007 (documents) always exist; the group's
# terceros/DPA extension (6 tables, views, 2 functions, g5_contract_control, users agente7/dpo/legal) and the write role
# agente7 that n8n uses are on by default (G5_BD_EXTENSION=true). 05_g5_documental.sql creates the read-only login
# agente_g5_lectura and lets the other agents read the G5 tables.
if [ "${G5_BD_EXTENSION:-true}" = "true" ] && [ -f /g5bd/agente7_terceros_dpa.sql ]; then
  echo "[db-init] Group 5 extension + roles (agents/Agente_terceros_dpa-Grupo5/bd) — G5_BD_EXTENSION=true"
  psql -v ON_ERROR_STOP=1 -q -v schema=demo -f /g5bd/agente7_terceros_dpa.sql
  psql -v ON_ERROR_STOP=1 -q -v schema=demo -v clave_agente7="$AGENTE7_DB_PASSWORD" -v clave_lectura="$AGENTE7_RO_PASSWORD" -f /g5bd/roles_agente7.sql
fi
if [ -f /database/roles/05_g5_documental.sql ]; then
  echo "[db-init] Group 5: roles and grants (agente_g5_lectura; other agents read the G5 tables)"
  psql -v ON_ERROR_STOP=1 -q -v schema=demo -v pw="${AGENTE_G5_RO_PASSWORD:-agente_g5_ro_dev_pw}" -f /database/roles/05_g5_documental.sql
fi

# Group 3 (Agente 3, DSAR + consentimientos): login roles agente_g3 (own schema dsar_g3) and agente_g3_lectura
# (read-only). Its synthetic data is the seed database/seeds/g3_01_arco_consentimientos.sql (loop below).
if [ -f /g3bd/rol_lectura_g3.sql ]; then
  echo "[db-init] Group 3: roles agente_g3 and agente_g3_lectura"
  psql -v ON_ERROR_STOP=1 -q -v schema=demo -v pw="${AGENTE_G3_RO_PASSWORD:-agente_g3_ro_dev_pw}" -v pw_rw="${AGENTE_G3_DB_PASSWORD:-agente_g3_dev_pw}" -f /g3bd/rol_lectura_g3.sql
fi

# Shared synthetic data of the Grupo B (issue #5): one idempotent script per group (gN_*.sql), in two steps.
# Step 1: G6 (processes, assets, ROPA) and G5 (documents), whose ids the others may reference. Step 2: everyone else.
# Inside a step, file-name order. A group's script must skip itself if what it needs is not installed.
# G3_SEED_DATA=false skips the Group 3 seed.
seed() {
  case "$(basename "$1")" in
    g3_*) [ "${G3_SEED_DATA:-true}" = "true" ] || { echo "[db-init] seed $1 skipped (G3_SEED_DATA=false)"; return; } ;;
  esac
  echo "[db-init] seed $1"
  psql -v ON_ERROR_STOP=1 -q -f "$1"
}
for f in /database/seeds/g6_*.sql /database/seeds/g5_*.sql; do
  [ -e "$f" ] || continue
  seed "$f"
done
for f in /database/seeds/*.sql; do
  case "$(basename "$f")" in g6_*|g5_*) continue ;; esac
  [ -e "$f" ] || continue
  seed "$f"
done

# Group 7 (Indicadores del PIMS + SoA): read-only login for agente_g7 (default_transaction_read_only, no auth_user).
# Runs after the seeds so the SELECT grant also covers tables they create.
if [ -f /g7bd/rol_lectura_g7.sql ]; then
  echo "[db-init] Group 7: read-only role agente_g7"
  psql -v ON_ERROR_STOP=1 -q -v schema=demo -v pw="${AGENTE_G7_DB_PASSWORD:-agente_g7_dev_pw}" -f /g7bd/rol_lectura_g7.sql
fi

if [ -f /database/seed_demo.sql ]; then
  echo "[db-init] labeled demo seed"
  psql -v ON_ERROR_STOP=1 -q -f /database/seed_demo.sql
fi

# Group 2 (risks): login role agente_g2 (demo read-only) + private schema riesgos_g2 (context, owners, follow-up, notice
# drafts), and synthetic risk data 2024-2026 for the Risks module (idempotent). It runs last so that it can link to the
# processes/assets published by other groups (G6); missing links are completed on the next run. G2_SEED_DATA=false skips the data.
if [ -f /g2bd/rol_esquema_g2.sql ]; then
  echo "[db-init] Group 2: role agente_g2 + schema riesgos_g2"
  psql -v ON_ERROR_STOP=1 -q -v pw="${AGENTE_G2_DB_PASSWORD:-agente_g2_dev_pw}" -f /g2bd/rol_esquema_g2.sql
fi
if [ "${G2_SEED_DATA:-true}" = "true" ] && [ -f /g2bd/datos_g2_riesgos_2024_2026.sql ]; then
  echo "[db-init] Group 2: synthetic risk data 2024-2026"
  psql -v ON_ERROR_STOP=1 -q -f /g2bd/datos_g2_riesgos_2024_2026.sql
fi
if [ "${G2_SEED_DATA:-true}" = "true" ] && [ -f /g2bd/evaluacion_documental_g2.sql ]; then
  echo "[db-init] Group 2: documentary assessment results (Dashboard / Matriz)"
  psql -v ON_ERROR_STOP=1 -q -f /g2bd/evaluacion_documental_g2.sql
fi
# G4: reviewed grants and optional login. Historical seed is an explicit separate step.
psql -v ON_ERROR_STOP=1 -q -f /database/roles/04_g4_write.sql
if [ -n "${G4_DB_PASSWORD:-}" ]; then
  psql -v ON_ERROR_STOP=1 -q -v pw="$G4_DB_PASSWORD" <<'G4SQL'
SELECT format('ALTER ROLE agente_g4 LOGIN PASSWORD %L', :'pw') \gexec
G4SQL
fi
echo "[db-init] done"
