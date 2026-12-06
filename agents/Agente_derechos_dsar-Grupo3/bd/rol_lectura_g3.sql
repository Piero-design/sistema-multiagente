-- Rol de LECTURA del Grupo 3: el agente DSAR consulta solo sus 3 tablas (nunca escribe, nunca ve auth_user).
-- Uso: psql -v schema=demo -v pw=... -f rol_lectura_g3.sql
\set ON_ERROR_STOP on
\if :{?schema}
\else
  \set schema demo
\endif
SELECT format('CREATE ROLE agente_g3_lectura LOGIN PASSWORD %L', :'pw')
 WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'agente_g3_lectura') \gexec
SELECT format('ALTER ROLE agente_g3_lectura LOGIN PASSWORD %L', :'pw') \gexec
ALTER ROLE agente_g3_lectura SET default_transaction_read_only = on;
SELECT format('GRANT CONNECT ON DATABASE %I TO agente_g3_lectura', current_database()) \gexec
SELECT format('GRANT USAGE ON SCHEMA %I TO agente_g3_lectura', :'schema') \gexec
SELECT format('GRANT SELECT ON %1$I.core_arcorequest, %1$I.core_consent, %1$I.core_consenthistory TO agente_g3_lectura', :'schema') \gexec
