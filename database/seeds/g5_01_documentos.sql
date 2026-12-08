-- =============================================================================
-- G5 · 01 · Gestión Documental del PIMS (core_document, core_documentversion y g5_*)
-- GENERADO por database/seeds/g5/generar_seeds.py a partir de datos_unsa.py: no editar a mano.
-- Datos SINTÉTICOS (responsables como cargos, sin nombres de personas; empresas y números de resolución ficticios;
-- correos en el dominio reservado .example). Fechas históricas fijas (nunca now()). Idempotente.
-- =============================================================================
\set ON_ERROR_STOP on

-- Requiere la migración 007 y g5_00_usuarios_provisional.sql (o el seed común de usuarios con los mismos username).
BEGIN;

-- LIN.PS4-001 · Alcance del Sistema de Gestión de Privacidad (PIMS) de la UNSA
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2019-12-16 09:00-05', '2026-05-18 09:00-05', false, 'LIN.PS4-001', 3.10, 'Alcance del Sistema de Gestión de Privacidad (PIMS) de la UNSA',
        'PR', 'V', 'Oficial de Datos Personales (DPO)', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), '2026-05-18 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2019-12-16 09:00-05', '2019-12-16 09:00-05', false, 1.00, 'pims/documentos/LIN.PS4-001/v1.00.pdf', 'Versión inicial: alcance limitado a admisión, matrícula y registro académico de la sede central (ISO/IEC 27701:2019).', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), d.id
FROM demo.core_document d WHERE d.code = 'LIN.PS4-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2019-12-16', 'RR N.° 1874-2019', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '1', 'Objetivo', 'Definir los límites del sistema de gestión de la información de privacidad de la UNSA conforme a ISO/IEC 27701:2019, como extensión del SGSI basado en ISO/IEC 27001:2013.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 1.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '2', 'Marco normativo', 'Ley N.° 29733; Reglamento aprobado por D.S. N.° 003-2013-JUS; ISO/IEC 27001:2013; ISO/IEC 27701:2019.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 1.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '3', 'Procesos incluidos', 'Admisión de pregrado; matrícula; registro académico y emisión de notas.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 1.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '4', 'Unidades orgánicas', 'Dirección Universitaria de Admisión; Dirección Universitaria de Formación Académica; Oficina Universitaria de Informática y Sistemas (OUIS); Secretaría General.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 1.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '5', 'Ubicaciones', 'Sede central de Arequipa (Cercado, áreas de Ingenierías, Biomédicas y Sociales).' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 1.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '6', 'Sistemas e infraestructura', 'Sistema académico y centro de datos propio de la OUIS; red institucional cableada.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 1.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '7', 'Rol frente a los datos personales', 'La UNSA actúa como responsable del tratamiento de los bancos de datos de postulantes y estudiantes.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 1.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '8', 'Terceros', 'No se incluyen proveedores ni encargados en esta versión.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 1.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '9', 'Exclusiones', 'Filiales; Escuela de Posgrado; investigación; Centro Médico; planillas del personal; servicios en la nube.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 1.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2022-08-22 09:00-05', '2022-08-22 09:00-05', false, 2.00, 'pims/documentos/LIN.PS4-001/v2.00.pdf', 'Incorpora educación virtual, pagos en línea, bienestar y planillas; filiales Camaná y Mollendo; nueva OTI (ROF 2022); servicios en nube.', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), d.id
FROM demo.core_document d WHERE d.code = 'LIN.PS4-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2022-08-22', 'RR N.° 0912-2022', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 2.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '1', 'Objetivo', 'Definir los límites del sistema de gestión de la información de privacidad de la UNSA conforme a ISO/IEC 27701:2019, como extensión del SGSI basado en ISO/IEC 27001:2013.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 2.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '2', 'Marco normativo', 'Ley N.° 29733; Reglamento aprobado por D.S. N.° 003-2013-JUS; D.U. N.° 006-2020 (Sistema Nacional de Transformación Digital); ISO/IEC 27001:2013; ISO/IEC 27701:2019.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 2.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '3', 'Procesos incluidos', 'Admisión de pregrado; matrícula; registro académico y emisión de notas; educación virtual (aulas virtuales); pagos en línea; bienestar universitario y Centro Médico; planillas CAS y docentes.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 2.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '4', 'Unidades orgánicas', 'Dirección Universitaria de Admisión; Dirección Universitaria de Formación Académica; Oficina de Tecnologías de la Información (OTI, ROF 2022); Secretaría General; Dirección de Bienestar Universitario; Subdirección de Recursos Humanos.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 2.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '5', 'Ubicaciones', 'Sede central de Arequipa; filiales de Camaná y Mollendo.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 2.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '6', 'Sistemas e infraestructura', 'Sistema académico; plataforma de aulas virtuales; pasarela de pagos; correo y colaboración en la nube; centro de datos de la OTI.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 2.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '7', 'Rol frente a los datos personales', 'La UNSA actúa como responsable del tratamiento; en convenios específicos con entidades públicas trata datos por encargo.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 2.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '8', 'Terceros', 'Proveedores de nube, pasarela de pagos y laboratorio clínico que tratan datos por cuenta de la UNSA.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 2.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '9', 'Exclusiones', 'Escuela de Posgrado; investigación; filial El Pedregal; videovigilancia.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 2.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2025-10-27 09:00-05', '2025-10-27 09:00-05', false, 3.00, 'pims/documentos/LIN.PS4-001/v3.00.pdf', 'Adecuación a ISO/IEC 27701:2025 y al D.S. N.° 016-2024-JUS; Oficial de Datos Personales (RR 0987-2025); rol de encargado; terceros con DPA obligatorio.', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), d.id
FROM demo.core_document d WHERE d.code = 'LIN.PS4-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2025-10-27', 'RCU N.° 0688-2025', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 3.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '1', 'Objetivo', 'Definir los límites del sistema de gestión de la información de privacidad (PIMS) de la UNSA conforme a ISO/IEC 27701:2025, norma de sistema de gestión independiente.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 3.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '2', 'Marco normativo', 'Ley N.° 29733; Reglamento aprobado por D.S. N.° 016-2024-JUS (vigente desde el 30/03/2025); D.U. N.° 006-2020; ISO/IEC 27701:2025; ISO/IEC 27002:2022.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 3.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '3', 'Procesos incluidos', 'Admisión de pregrado; matrícula; registro académico y emisión de notas; educación virtual (aulas virtuales); pagos en línea; bienestar universitario y Centro Médico; planillas CAS y docentes; grados y títulos; videovigilancia; atención de derechos ARCO.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 3.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '4', 'Unidades orgánicas', 'Dirección Universitaria de Admisión; Dirección Universitaria de Formación Académica; Oficina de Tecnologías de la Información (OTI); Secretaría General; Dirección de Bienestar Universitario; Subdirección de Recursos Humanos; Oficial de Datos Personales (RR N.° 0987-2025); Comité de Gobierno y Transformación Digital.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 3.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '5', 'Ubicaciones', 'Sede central de Arequipa; filiales de Camaná y Mollendo.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 3.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '6', 'Sistemas e infraestructura', 'Sistema académico; plataforma de aulas virtuales; pasarela de pagos; correo y colaboración en la nube; centro de datos de la OTI; respaldo en la nube; sistema de trámite documentario TRAMITED.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 3.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '7', 'Rol frente a los datos personales', 'La UNSA actúa como responsable del tratamiento (controles A.1) y como encargada cuando trata datos por cuenta de MINEDU o SUNEDU (controles A.2); aplica los controles de seguridad A.3.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 3.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '8', 'Terceros', 'Todo proveedor que trate datos personales por cuenta de la UNSA debe tener un contrato de encargo (DPA) evaluado y aprobado por el DPO y Legal antes del inicio del servicio (A.1.2.7).' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 3.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '9', 'Exclusiones', 'Escuela de Posgrado; investigación con datos anonimizados; filial El Pedregal.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 3.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2026-05-18 09:00-05', '2026-05-18 09:00-05', false, 3.10, 'pims/documentos/LIN.PS4-001/v3.10.pdf', 'Ajuste al Mapa de Procesos 2026 (RCU 0103-2026); incluye la filial El Pedregal, la Escuela de Posgrado, M3 Gestión de la Investigación (fondos institucionales) y el uso de IA con datos personales.', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), d.id
FROM demo.core_document d WHERE d.code = 'LIN.PS4-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2026-05-18', 'RCU N.° 0331-2026', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 3.10
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '1', 'Objetivo', 'Definir los límites del sistema de gestión de la información de privacidad (PIMS) de la UNSA conforme a ISO/IEC 27701:2025, norma de sistema de gestión independiente.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 3.10
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '2', 'Marco normativo', 'Ley N.° 29733; Reglamento aprobado por D.S. N.° 016-2024-JUS (vigente desde el 30/03/2025); D.U. N.° 006-2020; ISO/IEC 27701:2025; ISO/IEC 27002:2022.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 3.10
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '3', 'Procesos incluidos', 'Procesos M1 Formación Profesional (pregrado y Escuela de Posgrado: admisión, matrícula y registro académico), M2 Bienestar Universitario y M3 Gestión de la Investigación (registro de investigadores y proyectos con fondos institucionales); S3 Recursos Humanos; S4 Tecnologías de la Información; S5 Atención al Ciudadano y Gestión Documental (Mapa de Procesos, RCU N.° 0103-2026); incluye el uso de inteligencia artificial con datos personales.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 3.10
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '4', 'Unidades orgánicas', 'Dirección Universitaria de Admisión; Dirección Universitaria de Formación Académica; Escuela de Posgrado; Vicerrectorado de Investigación; Oficina de Tecnologías de la Información (OTI); Secretaría General; Dirección de Bienestar Universitario; Subdirección de Recursos Humanos; Oficial de Datos Personales (RR N.° 0987-2025); Comité de Gobierno y Transformación Digital.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 3.10
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '5', 'Ubicaciones', 'Sede central de Arequipa; filiales de Camaná, Mollendo y El Pedregal.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 3.10
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '6', 'Sistemas e infraestructura', 'Sistema académico; plataforma de aulas virtuales; pasarela de pagos; correo y colaboración en la nube; centro de datos de la OTI; respaldo en la nube; sistema de trámite documentario TRAMITED.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 3.10
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '7', 'Rol frente a los datos personales', 'La UNSA actúa como responsable del tratamiento (controles A.1) y como encargada cuando trata datos por cuenta de MINEDU o SUNEDU (controles A.2); aplica los controles de seguridad A.3.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 3.10
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '8', 'Terceros', 'Todo proveedor que trate datos personales por cuenta de la UNSA debe tener un contrato de encargo (DPA) evaluado y aprobado por el DPO y Legal antes del inicio del servicio (A.1.2.7).' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 3.10
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '9', 'Exclusiones', 'Repositorios de proyectos de investigación con financiamiento externo cuyo tratamiento determina la entidad financiadora (corresponsabilidad evaluada caso por caso, A.1.2.8).' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS4-001' AND v.version = 3.10
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'LIN', 'S4', 'Comité de Gobierno y Transformación Digital', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'PUBLICO', 'RCU N.° 0331-2026',
       12, '2027-05-18', NULL,
       ARRAY['4.3']::text[], NULL, true
