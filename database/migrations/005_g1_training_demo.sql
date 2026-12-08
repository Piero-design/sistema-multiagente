-- Grupo 1 · Training & Awareness en el esquema compartido demo (issue #10). Idempotente.
--
-- Modelo híbrido:
--   * demo (compartido, lo ven los 8 grupos): personas (auth_user + core_userprofile), cursos por año (core_training),
--     asignaciones (core_trainingassignment) e intentos de examen con fase pre/post (core_trainingexamattempt).
--   * formacion_g1 (privado): todo lo que demo no modela (chat, evidencias, correos, formularios nominales,
--     calendario, campañas...) y la tabla demo_vinculo, que traduce los ids de texto del agente a los ids de demo.
--
-- Rango de ids reservado para el Grupo 1 (opción B, hasta que exista un padrón único):
--   auth_user / core_userprofile ............ 1001 – 1999   (username con prefijo «g1.»)
--   core_training ........................... 1001 – 1999   (training_code «G1-F001-2025»)
--   core_trainingassignment / examattempt ... 1000001 – 1999999
--
-- Escritura: solo mediante las funciones de este archivo (SECURITY DEFINER, dueño g1_publicador, NOLOGIN), que
-- validan el rango. El rol de login agente_g1 sigue SIN permisos de escritura directos sobre demo.
-- Se ejecutan en triggers fila a fila sobre las tablas del agente y, completas, en el arranque del contenedor
-- (formacion_g1.g1_publicar_en_demo()), así una instalación existente también queda sincronizada.
-- Lectura: vistas formacion_g1.v_demo_* con la misma forma que las tablas del agente (dueño agente_g1).

DO $$ BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'g1_publicador') THEN CREATE ROLE g1_publicador NOLOGIN; END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'agente_g1') THEN CREATE ROLE agente_g1 NOLOGIN; END IF;
END $$;

GRANT USAGE ON SCHEMA demo, formacion_g1 TO g1_publicador;
GRANT SELECT, INSERT, UPDATE ON demo.auth_user, demo.core_userprofile, demo.core_training,
      demo.core_trainingassignment, demo.core_trainingexamattempt TO g1_publicador;
GRANT SELECT ON formacion_g1.usuarios, formacion_g1.formaciones, formacion_g1.formacion_usuario,
      formacion_g1.respuestas_formulario, formacion_g1.formularios_capacitacion TO g1_publicador;

CREATE TABLE IF NOT EXISTS formacion_g1.demo_vinculo (
    tipo    TEXT   NOT NULL CHECK (tipo IN ('usuario', 'curso', 'asignacion', 'intento')),
    g1_id   TEXT   NOT NULL,
    demo_id BIGINT NOT NULL,
    extra   JSONB  NOT NULL DEFAULT '{}'::jsonb,
    PRIMARY KEY (tipo, g1_id),
    UNIQUE (tipo, demo_id)
);
ALTER TABLE formacion_g1.demo_vinculo OWNER TO agente_g1;
GRANT SELECT, INSERT, UPDATE ON formacion_g1.demo_vinculo TO g1_publicador;

-- ---------------------------------------------------------------- utilidades
CREATE OR REPLACE FUNCTION formacion_g1.g1_ts(t TEXT) RETURNS TIMESTAMPTZ
LANGUAGE plpgsql IMMUTABLE AS $$
BEGIN
  IF t IS NULL OR btrim(t) = '' THEN RETURN NULL; END IF;
  RETURN (replace(t, 'T', ' ')::timestamp) AT TIME ZONE 'UTC';
EXCEPTION WHEN others THEN RETURN NULL;
END $$;

-- Devuelve el id de demo de un objeto del agente; si no existe lo asigna dentro del rango del Grupo 1.
CREATE OR REPLACE FUNCTION formacion_g1.g1_demo_id(p_tipo TEXT, p_g1_id TEXT) RETURNS BIGINT
LANGUAGE plpgsql SECURITY DEFINER SET search_path = formacion_g1, pg_temp AS $$
DECLARE
  v BIGINT; lo BIGINT; hi BIGINT;
