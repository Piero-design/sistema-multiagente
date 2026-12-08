# Grupo 6 · PII Process

El agente registra metadatos de activos, prepara el registro de actividades de tratamiento (ROPA) y responde a G3 cuando solicita confirmar la cobertura de un sistema. El histórico de Continua 3 identifica procesos, activos, responsables y el estado de su revisión al día de corte.

## Carga en Codespaces y en el VPS

Desde la raíz de esta rama, en el archivo privado `.env`, define `G6_DB_PASSWORD` para el rol de aplicación. Ejecuta la semilla una vez que exista Gestitel y antes de que G2, G7 y G8 referencien sus IDs. El inicializador crea una identidad técnica inactiva para satisfacer el campo de autor de Gestitel. La semilla se puede repetir.

```sh
docker compose up -d postgres
docker compose run --rm db-init
docker compose exec -T postgres sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < database/seeds/g6_pii_process.sql
docker compose up -d --build agent-g6 backend frontend
```

Para datos previos del inventario SQLite, conserva el volumen anterior y sigue las instrucciones de importación al final. Las consultas históricas se basan únicamente en expedientes del escenario académico identificados por el prefijo G6.

## Códigos para los otros equipos

Los procesos tienen los códigos G6-P-ADM (Admisión), MAT (Matrícula), NOT (Notas), PAY (PayUNSA), CAS (Planillas CAS), DOC (Planillas Docentes), BIE (Bienestar) y MED (Centro Médico), todos con el mismo prefijo. Cada activo combina proceso y sede, por ejemplo `G6-A-MAT-CAM`. Las cuatro terminaciones son CEN, CAM, MOL y PED. Consulta los IDs de la **instalación compartida** antes de crear una clave foránea:

```sql
SELECT proceso_codigo, proceso_id, activo_codigo, activo_id, sede
FROM demo.g6_catalogo ORDER BY proceso_codigo, sede;
```

La muestra comprende 8 procesos, 32 activos y 96 operaciones para 2024–2026 en la organización `UNSA-DEMO`. Gestitel enlaza cada operación a un registro de evaluación de impacto, y ese registro enlaza al activo. Los soportes sintéticos utilizados como padres están rotulados como pendientes de evaluación por el equipo de riesgos.

## Demostración y exposición

1. **Minutos 0–3.** Abre **G6 · Inventario**. Explica cómo el formulario envía la acción al orquestador, cómo el adaptador llama a FastAPI y cómo G6 aplica reglas de clasificación. Ubica PostgreSQL en la arquitectura del VPS una vez desplegado.
2. **3–6.** Muestra cómo se relacionan proceso, activo y operación. Busca Matrícula en Camaná y enseña el código estable junto al ID que la instancia asignó.
3. **6–9.** En **Histórico ROPA**, pregunta cuántas revisiones de Camaná quedaron pendientes al cierre de 2025. Selecciona 2025 en ambos años, Camaná y corte 2025-12-31. En los datos iniciales deben aparecer ocho operaciones: una atrasada, cuatro parciales y tres al día. Señala los IDs para justificar el resultado.
4. **9–12.** Selecciona **Redactar recordatorios** con los mismos filtros. Para Planillas Docentes aparece un pedido de regularización. Cambia a las revisiones parciales y muestra el texto que solicita el sustento faltante. El cliente MCP puede llamar a `inventario_redactar_recordatorios` con estos filtros. El frontend usa el adaptador HTTP. Ambos llaman al mismo código y devuelven borradores revisables con cero envíos.
5. **12–15.** Muestra el sobre `confirmar_cobertura` generado por G3, su SHA-256 y las dos respuestas posibles. En la muestra, Matrícula tiene activos en cuatro sedes y Biblioteca carece de coincidencias. La validación de identidad y la decisión sobre el titular pertenecen a G3.

## Importación de revisiones anteriores

En una máquina con acceso al antiguo archivo y al PostgreSQL de destino, instala las dependencias de G6, configura PGHOST, PGPORT, PGDATABASE, PGUSER y PGPASSWORD, y ejecuta desde la carpeta del agente:

```sh
python -m inventario.importar_sqlite /ruta/al/inventario.sqlite3
```

El importador abre el archivo en modo lectura y recupera las revisiones y la versión vigente de cada activo. El campo de fecha de las revisiones representa la fecha de importación en Gestitel.