FROM demo.core_document d WHERE d.code = 'LIN.PS4-001'
ON CONFLICT (document_id) DO NOTHING;

-- POL.PS4-001 · Política de Protección de Datos Personales de la UNSA
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2020-03-09 09:00-05', '2026-03-16 09:00-05', false, 'POL.PS4-001', 2.10, 'Política de Protección de Datos Personales de la UNSA',
        'PO', 'V', 'Oficial de Datos Personales (DPO)', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), '2026-03-16 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2020-03-09 09:00-05', '2020-03-09 09:00-05', false, 1.00, 'pims/documentos/POL.PS4-001/v1.00.pdf', 'Primera política de protección de datos personales (Ley 29733 y D.S. 003-2013-JUS).', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), d.id
FROM demo.core_document d WHERE d.code = 'POL.PS4-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2020-03-09', 'RCU N.° 0154-2020', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'POL.PS4-001' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '1', 'Compromiso', 'La UNSA trata los datos personales de su comunidad conforme a la Ley N.° 29733.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'POL.PS4-001' AND v.version = 1.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '2', 'Principios', 'Legalidad, consentimiento, finalidad, proporcionalidad, calidad y seguridad.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'POL.PS4-001' AND v.version = 1.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '3', 'Derechos de los titulares', 'Acceso, rectificación, cancelación y oposición ante Secretaría General.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'POL.PS4-001' AND v.version = 1.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '4', 'Seguridad', 'Medidas de seguridad según la Directiva de Seguridad de la ANPD.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'POL.PS4-001' AND v.version = 1.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '5', 'Responsable', 'Secretaría General.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'POL.PS4-001' AND v.version = 1.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2023-02-13 09:00-05', '2023-02-13 09:00-05', false, 2.00, 'pims/documentos/POL.PS4-001/v2.00.pdf', 'Agrega tratamiento en entornos virtuales, transferencias internacionales a proveedores en nube y canal ARCO digital.', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), d.id
FROM demo.core_document d WHERE d.code = 'POL.PS4-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2023-02-13', 'RCU N.° 0098-2023', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'POL.PS4-001' AND v.version = 2.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '1', 'Compromiso', 'La UNSA trata los datos personales de su comunidad conforme a la Ley N.° 29733, también en entornos virtuales.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'POL.PS4-001' AND v.version = 2.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '2', 'Principios', 'Legalidad, consentimiento, finalidad, proporcionalidad, calidad y seguridad.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'POL.PS4-001' AND v.version = 2.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '3', 'Derechos de los titulares', 'Acceso, rectificación, cancelación y oposición por mesa de partes virtual.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'POL.PS4-001' AND v.version = 2.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '4', 'Seguridad', 'Medidas de seguridad según la Directiva de Seguridad de la ANPD; cifrado en servicios en la nube.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'POL.PS4-001' AND v.version = 2.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '5', 'Responsable', 'Secretaría General con apoyo de la OTI.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'POL.PS4-001' AND v.version = 2.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '6', 'Transferencias', 'Transferencias internacionales solo a proveedores con garantías contractuales.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'POL.PS4-001' AND v.version = 2.00
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2026-03-16 09:00-05', '2026-03-16 09:00-05', false, 2.10, 'pims/documentos/POL.PS4-001/v2.10.pdf', 'Adecuación al D.S. N.° 016-2024-JUS (notificación de incidentes en 48 h) y a ISO/IEC 27701:2025 §5.2.', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), d.id
FROM demo.core_document d WHERE d.code = 'POL.PS4-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2026-03-16', 'RCU N.° 0187-2026', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'POL.PS4-001' AND v.version = 2.10
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '1', 'Compromiso', 'La UNSA trata los datos personales de su comunidad conforme a la Ley N.° 29733 y su Reglamento (D.S. N.° 016-2024-JUS), también en entornos virtuales.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'POL.PS4-001' AND v.version = 2.10
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '2', 'Principios', 'Legalidad, consentimiento, finalidad, proporcionalidad, calidad, seguridad y responsabilidad proactiva.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'POL.PS4-001' AND v.version = 2.10
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '3', 'Derechos de los titulares', 'Acceso, rectificación, cancelación, oposición y portabilidad por mesa de partes virtual, en los plazos del art. 69 del Reglamento.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'POL.PS4-001' AND v.version = 2.10
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '4', 'Seguridad', 'Controles A.3 de ISO/IEC 27701:2025; notificación de incidentes a la ANPD en 48 horas.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'POL.PS4-001' AND v.version = 2.10
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '5', 'Responsable', 'Oficial de Datos Personales (RR N.° 0987-2025), con el Comité de Gobierno y Transformación Digital.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'POL.PS4-001' AND v.version = 2.10
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_documentversion_section (version_id, numero, titulo, contenido)
SELECT v.id, '6', 'Transferencias', 'Transferencias internacionales solo a proveedores con contrato de encargo (DPA) aprobado.' FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'POL.PS4-001' AND v.version = 2.10
ON CONFLICT (version_id, numero) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'POL', 'S4', 'Comité de Gobierno y Transformación Digital', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'PUBLICO', 'RCU N.° 0187-2026',
       12, '2027-03-16', NULL,
       ARRAY['5.2', 'A.1.2.2']::text[], NULL, true
FROM demo.core_document d WHERE d.code = 'POL.PS4-001'
ON CONFLICT (document_id) DO NOTHING;

