DO $$ BEGIN
 IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='agente_g6') THEN CREATE ROLE agente_g6 NOLOGIN; END IF;
END $$;
SELECT format('GRANT CONNECT ON DATABASE %I TO agente_g6',current_database()) \gexec
GRANT USAGE ON SCHEMA demo TO agente_g6;
GRANT SELECT ON demo.g6_author,demo.g6_catalogo,demo.g6_review,demo.g6_inventory,demo.g6_revision,
 demo.core_personaldataoperation,demo.core_personaldataimpactassessment TO agente_g6;
GRANT INSERT,UPDATE ON demo.g6_inventory TO agente_g6;
GRANT INSERT ON demo.g6_revision TO agente_g6;
GRANT INSERT ON demo.core_asset TO agente_g6;
GRANT UPDATE(name,updated_at,data_categories,purpose,owner) ON demo.core_asset TO agente_g6;
GRANT SELECT(id,code) ON demo.core_asset TO agente_g6;
GRANT USAGE ON SEQUENCE demo.core_asset_id_seq TO agente_g6;
