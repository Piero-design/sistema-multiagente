-- Synthetic G4 fixtures. Apply as the seed administrator after step 1 of the shared load.
BEGIN;
SET LOCAL TIME ZONE 'America/Lima';
SELECT pg_advisory_xact_lock(hashtext('pims.g4.seed'));

INSERT INTO demo.auth_user(password,is_superuser,username,first_name,last_name,email,is_staff,is_active,date_joined)
VALUES ('!',false,'g4_seed_sintetico','Auditor','Sintético','auditor@example.invalid',false,false,now())
ON CONFLICT (username) DO NOTHING;

CREATE TEMP TABLE g4_seed_sites ON COMMIT DROP AS
SELECT year, site, site_no, format('G4-SYN-%s-%s',year,lpad(site_no::text,2,'0')) AS code
FROM generate_series(2024,2026) AS year
CROSS JOIN (VALUES (1,'Central'),(2,'Camaná'),(3,'Mollendo'),(4,'El Pedregal')) s(site_no,site);

INSERT INTO demo.core_audit(created_at,updated_at,is_deleted,audit_code,audit_type,name,scope,objective,
                            start_date,end_date,lead_auditor,audit_team,involved_areas,status,progress,created_by_id)
SELECT make_date(year,3,1)+time '09:00',make_date(year,3,15)+time '17:00',false,code,'I',
       format('Auditoría sintética %s %s',site,year),'Privacidad: documentación y derechos','Verificar evidencias y acciones',
       make_date(year,3,1),make_date(year,3,15),'Auditor de demostración','Grupo 4',site,'C',100,u.id
FROM g4_seed_sites CROSS JOIN demo.auth_user u WHERE u.username='g4_seed_sintetico'
ON CONFLICT (audit_code) DO NOTHING;

INSERT INTO demo.g4_audit_context(audit_id,sede,sintetico)
SELECT a.id,s.site,true FROM g4_seed_sites s JOIN demo.core_audit a ON a.audit_code=s.code
JOIN demo.auth_user u ON u.id=a.created_by_id AND u.username='g4_seed_sintetico'
ON CONFLICT DO NOTHING;

CREATE TEMP TABLE g4_seed_findings ON COMMIT DROP AS
SELECT a.id AS audit_id,s.*,x.pos,x.tema,
       CASE WHEN year=2026 THEN x.ref ELSE format('INT-%s',lpad(pos::text,2,'0')) END AS requisito,
       CASE WHEN year=2026 THEN 'ISO/IEC 27701:2025' ELSE 'Procedimiento interno sintético UNSA' END AS norma
FROM g4_seed_sites s JOIN demo.core_audit a ON a.audit_code=s.code
JOIN demo.g4_audit_context c ON c.audit_id=a.id AND c.sintetico
CROSS JOIN (VALUES (1,'Control documental','7.5.3'),(2,'Programa de auditoría','9.2'),
                   (3,'Solicitudes de titulares','A.1.3.10')) x(pos,tema,ref);

INSERT INTO demo.core_auditfinding(classification,description,evidence,position,audit_id)
SELECT 'N',format('[SINTÉTICO] %s: respaldo incompleto',tema),format('Expediente ficticio %s, revisión %s',code,pos),pos,audit_id
FROM g4_seed_findings s WHERE NOT EXISTS
(SELECT 1 FROM demo.core_auditfinding f WHERE f.audit_id=s.audit_id AND f.position=s.pos);

INSERT INTO demo.g4_finding_context(finding_id,norma,requisito,severidad,tema)
SELECT f.id,s.norma,s.requisito,'menor',s.tema FROM g4_seed_findings s
JOIN demo.core_auditfinding f ON f.audit_id=s.audit_id AND f.position=s.pos ON CONFLICT DO NOTHING;

CREATE TEMP TABLE g4_seed_actions ON COMMIT DROP AS
SELECT f.id AS finding_id,s.tema,act,format('%s-%s-%s',site_no,pos,act) AS owner_code,
       ((year+site_no-1+pos-1+act)%3)*50 AS progress,make_date(year,6,9+pos+act) AS due,
       make_date(year,3,16) AS first_update
FROM g4_seed_findings s JOIN demo.core_auditfinding f ON f.audit_id=s.audit_id AND f.position=s.pos
CROSS JOIN generate_series(1,2) AS act;

INSERT INTO demo.core_auditactionplan(action_plan,responsible,due_date,status,progress,closed_at,position,finding_id)
SELECT format('[SINTÉTICO] Completar y verificar respaldo %s de %s',act,tema),format('Responsable demo %s',owner_code),
       due,CASE progress WHEN 0 THEN 'P' WHEN 100 THEN 'C' ELSE 'E' END,progress,
       CASE WHEN progress=100 THEN due END,act,finding_id
FROM g4_seed_actions s WHERE NOT EXISTS
(SELECT 1 FROM demo.core_auditactionplan p WHERE p.finding_id=s.finding_id AND p.position=s.act);

INSERT INTO demo.g4_action_context(action_id,email)
SELECT p.id,format('g4-demo-%s@example.invalid',owner_code) FROM g4_seed_actions s
JOIN demo.core_auditactionplan p ON p.finding_id=s.finding_id AND p.position=s.act ON CONFLICT DO NOTHING;

INSERT INTO demo.g4_action_history(action_id,progress,evidence,actor,created_at)
SELECT p.id,s.progress,'[SINTÉTICO] Avance histórico inicial de demostración','g4_seed_sintetico',
       CASE WHEN s.progress=100 THEN s.due ELSE s.first_update END
FROM g4_seed_actions s JOIN demo.core_auditactionplan p ON p.finding_id=s.finding_id AND p.position=s.act
WHERE NOT EXISTS(SELECT 1 FROM demo.g4_action_history h WHERE h.action_id=p.id);
COMMIT;