-- DIR.PS4-002 · Directiva de atención de solicitudes de derechos ARCO
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2021-07-12 09:00-05', '2025-07-21 09:00-05', false, 'DIR.PS4-002', 2.00, 'Directiva de atención de solicitudes de derechos ARCO',
        'PR', 'V', 'Oficial de Datos Personales (DPO)', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), '2025-07-21 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2021-07-12 09:00-05', '2021-07-12 09:00-05', false, 1.00, 'pims/documentos/DIR.PS4-002/v1.00.pdf', 'Procedimiento inicial de atención de derechos de acceso, rectificación, cancelación y oposición.', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), d.id
FROM demo.core_document d WHERE d.code = 'DIR.PS4-002'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2021-07-12', 'RCU N.° 0402-2021', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'DIR.PS4-002' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2025-07-21 09:00-05', '2025-07-21 09:00-05', false, 2.00, 'pims/documentos/DIR.PS4-002/v2.00.pdf', 'Plazos del art. 69 del nuevo reglamento y atención por mesa de partes digital.', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), d.id
FROM demo.core_document d WHERE d.code = 'DIR.PS4-002'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2025-07-21', 'RCU N.° 0512-2025', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'DIR.PS4-002' AND v.version = 2.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'DIR', 'S4', 'Comité de Gobierno y Transformación Digital', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'INTERNO', 'RCU N.° 0512-2025',
       24, '2027-07-21', NULL,
       ARRAY['A.1.3.2', 'A.1.3.9']::text[], NULL, true
FROM demo.core_document d WHERE d.code = 'DIR.PS4-002'
ON CONFLICT (document_id) DO NOTHING;

-- DIR.PS4-002-F01 · Formulario de solicitud de derechos ARCO
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2025-07-21 09:00-05', '2025-07-21 09:00-05', false, 'DIR.PS4-002-F01', 1.00, 'Formulario de solicitud de derechos ARCO',
        'FO', 'V', 'Oficial de Datos Personales (DPO)', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), '2025-07-21 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2025-07-21 09:00-05', '2025-07-21 09:00-05', false, 1.00, 'pims/documentos/DIR.PS4-002-F01/v1.00.pdf', 'Formato anexo a la DIR.PS4-002 v2.00.', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), d.id
FROM demo.core_document d WHERE d.code = 'DIR.PS4-002-F01'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2025-07-21', 'RCU N.° 0512-2025', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'DIR.PS4-002-F01' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'FOR', 'S4', 'Comité de Gobierno y Transformación Digital', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'PUBLICO', 'RCU N.° 0512-2025',
       24, '2027-07-21', (SELECT id FROM demo.core_document WHERE code = 'DIR.PS4-002'),
       ARRAY['A.1.3.9']::text[], NULL, true
FROM demo.core_document d WHERE d.code = 'DIR.PS4-002-F01'
ON CONFLICT (document_id) DO NOTHING;

-- DIR.PE2-001 · Directiva Documento Normativo Institucional
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2026-11-18 09:00-05', '2026-11-18 09:00-05', false, 'DIR.PE2-001', 1.00, 'Directiva Documento Normativo Institucional',
        'PR', 'V', 'Jefe de la Unidad de Modernización', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.um'), '2026-11-18 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2026-11-18 09:00-05', '2026-11-18 09:00-05', false, 1.00, 'pims/documentos/DIR.PE2-001/v1.00.pdf', 'Aprobación: estructura, codificación, revisión (máx. 2 años) y difusión de documentos normativos.', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.um'), d.id
FROM demo.core_document d WHERE d.code = 'DIR.PE2-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2026-11-18', 'RCU N.° 0592-2026', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'DIR.PE2-001' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'DIR', 'E2', 'Oficina de Planeamiento, Presupuesto y Modernización', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.um'), 'PUBLICO', 'RCU N.° 0592-2026',
       24, '2028-11-18', NULL,
       ARRAY['7.5.2', '7.5.3']::text[], 'UNSA_B_RCU-0592-2026_Directiva-008-2026-Documento-Normativo-Institucional.pdf', false
FROM demo.core_document d WHERE d.code = 'DIR.PE2-001'
ON CONFLICT (document_id) DO NOTHING;

-- DIR.PS5-002 · Procedimiento de control de la información documentada del PIMS
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2024-08-19 09:00-05', '2026-11-30 09:00-05', false, 'DIR.PS5-002', 2.00, 'Procedimiento de control de la información documentada del PIMS',
        'PR', 'V', 'Jefe de la Unidad de Modernización', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.um'), '2026-11-30 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2024-08-19 09:00-05', '2024-08-19 09:00-05', false, 1.00, 'pims/documentos/DIR.PS5-002/v1.00.pdf', 'Control de documentos y registros del PIMS: aprobación, versiones, retención.', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.um'), d.id
FROM demo.core_document d WHERE d.code = 'DIR.PS5-002'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2024-08-19', 'RCU N.° 0577-2024', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'DIR.PS5-002' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2026-11-30 09:00-05', '2026-11-30 09:00-05', false, 2.00, 'pims/documentos/DIR.PS5-002/v2.00.pdf', 'Alineado con la DIR.PE2-001: codificación TIPO.P<proceso>-NNN, revisión máxima de 2 años y registro Anexo II.', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.um'), d.id
FROM demo.core_document d WHERE d.code = 'DIR.PS5-002'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2026-11-30', 'RCU N.° 0619-2026', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'DIR.PS5-002' AND v.version = 2.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'DIR', 'S5', 'Oficina de Planeamiento, Presupuesto y Modernización', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.um'), 'INTERNO', 'RCU N.° 0619-2026',
       24, '2028-11-30', NULL,
       ARRAY['7.5.2', '7.5.3']::text[], NULL, true
FROM demo.core_document d WHERE d.code = 'DIR.PS5-002'
ON CONFLICT (document_id) DO NOTHING;

-- DIR.PS5-002-F01 · Lista maestra de documentos del PIMS
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2026-11-30 09:00-05', '2026-11-30 09:00-05', false, 'DIR.PS5-002-F01', 1.00, 'Lista maestra de documentos del PIMS',
        'FO', 'V', 'Jefe de la Unidad de Modernización', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.um'), '2026-11-30 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2026-11-30 09:00-05', '2026-11-30 09:00-05', false, 1.00, 'pims/documentos/DIR.PS5-002-F01/v1.00.pdf', 'Formato anexo (estructura del Anexo II de la DIR.PE2-001 más campos del PIMS).', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.um'), d.id
FROM demo.core_document d WHERE d.code = 'DIR.PS5-002-F01'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2026-11-30', 'RCU N.° 0619-2026', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'DIR.PS5-002-F01' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'FOR', 'S5', 'Oficina de Planeamiento, Presupuesto y Modernización', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.um'), 'INTERNO', 'RCU N.° 0619-2026',
       24, '2028-11-30', (SELECT id FROM demo.core_document WHERE code = 'DIR.PS5-002'),
       ARRAY['7.5.3']::text[], NULL, true
FROM demo.core_document d WHERE d.code = 'DIR.PS5-002-F01'
ON CONFLICT (document_id) DO NOTHING;

-- LIN.PE2-002 · Mapa de Procesos Institucional de la UNSA
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2019-10-14 09:00-05', '2026-03-11 09:00-05', false, 'LIN.PE2-002', 2.00, 'Mapa de Procesos Institucional de la UNSA',
        'PR', 'V', 'Jefe de la Unidad de Modernización', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.um'), '2026-03-11 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2019-10-14 09:00-05', '2019-10-14 09:00-05', false, 1.00, 'pims/documentos/LIN.PE2-002/v1.00.pdf', 'Mapa de procesos nivel 0 (ROF 2016).', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.um'), d.id
FROM demo.core_document d WHERE d.code = 'LIN.PE2-002'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2019-10-14', 'RCU N.° 0679-2019', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PE2-002' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2026-03-11 09:00-05', '2026-03-11 09:00-05', false, 2.00, 'pims/documentos/LIN.PE2-002/v2.00.pdf', 'Actualización al ROF 2022 y al PEI 2025-2030 (Norma Técnica 002-2025-PCM/SGP).', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.um'), d.id
FROM demo.core_document d WHERE d.code = 'LIN.PE2-002'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2026-03-11', 'RCU N.° 0103-2026', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PE2-002' AND v.version = 2.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'LIN', 'E2', 'Oficina de Planeamiento, Presupuesto y Modernización', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.um'), 'PUBLICO', 'RCU N.° 0103-2026',
       24, '2028-03-11', NULL,
       ARRAY['4.1']::text[], 'UNSA_C_RCU-0103-2026_Mapa-de-Procesos.pdf', false
