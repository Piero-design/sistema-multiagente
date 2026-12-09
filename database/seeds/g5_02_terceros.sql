-- =============================================================================
-- G5 · 02 · Terceros y contratos de encargo (DPA) 2022-2026
-- GENERADO por database/seeds/g5/generar_seeds.py a partir de datos_unsa.py: no editar a mano.
-- Datos SINTÉTICOS (responsables como cargos, sin nombres de personas; empresas y números de resolución ficticios;
-- correos en el dominio reservado .example). Fechas históricas fijas (nunca now()). Idempotente.
-- =============================================================================
\set ON_ERROR_STOP on

-- Requiere la extensión del Agente 7 (G5_BD_EXTENSION=true: agents/Agente_terceros_dpa-Grupo5/bd/agente7_terceros_dpa.sql).
SELECT to_regclass('demo.core_thirdparty') IS NOT NULL AS g5_ext \gset
\if :g5_ext
BEGIN;
INSERT INTO demo.core_thirdparty (code, name, tax_id, country, service_description, contact_email, pims_role, pii_risk_level,
       uses_ai_on_data, status, source, created_by_id)
VALUES ('TER-001', 'Nubecampus Perú S.A.C.', '20600000011', 'PE', 'Alojamiento y soporte de la plataforma de aulas virtuales', 'privacidad@ter-001.example', 'E', 'A', false, 'A', 'M', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_thirdparty (code, name, tax_id, country, service_description, contact_email, pims_role, pii_risk_level,
       uses_ai_on_data, status, source, created_by_id)
VALUES ('TER-002', 'Colabora Cloud Ltd.', NULL, 'US', 'Correo institucional y suite de colaboración en la nube', 'privacidad@ter-002.example', 'E', 'A', true, 'A', 'M', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_thirdparty (code, name, tax_id, country, service_description, contact_email, pims_role, pii_risk_level,
       uses_ai_on_data, status, source, created_by_id)
VALUES ('TER-003', 'PagoSeguro Andino S.A.', '20600000029', 'PE', 'Pasarela de pagos en línea (PayUNSA)', 'privacidad@ter-003.example', 'E', 'A', false, 'A', 'M', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_thirdparty (code, name, tax_id, country, service_description, contact_email, pims_role, pii_risk_level,
       uses_ai_on_data, status, source, created_by_id)
VALUES ('TER-004', 'Labsur Diagnóstico S.A.C.', '20600000037', 'PE', 'Análisis de laboratorio clínico para el Centro Médico', 'privacidad@ter-004.example', 'E', 'A', false, 'A', 'M', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_thirdparty (code, name, tax_id, country, service_description, contact_email, pims_role, pii_risk_level,
       uses_ai_on_data, status, source, created_by_id)
VALUES ('TER-005', 'Vigilancia Integral del Sur S.R.L.', '20600000045', 'PE', 'Videovigilancia y monitoreo de cámaras', 'privacidad@ter-005.example', 'E', 'M', false, 'A', 'M', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_thirdparty (code, name, tax_id, country, service_description, contact_email, pims_role, pii_risk_level,
       uses_ai_on_data, status, source, created_by_id)
VALUES ('TER-006', 'Andes Software Factory S.A.C.', '20600000053', 'PE', 'Mantenimiento y soporte del sistema académico', 'privacidad@ter-006.example', 'E', 'A', false, 'A', 'M', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_thirdparty (code, name, tax_id, country, service_description, contact_email, pims_role, pii_risk_level,
       uses_ai_on_data, status, source, created_by_id)
VALUES ('TER-007', 'Evalúa Perú S.A.C.', '20600000061', 'PE', 'Impresión y lectura óptica de exámenes de admisión', 'privacidad@ter-007.example', 'E', 'M', false, 'A', 'M', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_thirdparty (code, name, tax_id, country, service_description, contact_email, pims_role, pii_risk_level,
       uses_ai_on_data, status, source, created_by_id)
VALUES ('TER-008', 'Contacto Total S.A.C.', '20600000079', 'PE', 'Centro de contacto para postulantes', 'privacidad@ter-008.example', 'E', 'M', true, 'A', 'M', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_thirdparty (code, name, tax_id, country, service_description, contact_email, pims_role, pii_risk_level,
       uses_ai_on_data, status, source, created_by_id)
VALUES ('TER-009', 'Mensajes Andinos S.A.C.', '20600000087', 'PE', 'Envío de SMS y notificaciones a estudiantes', 'privacidad@ter-009.example', 'E', 'B', false, 'A', 'M', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_thirdparty (code, name, tax_id, country, service_description, contact_email, pims_role, pii_risk_level,
       uses_ai_on_data, status, source, created_by_id)
VALUES ('TER-010', 'Seguros del Pacífico Sur S.A.', '20600000095', 'PE', 'Seguro de accidentes para estudiantes', 'privacidad@ter-010.example', 'R', 'M', false, 'A', 'M', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_thirdparty (code, name, tax_id, country, service_description, contact_email, pims_role, pii_risk_level,
       uses_ai_on_data, status, source, created_by_id)
VALUES ('TER-011', 'BiblioNube Internacional Inc.', NULL, 'US', 'Biblioteca digital y bases de datos académicas', 'privacidad@ter-011.example', 'E', 'B', false, 'A', 'M', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_thirdparty (code, name, tax_id, country, service_description, contact_email, pims_role, pii_risk_level,
       uses_ai_on_data, status, source, created_by_id)
VALUES ('TER-012', 'Planilla Fácil S.A.C.', '20600000108', 'PE', 'Procesamiento de planillas y boletas electrónicas', 'privacidad@ter-012.example', 'E', 'A', false, 'A', 'M', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_thirdparty (code, name, tax_id, country, service_description, contact_email, pims_role, pii_risk_level,
       uses_ai_on_data, status, source, created_by_id)
VALUES ('TER-013', 'Courier Arequipa Express S.R.L.', '20600000116', 'PE', 'Envío de diplomas y documentos a filiales', 'privacidad@ter-013.example', 'E', 'B', false, 'A', 'M', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_thirdparty (code, name, tax_id, country, service_description, contact_email, pims_role, pii_risk_level,
       uses_ai_on_data, status, source, created_by_id)
VALUES ('TER-014', 'Respaldo Seguro Latam S.A.', NULL, 'CL', 'Copias de respaldo en la nube', 'privacidad@ter-014.example', 'E', 'A', false, 'A', 'M', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_thirdparty (code, name, tax_id, country, service_description, contact_email, pims_role, pii_risk_level,
       uses_ai_on_data, status, source, created_by_id)
VALUES ('TER-015', 'Certifica Perú S.A.C.', '20600000124', 'PE', 'Certificados y firma digital', 'privacidad@ter-015.example', 'E', 'M', false, 'A', 'M', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_thirdparty (code, name, tax_id, country, service_description, contact_email, pims_role, pii_risk_level,
       uses_ai_on_data, status, source, created_by_id)
VALUES ('TER-016', 'Mente Sana Online S.A.C.', '20600000132', 'PE', 'Teleorientación psicológica a estudiantes', 'privacidad@ter-016.example', 'E', 'A', false, 'A', 'M', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_thirdparty (code, name, tax_id, country, service_description, contact_email, pims_role, pii_risk_level,
       uses_ai_on_data, status, source, created_by_id)
VALUES ('TER-017', 'Carnetiza Perú S.A.C.', '20600000141', 'PE', 'Emisión de carnés universitarios', 'privacidad@ter-017.example', 'E', 'M', false, 'A', 'M', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_thirdparty (code, name, tax_id, country, service_description, contact_email, pims_role, pii_risk_level,
       uses_ai_on_data, status, source, created_by_id)
VALUES ('TER-018', 'EmpleaU S.A.C.', '20600000159', 'PE', 'Plataforma de bolsa de trabajo para egresados', 'privacidad@ter-018.example', 'E', 'M', false, 'A', 'M', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_thirdparty (code, name, tax_id, country, service_description, contact_email, pims_role, pii_risk_level,
       uses_ai_on_data, status, source, created_by_id)
VALUES ('TER-019', 'Asistentes Inteligentes S.A.C.', '20600000167', 'PE', 'Chatbot de orientación a postulantes con IA', 'privacidad@ter-019.example', 'E', 'M', true, 'A', 'M', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_thirdparty (code, name, tax_id, country, service_description, contact_email, pims_role, pii_risk_level,
       uses_ai_on_data, status, source, created_by_id)
VALUES ('TER-020', 'Transportes Costa Sur E.I.R.L.', '20600000175', 'PE', 'Transporte de estudiantes a prácticas (filial Mollendo)', 'privacidad@ter-020.example', 'E', 'B', false, 'A', 'M', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_thirdparty (code, name, tax_id, country, service_description, contact_email, pims_role, pii_risk_level,
       uses_ai_on_data, status, source, created_by_id)
VALUES ('TER-021', 'Integra Plagio Check LLC', NULL, 'SE', 'Servicio de detección de similitud (antiplagio) de tesis', 'privacidad@ter-021.example', 'E', 'M', true, 'A', 'M', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_thirdparty (code, name, tax_id, country, service_description, contact_email, pims_role, pii_risk_level,
       uses_ai_on_data, status, source, created_by_id)
VALUES ('TER-022', 'Registro Nacional de Identificación y Estado Civil (RENIEC)', '20295613620', 'PE', 'Validación de identidad de postulantes (convenio)', 'privacidad@ter-022.example', 'R', 'M', false, 'A', 'M', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_thirdparty (code, name, tax_id, country, service_description, contact_email, pims_role, pii_risk_level,
       uses_ai_on_data, status, source, created_by_id)
VALUES ('TER-023', 'Superintendencia Nacional de Educación Superior Universitaria (SUNEDU)', '20600044975', 'PE', 'Registro de grados y títulos (convenio)', 'privacidad@ter-023.example', 'R', 'M', false, 'A', 'M', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_thirdparty (code, name, tax_id, country, service_description, contact_email, pims_role, pii_risk_level,
       uses_ai_on_data, status, source, created_by_id)
VALUES ('TER-024', 'Seguro Social de Salud (EsSalud)', '20131257750', 'PE', 'Atención de salud del personal (convenio)', 'privacidad@ter-024.example', 'R', 'A', false, 'A', 'M', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_thirdparty (code, name, tax_id, country, service_description, contact_email, pims_role, pii_risk_level,
       uses_ai_on_data, status, source, created_by_id)
VALUES ('TER-025', 'Banco de la Nación', '20100030595', 'PE', 'Recaudación de tasas educativas', 'privacidad@ter-025.example', 'E', 'M', false, 'A', 'M', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_thirdparty (code, name, tax_id, country, service_description, contact_email, pims_role, pii_risk_level,
       uses_ai_on_data, status, source, created_by_id)
VALUES ('TER-026', 'Ministerio de Educación (MINEDU)', '20131370998', 'PE', 'Becas y reporte de estudiantes (convenio)', 'privacidad@ter-026.example', 'R', 'M', false, 'A', 'M', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2024-02-05 10:00-05', '2024-02-05 10:00-05', 'C-2024-001', t.id, 'Servicio de alojamiento de aulas virtuales 2024-2026', 'C', '2024-02-05', '2024-03-01', '2027-02-28', 60, false, false,
       '[]'::jsonb, 'pims/contratos/C-2024-001.pdf', 'V', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-001'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oti'), 'Institucional', 'M1' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2024-001'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2024-01-15 10:00-05', '2024-01-15 10:00-05', 'C-2024-002', t.id, 'Suscripción de correo y colaboración 2024-2026', 'C', '2024-01-15', '2024-02-01', '2026-11-30', 30, false, true,
       '["Estados Unidos"]'::jsonb, 'pims/contratos/C-2024-002.pdf', 'V', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-002'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oti'), 'Institucional', 'S4' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2024-002'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2026-12-01 10:00-05', '2026-12-01 10:00-05', 'C-2026-031', t.id, 'Renovación de correo y colaboración 2026-2029', 'C', NULL, '2026-12-01', '2029-11-30', 30, false, true,
       '["Estados Unidos", "Irlanda"]'::jsonb, 'pims/contratos/C-2026-031.pdf', 'B', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-002'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oti'), 'Institucional', 'S4' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2026-031'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2024-04-08 10:00-05', '2024-04-08 10:00-05', 'C-2024-003', t.id, 'Pasarela de pagos PayUNSA', 'C', '2024-04-08', '2024-05-01', '2027-04-30', 60, true, false,
       '[]'::jsonb, 'pims/contratos/C-2024-003.pdf', 'V', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-003'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.abastecimiento'), 'Institucional', 'S2' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2024-003'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2024-03-18 10:00-05', '2024-03-18 10:00-05', 'C-2024-004', t.id, 'Laboratorio clínico para el Centro Médico', 'C', '2024-03-18', '2024-04-01', '2026-03-31', 30, false, false,
       '[]'::jsonb, 'pims/contratos/C-2024-004.pdf', 'V', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-004'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.bienestar'), 'Central', 'M2' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2024-004'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2026-04-01 10:00-05', '2026-04-01 10:00-05', 'C-2026-032', t.id, 'Renovación del laboratorio clínico 2026-2028', 'C', NULL, '2026-04-01', '2028-03-31', 30, false, false,
       '[]'::jsonb, 'pims/contratos/C-2026-032.pdf', 'B', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-004'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.bienestar'), 'Central', 'M2' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2026-032'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2024-06-03 10:00-05', '2024-06-03 10:00-05', 'C-2024-005', t.id, 'Servicio de videovigilancia', 'O', '2024-06-03', '2024-07-01', '2026-12-31', 30, false, false,
       '[]'::jsonb, 'pims/contratos/C-2024-005.pdf', 'V', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-005'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.servicios'), 'Institucional', 'S1' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2024-005'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2025-01-20 10:00-05', '2025-01-20 10:00-05', 'C-2025-006', t.id, 'Mantenimiento del sistema académico 2025-2027', 'C', '2025-01-20', '2025-02-01', '2027-01-31', 60, false, false,
       '[]'::jsonb, 'pims/contratos/C-2025-006.pdf', 'V', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-006'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oti'), 'Institucional', 'S4' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2025-006'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2024-02-12 10:00-05', '2024-02-12 10:00-05', 'C-2024-007', t.id, 'Exámenes de admisión 2024', 'O', '2024-02-12', '2024-02-15', '2024-12-31', 0, false, false,
       '[]'::jsonb, 'pims/contratos/C-2024-007.pdf', 'T', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-007'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.admision'), 'Institucional', 'M1' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2024-007'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2025-01-27 10:00-05', '2025-01-27 10:00-05', 'C-2025-008', t.id, 'Exámenes de admisión 2025-2026', 'O', '2025-01-27', '2025-02-01', '2026-12-31', 30, false, false,
       '[]'::jsonb, 'pims/contratos/C-2025-008.pdf', 'V', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-007'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.admision'), 'Institucional', 'M1' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2025-008'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2025-03-03 10:00-05', '2025-03-03 10:00-05', 'C-2025-009', t.id, 'Centro de contacto de admisión', 'O', '2025-03-03', '2025-03-15', '2026-09-30', 30, false, false,
       '[]'::jsonb, 'pims/contratos/C-2025-009.pdf', 'T', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-008'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.admision'), 'Institucional', 'M1' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2025-009'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2024-05-06 10:00-05', '2024-05-06 10:00-05', 'C-2024-010', t.id, 'Envío de SMS a estudiantes', 'O', '2024-05-06', '2024-06-01', '2027-05-31', 30, true, false,
       '[]'::jsonb, 'pims/contratos/C-2024-010.pdf', 'V', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-009'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oti'), 'Institucional', 'S4' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2024-010'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2024-03-25 10:00-05', '2024-03-25 10:00-05', 'C-2024-011', t.id, 'Seguro de accidentes estudiantil 2024-2025', 'C', '2024-03-25', '2024-04-01', '2025-03-31', 30, false, false,
       '[]'::jsonb, 'pims/contratos/C-2024-011.pdf', 'T', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-010'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.bienestar'), 'Institucional', 'M2' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2024-011'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2025-03-24 10:00-05', '2025-03-24 10:00-05', 'C-2025-012', t.id, 'Seguro de accidentes estudiantil 2025-2027', 'C', '2025-03-24', '2025-04-01', '2027-03-31', 60, false, false,
       '[]'::jsonb, 'pims/contratos/C-2025-012.pdf', 'V', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-010'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.bienestar'), 'Institucional', 'M2' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2025-012'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2024-07-15 10:00-05', '2024-07-15 10:00-05', 'C-2024-013', t.id, 'Biblioteca digital 2024-2027', 'C', '2024-07-15', '2024-08-01', '2027-07-31', 90, true, true,
       '["Estados Unidos"]'::jsonb, 'pims/contratos/C-2024-013.pdf', 'V', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-011'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.academico'), 'Institucional', 'M1' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2024-013'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2023-09-11 10:00-05', '2023-09-11 10:00-05', 'C-2023-014', t.id, 'Procesamiento de planillas 2023-2026', 'C', '2023-09-11', '2023-10-01', '2026-09-30', 60, false, false,
       '[]'::jsonb, 'pims/contratos/C-2023-014.pdf', 'V', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-012'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.rrhh'), 'Institucional', 'S3' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2023-014'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2025-02-17 10:00-05', '2025-02-17 10:00-05', 'C-2025-015', t.id, 'Courier filial Camaná', 'O', '2025-02-17', '2025-03-01', '2026-02-28', 15, false, false,
       '[]'::jsonb, 'pims/contratos/C-2025-015.pdf', 'V', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-013'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.coord.camana'), 'Camaná', 'S5' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2025-015'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2024-09-09 10:00-05', '2024-09-09 10:00-05', 'C-2024-016', t.id, 'Respaldo en la nube 2024-2027', 'C', '2024-09-09', '2024-10-01', '2027-09-30', 90, true, true,
       '["Chile"]'::jsonb, 'pims/contratos/C-2024-016.pdf', 'V', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-014'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oti'), 'Institucional', 'S4' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2024-016'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2025-05-12 10:00-05', '2025-05-12 10:00-05', 'C-2025-017', t.id, 'Certificados y firma digital', 'C', '2025-05-12', '2025-06-01', '2027-01-15', 30, false, false,
       '[]'::jsonb, 'pims/contratos/C-2025-017.pdf', 'V', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-015'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.utdau'), 'Institucional', 'S5' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2025-017'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2025-04-07 10:00-05', '2025-04-07 10:00-05', 'C-2025-018', t.id, 'Teleorientación psicológica 2025-2026', 'C', '2025-04-07', '2025-04-15', '2026-10-31', 30, false, false,
       '[]'::jsonb, 'pims/contratos/C-2025-018.pdf', 'V', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-016'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.bienestar'), 'Institucional', 'M2' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2025-018'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2026-11-01 10:00-05', '2026-11-01 10:00-05', 'C-2026-033', t.id, 'Renovación de teleorientación psicológica 2026-2027', 'C', NULL, '2026-11-01', '2027-10-31', 30, false, false,
       '[]'::jsonb, 'pims/contratos/C-2026-033.pdf', 'B', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-016'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.bienestar'), 'Institucional', 'M2' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2026-033'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2024-03-04 10:00-05', '2024-03-04 10:00-05', 'C-2024-019', t.id, 'Emisión de carnés universitarios', 'O', '2024-03-04', '2024-03-15', '2027-03-14', 30, false, false,
       '[]'::jsonb, 'pims/contratos/C-2024-019.pdf', 'V', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-017'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.academico'), 'Institucional', 'M1' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2024-019'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2025-08-18 10:00-05', '2025-08-18 10:00-05', 'C-2025-020', t.id, 'Bolsa de trabajo para egresados', 'C', '2025-08-18', '2025-09-01', '2028-08-31', 60, true, false,
       '[]'::jsonb, 'pims/contratos/C-2025-020.pdf', 'V', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-018'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.academico'), 'Institucional', 'M1' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2025-020'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2026-01-19 10:00-05', '2026-01-19 10:00-05', 'C-2026-021', t.id, 'Chatbot de orientación a postulantes', 'C', '2026-01-19', '2026-02-01', '2027-01-31', 30, false, true,
       '["Estados Unidos"]'::jsonb, 'pims/contratos/C-2026-021.pdf', 'V', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-019'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.admision'), 'Institucional', 'M1' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2026-021'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2025-03-10 10:00-05', '2025-03-10 10:00-05', 'C-2025-022', t.id, 'Transporte de estudiantes filial Mollendo', 'O', '2025-03-10', '2025-03-15', '2027-12-31', 30, false, false,
       '[]'::jsonb, 'pims/contratos/C-2025-022.pdf', 'V', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-020'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.coord.mollendo'), 'Mollendo', 'M2' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2025-022'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2024-05-20 10:00-05', '2024-05-20 10:00-05', 'C-2024-023', t.id, 'Servicio antiplagio de tesis 2024-2026', 'C', '2024-05-20', '2024-06-01', '2026-05-31', 60, false, true,
       '["Suecia"]'::jsonb, 'pims/contratos/C-2024-023.pdf', 'T', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-021'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.academico'), 'Institucional', 'M3' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2024-023'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2026-05-25 10:00-05', '2026-05-25 10:00-05', 'C-2026-034', t.id, 'Servicio antiplagio de tesis 2026-2028', 'C', '2026-05-25', '2026-06-01', '2028-05-31', 60, false, true,
       '["Suecia"]'::jsonb, 'pims/contratos/C-2026-034.pdf', 'V', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-021'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.academico'), 'Institucional', 'M3' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2026-034'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2023-11-06 10:00-05', '2023-11-06 10:00-05', 'C-2023-024', t.id, 'Convenio de validación de identidad RENIEC', 'A', '2023-11-06', '2023-12-01', '2027-11-30', 90, false, false,
       '[]'::jsonb, 'pims/contratos/C-2023-024.pdf', 'V', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-022'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.admision'), 'Institucional', 'M1' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2023-024'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2024-01-22 10:00-05', '2024-01-22 10:00-05', 'C-2024-025', t.id, 'Convenio de registro de grados SUNEDU', 'A', '2024-01-22', '2024-02-01', '2028-01-31', 90, false, false,
       '[]'::jsonb, 'pims/contratos/C-2024-025.pdf', 'V', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-023'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.academico'), 'Institucional', 'M1' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2024-025'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2022-06-13 10:00-05', '2022-06-13 10:00-05', 'C-2022-026', t.id, 'Convenio de atención de salud EsSalud', 'A', '2022-06-13', '2022-07-01', '2026-06-30', 90, false, false,
       '[]'::jsonb, 'pims/contratos/C-2022-026.pdf', 'V', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-024'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.rrhh'), 'Institucional', 'S3' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2022-026'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2025-01-06 10:00-05', '2025-01-06 10:00-05', 'C-2025-027', t.id, 'Recaudación de tasas educativas', 'C', '2025-01-06', '2025-01-15', '2028-01-14', 90, true, false,
       '[]'::jsonb, 'pims/contratos/C-2025-027.pdf', 'V', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-025'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.abastecimiento'), 'Institucional', 'S2' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2025-027'