BEGIN
  SELECT demo_id INTO v FROM demo_vinculo WHERE tipo = p_tipo AND g1_id = p_g1_id;
  IF v IS NOT NULL THEN RETURN v; END IF;
  IF p_tipo IN ('usuario', 'curso') THEN lo := 1001; hi := 1999; ELSE lo := 1000001; hi := 1999999; END IF;
  PERFORM pg_advisory_xact_lock(hashtext('g1_demo_vinculo:' || p_tipo));
  SELECT demo_id INTO v FROM demo_vinculo WHERE tipo = p_tipo AND g1_id = p_g1_id;   -- otra sesión pudo asignarlo
  IF v IS NOT NULL THEN RETURN v; END IF;
  SELECT COALESCE(max(demo_id) + 1, lo) INTO v FROM demo_vinculo WHERE tipo = p_tipo;
  IF v > hi THEN
    RAISE EXCEPTION 'G1: rango de ids de % agotado (% – %)', p_tipo, lo, hi;
  END IF;
  INSERT INTO demo_vinculo (tipo, g1_id, demo_id) VALUES (p_tipo, p_g1_id, v);
  RETURN v;
END $$;

-- ---------------------------------------------------------------- publicación fila a fila
CREATE OR REPLACE FUNCTION formacion_g1.g1_pub_usuario(p_id TEXT) RETURNS BIGINT
LANGUAGE plpgsql SECURITY DEFINER SET search_path = formacion_g1, pg_temp AS $$
DECLARE
  u formacion_g1.usuarios%ROWTYPE; did BIGINT;
BEGIN
  SELECT * INTO u FROM formacion_g1.usuarios WHERE id = p_id;
  IF NOT FOUND THEN RETURN NULL; END IF;
  did := g1_demo_id('usuario', u.id);
  INSERT INTO demo.auth_user AS a (id, password, last_login, is_superuser, username, first_name, last_name, email,
                                   is_staff, is_active, date_joined)
  VALUES (did, '!g1-sin-login-en-gestitel', NULL, false, left('g1.' || u.id, 150),
          left(split_part(u.nombre, ' ', 1), 150), left(btrim(substr(u.nombre, length(split_part(u.nombre, ' ', 1)) + 1)), 150),
          left(u.email, 254), u.rol = 'admin', COALESCE(u.activo, 1) = 1, COALESCE(g1_ts(u.created_at), now()))
  ON CONFLICT (id) DO UPDATE SET first_name = EXCLUDED.first_name, last_name = EXCLUDED.last_name,
      email = EXCLUDED.email, is_staff = EXCLUDED.is_staff, is_active = EXCLUDED.is_active,
      date_joined = EXCLUDED.date_joined;
  INSERT INTO demo.core_userprofile AS p (id, area, "position", user_id, is_platform_admin, must_change_password)
  VALUES (did,
          left(COALESCE(u.sede, 'Sede Central') || ' | ' || COALESCE(u.facultad, '') || ' | ' || COALESCE(u.departamento, ''), 100),
          left(COALESCE(u.modalidad_contrato, 'Docente') || ' | ' || u.rol, 100), did, false, false)
  ON CONFLICT (id) DO UPDATE SET area = EXCLUDED.area, "position" = EXCLUDED."position";
  RETURN did;
END $$;

CREATE OR REPLACE FUNCTION formacion_g1.g1_pub_curso(p_formacion TEXT, p_anio INT) RETURNS BIGINT
LANGUAGE plpgsql SECURITY DEFINER SET search_path = formacion_g1, pg_temp AS $$
DECLARE
  f formacion_g1.formaciones%ROWTYPE; did BIGINT; autor BIGINT; ini DATE; fin DATE;
BEGIN
  SELECT * INTO f FROM formacion_g1.formaciones WHERE id = p_formacion;
  IF NOT FOUND THEN RETURN NULL; END IF;
  did := g1_demo_id('curso', p_formacion || ':' || p_anio);
  autor := g1_pub_usuario('admin');
  IF autor IS NULL THEN SELECT demo_id INTO autor FROM demo_vinculo WHERE tipo = 'usuario' ORDER BY demo_id LIMIT 1; END IF;
  SELECT min(g1_ts(fecha_asignacion))::date, max(g1_ts(fecha_vencimiento))::date INTO ini, fin
    FROM formacion_g1.formacion_usuario WHERE formacion_id = p_formacion AND periodo_anio = p_anio;
  INSERT INTO demo.core_training AS t (id, created_at, updated_at, is_deleted, deleted_at, training_code, area, title,
        description, presenter, min_score, start_date, end_date, status, created_by_id, duration)
  VALUES (did, now(), now(), false, NULL, 'G1-' || upper(p_formacion) || '-' || p_anio,
          left(f.control_iso || ' | ' || COALESCE(f.obligatoria_para, ''), 100), left(f.titulo, 150), f.descripcion,
          'Oficina PIMS UNSA (Grupo 1)', 70, COALESCE(ini, make_date(p_anio, 1, 1)), COALESCE(fin, make_date(p_anio, 12, 15)),
          CASE WHEN p_anio < extract(year FROM current_date) THEN 'C' ELSE 'A' END, autor,
          COALESCE(f.duracion_minutos, 60) || ' min')
  ON CONFLICT (id) DO UPDATE SET updated_at = now(), area = EXCLUDED.area, title = EXCLUDED.title,
      description = EXCLUDED.description, start_date = EXCLUDED.start_date, end_date = EXCLUDED.end_date,
      status = EXCLUDED.status, duration = EXCLUDED.duration;
  RETURN did;
