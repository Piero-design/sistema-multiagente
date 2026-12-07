# G4 · Guía de ejecución y exposición

## Qué añadió el grupo

M1 prepara el checklist, M2 evalúa la evidencia y M3 consolida una propuesta para revisión humana. Continua 3 incorpora el historial del programa de auditorías, las no conformidades y el seguimiento de las acciones. El formulario de avance identifica al auditor y conserva el sustento. La fuente del histórico es la base PostgreSQL del Grupo B.

```mermaid
flowchart LR
  UI[Página G4] --> O[Orquestador]
  O --> A[Adaptador HTTP G4]
  A --> G[Agente FastAPI]
  UI --> H[Sesión Auditor o DPO]
  H --> G
  G --> L[Gateway LLM G4]
  S[Skill de auditoría] --> G
  G --> T[Herramientas de consulta y citación]
  T --> D[(PostgreSQL compartido · demo)]
  O --> X[(PostgreSQL · orchestrator.execution)]
```

El gateway entrega al agente la petición de herramienta del modelo. El agente valida el nombre y aplica los parámetros de la pantalla. El modelo recibe el resultado de la consulta para redactar la respuesta. Las citaciones se redactan con plantillas de seguimiento y se guardan con el actor autenticado y la clave de operación. Este recorrido usa HTTP, la skill y consultas SQL parametrizadas. Los componentes MCP y RAG del diagrama general corresponden a los flujos de la plataforma que efectivamente los invocan.

## Preparar Codespaces o el VPS

1. Abre esta rama del repositorio. En el archivo privado `.env`, define valores propios para `G4_DB_PASSWORD` y `G4_BRIDGE_TOKEN`. En `HUMAN_USERS` conserva las cuentas del equipo y agrega una con rol `Auditor` o `DPO`. Para la demo con modelo, configura la clave de G4 en el gateway y usa un modelo que admita llamadas a herramientas.
2. Desde la raíz, ejecuta las siguientes órdenes. El inicializador configura el acceso de G4 y aplica las migraciones. En la BD compartida, coordina la carga de esta semilla de paso 2 después de los grupos 6 y 5; en una copia local se puede probar de forma independiente.

```sh
docker compose up -d postgres
docker compose run --rm db-init
docker compose exec -T postgres sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < database/seeds/g4_audits_actions.sql
docker compose up -d --build backend agent-g4 frontend
```

3. Abre **G4 · Audits + Actions**. Los datos proceden del esquema `demo`. La pantalla recupera solo expedientes con metadatos G4. El seed identifica filas por expediente y posición. La cuenta sintética de autoría está inactiva. El filtro de no conformidades usa el código de la muestra `N`. Los años 2024 y 2025 conservan criterios internos del escenario, mientras que las auditorías de marzo de 2026 sí usan la edición 2025.
4. Como comprobación inicial, consulta las cuatro sedes y selecciona el corte **2026-12-06**. La semilla intacta da 12 auditorías, 36 hallazgos y 72 acciones, con 24 acciones en cada categoría de avance. Cada año aporta cuatro auditorías y doce hallazgos. Los cambios posteriores de avance pueden modificar el reparto. Para recorrer el caso sin proveedor, usa **Consultar histórico PostgreSQL** y **Generación directa**.

## Video técnico de 15 minutos

| Tiempo | Qué mostrar | Qué demostrar |
|---|---|---|
| 0–3 min · integrante 1 | Diagrama y pantalla G4 | Explica la entrada del orquestador al adaptador, el gateway y las herramientas. Identifica el VPS del equipo cuando puedan mostrar el despliegue. |
| 3–6 min · integrante 2 | Expediente G4-SYN-2026-01 y tablas | Sigue la relación de una auditoría a sus tres hallazgos y de un hallazgo a dos acciones. Muestra por qué contar filas del join duplicaría los hallazgos. |
| 6–9 min · integrante 3 | Consulta histórica | Con el corte de ejemplo pregunta «¿Qué temas de no conformidad se repiten desde 2024 en Camaná y qué acciones siguen al 0 %?» Selecciona Camaná, deja todos los avances y usa **Consultar al agente**. Contrasta sus identificadores con la fuente SQL desplegable. |
| 9–12 min · integrante 4 | Citaciones y sesión humana | Selecciona sede y una fecha futura. Inicia sesión y pulsa **Preparar citaciones diferenciadas** con el modo **Agente con herramienta**. Abre un borrador por estado y compara responsable, hora y evidencia requerida. Al repetir con la misma clave se recupera el lote. |
| 12–15 min · integrante 5 | Seguimiento y trazabilidad | Toma el ID de una acción abierta. Registra un avance con sustento, repite la consulta con corte de hoy y verifica el cambio. Distingue el avance declarado de la evaluación posterior de eficacia. Muestra el historial o el informe M3 según el ejemplo. |

La fecha de citación es la propuesta para cada reunión. El sistema guarda borradores y devuelve cuántos se enviaron (cero en este alcance). Usa **Nueva operación** si cambias los filtros o la fecha. Los correos de demostración terminan en `.invalid`.