ON CONFLICT (contract_id) DO NOTHING;
INSERT INTO demo.core_dpacontract (created_at, updated_at, contract_code, third_party_id, title, contract_type, signed_date, start_date,
       end_date, notice_days, auto_renewal, international_transfer, transfer_countries, contract_file, status, created_by_id)
SELECT '2024-08-05 10:00-05', '2024-08-05 10:00-05', 'C-2024-028', t.id, 'Convenio de becas y reporte de estudiantes', 'A', '2024-08-05', '2024-08-15', '2027-08-14', 90, false, false,
       '[]'::jsonb, 'pims/contratos/C-2024-028.pdf', 'V', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_thirdparty t WHERE t.code = 'TER-026'
ON CONFLICT (contract_code) DO NOTHING;
INSERT INTO demo.g5_contract_control (contract_id, responsable_id, sede, proceso_codigo)
SELECT c.id, (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'), 'Institucional', 'E5' FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2024-028'
ON CONFLICT (contract_id) DO NOTHING;

INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT '2024-02-20 11:00-05', '2024-02-20 11:00-05', 'G5-2024-0001', c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       'A', 71.59, 72, 'M', 'C', '{"A.2.2": 60, "A.2.3": 100, "A.2.4": 80, "A.2.5": 75, "A.3": 71}'::jsonb, '[]'::jsonb,
       'Evaluación sintética G5-2024-0001 del contrato C-2024-001 (datos de demostración del Grupo 5).', true, 'D', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2024-001'
ON CONFLICT (assessment_code) DO NOTHING;
INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES ('A.2.2.2', true, 3, 'P', 'M', 'N'),
       ('A.2.2.3', true, 3, 'P', 'M', 'N'),
       ('A.2.2.4', false, 1, 'C', NULL, 'N'),
       ('A.2.2.5', false, 1, 'P', 'M', 'N'),
       ('A.2.2.6', false, 1, 'P', 'M', 'N'),
       ('A.2.2.7', false, 1, 'C', NULL, 'N'),
       ('A.2.3.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.2', false, 1, 'P', 'M', 'N'),
       ('A.2.4.3', true, 3, 'C', NULL, 'N'),
       ('A.2.4.4', false, 1, 'P', 'M', 'N'),
       ('A.2.5.2', false, 1, 'P', 'M', 'N'),
       ('A.2.5.3', true, 3, 'C', NULL, 'N'),
       ('A.2.5.4', false, 1, 'P', 'M', 'N'),
       ('A.2.5.5', false, 1, 'C', NULL, 'N'),
       ('A.2.5.6', false, 1, 'C', NULL, 'N'),
       ('A.2.5.7', true, 3, 'C', NULL, 'N'),
       ('A.2.5.8', true, 3, 'P', 'M', 'N'),
       ('A.2.5.9', true, 3, 'P', 'M', 'N'),
       ('A.3.9', false, 1, 'C', NULL, 'N'),
       ('A.3.10', true, 3, 'P', 'M', 'N'),
       ('A.3.11', false, 1, 'P', 'M', 'N'),
       ('A.3.12', true, 3, 'C', NULL, 'N'),
       ('A.3.13', false, 1, 'P', 'M', 'N'),
       ('A.3.15', false, 1, 'P', 'M', 'N'),
       ('A.3.18', false, 1, 'P', 'M', 'N'),
       ('A.3.24', false, 1, 'C', NULL, 'N')) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = 'G5-2024-0001'
ON CONFLICT (assessment_id, control_code) DO NOTHING;
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'D', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'Oficial de Datos Personales (DPO)', 'Oficial de Datos Personales (DPO)', 'Conforme con el expediente y el plan de remediación.', '2024-02-22 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2024-0001'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'D');
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'L', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oaj'), 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Conforme con el expediente y el plan de remediación.', '2024-02-26 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2024-0001'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'L');

INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT '2024-01-25 11:00-05', '2024-01-25 11:00-05', 'G5-2024-0002', c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       'A', 73.3, 73, 'M', 'C', '{"A.2.2": 75, "A.2.3": 50, "A.2.4": 60, "A.2.5": 88, "A.3": 60}'::jsonb, '[]'::jsonb,
       'Evaluación sintética G5-2024-0002 del contrato C-2024-002 (datos de demostración del Grupo 5).', true, 'D', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2024-002'
ON CONFLICT (assessment_code) DO NOTHING;
INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES ('A.2.2.2', true, 3, 'C', NULL, 'N'),
       ('A.2.2.3', true, 3, 'P', 'M', 'N'),
       ('A.2.2.4', false, 1, 'P', 'M', 'N'),
       ('A.2.2.5', false, 1, 'C', NULL, 'N'),
       ('A.2.2.6', false, 1, 'P', 'M', 'N'),
       ('A.2.2.7', false, 1, 'C', NULL, 'N'),
       ('A.2.3.2', false, 1, 'P', 'M', 'N'),
       ('A.2.4.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.3', true, 3, 'P', 'M', 'N'),
       ('A.2.4.4', false, 1, 'P', 'M', 'N'),
       ('A.2.5.2', false, 1, 'C', NULL, 'N'),
       ('A.2.5.3', true, 3, 'P', 'M', 'N'),
       ('A.2.5.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.5', false, 1, 'P', 'M', 'N'),
       ('A.2.5.6', false, 1, 'C', NULL, 'N'),
       ('A.2.5.7', true, 3, 'C', NULL, 'N'),
       ('A.2.5.8', true, 3, 'C', NULL, 'N'),
       ('A.2.5.9', true, 3, 'C', NULL, 'N'),
       ('A.3.9', false, 1, 'P', 'M', 'N'),
       ('A.3.10', true, 3, 'P', 'M', 'N'),
       ('A.3.11', false, 1, 'C', NULL, 'N'),
       ('A.3.12', true, 3, 'P', 'M', 'N'),
       ('A.3.13', false, 1, 'S', 'M', 'N'),
       ('A.3.15', false, 1, 'P', 'M', 'N'),
       ('A.3.18', false, 1, 'C', NULL, 'N'),
       ('A.3.24', false, 1, 'C', NULL, 'N')) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = 'G5-2024-0002'