END $$;

-- Asignación = (persona, curso, año). La crea una fila de formacion_usuario (obligatoria) o, si una persona rindió
-- un examen sin estar asignada, el propio intento (is_mandatory = false). best_score / attempts se recalculan.
CREATE OR REPLACE FUNCTION formacion_g1.g1_pub_asignacion(p_user TEXT, p_formacion TEXT, p_anio INT) RETURNS BIGINT
LANGUAGE plpgsql SECURITY DEFINER SET search_path = formacion_g1, pg_temp AS $$
DECLARE
  fu formacion_g1.formacion_usuario%ROWTYPE; did BIGINT; uid BIGINT; tid BIGINT;
  n INT; best NUMERIC; aprob_post BOOLEAN; ultimo TIMESTAMPTZ;
BEGIN
  uid := g1_pub_usuario(p_user);
  tid := g1_pub_curso(p_formacion, p_anio);
  IF uid IS NULL OR tid IS NULL THEN RETURN NULL; END IF;
  SELECT * INTO fu FROM formacion_g1.formacion_usuario
   WHERE user_id = p_user AND formacion_id = p_formacion AND periodo_anio = p_anio;
  SELECT count(*), max(rf.puntaje_obtenido) FILTER (WHERE COALESCE(rf.fase_evaluacion, 'post') <> 'pre'),
         bool_or(rf.aprobado = 1) FILTER (WHERE COALESCE(rf.fase_evaluacion, 'post') <> 'pre'), max(g1_ts(rf.submitted_at))
    INTO n, best, aprob_post, ultimo
    FROM formacion_g1.respuestas_formulario rf JOIN formacion_g1.formularios_capacitacion fc ON fc.id = rf.form_id
   WHERE rf.user_id = p_user AND fc.curso_id = p_formacion AND rf.periodo_anio = p_anio;
  IF fu.id IS NULL AND n = 0 THEN RETURN NULL; END IF;
  did := g1_demo_id('asignacion', p_user || '|' || p_formacion || '|' || p_anio);
  INSERT INTO demo.core_trainingassignment AS a (id, is_mandatory, video_watched, attempts_count, best_score, passed,
        completed_at, assigned_at, training_id, user_id)
  VALUES (did, fu.id IS NOT NULL,
          CASE WHEN fu.id IS NOT NULL THEN fu.estado IN ('completado', 'en_curso', 'vencido') ELSE true END,
          n, round(best, 2),
          CASE WHEN fu.id IS NOT NULL THEN fu.estado = 'completado' ELSE COALESCE(aprob_post, false) END,
          CASE WHEN fu.id IS NOT NULL THEN g1_ts(fu.fecha_completado) WHEN aprob_post THEN ultimo END,
          COALESCE(g1_ts(fu.fecha_asignacion), ultimo, make_date(p_anio, 1, 1)::timestamptz), tid, uid)
  ON CONFLICT (id) DO UPDATE SET is_mandatory = EXCLUDED.is_mandatory, video_watched = EXCLUDED.video_watched,
      attempts_count = EXCLUDED.attempts_count, best_score = EXCLUDED.best_score, passed = EXCLUDED.passed,
      completed_at = EXCLUDED.completed_at, assigned_at = EXCLUDED.assigned_at;
  -- Lo que demo no modela (plazo individual y certificado) queda en el vínculo privado del agente.
  UPDATE demo_vinculo SET extra = jsonb_strip_nulls(jsonb_build_object(
           'fu_id', fu.id, 'fecha_vencimiento', fu.fecha_vencimiento, 'certificado_url', fu.certificado_url))
   WHERE tipo = 'asignacion' AND demo_id = did;
  RETURN did;
END $$;

