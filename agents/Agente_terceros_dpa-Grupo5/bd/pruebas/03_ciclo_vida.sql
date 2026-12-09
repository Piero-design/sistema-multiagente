-- Pruebas del ciclo de vida del proveedor (extensión §10), con los roles reales.
--   psql -d gestitel -f bd/pruebas/03_ciclo_vida.sql          (como superusuario: cambia de rol con SET ROLE)
-- Recorre: auditoría desfavorable → riesgo propuesto, enmiendas y subencargados; reevaluación → enmiendas sustituidas y
-- subencargado nuevo; seguimiento de una enmienda; DPO → Legal → expediente en la lista maestra con fecha de
-- reevaluación; contrato terminado → registro obsoleto; permisos de agente7 y de orchestrator_rw.
-- Cada prueba imprime OK o FALLA. Todo ocurre dentro de una transacción que se revierte.
\set ON_ERROR_STOP on
SET search_path TO demo, public;
BEGIN;

CREATE TEMP TABLE resultado (n serial, prueba text, ok boolean);
GRANT ALL ON resultado, resultado_n_seq TO PUBLIC;
CREATE FUNCTION pg_temp.debe_fallar(p_prueba text, p_sql text) RETURNS void LANGUAGE plpgsql AS $$
BEGIN
    BEGIN
        EXECUTE p_sql;
        INSERT INTO resultado (prueba, ok) VALUES (p_prueba, false);
    EXCEPTION WHEN OTHERS THEN
        INSERT INTO resultado (prueba, ok) VALUES (p_prueba || ' → ' || left(SQLERRM, 70), true);
    END;
END $$;

-- Registro de prueba como lo escribe el agente (solo los campos que usa la función). Proveedor ficticio.
CREATE FUNCTION pg_temp.registro(p_id text, p_subs jsonb, p_a3_10 text) RETURNS jsonb LANGUAGE sql AS $$
SELECT jsonb_build_object(
  '_registro', jsonb_build_object('id_registro', p_id, 'proveedor', 'prueba', 'modelo', 'prueba'),
  'tercero', jsonb_build_object('nombre', 'Proveedor de Prueba Ciclo S.A.C.', 'servicio', 'Servicio de prueba', 'rol', 'Encargado',
                                'paises_tratamiento', '["Perú"]'::jsonb, 'subencargados', p_subs),
  'contrato', jsonb_build_object('id_contrato', 'C-PRUEBA-CICLO', 'hash_documento_sha256', repeat('a', 64)),
  'nivel_riesgo_pii', 'Alto',
  'controles', (SELECT jsonb_agg(jsonb_build_object('control', c, 'estado',
                  CASE WHEN c = 'A.3.10' THEN p_a3_10 WHEN c IN ('A.2.5.8', 'A.2.5.9', 'A.3.12') THEN 'No cumple' ELSE 'Cumple' END))
                FROM unnest(ARRAY['A.2.2.2','A.2.2.3','A.2.2.4','A.2.2.5','A.2.2.6','A.2.2.7','A.2.3.2','A.2.4.2','A.2.4.3',
                  'A.2.4.4','A.2.5.2','A.2.5.3','A.2.5.4','A.2.5.5','A.2.5.6','A.2.5.7','A.2.5.8','A.2.5.9',
                  'A.3.9','A.3.10','A.3.11','A.3.12','A.3.13','A.3.15','A.3.18','A.3.24']) c),
  'puntaje_proveedor', jsonb_build_object('base', 70, 'valor', 45, 'banda', 'Riesgo alto'),
  'dictamen', 'No recomendable sin enmiendas',
  'remediacion', '[{"control":"A.2.5.8","accion":"Exigir autorización previa de subencargados","prioridad":"Alta"},
                   {"control":"A.3.12","accion":"Plazo de notificación de incidentes de 24 h","prioridad":"Alta"},
                   {"control":"A.2.2.5","accion":"Registro de actividades del encargado","prioridad":"Baja"}]'::jsonb)