ON CONFLICT (assessment_id, control_code) DO NOTHING;
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'D', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'Oficial de Datos Personales (DPO)', 'Oficial de Datos Personales (DPO)', 'Conforme con el expediente y el plan de remediación.', '2024-01-27 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2024-0002'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'D');
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'L', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oaj'), 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Conforme con el expediente y el plan de remediación.', '2024-01-31 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2024-0002'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'L');

INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT '2024-04-15 11:00-05', '2024-04-15 11:00-05', 'G5-2024-0003', c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       'A', 67.05, 67, 'M', 'C', '{"A.2.2": 68, "A.2.3": 100, "A.2.4": 70, "A.2.5": 52, "A.3": 83}'::jsonb, '[]'::jsonb,
       'Evaluación sintética G5-2024-0003 del contrato C-2024-003 (datos de demostración del Grupo 5).', true, 'D', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2024-003'
ON CONFLICT (assessment_code) DO NOTHING;
INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES ('A.2.2.2', true, 3, 'P', 'M', 'N'),
       ('A.2.2.3', true, 3, 'C', NULL, 'N'),
       ('A.2.2.4', false, 1, 'P', 'M', 'N'),
       ('A.2.2.5', false, 1, 'C', NULL, 'N'),
       ('A.2.2.6', false, 1, 'S', 'M', 'N'),
       ('A.2.2.7', false, 1, 'P', 'M', 'N'),
       ('A.2.3.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.3', true, 3, 'P', 'M', 'N'),
       ('A.2.4.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.2', false, 1, 'P', 'M', 'N'),
       ('A.2.5.3', true, 3, 'P', 'M', 'N'),
       ('A.2.5.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.5', false, 1, 'S', 'M', 'N'),
       ('A.2.5.6', false, 1, 'P', 'M', 'N'),
       ('A.2.5.7', true, 3, 'P', 'M', 'N'),
       ('A.2.5.8', true, 3, 'P', 'M', 'N'),
       ('A.2.5.9', true, 3, 'P', 'M', 'N'),
       ('A.3.9', false, 1, 'P', 'M', 'N'),
       ('A.3.10', true, 3, 'P', 'M', 'N'),
       ('A.3.11', false, 1, 'C', NULL, 'N'),
       ('A.3.12', true, 3, 'C', NULL, 'N'),
       ('A.3.13', false, 1, 'C', NULL, 'N'),
       ('A.3.15', false, 1, 'C', NULL, 'N'),
       ('A.3.18', false, 1, 'C', NULL, 'N'),
       ('A.3.24', false, 1, 'C', NULL, 'N')) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = 'G5-2024-0003'
ON CONFLICT (assessment_id, control_code) DO NOTHING;
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'D', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'Oficial de Datos Personales (DPO)', 'Oficial de Datos Personales (DPO)', 'Conforme con el expediente y el plan de remediación.', '2024-04-17 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2024-0003'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'D');
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'L', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oaj'), 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Conforme con el expediente y el plan de remediación.', '2024-04-21 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2024-0003'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'L');

INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT '2024-03-22 11:00-05', '2024-03-22 11:00-05', 'G5-2024-0004', c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       'A', 69.89, 70, 'M', 'C', '{"A.2.2": 70, "A.2.3": 25, "A.2.4": 70, "A.2.5": 69, "A.3": 75}'::jsonb, '[]'::jsonb,
       'Evaluación sintética G5-2024-0004 del contrato C-2024-004 (datos de demostración del Grupo 5).', true, 'D', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2024-004'
ON CONFLICT (assessment_code) DO NOTHING;
INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES ('A.2.2.2', true, 3, 'C', NULL, 'N'),
       ('A.2.2.3', true, 3, 'P', 'M', 'N'),
       ('A.2.2.4', false, 1, 'P', 'M', 'N'),
       ('A.2.2.5', false, 1, 'C', NULL, 'N'),
       ('A.2.2.6', false, 1, 'P', 'M', 'N'),
       ('A.2.2.7', false, 1, 'P', 'M', 'N'),
       ('A.2.3.2', false, 1, 'S', 'M', 'N'),
       ('A.2.4.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.3', true, 3, 'P', 'M', 'N'),
       ('A.2.4.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.2', false, 1, 'C', NULL, 'N'),
       ('A.2.5.3', true, 3, 'P', 'M', 'N'),
       ('A.2.5.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.5', false, 1, 'P', 'M', 'N'),
       ('A.2.5.6', false, 1, 'C', NULL, 'N'),
       ('A.2.5.7', true, 3, 'C', NULL, 'N'),
       ('A.2.5.8', true, 3, 'P', 'M', 'N'),
       ('A.2.5.9', true, 3, 'P', 'M', 'N'),
       ('A.3.9', false, 1, 'C', NULL, 'N'),
       ('A.3.10', true, 3, 'P', 'M', 'N'),
       ('A.3.11', false, 1, 'P', 'M', 'N'),
       ('A.3.12', true, 3, 'C', NULL, 'N'),
       ('A.3.13', false, 1, 'C', NULL, 'N'),
       ('A.3.15', false, 1, 'P', 'M', 'N'),
       ('A.3.18', false, 1, 'P', 'M', 'N'),
       ('A.3.24', false, 1, 'C', NULL, 'N')) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = 'G5-2024-0004'
ON CONFLICT (assessment_id, control_code) DO NOTHING;
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'D', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'Oficial de Datos Personales (DPO)', 'Oficial de Datos Personales (DPO)', 'Conforme con el expediente y el plan de remediación.', '2024-03-24 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2024-0004'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'D');
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'L', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oaj'), 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Conforme con el expediente y el plan de remediación.', '2024-03-28 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2024-0004'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'L');

INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT '2024-06-10 11:00-05', '2024-06-10 11:00-05', 'G5-2024-0005', c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       'M', 45.45, 25, 'A', 'N', '{"A.2.2": 25, "A.2.3": 100, "A.2.4": 30, "A.2.5": 47, "A.3": 62}'::jsonb, '[{"nivel": "Alta", "control": "A.2.2.3", "descripcion": "Control crítico A.2.2.3 sin cláusula que lo cumpla"}, {"nivel": "Alta", "control": "A.2.4.3", "descripcion": "Control crítico A.2.4.3 sin cláusula que lo cumpla"}, {"nivel": "Alta", "control": "A.2.5.3", "descripcion": "Control crítico A.2.5.3 sin cláusula que lo cumpla"}, {"nivel": "Alta", "control": "A.2.5.8", "descripcion": "Control crítico A.2.5.8 sin cláusula que lo cumpla"}]'::jsonb,
       'Evaluación sintética G5-2024-0005 del contrato C-2024-005 (datos de demostración del Grupo 5).', true, 'D', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2024-005'
ON CONFLICT (assessment_code) DO NOTHING;
INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES ('A.2.2.2', true, 3, 'P', 'B', 'N'),
       ('A.2.2.3', true, 3, 'N', 'A', 'N'),
       ('A.2.2.4', false, 1, 'N', 'A', 'N'),
       ('A.2.2.5', false, 1, 'P', 'B', 'N'),
       ('A.2.2.6', false, 1, 'P', 'B', 'N'),
       ('A.2.2.7', false, 1, 'N', 'A', 'N'),
       ('A.2.3.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.3', true, 3, 'N', 'A', 'N'),
       ('A.2.4.4', false, 1, 'P', 'B', 'N'),
       ('A.2.5.2', false, 1, 'N', 'A', 'N'),
       ('A.2.5.3', true, 3, 'N', 'A', 'N'),
       ('A.2.5.4', false, 1, 'N', 'A', 'N'),
       ('A.2.5.5', false, 1, 'P', 'B', 'N'),
       ('A.2.5.6', false, 1, 'C', NULL, 'N'),
       ('A.2.5.7', true, 3, 'C', NULL, 'N'),
       ('A.2.5.8', true, 3, 'N', 'A', 'N'),
       ('A.2.5.9', true, 3, 'C', NULL, 'N'),
       ('A.3.9', false, 1, 'C', NULL, 'N'),
       ('A.3.10', true, 3, 'N', 'A', 'N'),
       ('A.3.11', false, 1, 'C', NULL, 'N'),
       ('A.3.12', true, 3, 'C', NULL, 'N'),
       ('A.3.13', false, 1, 'P', 'B', 'N'),
       ('A.3.15', false, 1, 'C', NULL, 'N'),
       ('A.3.18', false, 1, 'C', NULL, 'N'),
       ('A.3.24', false, 1, 'N', 'A', 'N')) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = 'G5-2024-0005'
ON CONFLICT (assessment_id, control_code) DO NOTHING;
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'D', 'R', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'Oficial de Datos Personales (DPO)', 'Oficial de Datos Personales (DPO)', 'Rechazado: faltan cláusulas críticas (A.3.10, A.3.12). Solicitar enmienda al proveedor.', '2024-06-14 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2024-0005'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'D');

INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT '2024-02-13 11:00-05', '2024-02-13 11:00-05', 'G5-2024-0006', c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       'M', 76.14, 76, 'M', 'C', '{"A.2.2": 80, "A.2.3": 50, "A.2.4": 100, "A.2.5": 66, "A.3": 79}'::jsonb, '[]'::jsonb,
       'Evaluación sintética G5-2024-0006 del contrato C-2024-007 (datos de demostración del Grupo 5).', true, 'D', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2024-007'
ON CONFLICT (assessment_code) DO NOTHING;
INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES ('A.2.2.2', true, 3, 'P', 'B', 'N'),
       ('A.2.2.3', true, 3, 'C', NULL, 'N'),
       ('A.2.2.4', false, 1, 'P', 'B', 'N'),
       ('A.2.2.5', false, 1, 'C', NULL, 'N'),
       ('A.2.2.6', false, 1, 'C', NULL, 'N'),
       ('A.2.2.7', false, 1, 'C', NULL, 'N'),
       ('A.2.3.2', false, 1, 'P', 'B', 'N'),
       ('A.2.4.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.3', true, 3, 'C', NULL, 'N'),
       ('A.2.4.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.2', false, 1, 'P', 'B', 'N'),
       ('A.2.5.3', true, 3, 'P', 'B', 'N'),
       ('A.2.5.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.5', false, 1, 'P', 'B', 'N'),
       ('A.2.5.6', false, 1, 'C', NULL, 'N'),
       ('A.2.5.7', true, 3, 'P', 'B', 'N'),
       ('A.2.5.8', true, 3, 'C', NULL, 'N'),
       ('A.2.5.9', true, 3, 'P', 'B', 'N'),
       ('A.3.9', false, 1, 'C', NULL, 'N'),
       ('A.3.10', true, 3, 'C', NULL, 'N'),
       ('A.3.11', false, 1, 'C', NULL, 'N'),
       ('A.3.12', true, 3, 'P', 'B', 'N'),
       ('A.3.13', false, 1, 'N', 'A', 'N'),
       ('A.3.15', false, 1, 'C', NULL, 'N'),
       ('A.3.18', false, 1, 'C', NULL, 'N'),
       ('A.3.24', false, 1, 'C', NULL, 'N')) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = 'G5-2024-0006'
ON CONFLICT (assessment_id, control_code) DO NOTHING;
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'D', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'Oficial de Datos Personales (DPO)', 'Oficial de Datos Personales (DPO)', 'Conforme con el expediente y el plan de remediación.', '2024-02-15 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2024-0006'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'D');
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'L', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oaj'), 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Conforme con el expediente y el plan de remediación.', '2024-02-19 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2024-0006'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'L');

INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT '2024-05-13 11:00-05', '2024-05-13 11:00-05', 'G5-2024-0007', c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       'B', 53.98, 54, 'M', 'C', '{"A.2.2": 60, "A.2.3": 100, "A.2.4": 50, "A.2.5": 62, "A.3": 35}'::jsonb, '[]'::jsonb,
       'Evaluación sintética G5-2024-0007 del contrato C-2024-010 (datos de demostración del Grupo 5).', true, 'D', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2024-010'
ON CONFLICT (assessment_code) DO NOTHING;
INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES ('A.2.2.2', true, 3, 'P', 'B', 'N'),
       ('A.2.2.3', true, 3, 'P', 'B', 'N'),
       ('A.2.2.4', false, 1, 'C', NULL, 'N'),
       ('A.2.2.5', false, 1, 'P', 'B', 'N'),
       ('A.2.2.6', false, 1, 'C', NULL, 'N'),
       ('A.2.2.7', false, 1, 'P', 'B', 'N'),
       ('A.2.3.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.2', false, 1, 'N', 'M', 'N'),
       ('A.2.4.3', true, 3, 'P', 'B', 'N'),
       ('A.2.4.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.2', false, 1, 'P', 'B', 'N'),
       ('A.2.5.3', true, 3, 'P', 'B', 'N'),
       ('A.2.5.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.5', false, 1, 'C', NULL, 'N'),
       ('A.2.5.6', false, 1, 'N', 'M', 'N'),
       ('A.2.5.7', true, 3, 'C', NULL, 'N'),
       ('A.2.5.8', true, 3, 'P', 'B', 'N'),
       ('A.2.5.9', true, 3, 'P', 'B', 'N'),
       ('A.3.9', false, 1, 'N', 'M', 'N'),
       ('A.3.10', true, 3, 'P', 'B', 'N'),
       ('A.3.11', false, 1, 'N', 'M', 'N'),
       ('A.3.12', true, 3, 'P', 'B', 'N'),
       ('A.3.13', false, 1, 'C', NULL, 'N'),
       ('A.3.15', false, 1, 'S', 'B', 'N'),
       ('A.3.18', false, 1, 'N', 'M', 'N'),
       ('A.3.24', false, 1, 'N', 'M', 'N')) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = 'G5-2024-0007'
