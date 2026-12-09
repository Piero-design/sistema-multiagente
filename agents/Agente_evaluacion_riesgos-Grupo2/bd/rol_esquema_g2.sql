-- Grupo 2 (Gestión de riesgos): rol de login del agente y esquema privado riesgos_g2. Idempotente.
-- Uso (como superusuario): psql -v schema=demo -v pw=... -f rol_esquema_g2.sql
--
-- Qué puede hacer agente_g2:
--   * demo (PIMS compartido): SOLO lectura (lo concede database/roles/00_agent_roles.sql; nunca auth_user).
--   * riesgos_g2 (propio): lee todo; escribe solo los borradores de aviso a Risk Owners y su decisión humana.
-- Lo que Gestitel no modela y el módulo Risks necesita vive en riesgos_g2:
--   contexto  -> proceso y sede de cada riesgo (independiente de que G6 haya cargado sus activos)
--   owners    -> correo y área de cada Risk Owner (core_riskevaluation.risk_owner solo guarda el nombre)
--   seguimiento -> avance y costos (S/) de cada actividad de tratamiento (core_risktreatmentactivity no los tiene)
--   avisos    -> borradores de aviso a Risk Owners (Demo 2); NUNCA se envían: los aprueba o rechaza una persona.
\set ON_ERROR_STOP on
\if :{?schema}
\else
  \set schema demo
\endif

DO $$ BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'agente_g2') THEN CREATE ROLE agente_g2 NOLOGIN; END IF;
END $$;
SELECT format('ALTER ROLE agente_g2 LOGIN PASSWORD %L', :'pw') \gexec
SELECT format('GRANT CONNECT ON DATABASE %I TO agente_g2', current_database()) \gexec
SELECT format('GRANT USAGE ON SCHEMA %I TO agente_g2', :'schema') \gexec
SELECT format('GRANT SELECT ON ALL TABLES IN SCHEMA %I TO agente_g2', :'schema') \gexec
SELECT format('REVOKE ALL ON %I.auth_user FROM agente_g2', :'schema') \gexec

CREATE SCHEMA IF NOT EXISTS riesgos_g2;

CREATE TABLE IF NOT EXISTS riesgos_g2.contexto (
    evaluation_id   BIGINT PRIMARY KEY REFERENCES demo.core_riskevaluation(id),
    anio            INTEGER NOT NULL CHECK (anio BETWEEN 2024 AND 2026),
    proceso_codigo  TEXT    NOT NULL,          -- código de proceso de G6 (G6-P-ADM, ...)
    proceso         TEXT    NOT NULL,
    activo_codigo   TEXT    NOT NULL,          -- código de activo de G6 (G6-A-ADM-CEN, ...)
    sede            TEXT    NOT NULL CHECK (sede IN ('Central', 'Camaná', 'Mollendo', 'El Pedregal')),
    escenario       TEXT    NOT NULL           -- escenario del catálogo de G2 (para detectar recurrencia)
);

CREATE TABLE IF NOT EXISTS riesgos_g2.owners (
    nombre  TEXT PRIMARY KEY,                  -- igual a core_riskevaluation.risk_owner
    cargo   TEXT NOT NULL,
    area    TEXT NOT NULL,
    sede    TEXT NOT NULL,
    correo  TEXT NOT NULL                      -- dominio example.invalid: datos sintéticos, nunca direcciones reales
);

CREATE TABLE IF NOT EXISTS riesgos_g2.seguimiento (
    activity_id        BIGINT PRIMARY KEY REFERENCES demo.core_risktreatmentactivity(id),
    avance             INTEGER NOT NULL CHECK (avance BETWEEN 0 AND 100),
    fecha_cierre       DATE,                   -- fecha real de término (solo si avance = 100)
    costo_estimado     NUMERIC(12,2) NOT NULL CHECK (costo_estimado >= 0),   -- soles (S/)
    costo_real         NUMERIC(12,2) CHECK (costo_real >= 0),                -- soles (S/), al cerrar
    actualizado        DATE NOT NULL
);

CREATE TABLE IF NOT EXISTS riesgos_g2.avisos (
    id            BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    creado        TIMESTAMPTZ NOT NULL DEFAULT now(),
    lote          UUID NOT NULL,               -- una preparación = un lote
    owner         TEXT NOT NULL,
    correo        TEXT NOT NULL,
    situacion     TEXT NOT NULL CHECK (situacion IN ('atrasado', 'a_medias', 'al_dia')),
    asunto        TEXT NOT NULL,
    cuerpo        TEXT NOT NULL,
    actividades   JSONB NOT NULL,
    sha256        TEXT NOT NULL,
    estado        TEXT NOT NULL DEFAULT 'pendiente' CHECK (estado IN ('pendiente', 'aprobado', 'rechazado')),
    decidido_por  TEXT,
    decidido_en   TIMESTAMPTZ,
    nota          TEXT
);

