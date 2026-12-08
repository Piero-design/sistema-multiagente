-- Grupo 1 (Formación y Conciencia): login y mínimo privilegio del rol agente_g1.
-- Corre DESPUÉS de 00_agent_roles.sql (que ya da SELECT sobre demo.* y revoca demo.auth_user).
-- Ejecutar como superusuario: psql -v schema=demo -v pw=... -f 01_g1_formacion.sql (la clave viene de .env:
-- AGENTE_G1_DB_PASSWORD). Idempotente.
--   agente_g1 -> ALL solo en formacion_g1.* | SELECT en demo.* | de demo.auth_user solo id, username, nombre, correo,
--                activo y fecha de alta (nunca password) | nada en orchestrator.*
--   Sin escritura directa en demo: Training & Awareness (migración 005) se publica en demo.core_training* solo
--   mediante las funciones SECURITY DEFINER de g1_publicador, limitadas al rango de ids del Grupo 1.
--   orchestrator_rw y los demás agentes -> nada en formacion_g1.*
\set ON_ERROR_STOP on
\if :{?schema}
\else
  \set schema demo
\endif

SELECT format('ALTER ROLE agente_g1 LOGIN PASSWORD %L', :'pw') \gexec
ALTER ROLE agente_g1 SET search_path = formacion_g1, public;

-- Su propio esquema (dueño desde la migración 004; los GRANT dejan explícito el alcance).
GRANT USAGE, CREATE ON SCHEMA formacion_g1 TO agente_g1;
GRANT ALL ON ALL TABLES IN SCHEMA formacion_g1 TO agente_g1;
GRANT ALL ON ALL SEQUENCES IN SCHEMA formacion_g1 TO agente_g1;

-- PIMS Gestitel: solo lectura (ya concedida por 00_agent_roles.sql) y nunca la tabla de credenciales.
SELECT format('REVOKE INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON ALL TABLES IN SCHEMA %I FROM agente_g1', :'schema') \gexec
SELECT format('REVOKE CREATE ON SCHEMA %I FROM agente_g1', :'schema') \gexec
SELECT format('REVOKE ALL ON %I.auth_user FROM agente_g1', :'schema') \gexec
-- Training & Awareness: para citar por correo a las personas necesita nombre y correo (no la contraseña).
SELECT format('GRANT SELECT (id, username, first_name, last_name, email, is_active, date_joined) ON %I.auth_user TO agente_g1', :'schema') \gexec

-- Estado del orquestador: ningún acceso.
REVOKE ALL ON SCHEMA orchestrator FROM agente_g1;
REVOKE ALL ON ALL TABLES IN SCHEMA orchestrator FROM agente_g1;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA orchestrator FROM agente_g1;

-- Nadie más entra en formacion_g1 (orquestador incluido).
REVOKE ALL ON SCHEMA formacion_g1 FROM PUBLIC;
REVOKE ALL ON ALL TABLES IN SCHEMA formacion_g1 FROM PUBLIC;
DO $$
DECLARE r text;
BEGIN
  FOREACH r IN ARRAY ARRAY['orchestrator_rw','agente_g2','agente_g3','agente_g4','agente_g7','agente_g8']
  LOOP
    IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = r) THEN
      EXECUTE format('REVOKE ALL ON SCHEMA formacion_g1 FROM %I', r);
      EXECUTE format('REVOKE ALL ON ALL TABLES IN SCHEMA formacion_g1 FROM %I', r);
      EXECUTE format('REVOKE ALL ON ALL SEQUENCES IN SCHEMA formacion_g1 FROM %I', r);
    END IF;
  END LOOP;
END $$;
