-- =============================================================================
-- G5 · 00 · Responsables UNSA (PROVISIONAL hasta el seed común de usuarios, issue #5)
-- GENERADO por database/seeds/g5/generar_seeds.py a partir de datos_unsa.py: no editar a mano.
-- Datos SINTÉTICOS (personas, empresas y números de resolución ficticios; correos en el dominio reservado
-- .example). Idempotente: se puede ejecutar varias veces.
-- =============================================================================
\set ON_ERROR_STOP on

BEGIN;
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'agente.g5', 'Agente G5', 'Gestión Documental', 'agente.g5@unsa.example', false, true, now()
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'agente.g5');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'agente.g5'), 'Sistema', 'Usuario de sistema del agente G5', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'agente.g5'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'oficial.datos', 'Mariela', 'Quispe Huamaní', 'oficial.datos@unsa.example', false, true, now()
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'oficial.datos');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'oficial.datos'), 'Comité de Gobierno y Transformación Digital', 'Oficial de Datos Personales (DPO)', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'oficial.datos'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'oficial.seguridad', 'Renzo', 'Mamani Cáceres', 'oficial.seguridad@unsa.example', false, true, now()
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'oficial.seguridad');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'oficial.seguridad'), 'Oficina de Tecnologías de la Información', 'Oficial de Seguridad y Confianza Digital', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'oficial.seguridad'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'jefe.oti', 'Javier', 'Paredes Linares', 'jefe.oti@unsa.example', false, true, now()
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'jefe.oti');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'jefe.oti'), 'Oficina de Tecnologías de la Información', 'Jefe de la OTI y Líder de Gobierno y Transformación Digital', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'jefe.oti'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'coord.gtd', 'Lucía', 'Valdivia Torres', 'coord.gtd@unsa.example', false, true, now()
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'coord.gtd');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'coord.gtd'), 'Comité de Gobierno y Transformación Digital', 'Coordinadora del Comité de Gobierno y Transformación Digital', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'coord.gtd'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'oficial.ia', 'Andrea', 'Talavera Muñoz', 'oficial.ia@unsa.example', false, true, now()
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'oficial.ia');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'oficial.ia'), 'Oficina de Tecnologías de la Información', 'Oficial de Inteligencia Artificial', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'oficial.ia'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'jefe.um', 'Carlos', 'Benavente Ríos', 'jefe.um@unsa.example', false, true, now()
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'jefe.um');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'jefe.um'), 'Oficina de Planeamiento, Presupuesto y Modernización', 'Jefe de la Unidad de Modernización', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'jefe.um'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'jefe.oppm', 'Rosa', 'Chávez Medina', 'jefe.oppm@unsa.example', false, true, now()
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'jefe.oppm');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'jefe.oppm'), 'Oficina de Planeamiento, Presupuesto y Modernización', 'Jefa de la Oficina de Planeamiento, Presupuesto y Modernización', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'jefe.oppm'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'jefe.oaj', 'Álvaro', 'Zegarra Pinto', 'jefe.oaj@unsa.example', false, true, now()
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'jefe.oaj');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'jefe.oaj'), 'Oficina de Asesoría Jurídica', 'Jefe de la Oficina de Asesoría Jurídica (Legal)', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'jefe.oaj'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'secretaria.general', 'Patricia', 'Ugarte Salas', 'secretaria.general@unsa.example', false, true, now()
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'secretaria.general');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'secretaria.general'), 'Secretaría General', 'Secretaria General', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'secretaria.general'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'jefe.utdau', 'Miguel', 'Ccama Flores', 'jefe.utdau@unsa.example', false, true, now()
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'jefe.utdau');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'jefe.utdau'), 'Secretaría General', 'Jefe de la Unidad de Trámite Documentario y Atención al Usuario', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'jefe.utdau'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'jefe.archivo', 'Gloria', 'Huanqui Arce', 'jefe.archivo@unsa.example', false, true, now()
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'jefe.archivo');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'jefe.archivo'), 'Secretaría General', 'Jefa del Archivo Central', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'jefe.archivo'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'jefe.abastecimiento', 'Fernando', 'Lazo Cornejo', 'jefe.abastecimiento@unsa.example', false, true, now()
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'jefe.abastecimiento');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'jefe.abastecimiento'), 'Dirección General de Administración', 'Jefe de la Unidad de Abastecimiento', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'jefe.abastecimiento'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'jefe.rrhh', 'Silvia', 'Neyra Bustamante', 'jefe.rrhh@unsa.example', false, true, now()
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'jefe.rrhh');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'jefe.rrhh'), 'Dirección General de Administración', 'Jefa de la Subdirección de Recursos Humanos', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'jefe.rrhh'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'jefe.servicios', 'Raúl', 'Condori Begazo', 'jefe.servicios@unsa.example', false, true, now()
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'jefe.servicios');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'jefe.servicios'), 'Dirección General de Administración', 'Jefe de la Unidad de Servicios Generales', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'jefe.servicios'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'dir.admision', 'Óscar', 'Pacheco Vilca', 'dir.admision@unsa.example', false, true, now()
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'dir.admision');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'dir.admision'), 'Dirección Universitaria de Admisión', 'Director Universitario de Admisión', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'dir.admision'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'dir.academico', 'Elena', 'Rivera Gamarra', 'dir.academico@unsa.example', false, true, now()
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'dir.academico');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'dir.academico'), 'Vicerrectorado Académico', 'Directora Universitaria de Formación Académica', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'dir.academico'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'dir.bienestar', 'Hugo', 'Llerena Apaza', 'dir.bienestar@unsa.example', false, true, now()
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'dir.bienestar');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'dir.bienestar'), 'Dirección de Bienestar Universitario', 'Director de Bienestar Universitario', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'dir.bienestar'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'coord.camana', 'Julio', 'Rondón Zúñiga', 'coord.camana@unsa.example', false, true, now()
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'coord.camana');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'coord.camana'), 'Filial Camaná', 'Coordinador de la Filial Camaná', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'coord.camana'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'coord.mollendo', 'Karina', 'Cuadros Ojeda', 'coord.mollendo@unsa.example', false, true, now()
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'coord.mollendo');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'coord.mollendo'), 'Filial Mollendo', 'Coordinadora de la Filial Mollendo', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'coord.mollendo'));
INSERT INTO demo.auth_user (password, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined)
SELECT '!', false, 'coord.pedregal', 'Diego', 'Salinas Ponce', 'coord.pedregal@unsa.example', false, true, now()
WHERE NOT EXISTS (SELECT 1 FROM demo.auth_user WHERE username = 'coord.pedregal');
INSERT INTO demo.core_userprofile (user_id, area, position, must_change_password, is_platform_admin)
SELECT (SELECT id FROM demo.auth_user WHERE username = 'coord.pedregal'), 'Filial El Pedregal', 'Coordinador de la Filial El Pedregal', false, false
WHERE NOT EXISTS (SELECT 1 FROM demo.core_userprofile WHERE user_id = (SELECT id FROM demo.auth_user WHERE username = 'coord.pedregal'));
COMMIT;