-- Estado de cada actividad al día de hoy (se calcula, no se guarda: siempre coherente con la fecha actual).
--   completada : avance 100
--   atrasado   : pasó la fecha de fin y no está completa
--   a_medias   : en plazo, con avance parcial (1-99)
--   al_dia     : en plazo y aún sin avance que reportar (o aún no empieza)
--   reprogramada: no se completó y el riesgo pasó al periodo siguiente con un plan nuevo (ya no cuenta como atraso)
CREATE OR REPLACE VIEW riesgos_g2.v_actividades AS
SELECT a.id AS activity_id, t.id AS treatment_id, t.plan_code, e.id AS evaluation_id, e.risk_code,
       c.anio, c.proceso, c.sede, e.risk_owner AS owner, o.correo, a.description AS actividad,
       a.responsible_area, a.responsible, a.requires_investment, a.start_date, a.end_date,
       s.avance, s.fecha_cierre, s.costo_estimado, s.costo_real, ac.code AS control,
       CASE WHEN s.avance = 100 THEN 'completada'
            WHEN sig.id IS NOT NULL THEN 'reprogramada'
            WHEN a.end_date < CURRENT_DATE THEN 'atrasado'
            WHEN s.avance > 0 THEN 'a_medias'
            ELSE 'al_dia' END AS estado,
       CASE WHEN s.avance < 100 AND sig.id IS NULL THEN GREATEST(CURRENT_DATE - a.end_date, 0) END AS dias_atraso
FROM demo.core_risktreatmentactivity a
JOIN demo.core_risktreatment t ON t.id = a.treatment_id
JOIN demo.core_riskevaluation e ON e.id = t.evaluation_id AND NOT e.is_deleted
JOIN riesgos_g2.contexto c ON c.evaluation_id = e.id
JOIN riesgos_g2.seguimiento s ON s.activity_id = a.id
LEFT JOIN riesgos_g2.owners o ON o.nombre = e.risk_owner
LEFT JOIN demo.core_annexacontrol ac ON ac.id = t.annex_a_control_id
-- Si el riesgo pasó al periodo siguiente (carried_from_id), sus actividades abiertas quedan reemplazadas por el nuevo plan.
LEFT JOIN LATERAL (SELECT n.id FROM demo.core_riskevaluation n WHERE n.carried_from_id = e.id AND NOT n.is_deleted LIMIT 1) sig ON true;

-- Evaluación documental: riesgos que el AGENTE identifica al analizar documentos institucionales que sube una persona.
-- Son resultados reales del agente (no datos sembrados). Pestañas «Dashboard de riesgos» y «Matriz de riesgos».
CREATE TABLE IF NOT EXISTS riesgos_g2.evaluacion_doc (
    id                  UUID PRIMARY KEY,
    creado              TIMESTAMPTZ NOT NULL DEFAULT now(),
    terminado           TIMESTAMPTZ,
    titulo              TEXT NOT NULL,
    fecha_evaluacion    DATE NOT NULL,             -- fecha de corte que indica quien la ejecuta
    creado_por          TEXT NOT NULL,
    documentos          JSONB NOT NULL,            -- [{nombre, sha256, secciones}]
    estado              TEXT NOT NULL DEFAULT 'en_curso' CHECK (estado IN ('en_curso', 'completada', 'con_errores', 'fallida')),
    secciones_total     INTEGER NOT NULL DEFAULT 0,
    secciones_hechas    INTEGER NOT NULL DEFAULT 0,
    errores             JSONB NOT NULL DEFAULT '[]'
);
CREATE TABLE IF NOT EXISTS riesgos_g2.hallazgo_doc (
    id                  BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    evaluacion_id       UUID NOT NULL REFERENCES riesgos_g2.evaluacion_doc(id) ON DELETE CASCADE,
    codigo              TEXT NOT NULL,             -- ID del documento (p. ej. RP-2026-01) o uno asignado por el agente
    area                TEXT NOT NULL,
    riesgo              TEXT NOT NULL,
    descripcion         TEXT NOT NULL,
    activo              TEXT NOT NULL,
    causa               TEXT NOT NULL,
    impacto             INTEGER NOT NULL CHECK (impacto BETWEEN 1 AND 4),
    probabilidad        INTEGER NOT NULL CHECK (probabilidad BETWEEN 1 AND 4),
    nivel               INTEGER GENERATED ALWAYS AS (impacto * probabilidad) STORED,
    severidad           TEXT GENERATED ALWAYS AS (CASE WHEN impacto * probabilidad >= 12 THEN 'C' WHEN impacto * probabilidad >= 8 THEN 'H'
                                                       WHEN impacto * probabilidad >= 4 THEN 'M' ELSE 'L' END) STORED,
    clausula            TEXT NOT NULL,
    control_codigo      TEXT,
    control_nombre      TEXT,
    justificacion       TEXT NOT NULL,
    evidencias          JSONB NOT NULL,            -- [{documento, seccion, cita, verificada}]
    evidencia_verificada BOOLEAN NOT NULL,         -- alguna cita aparece textualmente en el documento
    tratamiento         TEXT NOT NULL,
    valoracion_documento TEXT,                     -- valoración propia del documento, si la trae (otra escala)
    UNIQUE (evaluacion_id, codigo)
);
CREATE INDEX IF NOT EXISTS hallazgo_doc_eval ON riesgos_g2.hallazgo_doc(evaluacion_id);