ON CONFLICT (assessment_id, control_code) DO NOTHING;
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'D', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'Oficial de Datos Personales (DPO)', 'Oficial de Datos Personales (DPO)', 'Conforme con el expediente y el plan de remediación.', '2024-05-15 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2024-0007'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'D');
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'L', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oaj'), 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Conforme con el expediente y el plan de remediación.', '2024-05-19 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2024-0007'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'L');

INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT '2024-03-27 11:00-05', '2024-03-27 11:00-05', 'G5-2024-0008', c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       'M', 71.59, 72, 'M', 'C', '{"A.2.2": 60, "A.2.3": 25, "A.2.4": 90, "A.2.5": 78, "A.3": 69}'::jsonb, '[]'::jsonb,
       'Evaluación sintética G5-2024-0008 del contrato C-2024-011 (datos de demostración del Grupo 5).', true, 'D', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2024-011'
ON CONFLICT (assessment_code) DO NOTHING;
INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES ('A.2.2.2', true, 3, 'C', NULL, 'N'),
       ('A.2.2.3', true, 3, 'P', 'B', 'N'),
       ('A.2.2.4', false, 1, 'N', 'A', 'N'),
       ('A.2.2.5', false, 1, 'P', 'B', 'N'),
       ('A.2.2.6', false, 1, 'N', 'A', 'N'),
       ('A.2.2.7', false, 1, 'C', NULL, 'N'),
       ('A.2.3.2', false, 1, 'S', 'B', 'N'),
       ('A.2.4.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.3', true, 3, 'C', NULL, 'N'),
       ('A.2.4.4', false, 1, 'P', 'B', 'N'),
       ('A.2.5.2', false, 1, 'C', NULL, 'N'),
       ('A.2.5.3', true, 3, 'C', NULL, 'N'),
       ('A.2.5.4', false, 1, 'N', 'A', 'N'),
       ('A.2.5.5', false, 1, 'N', 'A', 'N'),
       ('A.2.5.6', false, 1, 'C', NULL, 'N'),
       ('A.2.5.7', true, 3, 'C', NULL, 'N'),
       ('A.2.5.8', true, 3, 'C', NULL, 'N'),
       ('A.2.5.9', true, 3, 'P', 'B', 'N'),
       ('A.3.9', false, 1, 'C', NULL, 'N'),
       ('A.3.10', true, 3, 'P', 'B', 'N'),
       ('A.3.11', false, 1, 'C', NULL, 'N'),
       ('A.3.12', true, 3, 'P', 'B', 'N'),
       ('A.3.13', false, 1, 'C', NULL, 'N'),
       ('A.3.15', false, 1, 'S', 'B', 'N'),
       ('A.3.18', false, 1, 'C', NULL, 'N'),
       ('A.3.24', false, 1, 'C', NULL, 'N')) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = 'G5-2024-0008'
ON CONFLICT (assessment_id, control_code) DO NOTHING;
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'D', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'Oficial de Datos Personales (DPO)', 'Oficial de Datos Personales (DPO)', 'Conforme con el expediente y el plan de remediación.', '2024-03-29 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2024-0008'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'D');
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'L', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oaj'), 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Conforme con el expediente y el plan de remediación.', '2024-04-02 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2024-0008'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'L');

INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT '2024-07-22 11:00-05', '2024-07-22 11:00-05', 'G5-2024-0009', c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       'B', 71.59, 72, 'M', 'C', '{"A.2.2": 85, "A.2.3": 100, "A.2.4": 60, "A.2.5": 62, "A.3": 75}'::jsonb, '[]'::jsonb,
       'Evaluación sintética G5-2024-0009 del contrato C-2024-013 (datos de demostración del Grupo 5).', true, 'D', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2024-013'
ON CONFLICT (assessment_code) DO NOTHING;
INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES ('A.2.2.2', true, 3, 'C', NULL, 'N'),
       ('A.2.2.3', true, 3, 'C', NULL, 'N'),
       ('A.2.2.4', false, 1, 'N', 'M', 'N'),
       ('A.2.2.5', false, 1, 'C', NULL, 'N'),
       ('A.2.2.6', false, 1, 'C', NULL, 'N'),
       ('A.2.2.7', false, 1, 'P', 'B', 'N'),
       ('A.2.3.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.2', false, 1, 'P', 'B', 'N'),
       ('A.2.4.3', true, 3, 'P', 'B', 'N'),
       ('A.2.4.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.2', false, 1, 'S', 'B', 'N'),
       ('A.2.5.3', true, 3, 'C', NULL, 'N'),
       ('A.2.5.4', false, 1, 'P', 'B', 'N'),
       ('A.2.5.5', false, 1, 'N', 'M', 'N'),
       ('A.2.5.6', false, 1, 'S', 'B', 'N'),
       ('A.2.5.7', true, 3, 'P', 'B', 'N'),
       ('A.2.5.8', true, 3, 'P', 'B', 'N'),
       ('A.2.5.9', true, 3, 'C', NULL, 'N'),
       ('A.3.9', false, 1, 'N', 'M', 'N'),
       ('A.3.10', true, 3, 'C', NULL, 'N'),
       ('A.3.11', false, 1, 'P', 'B', 'N'),
       ('A.3.12', true, 3, 'C', NULL, 'N'),
       ('A.3.13', false, 1, 'C', NULL, 'N'),
       ('A.3.15', false, 1, 'N', 'M', 'N'),
       ('A.3.18', false, 1, 'C', NULL, 'N'),
       ('A.3.24', false, 1, 'P', 'B', 'N')) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = 'G5-2024-0009'
ON CONFLICT (assessment_id, control_code) DO NOTHING;
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'D', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'Oficial de Datos Personales (DPO)', 'Oficial de Datos Personales (DPO)', 'Conforme con el expediente y el plan de remediación.', '2024-07-24 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2024-0009'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'D');
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'L', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oaj'), 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Conforme con el expediente y el plan de remediación.', '2024-07-28 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2024-0009'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'L');

INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT '2024-09-16 11:00-05', '2024-09-16 11:00-05', 'G5-2024-0010', c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       'A', 82.39, 82, 'B', 'R', '{"A.2.2": 70, "A.2.3": 100, "A.2.4": 60, "A.2.5": 94, "A.3": 85}'::jsonb, '[]'::jsonb,
       'Evaluación sintética G5-2024-0010 del contrato C-2024-016 (datos de demostración del Grupo 5).', true, 'D', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2024-016'
ON CONFLICT (assessment_code) DO NOTHING;
INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES ('A.2.2.2', true, 3, 'C', NULL, 'N'),
       ('A.2.2.3', true, 3, 'P', 'M', 'N'),
       ('A.2.2.4', false, 1, 'P', 'M', 'N'),
       ('A.2.2.5', false, 1, 'P', 'M', 'N'),
       ('A.2.2.6', false, 1, 'C', NULL, 'N'),
       ('A.2.2.7', false, 1, 'P', 'M', 'N'),
       ('A.2.3.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.2', false, 1, 'P', 'M', 'N'),
       ('A.2.4.3', true, 3, 'P', 'M', 'N'),
       ('A.2.4.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.2', false, 1, 'C', NULL, 'N'),
       ('A.2.5.3', true, 3, 'C', NULL, 'N'),
       ('A.2.5.4', false, 1, 'P', 'M', 'N'),
       ('A.2.5.5', false, 1, 'C', NULL, 'N'),
       ('A.2.5.6', false, 1, 'P', 'M', 'N'),
       ('A.2.5.7', true, 3, 'C', NULL, 'N'),
       ('A.2.5.8', true, 3, 'C', NULL, 'N'),
       ('A.2.5.9', true, 3, 'C', NULL, 'N'),
       ('A.3.9', false, 1, 'C', NULL, 'N'),
       ('A.3.10', true, 3, 'C', NULL, 'N'),
       ('A.3.11', false, 1, 'C', NULL, 'N'),
       ('A.3.12', true, 3, 'C', NULL, 'N'),
       ('A.3.13', false, 1, 'P', 'M', 'N'),
       ('A.3.15', false, 1, 'S', 'M', 'N'),
       ('A.3.18', false, 1, 'C', NULL, 'N'),
       ('A.3.24', false, 1, 'P', 'M', 'N')) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = 'G5-2024-0010'
ON CONFLICT (assessment_id, control_code) DO NOTHING;
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'D', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'Oficial de Datos Personales (DPO)', 'Oficial de Datos Personales (DPO)', 'Conforme con el expediente y el plan de remediación.', '2024-09-18 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2024-0010'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'D');
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'L', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oaj'), 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Conforme con el expediente y el plan de remediación.', '2024-09-22 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2024-0010'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'L');

INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT '2024-03-08 11:00-05', '2024-03-08 11:00-05', 'G5-2024-0011', c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       'M', 74.43, 74, 'M', 'C', '{"A.2.2": 60, "A.2.3": 0, "A.2.4": 50, "A.2.5": 84, "A.3": 90}'::jsonb, '[]'::jsonb,
       'Evaluación sintética G5-2024-0011 del contrato C-2024-019 (datos de demostración del Grupo 5).', true, 'D', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2024-019'
ON CONFLICT (assessment_code) DO NOTHING;
INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES ('A.2.2.2', true, 3, 'P', 'B', 'N'),
       ('A.2.2.3', true, 3, 'P', 'B', 'N'),
       ('A.2.2.4', false, 1, 'P', 'B', 'N'),
       ('A.2.2.5', false, 1, 'C', NULL, 'N'),
       ('A.2.2.6', false, 1, 'C', NULL, 'N'),
       ('A.2.2.7', false, 1, 'P', 'B', 'N'),
       ('A.2.3.2', false, 1, 'N', 'A', 'N'),
       ('A.2.4.2', false, 1, 'N', 'A', 'N'),
       ('A.2.4.3', true, 3, 'P', 'B', 'N'),
       ('A.2.4.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.2', false, 1, 'C', NULL, 'N'),
       ('A.2.5.3', true, 3, 'C', NULL, 'N'),
       ('A.2.5.4', false, 1, 'N', 'A', 'N'),
       ('A.2.5.5', false, 1, 'C', NULL, 'N'),
       ('A.2.5.6', false, 1, 'C', NULL, 'N'),
       ('A.2.5.7', true, 3, 'P', 'B', 'N'),
       ('A.2.5.8', true, 3, 'C', NULL, 'N'),
       ('A.2.5.9', true, 3, 'C', NULL, 'N'),
       ('A.3.9', false, 1, 'C', NULL, 'N'),
       ('A.3.10', true, 3, 'C', NULL, 'N'),
       ('A.3.11', false, 1, 'C', NULL, 'N'),
       ('A.3.12', true, 3, 'C', NULL, 'N'),
       ('A.3.13', false, 1, 'C', NULL, 'N'),
       ('A.3.15', false, 1, 'C', NULL, 'N'),
       ('A.3.18', false, 1, 'S', 'B', 'N'),
       ('A.3.24', false, 1, 'P', 'B', 'N')) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = 'G5-2024-0011'
ON CONFLICT (assessment_id, control_code) DO NOTHING;
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'D', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'Oficial de Datos Personales (DPO)', 'Oficial de Datos Personales (DPO)', 'Conforme con el expediente y el plan de remediación.', '2024-03-10 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2024-0011'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'D');
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'L', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oaj'), 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Conforme con el expediente y el plan de remediación.', '2024-03-14 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2024-0011'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'L');

INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT '2024-05-27 11:00-05', '2024-05-27 11:00-05', 'G5-2024-0012', c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       'M', 68.18, 68, 'M', 'C', '{"A.2.2": 92, "A.2.3": 50, "A.2.4": 40, "A.2.5": 72, "A.3": 56}'::jsonb, '[]'::jsonb,
       'Evaluación sintética G5-2024-0012 del contrato C-2024-023 (datos de demostración del Grupo 5).', true, 'D', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2024-023'
ON CONFLICT (assessment_code) DO NOTHING;
INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES ('A.2.2.2', true, 3, 'C', NULL, 'N'),
       ('A.2.2.3', true, 3, 'C', NULL, 'N'),
       ('A.2.2.4', false, 1, 'C', NULL, 'N'),
       ('A.2.2.5', false, 1, 'S', 'B', 'N'),
       ('A.2.2.6', false, 1, 'C', NULL, 'N'),
       ('A.2.2.7', false, 1, 'C', NULL, 'N'),
       ('A.2.3.2', false, 1, 'P', 'B', 'N'),
       ('A.2.4.2', false, 1, 'N', 'A', 'N'),
       ('A.2.4.3', true, 3, 'P', 'B', 'N'),
       ('A.2.4.4', false, 1, 'P', 'B', 'N'),
       ('A.2.5.2', false, 1, 'S', 'B', 'N'),
       ('A.2.5.3', true, 3, 'C', NULL, 'N'),
       ('A.2.5.4', false, 1, 'P', 'B', 'N'),
       ('A.2.5.5', false, 1, 'S', 'B', 'N'),
       ('A.2.5.6', false, 1, 'N', 'A', 'N'),
       ('A.2.5.7', true, 3, 'P', 'B', 'N'),
       ('A.2.5.8', true, 3, 'C', NULL, 'N'),
       ('A.2.5.9', true, 3, 'C', NULL, 'N'),
       ('A.3.9', false, 1, 'C', NULL, 'N'),
       ('A.3.10', true, 3, 'P', 'B', 'N'),
       ('A.3.11', false, 1, 'C', NULL, 'N'),
       ('A.3.12', true, 3, 'P', 'B', 'N'),
       ('A.3.13', false, 1, 'N', 'A', 'N'),
       ('A.3.15', false, 1, 'S', 'B', 'N'),
       ('A.3.18', false, 1, 'P', 'B', 'N'),
       ('A.3.24', false, 1, 'C', NULL, 'N')) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = 'G5-2024-0012'