FROM demo.core_document d WHERE d.code = 'LIN.PE2-002'
ON CONFLICT (document_id) DO NOTHING;

-- PLN.PE1-001 · Plan Estratégico Institucional (PEI)
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2017-12-11 09:00-05', '2024-12-02 09:00-05', false, 'PLN.PE1-001', 6.00, 'Plan Estratégico Institucional (PEI)',
        'PR', 'V', 'Jefa de la Oficina de Planeamiento, Presupuesto y Modernización', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oppm'), '2024-12-02 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2017-12-11 09:00-05', '2017-12-11 09:00-05', false, 1.00, 'pims/documentos/PLN.PE1-001/v1.00.pdf', 'PEI 2018-2020.', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oppm'), d.id
FROM demo.core_document d WHERE d.code = 'PLN.PE1-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2017-12-11', 'RCU N.° 874-2017', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'PLN.PE1-001' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2021-04-26 09:00-05', '2021-04-26 09:00-05', false, 2.00, 'pims/documentos/PLN.PE1-001/v2.00.pdf', 'PEI ampliado 2018-2024.', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oppm'), d.id
FROM demo.core_document d WHERE d.code = 'PLN.PE1-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2021-04-26', 'RR N.° 0387-2021', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'PLN.PE1-001' AND v.version = 2.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2022-03-07 09:00-05', '2022-03-07 09:00-05', false, 3.00, 'pims/documentos/PLN.PE1-001/v3.00.pdf', 'PEI 2022-2025.', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oppm'), d.id
FROM demo.core_document d WHERE d.code = 'PLN.PE1-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2022-03-07', 'RCU N.° 0105-2022', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'PLN.PE1-001' AND v.version = 3.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2023-06-20 09:00-05', '2023-06-20 09:00-05', false, 4.00, 'pims/documentos/PLN.PE1-001/v4.00.pdf', 'PEI 2022-2026 ampliado.', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oppm'), d.id
FROM demo.core_document d WHERE d.code = 'PLN.PE1-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2023-06-20', 'RCU N.° 0277-2023', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'PLN.PE1-001' AND v.version = 4.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2024-05-13 09:00-05', '2024-05-13 09:00-05', false, 5.00, 'pims/documentos/PLN.PE1-001/v5.00.pdf', 'Ampliación del PEI al periodo 2022-2027.', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oppm'), d.id
FROM demo.core_document d WHERE d.code = 'PLN.PE1-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2024-05-13', 'RR N.° 0536-2024', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'PLN.PE1-001' AND v.version = 5.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2024-12-02 09:00-05', '2024-12-02 09:00-05', false, 6.00, 'pims/documentos/PLN.PE1-001/v6.00.pdf', 'PEI 2025-2030 (verificado por CEPLAN).', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oppm'), d.id
FROM demo.core_document d WHERE d.code = 'PLN.PE1-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2024-12-02', 'RCU N.° 0551-2024', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'PLN.PE1-001' AND v.version = 6.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'PLN', 'E1', 'Oficina de Planeamiento, Presupuesto y Modernización', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oppm'), 'PUBLICO', 'RCU N.° 0551-2024',
       NULL, '2027-06-30', NULL,
       ARRAY['4.1', '6.2']::text[], 'UNSA_C_RCU-0551-2024_PEI-2025-2030.pdf', false
FROM demo.core_document d WHERE d.code = 'PLN.PE1-001'
ON CONFLICT (document_id) DO NOTHING;

-- PLN.PE1-002 · Plan Operativo Institucional Multianual 2026-2028
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2025-06-30 09:00-05', '2026-04-27 09:00-05', false, 'PLN.PE1-002', 2.00, 'Plan Operativo Institucional Multianual 2026-2028',
        'PR', 'V', 'Jefa de la Oficina de Planeamiento, Presupuesto y Modernización', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oppm'), '2026-04-27 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2025-06-30 09:00-05', '2025-06-30 09:00-05', false, 1.00, 'pims/documentos/PLN.PE1-002/v1.00.pdf', 'Aprobación del POI multianual 2026-2028.', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oppm'), d.id
FROM demo.core_document d WHERE d.code = 'PLN.PE1-002'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2025-06-30', 'RR N.° 0617-2025', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'PLN.PE1-002' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2026-04-27 09:00-05', '2026-04-27 09:00-05', false, 2.00, 'pims/documentos/PLN.PE1-002/v2.00.pdf', 'POI multianual 2026-2028 consistente con el presupuesto.', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oppm'), d.id
FROM demo.core_document d WHERE d.code = 'PLN.PE1-002'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2026-04-27', 'RR N.° 0790-2026', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'PLN.PE1-002' AND v.version = 2.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'PLN', 'E1', 'Oficina de Planeamiento, Presupuesto y Modernización', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oppm'), 'PUBLICO', 'RR N.° 0790-2026',
       12, '2027-04-27', NULL,
       ARRAY['6.2']::text[], 'UNSA_C_RR-0790-2026_POI-Multianual-2026-2028.pdf', false
FROM demo.core_document d WHERE d.code = 'PLN.PE1-002'
ON CONFLICT (document_id) DO NOTHING;

-- RG.PM1-001 · Reglamento de Admisión de Pregrado
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2026-02-16 09:00-05', '2026-02-16 09:00-05', false, 'RG.PM1-001', 1.00, 'Reglamento de Admisión de Pregrado',
        'PR', 'V', 'Director Universitario de Admisión', (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.admision'), '2026-02-16 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2026-02-16 09:00-05', '2026-02-16 09:00-05', false, 1.00, 'pims/documentos/RG.PM1-001/v1.00.pdf', 'Reglamento vigente de admisión (tratamiento de datos de postulantes).', (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.admision'), d.id
FROM demo.core_document d WHERE d.code = 'RG.PM1-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2026-02-16', 'RCU N.° 0085-2026', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'RG.PM1-001' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'RG', 'M1', 'Dirección Universitaria de Admisión', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.admision'), 'PUBLICO', 'RCU N.° 0085-2026',
       24, '2028-02-16', NULL,
       ARRAY['A.1.2.2', 'A.1.4.2']::text[], 'UNSA_C_RCU-0085-2026_Reglamento-Admision-Pregrado.pdf', false
FROM demo.core_document d WHERE d.code = 'RG.PM1-001'
ON CONFLICT (document_id) DO NOTHING;

-- RG.PM1-002 · Reglamento de Matrícula
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2020-02-24 09:00-05', '2026-01-12 09:00-05', false, 'RG.PM1-002', 2.00, 'Reglamento de Matrícula',
        'PR', 'V', 'Directora Universitaria de Formación Académica', (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.academico'), '2026-01-12 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2020-02-24 09:00-05', '2020-02-24 09:00-05', false, 1.00, 'pims/documentos/RG.PM1-002/v1.00.pdf', 'Reglamento de matrícula.', (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.academico'), d.id
FROM demo.core_document d WHERE d.code = 'RG.PM1-002'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2020-02-24', 'RCU N.° 0127-2020', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'RG.PM1-002' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2026-01-12 09:00-05', '2026-01-12 09:00-05', false, 2.00, 'pims/documentos/RG.PM1-002/v2.00.pdf', 'Modificación: matrícula virtual y validación de identidad.', (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.academico'), d.id
FROM demo.core_document d WHERE d.code = 'RG.PM1-002'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2026-01-12', 'RCU N.° 0009-2026', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'RG.PM1-002' AND v.version = 2.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'RG', 'M1', 'Vicerrectorado Académico', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.academico'), 'PUBLICO', 'RCU N.° 0009-2026',
       24, '2028-01-12', NULL,
       ARRAY['A.1.2.2']::text[], 'UNSA_C_RCU-0009-2026_Reglamento-Matricula-modificacion.pdf', false
FROM demo.core_document d WHERE d.code = 'RG.PM1-002'
ON CONFLICT (document_id) DO NOTHING;

-- RG.PM1-003 · Reglamento de Grados y Títulos
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2026-07-06 09:00-05', '2026-07-06 09:00-05', false, 'RG.PM1-003', 1.00, 'Reglamento de Grados y Títulos',
        'PR', 'V', 'Directora Universitaria de Formación Académica', (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.academico'), '2026-07-06 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2026-07-06 09:00-05', '2026-07-06 09:00-05', false, 1.00, 'pims/documentos/RG.PM1-003/v1.00.pdf', 'Reglamento vigente (registro en SUNEDU).', (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.academico'), d.id
