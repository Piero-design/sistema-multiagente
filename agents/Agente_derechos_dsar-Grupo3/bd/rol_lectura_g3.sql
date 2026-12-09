-- Rol de LECTURA del Grupo 3: el agente DSAR consulta solo sus 3 tablas y los procesos del G6 (nunca escribe,
-- nunca ve auth_user).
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
-- Procesos del Grupo 6 (issue #8): el handoff de cobertura comprueba si sus códigos ya existen (solo código e id).
SELECT format('GRANT SELECT ON %I.core_process TO agente_g3_lectura', :'schema') \gexec

-- Rol del agente (agente_g3, creado NOLOGIN por database/roles/00_agent_roles.sql): ahora inicia sesión y es dueño
-- de su esquema propio `dsar_g3`, donde guarda expedientes, decisiones, handoffs, correos, alertas y recordatorios.
-- Sobre las tablas del PIMS (esquema demo) conserva solo SELECT; no puede escribir en ellas.
\if :{?pw_rw}
DO $$ BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'agente_g3') THEN CREATE ROLE agente_g3 NOLOGIN; END IF;
END $$;
SELECT format('ALTER ROLE agente_g3 LOGIN PASSWORD %L', :'pw_rw') \gexec
SELECT format('GRANT CONNECT ON DATABASE %I TO agente_g3', current_database()) \gexec
CREATE SCHEMA IF NOT EXISTS dsar_g3 AUTHORIZATION agente_g3;
SELECT format('GRANT USAGE ON SCHEMA %I TO agente_g3', :'schema') \gexec
SELECT format('GRANT SELECT ON %1$I.core_arcorequest, %1$I.core_consent, %1$I.core_consenthistory TO agente_g3', :'schema') \gexec
SELECT format('REVOKE ALL ON %I.auth_user FROM agente_g3', :'schema') \gexec
\endif