CREATE OR REPLACE FUNCTION formacion_g1.g1_pub_intento(p_id TEXT) RETURNS BIGINT
LANGUAGE plpgsql SECURITY DEFINER SET search_path = formacion_g1, pg_temp AS $$
DECLARE
  rf formacion_g1.respuestas_formulario%ROWTYPE; curso TEXT; aid BIGINT; did BIGINT;
BEGIN
  SELECT * INTO rf FROM formacion_g1.respuestas_formulario WHERE id = p_id;
  IF NOT FOUND THEN RETURN NULL; END IF;
  SELECT curso_id INTO curso FROM formacion_g1.formularios_capacitacion WHERE id = rf.form_id;
  IF curso IS NULL THEN RETURN NULL; END IF;                      -- examen sin curso: no hay asignación posible
  did := g1_demo_id('intento', rf.id);
  aid := g1_demo_id('asignacion', rf.user_id || '|' || curso || '|' || rf.periodo_anio);
  -- la asignación debe existir antes que el intento (FK): se publica primero y se recalcula después
  PERFORM g1_pub_asignacion(rf.user_id, curso, rf.periodo_anio);
  INSERT INTO demo.core_trainingexamattempt AS x (id, answers, score, passed, taken_at, assignment_id)
  VALUES (did, jsonb_strip_nulls(jsonb_build_object(
            'g1_id', rf.id, 'fase', COALESCE(rf.fase_evaluacion, 'post'), 'form_id', rf.form_id,
            'invitacion_id', rf.invitacion_id, 'puntaje_minimo', rf.puntaje_minimo,
            'indice_percepcion', rf.indice_percepcion, 'hash_sha256', rf.hash_sha256,
            'respuestas_json', rf.respuestas_json)),
          round(rf.puntaje_obtenido::numeric, 2), rf.aprobado = 1, COALESCE(g1_ts(rf.submitted_at), now()), aid)
  ON CONFLICT (id) DO UPDATE SET answers = EXCLUDED.answers, score = EXCLUDED.score, passed = EXCLUDED.passed,
      taken_at = EXCLUDED.taken_at, assignment_id = EXCLUDED.assignment_id;
  PERFORM g1_pub_asignacion(rf.user_id, curso, rf.periodo_anio);
  RETURN did;
END $$;

-- Publicación completa (arranque / backfill). Devuelve los conteos publicados.
CREATE OR REPLACE FUNCTION formacion_g1.g1_publicar_en_demo() RETURNS JSONB
LANGUAGE plpgsql SECURITY DEFINER SET search_path = formacion_g1, pg_temp AS $$
DECLARE r RECORD; nu INT := 0; na INT := 0; ni INT := 0;
BEGIN
  PERFORM g1_pub_usuario('admin');
  FOR r IN SELECT id FROM formacion_g1.usuarios ORDER BY id LOOP
    PERFORM g1_pub_usuario(r.id); nu := nu + 1;
  END LOOP;
  FOR r IN SELECT user_id, formacion_id, periodo_anio FROM formacion_g1.formacion_usuario
           ORDER BY periodo_anio, formacion_id, user_id LOOP
    PERFORM g1_pub_asignacion(r.user_id, r.formacion_id, r.periodo_anio); na := na + 1;
  END LOOP;
  FOR r IN SELECT id FROM formacion_g1.respuestas_formulario ORDER BY submitted_at, id LOOP
    IF g1_pub_intento(r.id) IS NOT NULL THEN ni := ni + 1; END IF;
  END LOOP;
  RETURN jsonb_build_object('usuarios', nu, 'asignaciones', na, 'intentos', ni);
END $$;

-- ---------------------------------------------------------------- triggers (fila a fila, baratos)
CREATE OR REPLACE FUNCTION formacion_g1.g1_trg_publicar() RETURNS TRIGGER
LANGUAGE plpgsql SECURITY DEFINER SET search_path = formacion_g1, pg_temp AS $$
BEGIN
  IF current_setting('g1.publicar_demo', true) = 'off' THEN RETURN NULL; END IF;
  IF TG_TABLE_NAME = 'usuarios' THEN
    PERFORM g1_pub_usuario(NEW.id);
  ELSIF TG_TABLE_NAME = 'formacion_usuario' THEN
    PERFORM g1_pub_asignacion(NEW.user_id, NEW.formacion_id, NEW.periodo_anio);
  ELSIF TG_TABLE_NAME = 'respuestas_formulario' THEN
    PERFORM g1_pub_intento(NEW.id);
  END IF;
  RETURN NULL;