ON CONFLICT (assessment_id, control_code) DO NOTHING;
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'D', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'Oficial de Datos Personales (DPO)', 'Oficial de Datos Personales (DPO)', 'Conforme con el expediente y el plan de remediación.', '2024-05-29 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2024-0012'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'D');
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'L', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oaj'), 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Conforme con el expediente y el plan de remediación.', '2024-06-02 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2024-0012'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'L');

INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT '2025-01-24 11:00-05', '2025-01-24 11:00-05', 'G5-2025-0001', c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       'A', 81.25, 81, 'B', 'R', '{"A.2.2": 88, "A.2.3": 100, "A.2.4": 90, "A.2.5": 69, "A.3": 88}'::jsonb, '[]'::jsonb,
       'Evaluación sintética G5-2025-0001 del contrato C-2025-006 (datos de demostración del Grupo 5).', true, 'D', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2025-006'
ON CONFLICT (assessment_code) DO NOTHING;
INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES ('A.2.2.2', true, 3, 'C', NULL, 'N'),
       ('A.2.2.3', true, 3, 'C', NULL, 'N'),
       ('A.2.2.4', false, 1, 'P', 'M', 'N'),
       ('A.2.2.5', false, 1, 'S', 'M', 'N'),
       ('A.2.2.6', false, 1, 'C', NULL, 'N'),
       ('A.2.2.7', false, 1, 'C', NULL, 'N'),
       ('A.2.3.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.2', false, 1, 'P', 'M', 'N'),
       ('A.2.4.3', true, 3, 'C', NULL, 'N'),
       ('A.2.4.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.2', false, 1, 'C', NULL, 'N'),
       ('A.2.5.3', true, 3, 'P', 'M', 'N'),
       ('A.2.5.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.5', false, 1, 'C', NULL, 'N'),
       ('A.2.5.6', false, 1, 'P', 'M', 'N'),
       ('A.2.5.7', true, 3, 'P', 'M', 'N'),
       ('A.2.5.8', true, 3, 'C', NULL, 'N'),
       ('A.2.5.9', true, 3, 'P', 'M', 'N'),
       ('A.3.9', false, 1, 'P', 'M', 'N'),
       ('A.3.10', true, 3, 'C', NULL, 'N'),
       ('A.3.11', false, 1, 'P', 'M', 'N'),
       ('A.3.12', true, 3, 'C', NULL, 'N'),
       ('A.3.13', false, 1, 'C', NULL, 'N'),
       ('A.3.15', false, 1, 'P', 'M', 'N'),
       ('A.3.18', false, 1, 'C', NULL, 'N'),
       ('A.3.24', false, 1, 'C', NULL, 'N')) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = 'G5-2025-0001'
ON CONFLICT (assessment_id, control_code) DO NOTHING;
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'D', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'Oficial de Datos Personales (DPO)', 'Oficial de Datos Personales (DPO)', 'Conforme con el expediente y el plan de remediación.', '2025-01-26 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2025-0001'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'D');
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'L', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oaj'), 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Conforme con el expediente y el plan de remediación.', '2025-01-30 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2025-0001'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'L');

INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT '2025-01-29 11:00-05', '2025-01-29 11:00-05', 'G5-2025-0002', c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       'M', 81.25, 81, 'B', 'R', '{"A.2.2": 80, "A.2.3": 50, "A.2.4": 100, "A.2.5": 73, "A.3": 88}'::jsonb, '[]'::jsonb,
       'Evaluación sintética G5-2025-0002 del contrato C-2025-008 (datos de demostración del Grupo 5).', true, 'D', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2025-008'
ON CONFLICT (assessment_code) DO NOTHING;
INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES ('A.2.2.2', true, 3, 'P', 'B', 'N'),
       ('A.2.2.3', true, 3, 'C', NULL, 'N'),
       ('A.2.2.4', false, 1, 'C', NULL, 'N'),
       ('A.2.2.5', false, 1, 'P', 'B', 'N'),
       ('A.2.2.6', false, 1, 'C', NULL, 'N'),
       ('A.2.2.7', false, 1, 'C', NULL, 'N'),
       ('A.2.3.2', false, 1, 'P', 'B', 'N'),
       ('A.2.4.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.3', true, 3, 'C', NULL, 'N'),
       ('A.2.4.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.2', false, 1, 'C', NULL, 'N'),
       ('A.2.5.3', true, 3, 'C', NULL, 'N'),
       ('A.2.5.4', false, 1, 'S', 'B', 'N'),
       ('A.2.5.5', false, 1, 'C', NULL, 'N'),
       ('A.2.5.6', false, 1, 'P', 'B', 'N'),
       ('A.2.5.7', true, 3, 'C', NULL, 'N'),
       ('A.2.5.8', true, 3, 'P', 'B', 'N'),
       ('A.2.5.9', true, 3, 'P', 'B', 'N'),
       ('A.3.9', false, 1, 'C', NULL, 'N'),
       ('A.3.10', true, 3, 'P', 'B', 'N'),
       ('A.3.11', false, 1, 'C', NULL, 'N'),
       ('A.3.12', true, 3, 'C', NULL, 'N'),
       ('A.3.13', false, 1, 'C', NULL, 'N'),
       ('A.3.15', false, 1, 'C', NULL, 'N'),
       ('A.3.18', false, 1, 'C', NULL, 'N'),
       ('A.3.24', false, 1, 'C', NULL, 'N')) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = 'G5-2025-0002'
ON CONFLICT (assessment_id, control_code) DO NOTHING;
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'D', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'Oficial de Datos Personales (DPO)', 'Oficial de Datos Personales (DPO)', 'Conforme con el expediente y el plan de remediación.', '2025-01-31 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2025-0002'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'D');
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'L', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oaj'), 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Conforme con el expediente y el plan de remediación.', '2025-02-04 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2025-0002'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'L');

INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT '2025-03-05 11:00-05', '2025-03-05 11:00-05', 'G5-2025-0003', c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       'M', 65.34, 65, 'M', 'C', '{"A.2.2": 65, "A.2.3": 0, "A.2.4": 60, "A.2.5": 78, "A.3": 56}'::jsonb, '[]'::jsonb,
       'Evaluación sintética G5-2025-0003 del contrato C-2025-009 (datos de demostración del Grupo 5).', true, 'D', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2025-009'
ON CONFLICT (assessment_code) DO NOTHING;
INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES ('A.2.2.2', true, 3, 'P', 'B', 'N'),
       ('A.2.2.3', true, 3, 'P', 'B', 'N'),
       ('A.2.2.4', false, 1, 'C', NULL, 'N'),
       ('A.2.2.5', false, 1, 'C', NULL, 'N'),
       ('A.2.2.6', false, 1, 'C', NULL, 'N'),
       ('A.2.2.7', false, 1, 'P', 'B', 'N'),
       ('A.2.3.2', false, 1, 'N', 'A', 'N'),
       ('A.2.4.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.3', true, 3, 'P', 'B', 'N'),
       ('A.2.4.4', false, 1, 'P', 'B', 'N'),
       ('A.2.5.2', false, 1, 'N', 'A', 'N'),
       ('A.2.5.3', true, 3, 'P', 'B', 'N'),
       ('A.2.5.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.5', false, 1, 'C', NULL, 'N'),
       ('A.2.5.6', false, 1, 'N', 'A', 'N'),
       ('A.2.5.7', true, 3, 'C', NULL, 'N'),
       ('A.2.5.8', true, 3, 'C', NULL, 'N'),
       ('A.2.5.9', true, 3, 'C', NULL, 'N'),
       ('A.3.9', false, 1, 'C', NULL, 'N'),
       ('A.3.10', true, 3, 'P', 'B', 'N'),
       ('A.3.11', false, 1, 'S', 'B', 'N'),
       ('A.3.12', true, 3, 'P', 'B', 'N'),
       ('A.3.13', false, 1, 'P', 'B', 'N'),
       ('A.3.15', false, 1, 'C', NULL, 'N'),
       ('A.3.18', false, 1, 'N', 'A', 'N'),
       ('A.3.24', false, 1, 'C', NULL, 'N')) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = 'G5-2025-0003'
ON CONFLICT (assessment_id, control_code) DO NOTHING;
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'D', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'Oficial de Datos Personales (DPO)', 'Oficial de Datos Personales (DPO)', 'Conforme con el expediente y el plan de remediación.', '2025-03-07 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2025-0003'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'D');
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'L', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oaj'), 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Conforme con el expediente y el plan de remediación.', '2025-03-11 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2025-0003'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'L');

INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT '2025-03-26 11:00-05', '2025-03-26 11:00-05', 'G5-2025-0004', c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       'M', 72.73, 73, 'M', 'C', '{"A.2.2": 92, "A.2.3": 50, "A.2.4": 45, "A.2.5": 62, "A.3": 83}'::jsonb, '[]'::jsonb,
       'Evaluación sintética G5-2025-0004 del contrato C-2025-012 (datos de demostración del Grupo 5).', true, 'D', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2025-012'
ON CONFLICT (assessment_code) DO NOTHING;
INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES ('A.2.2.2', true, 3, 'C', NULL, 'N'),
       ('A.2.2.3', true, 3, 'C', NULL, 'N'),
       ('A.2.2.4', false, 1, 'C', NULL, 'N'),
       ('A.2.2.5', false, 1, 'C', NULL, 'N'),
       ('A.2.2.6', false, 1, 'S', 'B', 'N'),
       ('A.2.2.7', false, 1, 'C', NULL, 'N'),
       ('A.2.3.2', false, 1, 'P', 'B', 'N'),
       ('A.2.4.2', false, 1, 'P', 'B', 'N'),
       ('A.2.4.3', true, 3, 'P', 'B', 'N'),
       ('A.2.4.4', false, 1, 'S', 'B', 'N'),
       ('A.2.5.2', false, 1, 'P', 'B', 'N'),
       ('A.2.5.3', true, 3, 'C', NULL, 'N'),
       ('A.2.5.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.5', false, 1, 'N', 'A', 'N'),
       ('A.2.5.6', false, 1, 'C', NULL, 'N'),
       ('A.2.5.7', true, 3, 'P', 'B', 'N'),
       ('A.2.5.8', true, 3, 'P', 'B', 'N'),
       ('A.2.5.9', true, 3, 'P', 'B', 'N'),
       ('A.3.9', false, 1, 'S', 'B', 'N'),
       ('A.3.10', true, 3, 'C', NULL, 'N'),
       ('A.3.11', false, 1, 'C', NULL, 'N'),
       ('A.3.12', true, 3, 'C', NULL, 'N'),
       ('A.3.13', false, 1, 'S', 'B', 'N'),
       ('A.3.15', false, 1, 'C', NULL, 'N'),
       ('A.3.18', false, 1, 'C', NULL, 'N'),
       ('A.3.24', false, 1, 'P', 'B', 'N')) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = 'G5-2025-0004'
ON CONFLICT (assessment_id, control_code) DO NOTHING;
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'D', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'Oficial de Datos Personales (DPO)', 'Oficial de Datos Personales (DPO)', 'Conforme con el expediente y el plan de remediación.', '2025-03-28 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2025-0004'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'D');
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'L', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oaj'), 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Conforme con el expediente y el plan de remediación.', '2025-04-01 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2025-0004'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'L');

INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT '2025-02-20 11:00-05', '2025-02-20 11:00-05', 'G5-2025-0005', c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       'B', 75.57, 76, 'M', 'C', '{"A.2.2": 80, "A.2.3": 0, "A.2.4": 50, "A.2.5": 80, "A.3": 83}'::jsonb, '[]'::jsonb,
       'Evaluación sintética G5-2025-0005 del contrato C-2025-015 (datos de demostración del Grupo 5).', true, 'D', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2025-015'
ON CONFLICT (assessment_code) DO NOTHING;
INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES ('A.2.2.2', true, 3, 'P', 'B', 'N'),
       ('A.2.2.3', true, 3, 'C', NULL, 'N'),
       ('A.2.2.4', false, 1, 'C', NULL, 'N'),
       ('A.2.2.5', false, 1, 'P', 'B', 'N'),
       ('A.2.2.6', false, 1, 'C', NULL, 'N'),
       ('A.2.2.7', false, 1, 'C', NULL, 'N'),
       ('A.2.3.2', false, 1, 'N', 'M', 'N'),
       ('A.2.4.2', false, 1, 'N', 'M', 'N'),
       ('A.2.4.3', true, 3, 'P', 'B', 'N'),
       ('A.2.4.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.2', false, 1, 'C', NULL, 'N'),
       ('A.2.5.3', true, 3, 'P', 'B', 'N'),
       ('A.2.5.4', false, 1, 'S', 'B', 'N'),
       ('A.2.5.5', false, 1, 'C', NULL, 'N'),
       ('A.2.5.6', false, 1, 'N', 'M', 'N'),
       ('A.2.5.7', true, 3, 'C', NULL, 'N'),
       ('A.2.5.8', true, 3, 'C', NULL, 'N'),
       ('A.2.5.9', true, 3, 'C', NULL, 'N'),
       ('A.3.9', false, 1, 'C', NULL, 'N'),
       ('A.3.10', true, 3, 'C', NULL, 'N'),
       ('A.3.11', false, 1, 'C', NULL, 'N'),
       ('A.3.12', true, 3, 'P', 'B', 'N'),
       ('A.3.13', false, 1, 'C', NULL, 'N'),
       ('A.3.15', false, 1, 'C', NULL, 'N'),
       ('A.3.18', false, 1, 'P', 'B', 'N'),
       ('A.3.24', false, 1, 'C', NULL, 'N')) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = 'G5-2025-0005'
ON CONFLICT (assessment_id, control_code) DO NOTHING;
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'D', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'Oficial de Datos Personales (DPO)', 'Oficial de Datos Personales (DPO)', 'Conforme con el expediente y el plan de remediación.', '2025-02-22 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2025-0005'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'D');
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'L', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oaj'), 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Conforme con el expediente y el plan de remediación.', '2025-02-26 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2025-0005'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'L');

INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT '2025-05-16 11:00-05', '2025-05-16 11:00-05', 'G5-2025-0006', c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       'M', 81.25, 81, 'B', 'R', '{"A.2.2": 90, "A.2.3": 100, "A.2.4": 90, "A.2.5": 73, "A.3": 79}'::jsonb, '[]'::jsonb,
       'Evaluación sintética G5-2025-0006 del contrato C-2025-017 (datos de demostración del Grupo 5).', true, 'D', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2025-017'
