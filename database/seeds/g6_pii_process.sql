-- Step 1. Synthetic organization UNSA-DEMO; no people or production identifiers.
BEGIN;
SET LOCAL TIME ZONE 'America/Lima';
SELECT pg_advisory_xact_lock(hashtext('g6.seed'));
CREATE TEMP TABLE g6_scope ON COMMIT DROP AS
SELECT * FROM (VALUES
 ('ADM','Admisión','C','Admisión','Gestionar postulaciones','["dni","correo"]'::jsonb),
 ('MAT','Matrícula','C','Registro académico','Registrar matrículas','["dni","codigo_estudiante"]'),
 ('NOT','Notas','C','Registro académico','Registrar calificaciones','["codigo_estudiante","promedio"]'),
 ('PAY','PayUNSA','C','Tesorería','Conciliar pagos','["dni","cuenta_bancaria"]'),
 ('CAS','Planillas CAS','A','Personal','Liquidar remuneraciones CAS','["dni","cuenta_bancaria"]'),
 ('DOC','Planillas Docentes','A','Personal','Liquidar remuneraciones docentes','["dni","cuenta_bancaria"]'),
 ('BIE','Bienestar','A','Bienestar','Gestionar apoyos estudiantiles','["dni","domicilio"]'),
 ('MED','Centro Médico','A','Salud','Atender consultas de salud','["dni","diagnostico"]')
) p(tag,system_name,kind,area,purpose,fields)
CROSS JOIN (VALUES ('CEN','Central',1),('CAM','Camaná',2),('MOL','Mollendo',3),('PED','El Pedregal',4)) l(site,site_name,site_no);
INSERT INTO demo.core_process(created_at,updated_at,is_deleted,code,name,type,area,responsible,objective,status,created_by_id)
SELECT DISTINCT '2024-01-01'::date,'2024-01-01'::date,false,'G6-P-'||tag,system_name,kind,area,'Coordinación '||area,purpose,'A',u.id
FROM g6_scope CROSS JOIN demo.g6_author u ON CONFLICT(code) DO NOTHING;
INSERT INTO demo.core_asset(created_at,updated_at,is_deleted,code,name,owner,location,is_data_asset,
 weight_confidentiality,weight_integrity,weight_availability,data_categories,pii_controls,third_party_transfer,
 national_transfers,cross_border_flow,international_flows,cid_method,created_by_id,process_id,purpose)
SELECT '2024-01-01','2024-01-01',false,'G6-A-'||tag||'-'||site,system_name||' · '||site_name,
 s.area||' · '||site_name,site_name,true,0,0,0,
 CASE WHEN tag IN ('PAY','CAS','DOC') THEN '["Identificación","Financieros"]'::jsonb
      WHEN tag='MED' THEN '["Identificación","Salud"]'::jsonb
      WHEN tag IN ('ADM','BIE') THEN '["Identificación","Contacto"]'::jsonb
      ELSE '["Identificación","Académicos"]'::jsonb END,'[]',false,'[]',false,'[]','M',u.id,p.id,purpose
FROM g6_scope s JOIN demo.core_process p ON p.code='G6-P-'||tag CROSS JOIN demo.g6_author u
ON CONFLICT(code) DO NOTHING;

INSERT INTO demo.g6_seed_fields(asset_id,campos)
SELECT a.id,s.fields FROM g6_scope s JOIN demo.core_asset a ON a.code='G6-A-'||s.tag||'-'||s.site
ON CONFLICT DO NOTHING;
-- Gestitel requires an assessment FK on every operation. The seed creates a labeled
-- draft technical parent, with no claim of approval by the risk agent.
INSERT INTO demo.core_personaldataimpactassessment(created_at,updated_at,is_deleted,asset_id,necessity_justification,
 proportionality_justification,data_subject_risks,mitigation_measures,prior_consultation_required,conclusion)
SELECT '2024-01-01','2024-01-01',false,c.activo_id,'Pendiente','Pendiente','Pendiente','Pendiente',false,
 'G6-SYN: soporte de la muestra ROPA, pendiente de evaluación'
FROM demo.g6_catalogo c WHERE NOT EXISTS(SELECT 1 FROM demo.core_personaldataimpactassessment x
 WHERE x.asset_id=c.activo_id AND x.conclusion='G6-SYN: soporte de la muestra ROPA, pendiente de evaluación');

CREATE TEMP TABLE g6_records ON COMMIT DROP AS
SELECT c.*,x.id AS assessment,year,format('G6-ROP-%s-%s',c.activo_codigo,year) AS ref,
       (year+s.site_no+ascii(right(s.tag,1)))%3 AS stage,s.site,s.tag
FROM demo.g6_catalogo c JOIN g6_scope s ON c.activo_codigo='G6-A-'||s.tag||'-'||s.site
JOIN demo.core_personaldataimpactassessment x ON x.asset_id=c.activo_id
 AND x.conclusion='G6-SYN: soporte de la muestra ROPA, pendiente de evaluación'
CROSS JOIN generate_series(2024,2026) AS year;
INSERT INTO demo.core_personaldataoperation(operation_type,occurred_at,description,recipient,purpose,legal_basis,
 responsible,is_cross_border,destination_country,data_categories_involved,annulment_reason,created_at,assessment_id)
SELECT 'Registro',make_date(year,3,1),ref,'Unidad interna',finalidad,'Pendiente de validación',
 responsable,false,'',(SELECT data_categories FROM demo.core_asset WHERE id=r.activo_id),'',make_date(year,3,1),assessment
FROM g6_records r WHERE NOT EXISTS (SELECT 1 FROM demo.core_personaldataoperation o WHERE o.assessment_id=r.assessment AND o.description=r.ref);
INSERT INTO demo.g6_review(operation_id,anio,sede,vence,entrega_parcial,entrega_completa,correo)
SELECT o.id,year,r.sede,make_date(year,6,30),CASE WHEN stage>0 THEN make_date(year,6,10) END,
 CASE WHEN stage=2 THEN make_date(year,6,23) END,lower(tag||'-'||site)||'@example.invalid'
FROM g6_records r JOIN demo.core_personaldataoperation o ON o.assessment_id=r.assessment AND o.description=r.ref
ON CONFLICT(operation_id) DO NOTHING;
COMMIT;