$$;
SELECT id AS autor FROM auth_user WHERE username = 'agente7' \gset

-- 1. Primera auditoría (como el rol de n8n)
SET ROLE agente7;
SELECT agente7_guardar_auditoria(pg_temp.registro('T-CICLO-1',
         '[{"nombre":"Sub Uno S.A.C.","pais":"Perú","servicio":"Hosting"},{"nombre":"Sub Dos Ltd.","pais":"Chile","servicio":"Respaldo","garantias_transferencia":true}]',
         'No cumple'), NULL, :autor) AS a1 \gset
RESET ROLE;
INSERT INTO resultado (prueba, ok)
SELECT 'Dictamen desfavorable → riesgo propuesto (nivel ' || nivel || ', P ' || probabilidad || ' × I ' || impacto || ')',
       nivel = 'C' AND controles_incumplidos @> ARRAY['A.2.5.8','A.3.10','A.3.12'] AND estado = 'propuesto'
FROM g5_riesgo_propuesto WHERE assessment_id = :a1;
INSERT INTO resultado (prueba, ok)
SELECT 'Plan de remediación → 3 enmiendas con plazo por prioridad',
       count(*) = 3 AND bool_and(fecha_compromiso = (SELECT (created_at AT TIME ZONE 'America/Lima')::date FROM core_dpaassessment WHERE id = :a1)
                                 + CASE prioridad WHEN 'Alta' THEN 30 ELSE 90 END)
FROM g5_remediacion WHERE assessment_id = :a1;
INSERT INTO resultado (prueba, ok)
SELECT 'Subencargados registrados, ninguno «nuevo» en la primera evaluación', count(*) = 2 AND NOT bool_or(nuevo_en_reevaluacion)
FROM g5_subencargado s JOIN core_dpacontract c ON c.id = s.contract_id WHERE c.contract_code = 'C-PRUEBA-CICLO';

-- 2. Reevaluación un año después: cambia un subencargado y A.3.10 pasa a Cumple
UPDATE core_dpaassessment SET created_at = created_at - interval '365 days' WHERE id = :a1;
SET ROLE agente7;
SELECT agente7_guardar_auditoria(pg_temp.registro('T-CICLO-2',
         '[{"nombre":"Sub Uno S.A.C.","pais":"Perú","servicio":"Hosting"},{"nombre":"Sub Tres Inc.","pais":"Estados Unidos","servicio":"Analítica","garantias_transferencia":false}]',
         'Cumple'), NULL, :autor) AS a2 \gset
RESET ROLE;
INSERT INTO resultado (prueba, ok)
SELECT 'Reevaluación: las enmiendas abiertas anteriores quedan sustituidas', count(*) = 3 AND bool_and(estado = 'X')
FROM g5_remediacion WHERE assessment_id = :a1;
INSERT INTO resultado (prueba, ok)
SELECT 'Subencargado nuevo sin aviso garantizado (A.2.5.9) → alerta ' || coalesce(alerta, '—') || '; el retirado queda inactivo',
       alerta = 'Alta' AND NOT EXISTS (SELECT 1 FROM v_g5_subencargados WHERE subencargado = 'Sub Dos Ltd.')
FROM v_g5_subencargados WHERE subencargado = 'Sub Tres Inc.';

-- 3. Seguimiento de una enmienda (agente7 solo por la función)
SELECT id AS enm FROM g5_remediacion WHERE assessment_id = :a2 ORDER BY orden LIMIT 1 \gset
SET ROLE agente7;
INSERT INTO resultado (prueba, ok) SELECT 'Enmienda marcada como cumplida', agente7_actualizar_remediacion(:enm, 'cumplida', 'Ana', 'Adenda firmada') = 'C';
SELECT pg_temp.debe_fallar('Estado de enmienda inválido rechazado', format('SELECT agente7_actualizar_remediacion(%s, ''hecha'', ''Ana'', '''')', :enm)) \gset
SELECT pg_temp.debe_fallar('Enmienda sustituida no se puede reabrir',
       format('SELECT agente7_actualizar_remediacion((SELECT min(id) FROM g5_remediacion WHERE assessment_id = %s), ''pendiente'', ''Ana'', '''')', :a1)) \gset
