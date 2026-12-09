-- Metadata for G6; the shared asset, process and ROPA remain in Gestitel.
BEGIN;
INSERT INTO demo.auth_user(password,is_superuser,username,first_name,last_name,email,is_staff,is_active,date_joined)
VALUES ('!',false,'g6_inventario_tecnico','Inventario','G6','',false,false,now()) ON CONFLICT(username) DO NOTHING;

CREATE OR REPLACE VIEW demo.g6_author AS
SELECT id FROM demo.auth_user WHERE username='g6_inventario_tecnico' AND NOT is_active;
CREATE TABLE IF NOT EXISTS demo.g6_inventory (
    asset_key text PRIMARY KEY,
    asset_id bigint UNIQUE NOT NULL REFERENCES demo.core_asset,
    organizacion text NOT NULL,
    sistema text NOT NULL,
    documento jsonb NOT NULL
);
CREATE INDEX IF NOT EXISTS g6_inventory_scope ON demo.g6_inventory(organizacion,sistema);
CREATE TABLE IF NOT EXISTS demo.g6_revision (
    asset_key text REFERENCES demo.g6_inventory, sha256 text NOT NULL,
    documento jsonb NOT NULL, creado timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY(asset_key,sha256)
);
CREATE TABLE IF NOT EXISTS demo.g6_review (
    operation_id bigint PRIMARY KEY REFERENCES demo.core_personaldataoperation,
    anio integer NOT NULL, sede text NOT NULL, vence date NOT NULL,
    entrega_parcial date, entrega_completa date, correo text NOT NULL,
    UNIQUE(anio,sede,operation_id)
);
CREATE TABLE IF NOT EXISTS demo.g6_seed_fields (
    asset_id bigint PRIMARY KEY REFERENCES demo.core_asset, campos jsonb NOT NULL
);
CREATE OR REPLACE VIEW demo.g6_catalogo AS
SELECT p.id AS proceso_id,p.code AS proceso_codigo,p.name AS proceso,
       a.id AS activo_id,a.code AS activo_codigo,a.name AS activo,a.location AS sede,
       f.campos,a.owner AS responsable,a.purpose AS finalidad
FROM demo.core_asset a JOIN demo.core_process p ON p.id=a.process_id
JOIN demo.g6_seed_fields f ON f.asset_id=a.id
WHERE NOT a.is_deleted AND NOT p.is_deleted AND p.code LIKE 'G6-P-%' AND a.code LIKE 'G6-A-%';
COMMIT;