FROM demo.core_document d WHERE d.code = 'RG.PM1-003'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2026-07-06', 'RCU N.° 0450-2026', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'RG.PM1-003' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'RG', 'M1', 'Vicerrectorado Académico', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.academico'), 'PUBLICO', 'RCU N.° 0450-2026',
       24, '2028-07-06', NULL,
       ARRAY['A.1.5.2']::text[], 'UNSA_C_RCU-0450-2026_Reglamento-Grados-Titulos.pdf', false
FROM demo.core_document d WHERE d.code = 'RG.PM1-003'
ON CONFLICT (document_id) DO NOTHING;

-- DIR.PS1-001 · Directiva de contratación de proveedores que tratan datos personales
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2023-06-05 09:00-05', '2025-09-22 09:00-05', false, 'DIR.PS1-001', 2.00, 'Directiva de contratación de proveedores que tratan datos personales',
        'PR', 'V', 'Jefe de la Unidad de Abastecimiento', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.abastecimiento'), '2025-09-22 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2023-06-05 09:00-05', '2023-06-05 09:00-05', false, 1.00, 'pims/documentos/DIR.PS1-001/v1.00.pdf', 'Exige cláusulas de encargo de tratamiento en contratos con proveedores.', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.abastecimiento'), d.id
FROM demo.core_document d WHERE d.code = 'DIR.PS1-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2023-06-05', 'RCU N.° 0361-2023', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'DIR.PS1-001' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2025-09-22 09:00-05', '2025-09-22 09:00-05', false, 2.00, 'pims/documentos/DIR.PS1-001/v2.00.pdf', 'Cláusulas DPA mínimas según ISO/IEC 27701:2025 (A.1.2.7, A.2.5.7-A.2.5.9) y aviso de incidentes en 48 h.', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.abastecimiento'), d.id
FROM demo.core_document d WHERE d.code = 'DIR.PS1-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2025-09-22', 'RCU N.° 0640-2025', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'DIR.PS1-001' AND v.version = 2.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'DIR', 'S1', 'Dirección General de Administración', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.abastecimiento'), 'INTERNO', 'RCU N.° 0640-2025',
       24, '2027-09-22', NULL,
       ARRAY['A.1.2.7', 'A.1.5.2', 'A.3.10']::text[], NULL, true
FROM demo.core_document d WHERE d.code = 'DIR.PS1-001'
ON CONFLICT (document_id) DO NOTHING;

-- DIR.PS1-001-F01 · Modelo de cláusulas de encargo de tratamiento (DPA)
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2025-09-22 09:00-05', '2025-09-22 09:00-05', false, 'DIR.PS1-001-F01', 1.00, 'Modelo de cláusulas de encargo de tratamiento (DPA)',
        'FO', 'V', 'Jefe de la Unidad de Abastecimiento', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.abastecimiento'), '2025-09-22 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2025-09-22 09:00-05', '2025-09-22 09:00-05', false, 1.00, 'pims/documentos/DIR.PS1-001-F01/v1.00.pdf', 'Formato anexo a la DIR.PS1-001 v2.00.', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.abastecimiento'), d.id
FROM demo.core_document d WHERE d.code = 'DIR.PS1-001-F01'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2025-09-22', 'RCU N.° 0640-2025', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'DIR.PS1-001-F01' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'FOR', 'S1', 'Dirección General de Administración', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.abastecimiento'), 'INTERNO', 'RCU N.° 0640-2025',
       24, '2027-09-22', (SELECT id FROM demo.core_document WHERE code = 'DIR.PS1-001'),
       ARRAY['A.1.2.7']::text[], NULL, true
FROM demo.core_document d WHERE d.code = 'DIR.PS1-001-F01'
ON CONFLICT (document_id) DO NOTHING;

-- DIR.PS4-005 · Directiva de uso responsable de inteligencia artificial con datos personales
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2026-08-24 09:00-05', '2026-08-24 09:00-05', false, 'DIR.PS4-005', 1.00, 'Directiva de uso responsable de inteligencia artificial con datos personales',
        'PR', 'V', 'Oficial de Inteligencia Artificial', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.ia'), '2026-08-24 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2026-08-24 09:00-05', '2026-08-24 09:00-05', false, 1.00, 'pims/documentos/DIR.PS4-005/v1.00.pdf', 'Reglas para usar IA con datos personales (evaluación previa, minimización, revisión humana).', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.ia'), d.id
FROM demo.core_document d WHERE d.code = 'DIR.PS4-005'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2026-08-24', 'RCU N.° 0520-2026', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'DIR.PS4-005' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'DIR', 'S4', 'Oficina de Tecnologías de la Información', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.ia'), 'INTERNO', 'RCU N.° 0520-2026',
       24, '2028-08-24', NULL,
       ARRAY['A.1.4.2', 'A.1.2.6']::text[], NULL, true
FROM demo.core_document d WHERE d.code = 'DIR.PS4-005'
ON CONFLICT (document_id) DO NOTHING;

-- PT.PM1-003 · Protocolo de custodia de expedientes de admisión - Filial Mollendo
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2025-03-17 09:00-05', '2025-03-17 09:00-05', false, 'PT.PM1-003', 1.00, 'Protocolo de custodia de expedientes de admisión - Filial Mollendo',
        'PR', 'V', 'Coordinadora de la Filial Mollendo', (SELECT id FROM demo.auth_user WHERE username = 'g5.coord.mollendo'), '2025-03-17 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2025-03-17 09:00-05', '2025-03-17 09:00-05', false, 1.00, 'pims/documentos/PT.PM1-003/v1.00.pdf', 'Custodia física y digital de expedientes de postulantes en la filial.', (SELECT id FROM demo.auth_user WHERE username = 'g5.coord.mollendo'), d.id
FROM demo.core_document d WHERE d.code = 'PT.PM1-003'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2025-03-17', 'RD N.° 012-2025-FM', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'PT.PM1-003' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'PT', 'M1', 'Filial Mollendo', 'Mollendo', (SELECT id FROM demo.auth_user WHERE username = 'g5.coord.mollendo'), 'INTERNO', 'RD N.° 012-2025-FM',
       24, '2027-03-17', NULL,
       ARRAY['A.3.6']::text[], NULL, true
FROM demo.core_document d WHERE d.code = 'PT.PM1-003'
ON CONFLICT (document_id) DO NOTHING;

-- DIR.PS4-003 · Directiva de gestión de incidentes de seguridad y brechas de datos personales
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2022-05-23 09:00-05', '2026-10-19 09:00-05', false, 'DIR.PS4-003', 2.00, 'Directiva de gestión de incidentes de seguridad y brechas de datos personales',
        'PR', 'R', 'Oficial de Seguridad y Confianza Digital', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.seguridad'), '2022-05-23 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2022-05-23 09:00-05', '2022-05-23 09:00-05', false, 1.00, 'pims/documentos/DIR.PS4-003/v1.00.pdf', 'Gestión de incidentes de seguridad de la información.', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.seguridad'), d.id
FROM demo.core_document d WHERE d.code = 'DIR.PS4-003'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2022-05-23', 'RCU N.° 0298-2022', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'DIR.PS4-003' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2026-10-19 09:00-05', '2026-10-19 09:00-05', false, 2.00, 'pims/documentos/DIR.PS4-003/v2.00.pdf', 'Borrador: notificación a la ANPD en 48 h (art. 34 del D.S. 016-2024-JUS) y registro de brechas.', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.seguridad'), d.id
FROM demo.core_document d WHERE d.code = 'DIR.PS4-003'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'R', NULL, NULL, NULL
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'DIR.PS4-003' AND v.version = 2.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'DIR', 'S4', 'Oficina de Tecnologías de la Información', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.seguridad'), 'INTERNO', 'RCU N.° 0298-2022',
       24, '2024-05-23', NULL,
       ARRAY['A.3.11', 'A.3.12']::text[], NULL, true
FROM demo.core_document d WHERE d.code = 'DIR.PS4-003'
ON CONFLICT (document_id) DO NOTHING;

