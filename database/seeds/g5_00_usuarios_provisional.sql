-- =============================================================================
-- G5 · 00 · Responsables UNSA (PROVISIONAL hasta el seed común de usuarios, issue #5)
-- GENERADO por database/seeds/g5/generar_seeds.py a partir de datos_unsa.py: no editar a mano.
-- Datos SINTÉTICOS (responsables como cargos, sin nombres de personas; empresas y números de resolución ficticios;
-- correos en el dominio reservado .example). Fechas históricas fijas (nunca now()). Idempotente.
-- =============================================================================
\set ON_ERROR_STOP on

BEGIN;
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'g5.agente', 'Agente de Gestión Documental y Terceros (G5)', '', 'g5.agente@unsa.example', false, false, '2019-10-01 08:00-05'
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'g5.agente');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'g5.agente'), 'Sistema', 'Agente de Gestión Documental y Terceros (G5)', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'g5.agente'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'g5.oficial.datos', 'Oficial de Datos Personales (DPO)', '', 'g5.oficial.datos@unsa.example', false, false, '2019-10-01 08:00-05'
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'g5.oficial.datos');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'), 'Comité de Gobierno y Transformación Digital', 'Oficial de Datos Personales (DPO)', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.datos'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'g5.oficial.seguridad', 'Oficial de Seguridad y Confianza Digital', '', 'g5.oficial.seguridad@unsa.example', false, false, '2019-10-01 08:00-05'
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'g5.oficial.seguridad');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.seguridad'), 'Oficina de Tecnologías de la Información', 'Oficial de Seguridad y Confianza Digital', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.seguridad'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'g5.jefe.oti', 'Jefe de la OTI y Líder de Gobierno y Transformación Digital', '', 'g5.jefe.oti@unsa.example', false, false, '2019-10-01 08:00-05'
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'g5.jefe.oti');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oti'), 'Oficina de Tecnologías de la Información', 'Jefe de la OTI y Líder de Gobierno y Transformación Digital', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oti'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'g5.coord.gtd', 'Coordinadora del Comité de Gobierno y Transformación Digital', '', 'g5.coord.gtd@unsa.example', false, false, '2019-10-01 08:00-05'
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'g5.coord.gtd');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'g5.coord.gtd'), 'Comité de Gobierno y Transformación Digital', 'Coordinadora del Comité de Gobierno y Transformación Digital', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'g5.coord.gtd'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'g5.oficial.ia', 'Oficial de Inteligencia Artificial', '', 'g5.oficial.ia@unsa.example', false, false, '2019-10-01 08:00-05'
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'g5.oficial.ia');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.ia'), 'Oficina de Tecnologías de la Información', 'Oficial de Inteligencia Artificial', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'g5.oficial.ia'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'g5.jefe.um', 'Jefe de la Unidad de Modernización', '', 'g5.jefe.um@unsa.example', false, false, '2019-10-01 08:00-05'
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'g5.jefe.um');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.um'), 'Oficina de Planeamiento, Presupuesto y Modernización', 'Jefe de la Unidad de Modernización', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.um'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'g5.jefe.oppm', 'Jefa de la Oficina de Planeamiento, Presupuesto y Modernización', '', 'g5.jefe.oppm@unsa.example', false, false, '2019-10-01 08:00-05'
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'g5.jefe.oppm');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oppm'), 'Oficina de Planeamiento, Presupuesto y Modernización', 'Jefa de la Oficina de Planeamiento, Presupuesto y Modernización', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oppm'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'g5.jefe.oaj', 'Jefe de la Oficina de Asesoría Jurídica (Legal)', '', 'g5.jefe.oaj@unsa.example', false, false, '2019-10-01 08:00-05'
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'g5.jefe.oaj');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oaj'), 'Oficina de Asesoría Jurídica', 'Jefe de la Oficina de Asesoría Jurídica (Legal)', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.oaj'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'g5.secretaria.general', 'Secretaria General', '', 'g5.secretaria.general@unsa.example', false, false, '2019-10-01 08:00-05'
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'g5.secretaria.general');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'), 'Secretaría General', 'Secretaria General', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'g5.secretaria.general'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'g5.jefe.utdau', 'Jefe de la Unidad de Trámite Documentario y Atención al Usuario', '', 'g5.jefe.utdau@unsa.example', false, false, '2019-10-01 08:00-05'
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'g5.jefe.utdau');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.utdau'), 'Secretaría General', 'Jefe de la Unidad de Trámite Documentario y Atención al Usuario', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.utdau'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'g5.jefe.archivo', 'Jefa del Archivo Central', '', 'g5.jefe.archivo@unsa.example', false, false, '2019-10-01 08:00-05'
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'g5.jefe.archivo');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.archivo'), 'Secretaría General', 'Jefa del Archivo Central', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.archivo'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'g5.jefe.abastecimiento', 'Jefe de la Unidad de Abastecimiento', '', 'g5.jefe.abastecimiento@unsa.example', false, false, '2019-10-01 08:00-05'
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'g5.jefe.abastecimiento');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.abastecimiento'), 'Dirección General de Administración', 'Jefe de la Unidad de Abastecimiento', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.abastecimiento'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'g5.jefe.rrhh', 'Jefa de la Subdirección de Recursos Humanos', '', 'g5.jefe.rrhh@unsa.example', false, false, '2019-10-01 08:00-05'
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'g5.jefe.rrhh');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.rrhh'), 'Dirección General de Administración', 'Jefa de la Subdirección de Recursos Humanos', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.rrhh'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'g5.jefe.servicios', 'Jefe de la Unidad de Servicios Generales', '', 'g5.jefe.servicios@unsa.example', false, false, '2019-10-01 08:00-05'
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'g5.jefe.servicios');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.servicios'), 'Dirección General de Administración', 'Jefe de la Unidad de Servicios Generales', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'g5.jefe.servicios'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'g5.dir.admision', 'Director Universitario de Admisión', '', 'g5.dir.admision@unsa.example', false, false, '2019-10-01 08:00-05'
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'g5.dir.admision');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.admision'), 'Dirección Universitaria de Admisión', 'Director Universitario de Admisión', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.admision'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'g5.dir.academico', 'Directora Universitaria de Formación Académica', '', 'g5.dir.academico@unsa.example', false, false, '2019-10-01 08:00-05'
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'g5.dir.academico');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.academico'), 'Vicerrectorado Académico', 'Directora Universitaria de Formación Académica', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.academico'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'g5.dir.bienestar', 'Director de Bienestar Universitario', '', 'g5.dir.bienestar@unsa.example', false, false, '2019-10-01 08:00-05'
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'g5.dir.bienestar');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.bienestar'), 'Dirección de Bienestar Universitario', 'Director de Bienestar Universitario', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'g5.dir.bienestar'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'g5.coord.camana', 'Coordinador de la Filial Camaná', '', 'g5.coord.camana@unsa.example', false, false, '2019-10-01 08:00-05'
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'g5.coord.camana');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'g5.coord.camana'), 'Filial Camaná', 'Coordinador de la Filial Camaná', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'g5.coord.camana'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'g5.coord.mollendo', 'Coordinadora de la Filial Mollendo', '', 'g5.coord.mollendo@unsa.example', false, false, '2019-10-01 08:00-05'
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'g5.coord.mollendo');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'g5.coord.mollendo'), 'Filial Mollendo', 'Coordinadora de la Filial Mollendo', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'g5.coord.mollendo'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'g5.coord.pedregal', 'Coordinador de la Filial El Pedregal', '', 'g5.coord.pedregal@unsa.example', false, false, '2019-10-01 08:00-05'
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'g5.coord.pedregal');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'g5.coord.pedregal'), 'Filial El Pedregal', 'Coordinador de la Filial El Pedregal', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'g5.coord.pedregal'));
COMMIT;
