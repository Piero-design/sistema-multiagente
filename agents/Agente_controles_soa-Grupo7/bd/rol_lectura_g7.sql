-- Rol de LECTURA del Grupo 7 (Indicadores del PIMS + Brecha y SoA).
-- agente_g7 ya existe como NOLOGIN (database/roles/00_agent_roles.sql, con SELECT sobre todo el esquema demo
-- salvo auth_user). Este script solo le da LOGIN con clave y fuerza que toda sesión sea de solo lectura:
-- el agente nunca escribe en el PostgreSQL compartido (los datos del G7 se cargan por seed).
-- Uso: psql -v ON_ERROR_STOP=1 -v schema=demo -v pw=... -f rol_lectura_g7.sql
\set ON_ERROR_STOP on
\if :{?schema}
\else
  \set schema demo
\endif
DO $$ BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'agente_g7') THEN CREATE ROLE agente_g7 NOLOGIN; END IF;
END $$;
SELECT format('ALTER ROLE agente_g7 LOGIN PASSWORD %L', :'pw') \gexec
ALTER ROLE agente_g7 SET default_transaction_read_only = on;
SELECT format('GRANT CONNECT ON DATABASE %I TO agente_g7', current_database()) \gexec
SELECT format('GRANT USAGE ON SCHEMA %I TO agente_g7', :'schema') \gexec
SELECT format('GRANT SELECT ON ALL TABLES IN SCHEMA %I TO agente_g7', :'schema') \gexec
SELECT format('REVOKE ALL ON %I.auth_user FROM agente_g7', :'schema') \gexec