-- INS.PS4-001 · Instructivo de clasificación y etiquetado de la información
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2025-01-27 09:00-05', '2025-01-27 09:00-05', false, 'INS.PS4-001', 1.00, 'Instructivo de clasificación y etiquetado de la información',
        'IN', 'V', 'Oficial de Seguridad y Confianza Digital', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.seguridad'), '2025-01-27 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2025-01-27 09:00-05', '2025-01-27 09:00-05', false, 1.00, 'pims/documentos/INS.PS4-001/v1.00.pdf', 'Niveles Público / Interno / Restringido y etiquetado de documentos y correos.', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.seguridad'), d.id
FROM demo.core_document d WHERE d.code = 'INS.PS4-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2025-01-27', 'RD N.° 004-2025-OTI', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'INS.PS4-001' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'INS', 'S4', 'Oficina de Tecnologías de la Información', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.seguridad'), 'INTERNO', 'RD N.° 004-2025-OTI',
       24, '2027-01-27', NULL,
       ARRAY['A.3.5', 'A.3.6']::text[], NULL, true
FROM demo.core_document d WHERE d.code = 'INS.PS4-001'
ON CONFLICT (document_id) DO NOTHING;

-- GT.PS4-001 · Guía técnica de anonimización y seudonimización
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2023-04-10 09:00-05', '2025-06-16 09:00-05', false, 'GT.PS4-001', 1.10, 'Guía técnica de anonimización y seudonimización',
        'PR', 'V', 'Oficial de Seguridad y Confianza Digital', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.seguridad'), '2025-06-16 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2023-04-10 09:00-05', '2023-04-10 09:00-05', false, 1.00, 'pims/documentos/GT.PS4-001/v1.00.pdf', 'Técnicas para publicar estadísticas y compartir datos de investigación sin identificar personas.', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.seguridad'), d.id
FROM demo.core_document d WHERE d.code = 'GT.PS4-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2023-04-10', 'RD N.° 021-2023-OTI', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'GT.PS4-001' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2025-06-16 09:00-05', '2025-06-16 09:00-05', false, 1.10, 'pims/documentos/GT.PS4-001/v1.10.pdf', 'Agrega seudonimización de conjuntos de datos usados para entrenar o probar modelos de IA.', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.seguridad'), d.id
FROM demo.core_document d WHERE d.code = 'GT.PS4-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2025-06-16', 'RD N.° 018-2025-OTI', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'GT.PS4-001' AND v.version = 1.10
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'GT', 'S4', 'Oficina de Tecnologías de la Información', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.seguridad'), 'INTERNO', 'RD N.° 018-2025-OTI',
       24, '2027-06-16', NULL,
       ARRAY['A.1.4.4', 'A.1.4.5']::text[], NULL, true
FROM demo.core_document d WHERE d.code = 'GT.PS4-001'
ON CONFLICT (document_id) DO NOTHING;

-- PLN.PE2-003 · Plan de Gobierno Digital de la UNSA
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2023-03-20 09:00-05', '2026-11-09 09:00-05', false, 'PLN.PE2-003', 2.00, 'Plan de Gobierno Digital de la UNSA',
        'PR', 'R', 'Coordinadora del Comité de Gobierno y Transformación Digital', (SELECT id FROM demo.auth_user WHERE username = 'g5.coord.gtd'), '2023-03-20 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2023-03-20 09:00-05', '2023-03-20 09:00-05', false, 1.00, 'pims/documentos/PLN.PE2-003/v1.00.pdf', 'Plan de Gobierno Digital.', (SELECT id FROM demo.auth_user WHERE username = 'g5.coord.gtd'), d.id
FROM demo.core_document d WHERE d.code = 'PLN.PE2-003'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2023-03-20', 'RCU N.° 0152-2023', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'PLN.PE2-003' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2026-11-09 09:00-05', '2026-11-09 09:00-05', false, 2.00, 'pims/documentos/PLN.PE2-003/v2.00.pdf', 'Borrador de actualización: transformación digital 2026-2028, IA y datos.', (SELECT id FROM demo.auth_user WHERE username = 'g5.coord.gtd'), d.id
FROM demo.core_document d WHERE d.code = 'PLN.PE2-003'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'R', NULL, NULL, NULL
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'PLN.PE2-003' AND v.version = 2.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'PLN', 'E2', 'Comité de Gobierno y Transformación Digital', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.coord.gtd'), 'INTERNO', 'RCU N.° 0152-2023',
       24, '2025-03-20', NULL,
       ARRAY['6.2']::text[], 'UNSA_A_RCU-0152-2023_Plan-Gobierno-Digital.pdf', false
FROM demo.core_document d WHERE d.code = 'PLN.PE2-003'
ON CONFLICT (document_id) DO NOTHING;

-- DIR.PS5-001 · Directiva del Sistema de Trámite Documentario TRAMITED
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2023-01-30 09:00-05', '2026-09-28 09:00-05', false, 'DIR.PS5-001', 2.00, 'Directiva del Sistema de Trámite Documentario TRAMITED',
        'PR', 'R', 'Jefe de la Unidad de Trámite Documentario y Atención al Usuario', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.utdau'), '2023-01-30 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2023-01-30 09:00-05', '2023-01-30 09:00-05', false, 1.00, 'pims/documentos/DIR.PS5-001/v1.00.pdf', 'Uso obligatorio del sistema de trámite documentario TRAMITED.', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.utdau'), d.id
FROM demo.core_document d WHERE d.code = 'DIR.PS5-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2023-01-30', 'RCU N.° 0046-2023', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'DIR.PS5-001' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2026-09-28 09:00-05', '2026-09-28 09:00-05', false, 2.00, 'pims/documentos/DIR.PS5-001/v2.00.pdf', 'Borrador: firma digital y notificación electrónica de documentos normativos (DIR.PE2-001 §8.4).', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.utdau'), d.id
FROM demo.core_document d WHERE d.code = 'DIR.PS5-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'R', NULL, NULL, NULL
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'DIR.PS5-001' AND v.version = 2.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'DIR', 'S5', 'Secretaría General', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.utdau'), 'INTERNO', 'RCU N.° 0046-2023',
       24, '2025-01-30', NULL,
       ARRAY['7.5.3']::text[], 'UNSA_B_RCU-0046-2023_Sistema-Tramite-Documentario-TRAMITED.pdf', false
FROM demo.core_document d WHERE d.code = 'DIR.PS5-001'
ON CONFLICT (document_id) DO NOTHING;

-- INS.PM1-001 · Instructivo de matrícula presencial - Filial El Pedregal
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2024-12-23 09:00-05', '2026-11-23 09:00-05', false, 'INS.PM1-001', 2.00, 'Instructivo de matrícula presencial - Filial El Pedregal',
        'IN', 'R', 'Coordinador de la Filial El Pedregal', (SELECT id FROM demo.auth_user WHERE username = 'g5.coord.pedregal'), '2024-12-23 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2024-12-23 09:00-05', '2024-12-23 09:00-05', false, 1.00, 'pims/documentos/INS.PM1-001/v1.00.pdf', 'Verificación de identidad y archivo de fichas de matrícula en la filial.', (SELECT id FROM demo.auth_user WHERE username = 'g5.coord.pedregal'), d.id
FROM demo.core_document d WHERE d.code = 'INS.PM1-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2024-12-23', 'RD N.° 031-2024-FEP', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'INS.PM1-001' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2026-11-23 09:00-05', '2026-11-23 09:00-05', false, 2.00, 'pims/documentos/INS.PM1-001/v2.00.pdf', 'Borrador: matrícula con validación RENIEC y fichas digitales.', (SELECT id FROM demo.auth_user WHERE username = 'g5.coord.pedregal'), d.id
FROM demo.core_document d WHERE d.code = 'INS.PM1-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'R', NULL, NULL, NULL
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'INS.PM1-001' AND v.version = 2.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'INS', 'M1', 'Filial El Pedregal', 'El Pedregal', (SELECT id FROM demo.auth_user WHERE username = 'g5.coord.pedregal'), 'INTERNO', 'RD N.° 031-2024-FEP',
       24, '2026-12-23', NULL,
       ARRAY['A.1.2.2']::text[], NULL, true
FROM demo.core_document d WHERE d.code = 'INS.PM1-001'
ON CONFLICT (document_id) DO NOTHING;