ON CONFLICT (assessment_code) DO NOTHING;
INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES ('A.2.2.2', true, 3, 'C', NULL, 'N'),
       ('A.2.2.3', true, 3, 'C', NULL, 'N'),
       ('A.2.2.4', false, 1, 'P', 'B', 'N'),
       ('A.2.2.5', false, 1, 'P', 'B', 'N'),
       ('A.2.2.6', false, 1, 'C', NULL, 'N'),
       ('A.2.2.7', false, 1, 'C', NULL, 'N'),
       ('A.2.3.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.3', true, 3, 'C', NULL, 'N'),
       ('A.2.4.4', false, 1, 'P', 'B', 'N'),
       ('A.2.5.2', false, 1, 'C', NULL, 'N'),
       ('A.2.5.3', true, 3, 'P', 'B', 'N'),
       ('A.2.5.4', false, 1, 'S', 'B', 'N'),
       ('A.2.5.5', false, 1, 'P', 'B', 'N'),
       ('A.2.5.6', false, 1, 'C', NULL, 'N'),
       ('A.2.5.7', true, 3, 'C', NULL, 'N'),
       ('A.2.5.8', true, 3, 'C', NULL, 'N'),
       ('A.2.5.9', true, 3, 'P', 'B', 'N'),
       ('A.3.9', false, 1, 'S', 'B', 'N'),
       ('A.3.10', true, 3, 'C', NULL, 'N'),
       ('A.3.11', false, 1, 'C', NULL, 'N'),
       ('A.3.12', true, 3, 'C', NULL, 'N'),
       ('A.3.13', false, 1, 'N', 'A', 'N'),
       ('A.3.15', false, 1, 'C', NULL, 'N'),
       ('A.3.18', false, 1, 'S', 'B', 'N'),
       ('A.3.24', false, 1, 'C', NULL, 'N')) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = 'G5-2025-0006'
ON CONFLICT (assessment_id, control_code) DO NOTHING;
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'D', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'Oficial de Datos Personales (DPO)', 'Oficial de Datos Personales (DPO)', 'Conforme con el expediente y el plan de remediación.', '2025-05-18 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2025-0006'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'D');
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'L', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oaj'), 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Conforme con el expediente y el plan de remediación.', '2025-05-22 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2025-0006'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'L');

INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT '2025-04-09 11:00-05', '2025-04-09 11:00-05', 'G5-2025-0007', c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       'A', 77.27, 77, 'M', 'C', '{"A.2.2": 85, "A.2.3": 50, "A.2.4": 100, "A.2.5": 73, "A.3": 69}'::jsonb, '[]'::jsonb,
       'Evaluación sintética G5-2025-0007 del contrato C-2025-018 (datos de demostración del Grupo 5).', true, 'D', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2025-018'
ON CONFLICT (assessment_code) DO NOTHING;
INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES ('A.2.2.2', true, 3, 'P', 'M', 'N'),
       ('A.2.2.3', true, 3, 'C', NULL, 'N'),
       ('A.2.2.4', false, 1, 'C', NULL, 'N'),
       ('A.2.2.5', false, 1, 'C', NULL, 'N'),
       ('A.2.2.6', false, 1, 'C', NULL, 'N'),
       ('A.2.2.7', false, 1, 'C', NULL, 'N'),
       ('A.2.3.2', false, 1, 'P', 'M', 'N'),
       ('A.2.4.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.3', true, 3, 'C', NULL, 'N'),
       ('A.2.4.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.2', false, 1, 'C', NULL, 'N'),
       ('A.2.5.3', true, 3, 'C', NULL, 'N'),
       ('A.2.5.4', false, 1, 'P', 'M', 'N'),
       ('A.2.5.5', false, 1, 'C', NULL, 'N'),
       ('A.2.5.6', false, 1, 'S', 'M', 'N'),
       ('A.2.5.7', true, 3, 'C', NULL, 'N'),
       ('A.2.5.8', true, 3, 'P', 'M', 'N'),
       ('A.2.5.9', true, 3, 'P', 'M', 'N'),
       ('A.3.9', false, 1, 'P', 'M', 'N'),
       ('A.3.10', true, 3, 'C', NULL, 'N'),
       ('A.3.11', false, 1, 'C', NULL, 'N'),
       ('A.3.12', true, 3, 'P', 'M', 'N'),
       ('A.3.13', false, 1, 'P', 'M', 'N'),
       ('A.3.15', false, 1, 'S', 'M', 'N'),
       ('A.3.18', false, 1, 'P', 'M', 'N'),
       ('A.3.24', false, 1, 'C', NULL, 'N')) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = 'G5-2025-0007'
ON CONFLICT (assessment_id, control_code) DO NOTHING;
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'D', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'Oficial de Datos Personales (DPO)', 'Oficial de Datos Personales (DPO)', 'Conforme con el expediente y el plan de remediación.', '2025-04-11 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2025-0007'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'D');
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'L', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oaj'), 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Conforme con el expediente y el plan de remediación.', '2025-04-15 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2025-0007'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'L');

INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT '2025-08-25 11:00-05', '2025-08-25 11:00-05', 'G5-2025-0008', c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       'M', 79.55, 80, 'B', 'R', '{"A.2.2": 75, "A.2.3": 50, "A.2.4": 100, "A.2.5": 78, "A.3": 79}'::jsonb, '[]'::jsonb,
       'Evaluación sintética G5-2025-0008 del contrato C-2025-020 (datos de demostración del Grupo 5).', true, 'D', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2025-020'
ON CONFLICT (assessment_code) DO NOTHING;
INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES ('A.2.2.2', true, 3, 'C', NULL, 'N'),
       ('A.2.2.3', true, 3, 'P', 'B', 'N'),
       ('A.2.2.4', false, 1, 'P', 'B', 'N'),
       ('A.2.2.5', false, 1, 'C', NULL, 'N'),
       ('A.2.2.6', false, 1, 'C', NULL, 'N'),
       ('A.2.2.7', false, 1, 'P', 'B', 'N'),
       ('A.2.3.2', false, 1, 'P', 'B', 'N'),
       ('A.2.4.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.3', true, 3, 'C', NULL, 'N'),
       ('A.2.4.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.2', false, 1, 'P', 'B', 'N'),
       ('A.2.5.3', true, 3, 'P', 'B', 'N'),
       ('A.2.5.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.5', false, 1, 'C', NULL, 'N'),
       ('A.2.5.6', false, 1, 'C', NULL, 'N'),
       ('A.2.5.7', true, 3, 'C', NULL, 'N'),
       ('A.2.5.8', true, 3, 'P', 'B', 'N'),
       ('A.2.5.9', true, 3, 'C', NULL, 'N'),
       ('A.3.9', false, 1, 'C', NULL, 'N'),
       ('A.3.10', true, 3, 'C', NULL, 'N'),
       ('A.3.11', false, 1, 'C', NULL, 'N'),
       ('A.3.12', true, 3, 'C', NULL, 'N'),
       ('A.3.13', false, 1, 'P', 'B', 'N'),
       ('A.3.15', false, 1, 'P', 'B', 'N'),
       ('A.3.18', false, 1, 'P', 'B', 'N'),
       ('A.3.24', false, 1, 'N', 'A', 'N')) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = 'G5-2025-0008'
ON CONFLICT (assessment_id, control_code) DO NOTHING;
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'D', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'Oficial de Datos Personales (DPO)', 'Oficial de Datos Personales (DPO)', 'Conforme con el expediente y el plan de remediación.', '2025-08-27 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2025-0008'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'D');
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'L', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oaj'), 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Conforme con el expediente y el plan de remediación.', '2025-08-31 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2025-0008'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'L');

INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT '2025-03-12 11:00-05', '2025-03-12 11:00-05', 'G5-2025-0009', c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       'B', 68.75, 69, 'M', 'C', '{"A.2.2": 95, "A.2.3": 100, "A.2.4": 35, "A.2.5": 58, "A.3": 73}'::jsonb, '[]'::jsonb,
       'Evaluación sintética G5-2025-0009 del contrato C-2025-022 (datos de demostración del Grupo 5).', true, 'D', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2025-022'
ON CONFLICT (assessment_code) DO NOTHING;
INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES ('A.2.2.2', true, 3, 'C', NULL, 'N'),
       ('A.2.2.3', true, 3, 'C', NULL, 'N'),
       ('A.2.2.4', false, 1, 'C', NULL, 'N'),
       ('A.2.2.5', false, 1, 'P', 'B', 'N'),
       ('A.2.2.6', false, 1, 'C', NULL, 'N'),
       ('A.2.2.7', false, 1, 'C', NULL, 'N'),
       ('A.2.3.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.2', false, 1, 'N', 'M', 'N'),
       ('A.2.4.3', true, 3, 'P', 'B', 'N'),
       ('A.2.4.4', false, 1, 'S', 'B', 'N'),
       ('A.2.5.2', false, 1, 'S', 'B', 'N'),
       ('A.2.5.3', true, 3, 'P', 'B', 'N'),
       ('A.2.5.4', false, 1, 'P', 'B', 'N'),
       ('A.2.5.5', false, 1, 'N', 'M', 'N'),
       ('A.2.5.6', false, 1, 'C', NULL, 'N'),
       ('A.2.5.7', true, 3, 'P', 'B', 'N'),
       ('A.2.5.8', true, 3, 'C', NULL, 'N'),
       ('A.2.5.9', true, 3, 'P', 'B', 'N'),
       ('A.3.9', false, 1, 'C', NULL, 'N'),
       ('A.3.10', true, 3, 'C', NULL, 'N'),
       ('A.3.11', false, 1, 'C', NULL, 'N'),
       ('A.3.12', true, 3, 'P', 'B', 'N'),
       ('A.3.13', false, 1, 'C', NULL, 'N'),
       ('A.3.15', false, 1, 'C', NULL, 'N'),
       ('A.3.18', false, 1, 'S', 'B', 'N'),
       ('A.3.24', false, 1, 'N', 'M', 'N')) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = 'G5-2025-0009'
ON CONFLICT (assessment_id, control_code) DO NOTHING;
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'D', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'Oficial de Datos Personales (DPO)', 'Oficial de Datos Personales (DPO)', 'Conforme con el expediente y el plan de remediación.', '2025-03-14 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2025-0009'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'D');
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'L', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oaj'), 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Conforme con el expediente y el plan de remediación.', '2025-03-18 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2025-0009'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'L');

INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT '2025-01-09 11:00-05', '2025-01-09 11:00-05', 'G5-2025-0010', c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       'M', 70.45, 70, 'M', 'C', '{"A.2.2": 85, "A.2.3": 50, "A.2.4": 70, "A.2.5": 56, "A.3": 79}'::jsonb, '[]'::jsonb,
       'Evaluación sintética G5-2025-0010 del contrato C-2025-027 (datos de demostración del Grupo 5).', true, 'D', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2025-027'
ON CONFLICT (assessment_code) DO NOTHING;
INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES ('A.2.2.2', true, 3, 'P', 'B', 'N'),
       ('A.2.2.3', true, 3, 'C', NULL, 'N'),
       ('A.2.2.4', false, 1, 'C', NULL, 'N'),
       ('A.2.2.5', false, 1, 'C', NULL, 'N'),
       ('A.2.2.6', false, 1, 'C', NULL, 'N'),
       ('A.2.2.7', false, 1, 'C', NULL, 'N'),
       ('A.2.3.2', false, 1, 'P', 'B', 'N'),
       ('A.2.4.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.3', true, 3, 'P', 'B', 'N'),
       ('A.2.4.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.2', false, 1, 'P', 'B', 'N'),
       ('A.2.5.3', true, 3, 'P', 'B', 'N'),
       ('A.2.5.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.5', false, 1, 'P', 'B', 'N'),
       ('A.2.5.6', false, 1, 'C', NULL, 'N'),
       ('A.2.5.7', true, 3, 'P', 'B', 'N'),
       ('A.2.5.8', true, 3, 'P', 'B', 'N'),
       ('A.2.5.9', true, 3, 'P', 'B', 'N'),
       ('A.3.9', false, 1, 'P', 'B', 'N'),
       ('A.3.10', true, 3, 'C', NULL, 'N'),
       ('A.3.11', false, 1, 'C', NULL, 'N'),
       ('A.3.12', true, 3, 'P', 'B', 'N'),
       ('A.3.13', false, 1, 'C', NULL, 'N'),
       ('A.3.15', false, 1, 'C', NULL, 'N'),
       ('A.3.18', false, 1, 'P', 'B', 'N'),
       ('A.3.24', false, 1, 'C', NULL, 'N')) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = 'G5-2025-0010'
ON CONFLICT (assessment_id, control_code) DO NOTHING;
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'D', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'Oficial de Datos Personales (DPO)', 'Oficial de Datos Personales (DPO)', 'Conforme con el expediente y el plan de remediación.', '2025-01-11 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2025-0010'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'D');
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'L', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oaj'), 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Conforme con el expediente y el plan de remediación.', '2025-01-15 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2025-0010'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'L');

INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT '2025-10-06 11:00-05', '2025-10-06 11:00-05', 'G5-2025-0011', c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       'M', 77.84, 78, 'M', 'C', '{"A.2.2": 80, "A.2.3": 100, "A.2.4": 85, "A.2.5": 78, "A.3": 71}'::jsonb, '[]'::jsonb,
       'Evaluación sintética G5-2025-0011 del contrato C-2024-005 (datos de demostración del Grupo 5).', true, 'D', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2024-005'