EXCEPTION WHEN others THEN
  -- Publicar en demo nunca debe impedir la operación del agente; el arranque vuelve a sincronizar todo.
  RAISE WARNING 'G1: no se pudo publicar % en demo: %', TG_TABLE_NAME, SQLERRM;
  RETURN NULL;
END $$;

DROP TRIGGER IF EXISTS g1_publicar_demo ON formacion_g1.usuarios;
CREATE TRIGGER g1_publicar_demo AFTER INSERT OR UPDATE ON formacion_g1.usuarios
  FOR EACH ROW EXECUTE FUNCTION formacion_g1.g1_trg_publicar();
DROP TRIGGER IF EXISTS g1_publicar_demo ON formacion_g1.formacion_usuario;
CREATE TRIGGER g1_publicar_demo AFTER INSERT OR UPDATE ON formacion_g1.formacion_usuario
  FOR EACH ROW EXECUTE FUNCTION formacion_g1.g1_trg_publicar();
DROP TRIGGER IF EXISTS g1_publicar_demo ON formacion_g1.respuestas_formulario;
CREATE TRIGGER g1_publicar_demo AFTER INSERT OR UPDATE ON formacion_g1.respuestas_formulario
  FOR EACH ROW EXECUTE FUNCTION formacion_g1.g1_trg_publicar();

ALTER FUNCTION formacion_g1.g1_ts(TEXT) OWNER TO g1_publicador;
ALTER FUNCTION formacion_g1.g1_demo_id(TEXT, TEXT) OWNER TO g1_publicador;
ALTER FUNCTION formacion_g1.g1_pub_usuario(TEXT) OWNER TO g1_publicador;
ALTER FUNCTION formacion_g1.g1_pub_curso(TEXT, INT) OWNER TO g1_publicador;
ALTER FUNCTION formacion_g1.g1_pub_asignacion(TEXT, TEXT, INT) OWNER TO g1_publicador;
ALTER FUNCTION formacion_g1.g1_pub_intento(TEXT) OWNER TO g1_publicador;
ALTER FUNCTION formacion_g1.g1_publicar_en_demo() OWNER TO g1_publicador;
ALTER FUNCTION formacion_g1.g1_trg_publicar() OWNER TO g1_publicador;
REVOKE ALL ON FUNCTION formacion_g1.g1_demo_id(TEXT, TEXT), formacion_g1.g1_pub_usuario(TEXT),
       formacion_g1.g1_pub_curso(TEXT, INT), formacion_g1.g1_pub_asignacion(TEXT, TEXT, INT),
       formacion_g1.g1_pub_intento(TEXT), formacion_g1.g1_publicar_en_demo(), formacion_g1.g1_trg_publicar() FROM PUBLIC;
GRANT EXECUTE ON FUNCTION formacion_g1.g1_publicar_en_demo(), formacion_g1.g1_trg_publicar() TO agente_g1;

-- ---------------------------------------------------------------- vistas de lectura (misma forma que las tablas del agente)
CREATE OR REPLACE VIEW formacion_g1.v_demo_usuarios AS
SELECT v.g1_id AS id,
       btrim(u.first_name || ' ' || u.last_name) AS nombre,
       u.email,
       split_part(p."position", ' | ', 2) AS rol,
       NULLIF(split_part(p.area, ' | ', 2), '') AS facultad,
       NULLIF(split_part(p.area, ' | ', 3), '') AS departamento,
       split_part(p.area, ' | ', 1) AS sede,
       split_part(p."position", ' | ', 1) AS modalidad_contrato,
       CASE WHEN u.is_active THEN 1 ELSE 0 END AS activo,
       to_char(u.date_joined AT TIME ZONE 'UTC', 'YYYY-MM-DD HH24:MI:SS') AS created_at
  FROM formacion_g1.demo_vinculo v
  JOIN demo.auth_user u ON u.id = v.demo_id
  JOIN demo.core_userprofile p ON p.user_id = u.id
 WHERE v.tipo = 'usuario'
 ORDER BY v.demo_id;   -- orden de publicación = orden de alta en el agente (listas con empates idénticas)