-- PT.PM2-001 · Protocolo de tratamiento de datos de salud en el Centro Médico
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2024-03-11 09:00-05', '2026-10-05 09:00-05', false, 'PT.PM2-001', 2.00, 'Protocolo de tratamiento de datos de salud en el Centro Médico',
        'PR', 'R', 'Director de Bienestar Universitario', (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.bienestar'), '2024-03-11 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2024-03-11 09:00-05', '2024-03-11 09:00-05', false, 1.00, 'pims/documentos/PT.PM2-001/v1.00.pdf', 'Historias clínicas y datos sensibles de estudiantes.', (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.bienestar'), d.id
FROM demo.core_document d WHERE d.code = 'PT.PM2-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2024-03-11', 'RD N.° 009-2024-DBU', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'PT.PM2-001' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2026-10-05 09:00-05', '2026-10-05 09:00-05', false, 2.00, 'pims/documentos/PT.PM2-001/v2.00.pdf', 'Borrador: consentimiento expreso y acceso restringido a historias clínicas digitales.', (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.bienestar'), d.id
FROM demo.core_document d WHERE d.code = 'PT.PM2-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'R', NULL, NULL, NULL
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'PT.PM2-001' AND v.version = 2.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'PT', 'M2', 'Dirección de Bienestar Universitario', 'Central', (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.bienestar'), 'RESTRINGIDO', 'RD N.° 009-2024-DBU',
       24, '2026-03-11', NULL,
       ARRAY['A.1.2.4', 'A.3.9']::text[], NULL, true
FROM demo.core_document d WHERE d.code = 'PT.PM2-001'
ON CONFLICT (document_id) DO NOTHING;

-- RG.PM2-001 · Reglamento de Salud Mental
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2020-10-12 09:00-05', '2026-11-02 09:00-05', false, 'RG.PM2-001', 2.00, 'Reglamento de Salud Mental',
        'PR', 'R', 'Director de Bienestar Universitario', (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.bienestar'), '2020-10-12 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2020-10-12 09:00-05', '2020-10-12 09:00-05', false, 1.00, 'pims/documentos/RG.PM2-001/v1.00.pdf', 'Atención de salud mental de estudiantes.', (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.bienestar'), d.id
FROM demo.core_document d WHERE d.code = 'RG.PM2-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2020-10-12', 'RCU N.° 0559-2020', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'RG.PM2-001' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2026-11-02 09:00-05', '2026-11-02 09:00-05', false, 2.00, 'pims/documentos/RG.PM2-001/v2.00.pdf', 'Borrador: teleorientación psicológica por terceros y consentimiento para datos sensibles.', (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.bienestar'), d.id
FROM demo.core_document d WHERE d.code = 'RG.PM2-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'R', NULL, NULL, NULL
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'RG.PM2-001' AND v.version = 2.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'RG', 'M2', 'Dirección de Bienestar Universitario', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.bienestar'), 'INTERNO', 'RCU N.° 0559-2020',
       24, '2022-10-12', NULL,
       ARRAY['A.1.2.4']::text[], 'UNSA_C_RCU-0559-2020_Reglamento-Salud-Mental.pdf', false
FROM demo.core_document d WHERE d.code = 'RG.PM2-001'
ON CONFLICT (document_id) DO NOTHING;

-- RG.PS4-001 · Reglamento de uso de internet, correo electrónico y recursos informáticos
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2016-11-28 09:00-05', '2016-11-28 09:00-05', false, 'RG.PS4-001', 1.00, 'Reglamento de uso de internet, correo electrónico y recursos informáticos',
        'PR', 'V', 'Jefe de la OTI y Líder de Gobierno y Transformación Digital', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oti'), '2016-11-28 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2016-11-28 09:00-05', '2016-11-28 09:00-05', false, 1.00, 'pims/documentos/RG.PS4-001/v1.00.pdf', 'Uso aceptable de internet, correo y equipos.', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oti'), d.id
FROM demo.core_document d WHERE d.code = 'RG.PS4-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2016-11-28', 'RCU N.° 0875-2016', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'RG.PS4-001' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'RG', 'S4', 'Oficina de Tecnologías de la Información', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oti'), 'INTERNO', 'RCU N.° 0875-2016',
       24, '2018-11-28', NULL,
       ARRAY['A.3.9']::text[], 'UNSA_A_RCU-0875-2016_Reglamento-Uso-Internet-Correo-Recursos.pdf', false
FROM demo.core_document d WHERE d.code = 'RG.PS4-001'
ON CONFLICT (document_id) DO NOTHING;

-- PLN.PS4-001 · Plan de contingencias de tecnologías de la información
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2021-06-14 09:00-05', '2021-06-14 09:00-05', false, 'PLN.PS4-001', 1.00, 'Plan de contingencias de tecnologías de la información',
        'PR', 'V', 'Jefe de la OTI y Líder de Gobierno y Transformación Digital', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oti'), '2021-06-14 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2021-06-14 09:00-05', '2021-06-14 09:00-05', false, 1.00, 'pims/documentos/PLN.PS4-001/v1.00.pdf', 'Continuidad de servicios de TI.', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oti'), d.id
FROM demo.core_document d WHERE d.code = 'PLN.PS4-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2021-06-14', 'RCU N.° 0350-2021', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'PLN.PS4-001' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'PLN', 'S4', 'Oficina de Tecnologías de la Información', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oti'), 'INTERNO', 'RCU N.° 0350-2021',
       24, '2023-06-14', NULL,
       ARRAY['A.3.24']::text[], 'UNSA_A_RCU-0350-2021_Plan-Contingencias-TI.pdf', false
FROM demo.core_document d WHERE d.code = 'PLN.PS4-001'
ON CONFLICT (document_id) DO NOTHING;

-- DIR.PS4-004 · Directiva de almacenamiento de las aulas virtuales
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2025-03-24 09:00-05', '2025-03-24 09:00-05', false, 'DIR.PS4-004', 1.00, 'Directiva de almacenamiento de las aulas virtuales',
        'PR', 'V', 'Jefe de la OTI y Líder de Gobierno y Transformación Digital', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oti'), '2025-03-24 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2025-03-24 09:00-05', '2025-03-24 09:00-05', false, 1.00, 'pims/documentos/DIR.PS4-004/v1.00.pdf', 'Retención y depuración de contenidos y grabaciones de aulas virtuales.', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oti'), d.id
FROM demo.core_document d WHERE d.code = 'DIR.PS4-004'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2025-03-24', 'RCU N.° 0153-2025', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'DIR.PS4-004' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'DIR', 'S4', 'Oficina de Tecnologías de la Información', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oti'), 'INTERNO', 'RCU N.° 0153-2025',
       24, '2027-03-24', NULL,
       ARRAY['A.1.4.7']::text[], 'UNSA_A_RCU-0153-2025_Directiva-003-2025-Almacenamiento-Aulas-Virtuales.pdf', false
FROM demo.core_document d WHERE d.code = 'DIR.PS4-004'
ON CONFLICT (document_id) DO NOTHING;

-- POL.PS4-000 · Política de seguridad de la información (2018)
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2018-05-14 09:00-05', '2018-05-14 09:00-05', false, 'POL.PS4-000', 1.00, 'Política de seguridad de la información (2018)',
        'PO', 'O', 'Jefe de la OTI y Líder de Gobierno y Transformación Digital', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oti'), '2018-05-14 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2018-05-14 09:00-05', '2018-05-14 09:00-05', false, 1.00, 'pims/documentos/POL.PS4-000/v1.00.pdf', 'Política de seguridad de la información anterior al PIMS.', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oti'), d.id
FROM demo.core_document d WHERE d.code = 'POL.PS4-000'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2018-05-14', 'RR N.° 0702-2018', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'POL.PS4-000' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'POL', 'S4', 'Oficina de Tecnologías de la Información', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oti'), 'INTERNO', 'RR N.° 0702-2018',
       24, '2020-05-14', NULL,
       ARRAY['5.2']::text[], NULL, true
FROM demo.core_document d WHERE d.code = 'POL.PS4-000'
ON CONFLICT (document_id) DO NOTHING;

-- DIR.PE5-001 · Directiva de transparencia y acceso a la información pública
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2019-08-26 09:00-05', '2019-08-26 09:00-05', false, 'DIR.PE5-001', 1.00, 'Directiva de transparencia y acceso a la información pública',
        'PR', 'V', 'Secretaria General', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'), '2019-08-26 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2019-08-26 09:00-05', '2019-08-26 09:00-05', false, 1.00, 'pims/documentos/DIR.PE5-001/v1.00.pdf', 'Atención de solicitudes de acceso a la información pública.', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'), d.id
