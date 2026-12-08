-- Grupo 1 (Formación y Conciencia): RAG en PostgreSQL (issue #10, «migrar rag.py a PostgreSQL con rol agente_g1").
-- Reemplaza a ChromaDB (archivos propios en el volumen del agente): los fragmentos de normas ISO 27701/29100,
-- Ley 29733, DS 003-2013-JUS y políticas UNSA viven en formacion_g1.rag_fragmentos con su embedding ONNX local
-- (all-MiniLM-L6-v2, 384 dim, 0 tokens LLM). No toca demo, orchestrator ni ningún otro agente.
-- El DDL es copia exacta de agents/Agente_formacion_conciencia-Grupo1/backend/sql/rag_postgres.sql
-- (tests/unit/test_g1_formacion.py verifica que no diverjan); el agente también lo ejecuta al iniciar. Idempotente.
\set ON_ERROR_STOP on

DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'agente_g1') THEN
    CREATE ROLE agente_g1 NOLOGIN;
  END IF;
END $$;

CREATE SCHEMA IF NOT EXISTS formacion_g1 AUTHORIZATION agente_g1;

SET ROLE agente_g1;
SET search_path = formacion_g1;

CREATE TABLE IF NOT EXISTS rag_fragmentos (
    coleccion      TEXT        NOT NULL CHECK (coleccion IN ('normas_iso', 'politicas_negocio')),
    id             TEXT        NOT NULL,
    documento      TEXT        NOT NULL,
    metadata       JSONB       NOT NULL DEFAULT '{}'::jsonb,
    embedding      REAL[]      NOT NULL,
    modelo         TEXT        NOT NULL,
    actualizado_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (coleccion, id)
);

RESET search_path;
RESET ROLE;