SELECT pg_temp.debe_fallar('agente7 no escribe directamente en core_document',
       'INSERT INTO core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible, created_by_id) VALUES (now(), now(), false, ''X-1'', 1, ''x'', ''RE'', ''V'', ''x'', 1)') \gset

-- 4. Doble aprobación → el expediente pasa a la lista maestra
SELECT agente7_registrar_decision('T-CICLO-2', 'DPO', 'aprobar', 'Luis', 'Oficial de Datos Personales', 'Conforme') AS e1 \gset
INSERT INTO resultado (prueba, ok)
SELECT 'Con solo el DPO aún no hay documento', approved_document_id IS NULL FROM core_dpaassessment WHERE id = :a2;
SELECT agente7_registrar_decision('T-CICLO-2', 'Legal', 'aprobar', 'Ana', 'Asesoría Legal', 'Visto bueno') AS e2 \gset
RESET ROLE;
INSERT INTO resultado (prueba, ok)
SELECT 'Aprobado por Legal → ' || d.code || ' v' || d.current_version || ' (' || d.category || ')',
       d.category = 'RE' AND d.status = 'V' AND d.approved_by_id IS NOT NULL AND gc.tipo_normativo = 'REG'
       AND gc.periodo_revision_meses IS NULL AND gc.clasificacion = 'RESTRINGIDO'
FROM core_dpaassessment a JOIN core_document d ON d.id = a.approved_document_id JOIN g5_document_control gc ON gc.document_id = d.id
WHERE a.id = :a2 AND d.code = 'DIR.PS1-001-EV-C-PRUEBA-CICLO';
INSERT INTO resultado (prueba, ok)
SELECT 'Reevaluación a los 12 meses por riesgo PII alto (' || reevaluar_antes_de || ')',
       periodo_meses = 12 AND reevaluar_antes_de = (SELECT (decided_at AT TIME ZONE 'America/Lima')::date + 365 FROM core_dpaapproval
                                                    WHERE assessment_id = :a2 AND step = 'L')
FROM v_g5_reevaluaciones WHERE contrato = 'C-PRUEBA-CICLO';

-- 5. El orquestador solo anota la respuesta del G2
SET ROLE orchestrator_rw;
UPDATE g5_riesgo_propuesto SET estado = 'enviado_g2', respuesta_g2 = 'evaluado', enviado_at = now() WHERE assessment_id = :a1;
INSERT INTO resultado (prueba, ok) SELECT 'orchestrator_rw anota la respuesta del G2', estado = 'enviado_g2' FROM g5_riesgo_propuesto WHERE assessment_id = :a1;
SELECT pg_temp.debe_fallar('orchestrator_rw no puede cambiar la propuesta', 'UPDATE g5_riesgo_propuesto SET nivel = ''B''') \gset
RESET ROLE;

-- 6. Contrato terminado → su registro de evaluación queda obsoleto
UPDATE core_dpacontract SET status = 'T' WHERE contract_code = 'C-PRUEBA-CICLO';
INSERT INTO resultado (prueba, ok)
SELECT 'Contrato terminado → registro obsoleto y fuera de las reevaluaciones',
       status = 'O' AND NOT EXISTS (SELECT 1 FROM v_g5_reevaluaciones WHERE contrato = 'C-PRUEBA-CICLO')
FROM core_document WHERE code = 'DIR.PS1-001-EV-C-PRUEBA-CICLO';

SELECT CASE WHEN ok THEN 'OK   ' ELSE 'FALLA' END || ' ' || prueba AS "Ciclo de vida del proveedor" FROM resultado ORDER BY n;
SELECT count(*) FILTER (WHERE ok) || '/' || count(*) || ' pruebas correctas' AS total FROM resultado;

ROLLBACK;