FROM demo.core_document d WHERE d.code = 'DIR.PE5-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2019-08-26', 'RCU N.° 0748-2019', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'DIR.PE5-001' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'DIR', 'E5', 'Secretaría General', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'), 'PUBLICO', 'RCU N.° 0748-2019',
       24, '2021-08-26', NULL,
       ARRAY['A.1.5.2']::text[], 'UNSA_A_RCU-0748-2019_Directiva-Transparencia-Acceso-Info.pdf', false
FROM demo.core_document d WHERE d.code = 'DIR.PE5-001'
ON CONFLICT (document_id) DO NOTHING;

-- RG.PS5-001 · Reglamento de descarte de material documental
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2017-10-23 09:00-05', '2017-10-23 09:00-05', false, 'RG.PS5-001', 1.00, 'Reglamento de descarte de material documental',
        'PR', 'V', 'Jefa del Archivo Central', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.archivo'), '2017-10-23 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2017-10-23 09:00-05', '2017-10-23 09:00-05', false, 1.00, 'pims/documentos/RG.PS5-001/v1.00.pdf', 'Eliminación de documentos con plazo de retención vencido.', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.archivo'), d.id
FROM demo.core_document d WHERE d.code = 'RG.PS5-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2017-10-23', 'RCU N.° 575-2017', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'RG.PS5-001' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'RG', 'S5', 'Secretaría General', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.archivo'), 'INTERNO', 'RCU N.° 575-2017',
       24, '2019-10-23', NULL,
       ARRAY['A.1.4.7', '7.5.3']::text[], 'UNSA_B_RCU-575-2017_Reglamento-Descarte-Material-Documental.pdf', false
FROM demo.core_document d WHERE d.code = 'RG.PS5-001'
ON CONFLICT (document_id) DO NOTHING;

-- PLN.PS5-002 · Plan Anual de Trabajo Archivístico (PATA)
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2024-12-16 09:00-05', '2025-12-15 09:00-05', false, 'PLN.PS5-002', 2.00, 'Plan Anual de Trabajo Archivístico (PATA)',
        'PR', 'V', 'Jefa del Archivo Central', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.archivo'), '2025-12-15 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2024-12-16 09:00-05', '2024-12-16 09:00-05', false, 1.00, 'pims/documentos/PLN.PS5-002/v1.00.pdf', 'PATA 2025.', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.archivo'), d.id
FROM demo.core_document d WHERE d.code = 'PLN.PS5-002'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2024-12-16', 'RR N.° 1458-2024', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'PLN.PS5-002' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2025-12-15 09:00-05', '2025-12-15 09:00-05', false, 2.00, 'pims/documentos/PLN.PS5-002/v2.00.pdf', 'PATA 2026.', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.archivo'), d.id
FROM demo.core_document d WHERE d.code = 'PLN.PS5-002'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2025-12-15', 'RR N.° 1373-2025', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'PLN.PS5-002' AND v.version = 2.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'PLN', 'S5', 'Secretaría General', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.archivo'), 'INTERNO', 'RR N.° 1373-2025',
       12, '2026-12-15', NULL,
       ARRAY['7.5.3']::text[], 'UNSA_B_RR-1373-2025_PATA-2026.pdf', false
FROM demo.core_document d WHERE d.code = 'PLN.PS5-002'
ON CONFLICT (document_id) DO NOTHING;

-- LIN.PS3-001 · Lineamientos de tratamiento de datos personales del personal (planillas CAS y docentes)
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2022-11-21 09:00-05', '2022-11-21 09:00-05', false, 'LIN.PS3-001', 1.00, 'Lineamientos de tratamiento de datos personales del personal (planillas CAS y docentes)',
        'PR', 'V', 'Jefa de la Subdirección de Recursos Humanos', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.rrhh'), '2022-11-21 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2022-11-21 09:00-05', '2022-11-21 09:00-05', false, 1.00, 'pims/documentos/LIN.PS3-001/v1.00.pdf', 'Datos del personal en planillas, legajos y boletas electrónicas.', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.rrhh'), d.id
FROM demo.core_document d WHERE d.code = 'LIN.PS3-001'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2022-11-21', 'RCU N.° 0745-2022', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'LIN.PS3-001' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'LIN', 'S3', 'Dirección General de Administración', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.rrhh'), 'INTERNO', 'RCU N.° 0745-2022',
       24, '2024-11-21', NULL,
       ARRAY['A.1.2.2', 'A.1.4.7']::text[], NULL, true
FROM demo.core_document d WHERE d.code = 'LIN.PS3-001'
ON CONFLICT (document_id) DO NOTHING;

-- PT.PM1-002 · Protocolo de custodia de expedientes de admisión - Filial Camaná
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2024-04-15 09:00-05', '2024-04-15 09:00-05', false, 'PT.PM1-002', 1.00, 'Protocolo de custodia de expedientes de admisión - Filial Camaná',
        'PR', 'V', 'Coordinador de la Filial Camaná', (SELECT id FROM demo.auth_user WHERE username = 'g5.coord.camana'), '2024-04-15 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2024-04-15 09:00-05', '2024-04-15 09:00-05', false, 1.00, 'pims/documentos/PT.PM1-002/v1.00.pdf', 'Custodia física y digital de expedientes de postulantes en la filial.', (SELECT id FROM demo.auth_user WHERE username = 'g5.coord.camana'), d.id
FROM demo.core_document d WHERE d.code = 'PT.PM1-002'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2024-04-15', 'RD N.° 007-2024-FC', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'PT.PM1-002' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'PT', 'M1', 'Filial Camaná', 'Camaná', (SELECT id FROM demo.auth_user WHERE username = 'g5.coord.camana'), 'INTERNO', 'RD N.° 007-2024-FC',
       24, '2026-04-15', NULL,
       ARRAY['A.3.6']::text[], NULL, true
FROM demo.core_document d WHERE d.code = 'PT.PM1-002'
ON CONFLICT (document_id) DO NOTHING;

-- PT.PS4-002 · Protocolo de videovigilancia y tratamiento de imágenes
INSERT INTO demo.core_document (created_at, updated_at, is_deleted, code, current_version, name, category, status, responsible,
                                created_by_id, approved_at, approved_by_id)
VALUES ('2025-01-20 09:00-05', '2025-01-20 09:00-05', false, 'PT.PS4-002', 1.00, 'Protocolo de videovigilancia y tratamiento de imágenes',
        'PR', 'V', 'Jefe de la Unidad de Servicios Generales', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.servicios'), '2025-01-20 12:00-05', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'))
ON CONFLICT (code) DO NOTHING;
INSERT INTO demo.core_documentversion (created_at, updated_at, is_deleted, version, file, change_summary, created_by_id, document_id)
SELECT '2025-01-20 09:00-05', '2025-01-20 09:00-05', false, 1.00, 'pims/documentos/PT.PS4-002/v1.00.pdf', 'Cámaras en campus y filiales: avisos, conservación de 30 días y acceso a grabaciones.', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.servicios'), d.id
FROM demo.core_document d WHERE d.code = 'PT.PS4-002'
ON CONFLICT (document_id, version) DO NOTHING;
INSERT INTO demo.g5_documentversion_detail (version_id, estado_version, fecha_aprobacion, documento_aprobacion, aprobado_por_id)
SELECT v.id, 'A', '2025-01-20', 'RD N.° 002-2025-DIGA', (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general')
FROM demo.core_documentversion v JOIN demo.core_document d ON d.id = v.document_id
WHERE d.code = 'PT.PS4-002' AND v.version = 1.00
ON CONFLICT (version_id) DO NOTHING;
INSERT INTO demo.g5_document_control (document_id, tipo_normativo, proceso_codigo, unidad_organizacion, sede, responsable_id,
       clasificacion, documento_aprobacion, periodo_revision_meses, fecha_proxima_revision, documento_padre_id, referencias_iso, fuente_real, es_sintetico)
SELECT d.id, 'PT', 'S4', 'Dirección General de Administración', 'Institucional', (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.servicios'), 'INTERNO', 'RD N.° 002-2025-DIGA',
       24, '2027-01-20', NULL,
       ARRAY['A.1.2.2', 'A.1.4.7']::text[], NULL, true
FROM demo.core_document d WHERE d.code = 'PT.PS4-002'
ON CONFLICT (document_id) DO NOTHING;
COMMIT;