CREATE OR REPLACE VIEW formacion_g1.v_demo_formaciones AS
SELECT DISTINCT ON (lower(split_part(t.training_code, '-', 2)))
       lower(split_part(t.training_code, '-', 2)) AS id,
       t.title AS titulo,
       t.description AS descripcion,
       NULLIF(split_part(t.area, ' | ', 2), '') AS obligatoria_para,
       COALESCE(NULLIF(split_part(t.duration, ' ', 1), '')::int, 60) AS duracion_minutos,
       split_part(t.area, ' | ', 1) AS control_iso,
       to_char(t.created_at AT TIME ZONE 'UTC', 'YYYY-MM-DD HH24:MI:SS') AS created_at
  FROM demo.core_training t
 WHERE t.training_code LIKE 'G1-%' AND NOT t.is_deleted
 ORDER BY lower(split_part(t.training_code, '-', 2)), t.training_code DESC;

-- estado: completado si aprobó; si no, en curso/vencido según si empezó y su plazo individual; si no empezó, pendiente.
CREATE OR REPLACE VIEW formacion_g1.v_demo_formacion_usuario AS
SELECT COALESCE(va.extra->>'fu_id', 'demo_' || a.id) AS id,
       vu.g1_id AS user_id,
       lower(split_part(t.training_code, '-', 2)) AS formacion_id,
       CASE WHEN a.passed THEN 'completado'
            WHEN a.video_watched AND COALESCE((va.extra->>'fecha_vencimiento')::date, t.end_date) < current_date THEN 'vencido'
            WHEN a.video_watched THEN 'en_curso'
            ELSE 'pendiente' END AS estado,
       to_char(a.assigned_at AT TIME ZONE 'UTC', 'YYYY-MM-DD') AS fecha_asignacion,
       to_char(a.completed_at AT TIME ZONE 'UTC', 'YYYY-MM-DD') AS fecha_completado,
       COALESCE(va.extra->>'fecha_vencimiento', to_char(t.end_date, 'YYYY-MM-DD')) AS fecha_vencimiento,
       va.extra->>'certificado_url' AS certificado_url,
       split_part(t.training_code, '-', 3)::int AS periodo_anio
  FROM demo.core_trainingassignment a
  JOIN demo.core_training t ON t.id = a.training_id
  JOIN formacion_g1.demo_vinculo vu ON vu.tipo = 'usuario' AND vu.demo_id = a.user_id
  LEFT JOIN formacion_g1.demo_vinculo va ON va.tipo = 'asignacion' AND va.demo_id = a.id
 WHERE a.is_mandatory AND t.training_code LIKE 'G1-%' AND NOT t.is_deleted
 ORDER BY a.id;

CREATE OR REPLACE VIEW formacion_g1.v_demo_respuestas_formulario AS
SELECT COALESCE(x.answers->>'g1_id', 'demo_' || x.id) AS id,
       x.answers->>'form_id' AS form_id,
       vu.g1_id AS user_id,
       x.answers->>'invitacion_id' AS invitacion_id,
       COALESCE(x.answers->>'respuestas_json', '[]') AS respuestas_json,
       x.score::float8 AS puntaje_obtenido,
       COALESCE((x.answers->>'puntaje_minimo')::float8, t.min_score::float8) AS puntaje_minimo,
       CASE WHEN x.passed THEN 1 ELSE 0 END AS aprobado,
       (x.answers->>'indice_percepcion')::float8 AS indice_percepcion,
       COALESCE(x.answers->>'fase', 'post') AS fase_evaluacion,
       split_part(t.training_code, '-', 3)::int AS periodo_anio,
       COALESCE(x.answers->>'hash_sha256', '') AS hash_sha256,
       to_char(x.taken_at AT TIME ZONE 'UTC', 'YYYY-MM-DD HH24:MI:SS') AS submitted_at,
       lower(split_part(t.training_code, '-', 2)) AS curso_id
  FROM demo.core_trainingexamattempt x
  JOIN demo.core_trainingassignment a ON a.id = x.assignment_id
  JOIN demo.core_training t ON t.id = a.training_id
  JOIN formacion_g1.demo_vinculo vu ON vu.tipo = 'usuario' AND vu.demo_id = a.user_id
 WHERE t.training_code LIKE 'G1-%' AND NOT t.is_deleted
 ORDER BY x.id;

ALTER VIEW formacion_g1.v_demo_usuarios OWNER TO agente_g1;
ALTER VIEW formacion_g1.v_demo_formaciones OWNER TO agente_g1;
ALTER VIEW formacion_g1.v_demo_formacion_usuario OWNER TO agente_g1;
ALTER VIEW formacion_g1.v_demo_respuestas_formulario OWNER TO agente_g1;