ON CONFLICT (assessment_code) DO NOTHING;
INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES ('A.2.2.2', true, 3, 'P', 'B', 'N'),
       ('A.2.2.3', true, 3, 'C', NULL, 'N'),
       ('A.2.2.4', false, 1, 'C', NULL, 'N'),
       ('A.2.2.5', false, 1, 'P', 'B', 'N'),
       ('A.2.2.6', false, 1, 'C', NULL, 'N'),
       ('A.2.2.7', false, 1, 'C', NULL, 'N'),
       ('A.2.3.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.3', true, 3, 'C', NULL, 'N'),
       ('A.2.4.4', false, 1, 'S', 'B', 'N'),
       ('A.2.5.2', false, 1, 'C', NULL, 'N'),
       ('A.2.5.3', true, 3, 'C', NULL, 'N'),
       ('A.2.5.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.5', false, 1, 'N', 'A', 'N'),
       ('A.2.5.6', false, 1, 'N', 'A', 'N'),
       ('A.2.5.7', true, 3, 'C', NULL, 'N'),
       ('A.2.5.8', true, 3, 'C', NULL, 'N'),
       ('A.2.5.9', true, 3, 'P', 'B', 'N'),
       ('A.3.9', false, 1, 'C', NULL, 'N'),
       ('A.3.10', true, 3, 'C', NULL, 'N'),
       ('A.3.11', false, 1, 'P', 'B', 'N'),
       ('A.3.12', true, 3, 'P', 'B', 'N'),
       ('A.3.13', false, 1, 'C', NULL, 'N'),
       ('A.3.15', false, 1, 'C', NULL, 'N'),
       ('A.3.18', false, 1, 'N', 'A', 'N'),
       ('A.3.24', false, 1, 'P', 'B', 'N')) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = 'G5-2025-0011'
ON CONFLICT (assessment_id, control_code) DO NOTHING;
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'D', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'Oficial de Datos Personales (DPO)', 'Oficial de Datos Personales (DPO)', 'Conforme con el expediente y el plan de remediación.', '2025-10-08 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2025-0011'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'D');
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'L', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oaj'), 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Conforme con el expediente y el plan de remediación.', '2025-10-12 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2025-0011'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'L');

INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT '2026-01-23 11:00-05', '2026-01-23 11:00-05', 'G5-2026-0001', c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       'M', 87.5, 88, 'B', 'R', '{"A.2.2": 100, "A.2.3": 100, "A.2.4": 100, "A.2.5": 91, "A.3": 67}'::jsonb, '[]'::jsonb,
       'Evaluación sintética G5-2026-0001 del contrato C-2026-021 (datos de demostración del Grupo 5).', true, 'D', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2026-021'
ON CONFLICT (assessment_code) DO NOTHING;
INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES ('A.2.2.2', true, 3, 'C', NULL, 'N'),
       ('A.2.2.3', true, 3, 'C', NULL, 'N'),
       ('A.2.2.4', false, 1, 'C', NULL, 'N'),
       ('A.2.2.5', false, 1, 'C', NULL, 'N'),
       ('A.2.2.6', false, 1, 'C', NULL, 'N'),
       ('A.2.2.7', false, 1, 'C', NULL, 'N'),
       ('A.2.3.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.3', true, 3, 'C', NULL, 'N'),
       ('A.2.4.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.2', false, 1, 'C', NULL, 'N'),
       ('A.2.5.3', true, 3, 'C', NULL, 'N'),
       ('A.2.5.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.5', false, 1, 'C', NULL, 'N'),
       ('A.2.5.6', false, 1, 'C', NULL, 'N'),
       ('A.2.5.7', true, 3, 'C', NULL, 'N'),
       ('A.2.5.8', true, 3, 'C', NULL, 'N'),
       ('A.2.5.9', true, 3, 'P', 'B', 'N'),
       ('A.3.9', false, 1, 'N', 'A', 'N'),
       ('A.3.10', true, 3, 'C', NULL, 'N'),
       ('A.3.11', false, 1, 'P', 'B', 'N'),
       ('A.3.12', true, 3, 'C', NULL, 'N'),
       ('A.3.13', false, 1, 'S', 'B', 'N'),
       ('A.3.15', false, 1, 'C', NULL, 'N'),
       ('A.3.18', false, 1, 'N', 'A', 'N'),
       ('A.3.24', false, 1, 'S', 'B', 'N')) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = 'G5-2026-0001'
ON CONFLICT (assessment_id, control_code) DO NOTHING;
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'D', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'Oficial de Datos Personales (DPO)', 'Oficial de Datos Personales (DPO)', 'Conforme con el expediente y el plan de remediación.', '2026-01-25 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2026-0001'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'D');
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'L', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oaj'), 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Conforme con el expediente y el plan de remediación.', '2026-01-29 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2026-0001'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'L');

INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT '2026-11-16 11:00-05', '2026-11-16 11:00-05', 'G5-2026-0002', c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       'A', 89.77, 90, 'B', 'R', '{"A.2.2": 95, "A.2.3": 100, "A.2.4": 100, "A.2.5": 78, "A.3": 96}'::jsonb, '[]'::jsonb,
       'Evaluación sintética G5-2026-0002 del contrato C-2026-031 (datos de demostración del Grupo 5).', true, 'D', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2026-031'
ON CONFLICT (assessment_code) DO NOTHING;
INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES ('A.2.2.2', true, 3, 'C', NULL, 'N'),
       ('A.2.2.3', true, 3, 'C', NULL, 'N'),
       ('A.2.2.4', false, 1, 'C', NULL, 'N'),
       ('A.2.2.5', false, 1, 'C', NULL, 'N'),
       ('A.2.2.6', false, 1, 'P', 'M', 'N'),
       ('A.2.2.7', false, 1, 'C', NULL, 'N'),
       ('A.2.3.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.3', true, 3, 'C', NULL, 'N'),
       ('A.2.4.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.2', false, 1, 'C', NULL, 'N'),
       ('A.2.5.3', true, 3, 'C', NULL, 'N'),
       ('A.2.5.4', false, 1, 'P', 'M', 'N'),
       ('A.2.5.5', false, 1, 'C', NULL, 'N'),
       ('A.2.5.6', false, 1, 'C', NULL, 'N'),
       ('A.2.5.7', true, 3, 'C', NULL, 'N'),
       ('A.2.5.8', true, 3, 'P', 'M', 'N'),
       ('A.2.5.9', true, 3, 'P', 'M', 'N'),
       ('A.3.9', false, 1, 'C', NULL, 'N'),
       ('A.3.10', true, 3, 'C', NULL, 'N'),
       ('A.3.11', false, 1, 'C', NULL, 'N'),
       ('A.3.12', true, 3, 'C', NULL, 'N'),
       ('A.3.13', false, 1, 'C', NULL, 'N'),
       ('A.3.15', false, 1, 'P', 'M', 'N'),
       ('A.3.18', false, 1, 'C', NULL, 'N'),
       ('A.3.24', false, 1, 'C', NULL, 'N')) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = 'G5-2026-0002'
ON CONFLICT (assessment_id, control_code) DO NOTHING;
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'D', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'Oficial de Datos Personales (DPO)', 'Oficial de Datos Personales (DPO)', 'Conforme con el expediente y el plan de remediación.', '2026-11-19 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2026-0002'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'D');

INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT '2026-03-23 11:00-05', '2026-03-23 11:00-05', 'G5-2026-0003', c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       'A', 80.68, 76, 'M', 'N', '{"A.2.2": 92, "A.2.3": 100, "A.2.4": 90, "A.2.5": 83, "A.3": 62}'::jsonb, '[{"nivel": "Alta", "control": "A.3.10", "descripcion": "Control crítico A.3.10 sin cláusula que lo cumpla"}]'::jsonb,
       'Evaluación sintética G5-2026-0003 del contrato C-2026-032 (datos de demostración del Grupo 5).', true, 'D', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2026-032'
ON CONFLICT (assessment_code) DO NOTHING;
INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES ('A.2.2.2', true, 3, 'C', NULL, 'N'),
       ('A.2.2.3', true, 3, 'C', NULL, 'N'),
       ('A.2.2.4', false, 1, 'C', NULL, 'N'),
       ('A.2.2.5', false, 1, 'S', 'M', 'N'),
       ('A.2.2.6', false, 1, 'C', NULL, 'N'),
       ('A.2.2.7', false, 1, 'C', NULL, 'N'),
       ('A.2.3.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.2', false, 1, 'P', 'M', 'N'),
       ('A.2.4.3', true, 3, 'C', NULL, 'N'),
       ('A.2.4.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.2', false, 1, 'C', NULL, 'N'),
       ('A.2.5.3', true, 3, 'C', NULL, 'N'),
       ('A.2.5.4', false, 1, 'P', 'M', 'N'),
       ('A.2.5.5', false, 1, 'C', NULL, 'N'),
       ('A.2.5.6', false, 1, 'S', 'M', 'N'),
       ('A.2.5.7', true, 3, 'C', NULL, 'N'),
       ('A.2.5.8', true, 3, 'P', 'M', 'N'),
       ('A.2.5.9', true, 3, 'C', NULL, 'N'),
       ('A.3.9', false, 1, 'C', NULL, 'N'),
       ('A.3.10', true, 3, 'N', 'C', 'N'),
       ('A.3.11', false, 1, 'C', NULL, 'N'),
       ('A.3.12', true, 3, 'C', NULL, 'N'),
       ('A.3.13', false, 1, 'P', 'M', 'N'),
       ('A.3.15', false, 1, 'P', 'M', 'N'),
       ('A.3.18', false, 1, 'P', 'M', 'N'),
       ('A.3.24', false, 1, 'C', NULL, 'N')) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = 'G5-2026-0003'
ON CONFLICT (assessment_id, control_code) DO NOTHING;

INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT '2026-10-26 11:00-05', '2026-10-26 11:00-05', 'G5-2026-0004', c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       'A', 83.52, 84, 'B', 'N', '{"A.2.2": 100, "A.2.3": 100, "A.2.4": 90, "A.2.5": 83, "A.3": 67}'::jsonb, '[]'::jsonb,
       'Evaluación sintética G5-2026-0004 del contrato C-2026-033 (datos de demostración del Grupo 5).', true, 'D', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2026-033'
ON CONFLICT (assessment_code) DO NOTHING;
INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES ('A.2.2.2', true, 3, 'C', NULL, 'N'),
       ('A.2.2.3', true, 3, 'C', NULL, 'N'),
       ('A.2.2.4', false, 1, 'C', NULL, 'N'),
       ('A.2.2.5', false, 1, 'C', NULL, 'N'),
       ('A.2.2.6', false, 1, 'C', NULL, 'N'),
       ('A.2.2.7', false, 1, 'C', NULL, 'N'),
       ('A.2.3.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.2', false, 1, 'P', 'M', 'N'),
       ('A.2.4.3', true, 3, 'C', NULL, 'N'),
       ('A.2.4.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.2', false, 1, 'P', 'M', 'N'),
       ('A.2.5.3', true, 3, 'P', 'M', 'N'),
       ('A.2.5.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.5', false, 1, 'S', 'M', 'N'),
       ('A.2.5.6', false, 1, 'C', NULL, 'N'),
       ('A.2.5.7', true, 3, 'C', NULL, 'N'),
       ('A.2.5.8', true, 3, 'C', NULL, 'N'),
       ('A.2.5.9', true, 3, 'C', NULL, 'N'),
       ('A.3.9', false, 1, 'C', NULL, 'N'),
       ('A.3.10', true, 3, 'P', 'M', 'N'),
       ('A.3.11', false, 1, 'N', 'C', 'N'),
       ('A.3.12', true, 3, 'P', 'M', 'N'),
       ('A.3.13', false, 1, 'C', NULL, 'N'),
       ('A.3.15', false, 1, 'C', NULL, 'N'),
       ('A.3.18', false, 1, 'C', NULL, 'N'),
       ('A.3.24', false, 1, 'C', NULL, 'N')) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = 'G5-2026-0004'
ON CONFLICT (assessment_id, control_code) DO NOTHING;

INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT '2026-04-20 11:00-05', '2026-04-20 11:00-05', 'G5-2026-0005', c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       'A', 85.23, 85, 'B', 'R', '{"A.2.2": 70, "A.2.3": 100, "A.2.4": 80, "A.2.5": 94, "A.3": 88}'::jsonb, '[]'::jsonb,
       'Evaluación sintética G5-2026-0005 del contrato C-2024-003 (datos de demostración del Grupo 5).', true, 'D', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2024-003'
ON CONFLICT (assessment_code) DO NOTHING;
INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES ('A.2.2.2', true, 3, 'C', NULL, 'N'),
       ('A.2.2.3', true, 3, 'P', 'M', 'N'),
       ('A.2.2.4', false, 1, 'P', 'M', 'N'),
       ('A.2.2.5', false, 1, 'P', 'M', 'N'),
       ('A.2.2.6', false, 1, 'C', NULL, 'N'),
       ('A.2.2.7', false, 1, 'P', 'M', 'N'),
       ('A.2.3.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.2', false, 1, 'P', 'M', 'N'),
       ('A.2.4.3', true, 3, 'C', NULL, 'N'),
       ('A.2.4.4', false, 1, 'P', 'M', 'N'),
       ('A.2.5.2', false, 1, 'C', NULL, 'N'),
       ('A.2.5.3', true, 3, 'C', NULL, 'N'),
       ('A.2.5.4', false, 1, 'P', 'M', 'N'),
       ('A.2.5.5', false, 1, 'C', NULL, 'N'),
       ('A.2.5.6', false, 1, 'P', 'M', 'N'),
       ('A.2.5.7', true, 3, 'C', NULL, 'N'),
       ('A.2.5.8', true, 3, 'C', NULL, 'N'),
       ('A.2.5.9', true, 3, 'C', NULL, 'N'),
       ('A.3.9', false, 1, 'C', NULL, 'N'),
       ('A.3.10', true, 3, 'C', NULL, 'N'),
       ('A.3.11', false, 1, 'C', NULL, 'N'),
       ('A.3.12', true, 3, 'C', NULL, 'N'),
       ('A.3.13', false, 1, 'P', 'M', 'N'),
       ('A.3.15', false, 1, 'C', NULL, 'N'),
       ('A.3.18', false, 1, 'P', 'M', 'N'),
       ('A.3.24', false, 1, 'P', 'M', 'N')) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = 'G5-2026-0005'
ON CONFLICT (assessment_id, control_code) DO NOTHING;
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'D', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'Oficial de Datos Personales (DPO)', 'Oficial de Datos Personales (DPO)', 'Conforme con el expediente y el plan de remediación.', '2026-04-22 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2026-0005'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'D');
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'L', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oaj'), 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Conforme con el expediente y el plan de remediación.', '2026-04-26 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2026-0005'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'L');

