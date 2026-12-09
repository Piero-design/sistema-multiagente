-- =============================================================================
-- Grupo 5 · Roles y permisos de Gestión Documental + Terceros/DPA (issue #9)
-- Lo ejecuta docker/scripts/db-init.sh como superusuario, DESPUÉS de las migraciones (007), de 00_agent_roles.sql y
-- de la extensión del grupo (si G5_BD_EXTENSION=true). Idempotente.
--
--   psql -v schema=demo -v pw=<clave de agente_g5_lectura> -f 05_g5_documental.sql
--
-- Quién puede qué:
--   agente7            (login de n8n, lo crea bd/roles_agente7.sql): lee demo; escribe solo sus tablas de terceros/DPA
--                      y registra los sobres que recibe del G3 (g5_handoff_recibido). Nunca escribe en core_document*.
--   agente_g5_lectura  (login opcional, solo lectura): para usar el agente sin modo escritura (G5_BD_ESCRIBIR=false).
--   agente_g1..g8, orchestrator_rw: leen las tablas y vistas del G5 (no auth_user).
-- Los documentos (core_document, core_documentversion) solo los carga el seed (superusuario).
-- =============================================================================
\set ON_ERROR_STOP on
\if :{?schema}
\else
  \set schema demo
\endif
\if :{?pw}
\else
  \set pw agente_g5_ro_dev_pw
\endif

-- 1. Login de solo lectura del agente
SELECT format('CREATE ROLE agente_g5_lectura LOGIN PASSWORD %L', :'pw')
 WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'agente_g5_lectura') \gexec
SELECT format('ALTER ROLE agente_g5_lectura LOGIN PASSWORD %L', :'pw') \gexec
-- Toda sesión de este rol es de solo lectura, aunque una consulta intentara escribir.
ALTER ROLE agente_g5_lectura SET default_transaction_read_only = on;
SELECT format('GRANT CONNECT ON DATABASE %I TO agente_g5_lectura', current_database()) \gexec
SELECT format('GRANT USAGE ON SCHEMA %I TO agente_g5_lectura', :'schema') \gexec
SELECT format('GRANT SELECT ON ALL TABLES IN SCHEMA %I TO agente_g5_lectura', :'schema') \gexec
SELECT format('REVOKE ALL ON %I.auth_user FROM agente_g5_lectura', :'schema') \gexec

-- 2. Lectura de las tablas y vistas del G5 para los demás agentes. 00_agent_roles.sql corre antes que la extensión
--    del G5, así que sus GRANT SELECT ON ALL TABLES no alcanzan a estas tablas: se conceden aquí, solo a los roles
--    que existan y solo sobre los objetos que existan.
DO $$
DECLARE
  r text; o text;
  objetos text[] := ARRAY['g5_document_control', 'g5_documentversion_detail', 'g5_documentversion_section',
                          'g5_mapa_sistema_tercero', 'g5_handoff_recibido', 'v_g5_vigencia_documentos', 'v_g5_versiones',
                          'g5_contract_control', 'v_g5_vigencia_contratos', 'core_thirdparty', 'core_dpacontract',
                          'core_dpacontract_assets', 'core_dpaassessment', 'core_dpacontrolresult', 'core_dpaapproval',
                          'g5_riesgo_propuesto', 'g5_remediacion', 'g5_subencargado', 'g5_meta_indicador',
                          'v_g5_remediacion', 'v_g5_subencargados', 'v_g5_transferencias', 'v_g5_reevaluaciones'];
BEGIN
  FOREACH r IN ARRAY ARRAY['agente_g5_lectura', 'agente7', 'agente7_lectura', 'agente_g1', 'agente_g2', 'agente_g3',
                           'agente_g4', 'agente_g6', 'agente_g7', 'agente_g8', 'orchestrator_rw'] LOOP
    CONTINUE WHEN NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = r);
    FOREACH o IN ARRAY objetos LOOP
      IF to_regclass('demo.' || o) IS NOT NULL THEN
        EXECUTE format('GRANT SELECT ON demo.%I TO %I', o, r);
      END IF;
    END LOOP;
  END LOOP;
END $$;

-- 3. agente7 (n8n) registra los sobres que recibe del G3 y su decisión humana. No puede borrar ni reescribir el sobre.
DO $$
BEGIN
  IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'agente7') THEN
    GRANT INSERT ON demo.g5_handoff_recibido TO agente7;
    GRANT UPDATE (estado, decidido_por, decidido_at) ON demo.g5_handoff_recibido TO agente7;
    GRANT USAGE ON SEQUENCE demo.g5_handoff_recibido_id_seq TO agente7;
  END IF;
END $$;

-- Flujo terceros_a_riesgos (G5 -> G2): el orquestador anota a quién llevó la propuesta de riesgo y qué respondió el G2.
-- Solo esas columnas: no puede crear ni cambiar la propuesta.
DO $$
BEGIN
  IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'orchestrator_rw') AND to_regclass('demo.g5_riesgo_propuesto') IS NOT NULL THEN
    GRANT UPDATE (estado, respuesta_g2, flujo_id, enviado_at) ON demo.g5_riesgo_propuesto TO orchestrator_rw;
  END IF;
END $$;