-- Inventario de activos y datos personales: ficha de privacidad de cada activo (pestaña «Inventario»). Los activos de G6
-- (demo.core_asset) se leen sin modificarlos; aquí G2 guarda lo que el inventario de G6 aún no registra (titulares,
-- base legal, conservación, terceros, transferencias). origen = 'G2' marca activos complementarios que G2 propone y
-- que aún no existen en el inventario de G6 (llevan su propio nombre, área y sede). Datos sintéticos.
CREATE TABLE IF NOT EXISTS riesgos_g2.activo_privacidad (
    activo_codigo       TEXT PRIMARY KEY,          -- mismo código que el inventario de G6 (G6-A-MED-CEN) o G2-A-...
    origen              TEXT NOT NULL CHECK (origen IN ('G6', 'G2')),
    nombre              TEXT,                      -- solo origen G2 (en G6 se lee de core_asset)
    area                TEXT,
    sede                TEXT,
    finalidad           TEXT,                      -- si es NULL se usa core_asset.purpose
    datos               TEXT[] NOT NULL,           -- datos personales tratados
    datos_sensibles     TEXT[] NOT NULL DEFAULT '{}',  -- subconjunto sensible (Ley 29733, art. 2)
    titulares           TEXT[] NOT NULL,
    base_legal          TEXT NOT NULL,             -- categoría corta (filtro)
    base_legal_detalle  TEXT NOT NULL,
    plazo_conservacion  TEXT NOT NULL,
    terceros            TEXT[] NOT NULL DEFAULT '{}',
    transferencia_internacional BOOLEAN NOT NULL DEFAULT false,
    pais_destino        TEXT,
    actualizado         DATE NOT NULL,
    CHECK (origen = 'G6' OR (nombre IS NOT NULL AND area IS NOT NULL AND sede IS NOT NULL)),
    CHECK (NOT transferencia_internacional OR pais_destino IS NOT NULL)
);

-- Envío real de avisos (decisión humana del DPO): destinatario editable, fecha e identificador del envío o el error.
-- «enviado» = el DPO lo envió; «rechazado» = descartado (no se envía). «aprobado» queda para avisos anteriores.
ALTER TABLE riesgos_g2.avisos ADD COLUMN IF NOT EXISTS para TEXT;
ALTER TABLE riesgos_g2.avisos ADD COLUMN IF NOT EXISTS enviado_en TIMESTAMPTZ;
ALTER TABLE riesgos_g2.avisos ADD COLUMN IF NOT EXISTS envio_id TEXT;
ALTER TABLE riesgos_g2.avisos ADD COLUMN IF NOT EXISTS envio_error TEXT;
-- Texto que el DPO envió de verdad (puede editarlo); asunto y cuerpo conservan el borrador original del agente.
ALTER TABLE riesgos_g2.avisos ADD COLUMN IF NOT EXISTS asunto_enviado TEXT;
ALTER TABLE riesgos_g2.avisos ADD COLUMN IF NOT EXISTS cuerpo_enviado TEXT;
ALTER TABLE riesgos_g2.avisos DROP CONSTRAINT IF EXISTS avisos_estado_check;
ALTER TABLE riesgos_g2.avisos ADD CONSTRAINT avisos_estado_check CHECK (estado IN ('pendiente', 'aprobado', 'rechazado', 'enviado'));

GRANT USAGE ON SCHEMA riesgos_g2 TO agente_g2;
GRANT SELECT ON ALL TABLES IN SCHEMA riesgos_g2 TO agente_g2;
GRANT INSERT ON riesgos_g2.avisos TO agente_g2;
GRANT UPDATE (estado, decidido_por, decidido_en, nota, para, enviado_en, envio_id, envio_error, asunto_enviado, cuerpo_enviado) ON riesgos_g2.avisos TO agente_g2;
GRANT INSERT, UPDATE, DELETE ON riesgos_g2.evaluacion_doc, riesgos_g2.hallazgo_doc TO agente_g2;