INSERT INTO demo.core_dpaassessment (created_at, updated_at, assessment_code, contract_id, standard_edition, jurisdiction, skill_version,
       model_provider, model_name, pii_risk_level, score_base, score, band, verdict, section_scores, alerts, report_md, profile_validated,
       approval_status, created_by_id)
SELECT '2026-05-20 11:00-05', '2026-05-20 11:00-05', 'G5-2026-0006', c.id, 'ISO27701_2025', 'peru', '2.0', 'sintetico', 'datos-sinteticos-g5',
       'M', 83.52, 84, 'B', 'R', '{"A.2.2": 80, "A.2.3": 100, "A.2.4": 90, "A.2.5": 86, "A.3": 79}'::jsonb, '[]'::jsonb,
       'Evaluación sintética G5-2026-0006 del contrato C-2026-034 (datos de demostración del Grupo 5).', true, 'D', (SELECT id FROM demo.auth_user WHERE username = 'g5.agente')
FROM demo.core_dpacontract c WHERE c.contract_code = 'C-2026-034'
ON CONFLICT (assessment_code) DO NOTHING;
INSERT INTO demo.core_dpacontrolresult (assessment_id, control_code, is_critical, weight, result_status, severity, requirement_source)
SELECT a.id, x.c, x.k, x.w, x.e, x.s, x.r FROM demo.core_dpaassessment a,
  (VALUES ('A.2.2.2', true, 3, 'C', NULL, 'N'),
       ('A.2.2.3', true, 3, 'P', 'B', 'N'),
       ('A.2.2.4', false, 1, 'C', NULL, 'N'),
       ('A.2.2.5', false, 1, 'C', NULL, 'N'),
       ('A.2.2.6', false, 1, 'C', NULL, 'N'),
       ('A.2.2.7', false, 1, 'P', 'B', 'N'),
       ('A.2.3.2', false, 1, 'C', NULL, 'N'),
       ('A.2.4.2', false, 1, 'P', 'B', 'N'),
       ('A.2.4.3', true, 3, 'C', NULL, 'N'),
       ('A.2.4.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.2', false, 1, 'C', NULL, 'N'),
       ('A.2.5.3', true, 3, 'P', 'B', 'N'),
       ('A.2.5.4', false, 1, 'C', NULL, 'N'),
       ('A.2.5.5', false, 1, 'S', 'B', 'N'),
       ('A.2.5.6', false, 1, 'C', NULL, 'N'),
       ('A.2.5.7', true, 3, 'C', NULL, 'N'),
       ('A.2.5.8', true, 3, 'C', NULL, 'N'),
       ('A.2.5.9', true, 3, 'C', NULL, 'N'),
       ('A.3.9', false, 1, 'P', 'B', 'N'),
       ('A.3.10', true, 3, 'C', NULL, 'N'),
       ('A.3.11', false, 1, 'P', 'B', 'N'),
       ('A.3.12', true, 3, 'C', NULL, 'N'),
       ('A.3.13', false, 1, 'C', NULL, 'N'),
       ('A.3.15', false, 1, 'P', 'B', 'N'),
       ('A.3.18', false, 1, 'C', NULL, 'N'),
       ('A.3.24', false, 1, 'N', 'A', 'N')) AS x(c, k, w, e, s, r)
WHERE a.assessment_code = 'G5-2026-0006'
ON CONFLICT (assessment_id, control_code) DO NOTHING;
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'D', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'Oficial de Datos Personales (DPO)', 'Oficial de Datos Personales (DPO)', 'Conforme con el expediente y el plan de remediación.', '2026-05-22 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2026-0006'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'D');
INSERT INTO demo.core_dpaapproval (assessment_id, step, decision, decided_by_id, decider_name, decider_position, comment, decided_at)
SELECT a.id, 'L', 'A', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oaj'), 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Jefe de la Oficina de Asesoría Jurídica (Legal)', 'Conforme con el expediente y el plan de remediación.', '2026-05-26 16:00-05'
FROM demo.core_dpaassessment a WHERE a.assessment_code = 'G5-2026-0006'
  AND NOT EXISTS (SELECT 1 FROM demo.core_dpaapproval p WHERE p.assessment_id = a.id AND p.step = 'L');
-- Receptor G3 -> G5: qué encargado trata cada sistema que reporta el G3 (source_systems del sobre)
INSERT INTO demo.g5_mapa_sistema_tercero (source_system, tercero_codigo, nota)
VALUES ('crm-demo', 'TER-008', 'Centro de contacto de admisión: atiende el CRM de postulantes') ON CONFLICT (source_system, tercero_codigo) DO NOTHING;
INSERT INTO demo.g5_mapa_sistema_tercero (source_system, tercero_codigo, nota)
VALUES ('crm-demo', 'TER-002', 'Correo y colaboración: copias del CRM en buzones institucionales') ON CONFLICT (source_system, tercero_codigo) DO NOTHING;
INSERT INTO demo.g5_mapa_sistema_tercero (source_system, tercero_codigo, nota)
VALUES ('benefits-demo', 'TER-016', 'Teleorientación psicológica: historial de bienestar') ON CONFLICT (source_system, tercero_codigo) DO NOTHING;
INSERT INTO demo.g5_mapa_sistema_tercero (source_system, tercero_codigo, nota)
VALUES ('benefits-demo', 'TER-010', 'Seguro de accidentes estudiantil: asegurados') ON CONFLICT (source_system, tercero_codigo) DO NOTHING;
INSERT INTO demo.g5_mapa_sistema_tercero (source_system, tercero_codigo, nota)
VALUES ('hris-demo', 'TER-012', 'Procesamiento de planillas y boletas') ON CONFLICT (source_system, tercero_codigo) DO NOTHING;
INSERT INTO demo.g5_mapa_sistema_tercero (source_system, tercero_codigo, nota)
VALUES ('hris-demo', 'TER-024', 'EsSalud: atención de salud del personal') ON CONFLICT (source_system, tercero_codigo) DO NOTHING;
INSERT INTO demo.g5_mapa_sistema_tercero (source_system, tercero_codigo, nota)
VALUES ('sistema-academico', 'TER-006', 'Mantenimiento y soporte del sistema académico') ON CONFLICT (source_system, tercero_codigo) DO NOTHING;
INSERT INTO demo.g5_mapa_sistema_tercero (source_system, tercero_codigo, nota)
VALUES ('aula-virtual', 'TER-001', 'Alojamiento de la plataforma de aulas virtuales') ON CONFLICT (source_system, tercero_codigo) DO NOTHING;
INSERT INTO demo.g5_mapa_sistema_tercero (source_system, tercero_codigo, nota)
VALUES ('payunsa', 'TER-003', 'Pasarela de pagos en línea') ON CONFLICT (source_system, tercero_codigo) DO NOTHING;
INSERT INTO demo.g5_mapa_sistema_tercero (source_system, tercero_codigo, nota)
VALUES ('payunsa', 'TER-025', 'Recaudación de tasas educativas') ON CONFLICT (source_system, tercero_codigo) DO NOTHING;

-- Ciclo de vida del proveedor (extensión §10): subencargados declarados, riesgo propuesto y enmiendas derivados de
-- cada evaluación (g5_derivar_ciclo es idempotente). Los expedientes aprobados ya pasaron a la lista maestra con el
-- disparador de la aprobación de Legal.
INSERT INTO demo.g5_subencargado (contract_id, nombre, pais, servicio, garantias_transferencia, primera_evaluacion_id,
       ultima_evaluacion_id, nuevo_en_reevaluacion, aviso_garantizado)
SELECT c.id, 'Centro de Datos Norteamérica LLC', 'Estados Unidos', 'Alojamiento del correo y los archivos', true, a.id, a.id, false,
       EXISTS (SELECT 1 FROM demo.core_dpacontrolresult r WHERE r.assessment_id = a.id AND r.control_code = 'A.2.5.9' AND r.result_status = 'C')
FROM demo.core_dpacontract c JOIN demo.core_dpaassessment a ON a.assessment_code = 'G5-2024-0002'
WHERE c.contract_code = 'C-2024-002'
ON CONFLICT (contract_id, nombre) DO NOTHING;
INSERT INTO demo.g5_subencargado (contract_id, nombre, pais, servicio, garantias_transferencia, primera_evaluacion_id,
       ultima_evaluacion_id, nuevo_en_reevaluacion, aviso_garantizado)
SELECT c.id, 'Verifica Tarjetas S.A.C.', 'Perú', 'Validación de tarjetas y prevención de fraude', NULL, a.id, a.id, false,
       EXISTS (SELECT 1 FROM demo.core_dpacontrolresult r WHERE r.assessment_id = a.id AND r.control_code = 'A.2.5.9' AND r.result_status = 'C')
FROM demo.core_dpacontract c JOIN demo.core_dpaassessment a ON a.assessment_code = 'G5-2024-0003'
WHERE c.contract_code = 'C-2024-003'
ON CONFLICT (contract_id, nombre) DO NOTHING;
INSERT INTO demo.g5_subencargado (contract_id, nombre, pais, servicio, garantias_transferencia, primera_evaluacion_id,
       ultima_evaluacion_id, nuevo_en_reevaluacion, aviso_garantizado)
SELECT c.id, 'Antifraude Digital Global Ltd.', 'Reino Unido', 'Puntuación de riesgo de transacciones', false, a.id, a.id, true,
       EXISTS (SELECT 1 FROM demo.core_dpacontrolresult r WHERE r.assessment_id = a.id AND r.control_code = 'A.2.5.9' AND r.result_status = 'C')
FROM demo.core_dpacontract c JOIN demo.core_dpaassessment a ON a.assessment_code = 'G5-2026-0005'
WHERE c.contract_code = 'C-2024-003'
ON CONFLICT (contract_id, nombre) DO NOTHING;
INSERT INTO demo.g5_subencargado (contract_id, nombre, pais, servicio, garantias_transferencia, primera_evaluacion_id,
       ultima_evaluacion_id, nuevo_en_reevaluacion, aviso_garantizado)
SELECT c.id, 'Hosting Académico Global Inc.', 'Estados Unidos', 'Alojamiento de la biblioteca digital', true, a.id, a.id, false,
       EXISTS (SELECT 1 FROM demo.core_dpacontrolresult r WHERE r.assessment_id = a.id AND r.control_code = 'A.2.5.9' AND r.result_status = 'C')
FROM demo.core_dpacontract c JOIN demo.core_dpaassessment a ON a.assessment_code = 'G5-2024-0009'
WHERE c.contract_code = 'C-2024-013'
ON CONFLICT (contract_id, nombre) DO NOTHING;
INSERT INTO demo.g5_subencargado (contract_id, nombre, pais, servicio, garantias_transferencia, primera_evaluacion_id,
       ultima_evaluacion_id, nuevo_en_reevaluacion, aviso_garantizado)
SELECT c.id, 'Almacenamiento Austral SpA', 'Chile', 'Centro de datos de respaldo', true, a.id, a.id, false,
       EXISTS (SELECT 1 FROM demo.core_dpacontrolresult r WHERE r.assessment_id = a.id AND r.control_code = 'A.2.5.9' AND r.result_status = 'C')
FROM demo.core_dpacontract c JOIN demo.core_dpaassessment a ON a.assessment_code = 'G5-2024-0010'
WHERE c.contract_code = 'C-2024-016'
ON CONFLICT (contract_id, nombre) DO NOTHING;
INSERT INTO demo.g5_subencargado (contract_id, nombre, pais, servicio, garantias_transferencia, primera_evaluacion_id,
       ultima_evaluacion_id, nuevo_en_reevaluacion, aviso_garantizado)
SELECT c.id, 'Modelos de Lenguaje Cloud Inc.', 'Estados Unidos', 'Inferencia del modelo de IA del chatbot', false, a.id, a.id, false,
       EXISTS (SELECT 1 FROM demo.core_dpacontrolresult r WHERE r.assessment_id = a.id AND r.control_code = 'A.2.5.9' AND r.result_status = 'C')
FROM demo.core_dpacontract c JOIN demo.core_dpaassessment a ON a.assessment_code = 'G5-2026-0001'
WHERE c.contract_code = 'C-2026-021'
ON CONFLICT (contract_id, nombre) DO NOTHING;
INSERT INTO demo.g5_subencargado (contract_id, nombre, pais, servicio, garantias_transferencia, primera_evaluacion_id,
       ultima_evaluacion_id, nuevo_en_reevaluacion, aviso_garantizado)
SELECT c.id, 'Nordic Cloud AB', 'Suecia', 'Alojamiento del repositorio de tesis', true, a.id, a.id, false,
       EXISTS (SELECT 1 FROM demo.core_dpacontrolresult r WHERE r.assessment_id = a.id AND r.control_code = 'A.2.5.9' AND r.result_status = 'C')
FROM demo.core_dpacontract c JOIN demo.core_dpaassessment a ON a.assessment_code = 'G5-2026-0006'
WHERE c.contract_code = 'C-2026-034'
ON CONFLICT (contract_id, nombre) DO NOTHING;
SELECT count(*) AS g5_derivadas FROM (SELECT demo.g5_derivar_ciclo(id) FROM demo.core_dpaassessment
  WHERE model_provider = 'sintetico' ORDER BY created_at) x;
-- Seguimiento sintético de las enmiendas: las de evaluaciones aprobadas con plazo anterior a octubre de 2026 se
-- cumplieron en su mayoría; una de cada ocho sigue pendiente y otra de cada ocho está en curso (regla fija, md5).
UPDATE demo.g5_remediacion m
   SET estado = CASE WHEN substr(md5(a.assessment_code || m.orden), 1, 1) IN ('0', '1') THEN 'P'
                     WHEN substr(md5(a.assessment_code || m.orden), 1, 1) IN ('2', '3') THEN 'E' ELSE 'C' END,
       actualizado_por = 'g5.oficial.datos', actualizado_at = (m.fecha_compromiso - 3)::timestamptz,
       nota = 'Seguimiento sintético (datos de demostración)'
  FROM demo.core_dpaassessment a
 WHERE a.id = m.assessment_id AND a.model_provider = 'sintetico' AND a.approval_status = 'A'
   AND m.estado = 'P' AND m.actualizado_por IS NULL AND m.fecha_compromiso < '2026-10-01';
COMMIT;
\else
\echo '[g5_02] Extensión del Agente 7 no instalada (G5_BD_EXTENSION=false): se omiten terceros y DPA.'
\endif
