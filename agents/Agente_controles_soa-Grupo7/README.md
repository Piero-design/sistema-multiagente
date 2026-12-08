# Agente G7: Indicadores / Dashboard del PIMS + Brecha normativa y SoA

Grupo 7 del sistema multiagente PIMS de la UNSA (ISO/IEC 27701:2025 sobre ISO/IEC 27001:2022, Ley N.° 29733).
Avance 3 (issue #14): el módulo obligatorio es **Indicators**. El agente ya no es "solo de SoA". Mide el PIMS con
40 KPIs mensuales (2024-2026), calcula la brecha de las cláusulas 4 a 10 y del Anexo A, y avisa a los responsables
de los KPIs fuera de meta. La Declaración de Aplicabilidad (SoA) se queda como un módulo más.

> Todos los datos son **sintéticos**. Los responsables se identifican solo por **cargo**, con el catálogo común de la
> UNSA que publicó el Grupo 5 (`database/seeds/g5/datos_unsa.py`): sedes Central, Camaná, Mollendo y El Pedregal, sin
> nombres de personas. Los correos usan el dominio reservado `@unsa.example`, que no existe.
> Los correos se generan solo como **borradores** (.eml). El agente no envía nada.

## Módulos

| # | Módulo | Qué hace | Tablas del esquema `demo` |
|---|---|---|---|
| 1 | Dashboard de Indicadores | 40 KPIs con semáforo, serie mensual 2024-01 a 2026-11, comparativa anual y por sede (central, Camaná, Mollendo, El Pedregal) | `core_dashboardtarget`, `core_dashboardsnapshot` |
| 2 | Brecha normativa | Cumplimiento de 69 requisitos (cláusulas 4 a 10) y madurez CMMI (0 a 5) de 142 controles | `core_gaprequirement`, `core_gapannexaassessment`, `core_annexacontrol` |
| 3 | Alertas a responsables (Demo 2) | Clasifica a los 12 responsables con acciones asignadas en **sin avance / a medias / al día** y redacta tres correos distintos: citación, recordatorio y reconocimiento | lectura de las anteriores |
| 4 | SoA (Declaración de Aplicabilidad) | Aplicabilidad por rol (responsable/encargado) de los 142 controles y exportación Word con la plantilla docente | `core_annexacontrol` + estado local |
| 5 | Base normativa (RAG) | Consulta semántica sobre normativa y políticas de la UNSA | `knowledge/` |

## Preguntas de la demo (diseño SDD)

Los datos se generaron **a partir de estas preguntas**. Cada una tiene una respuesta verificable en los tests
(`tif-pims-controles/tests/test_indicadores.py`).

| Pregunta | Respuesta esperada con los datos sintéticos |
|---|---|
| ¿Cómo evolucionó el cumplimiento global del PIMS entre 2024 y 2026? | Sube cada año (cierre 2026: 59,4 %), con una caída en jun-jul 2025 |
| ¿Qué sede está más rezagada y cuál mejoró más desde 2024? | Mollendo es la más rezagada y El Pedregal la que más mejoró |
| ¿Qué cláusula tiene la mayor brecha? | Cláusula 9 (evaluación del desempeño), 41,8 % |
| ¿Cómo está la madurez del Anexo A? | Madurez global 2,96 de 5; A.7 (controles físicos) es el grupo más débil |
| ¿Qué KPIs están en rojo en el último cierre? | 6 en rojo, 25 en ámbar y 9 en verde |
| ¿Quiénes tienen brechas vencidas? | Lista por responsable, con los días de atraso |
| Avisa a los responsables según su avance | Citación (sin avance), recordatorio (a medias) y reconocimiento (al día), con copia al Oficial de Datos Personales (DPO) |

## Cómo ejecutarlo

```bash
cd agents/Agente_controles_soa-Grupo7/tif-pims-controles
pip install -r requirements.txt
python app.py            # http://127.0.0.1:5007
python -m pytest tests -q
```

Sin PostgreSQL, el agente usa el respaldo local (`knowledge/indicadores/*.json`). Son los mismos datos que el seed,
y la pantalla indica la fuente que está usando ("PostgreSQL" o "respaldo local").

### Datos en el PostgreSQL compartido

El seed del G7 sigue la convención común de `main`: cada grupo deja su script en `database/seeds/gN_*.sql` y
`db-init` los ejecuta en orden en cada arranque. El del G7 es **`database/seeds/g7_01_indicadores_2024_2026.sql`**, así
que **se carga solo** con `docker compose up`, sin cambios en `db-init.sh`. Se probó con el `db-init.sh` real sobre una
base nueva (después de los seeds `g5_00..02`) y con una segunda ejecución: no da errores ni duplica filas.

El seed es idempotente: añade 20 KPIs propios a `core_dashboardtarget`, rellena los niveles de las 69 + 142 filas
de brecha (solo las que siguen vacías o las que dejó el mismo seed) e inserta 1400 cierres mensuales. No crea usuarios
ni toca tablas de otros grupos. Para regenerarlo: `python bd/generar_datos_g7.py` (semilla fija, siempre produce el
mismo resultado, y escribe también el respaldo JSON). El catálogo del motor de reglas heredado se regenera con
`python bd/generar_catalogo_controles.py` (142 controles).

A mano (fuera de Docker): `psql -v ON_ERROR_STOP=1 -f database/seeds/g7_01_indicadores_2024_2026.sql`.

### Conectarlo en Docker (pendiente de la coordinación)

Los datos ya entran solos, pero el servicio `agent-g7` todavía no recibe variables de base de datos y el rol
`agente_g7` que crea `database/roles/00_agent_roles.sql` no tiene login. Mientras tanto el agente usa el respaldo local
(la pantalla muestra "respaldo local"). La coordinación tiene que hacer **dos** cambios:

**1. Login de solo lectura.** En `docker-compose.yml`, servicio `db-init`, montar la carpeta `bd/` del G7 (junto a la
línea `/g3bd`) y, en `docker/scripts/db-init.sh`, ejecutar el script del rol (debajo del bloque del Grupo 3):

```yaml
      - ./agents/Agente_controles_soa-Grupo7/bd:/g7bd:ro
```

```sh
# Group 7: login de solo lectura agente_g7 (default_transaction_read_only, sin auth_user)
if [ -f /g7bd/rol_lectura_g7.sql ]; then
  echo "[db-init] Group 7: read-only role agente_g7"
  psql -v ON_ERROR_STOP=1 -q -v schema=demo -v pw="${AGENTE_G7_DB_PASSWORD:-agente_g7_dev_pw}" -f /g7bd/rol_lectura_g7.sql
fi
```

**2. `docker-compose.yml`, servicio `agent-g7`**: añadir las variables de conexión **sin quitar** las `OLLAMA_*`
ni la dependencia de `llm-gateway` que ya tiene:

```yaml
    environment:
      # ... OLLAMA_* existentes ...
      G7_DB_HOST: postgres
      G7_DB_NAME: ${POSTGRES_DB:-gestitel}
      G7_DB_USER: agente_g7
      G7_DB_PASSWORD: ${AGENTE_G7_DB_PASSWORD:-agente_g7_dev_pw}
    depends_on:
      llm-gateway: {condition: service_healthy}
      db-init: {condition: service_completed_successfully}
```

Después basta con `docker compose up -d --build`; **no hace falta borrar el volumen**. Para comprobarlo, la pantalla
del G7 debe mostrar "Fuente: PostgreSQL" y `SELECT count(*) FROM demo.core_dashboardsnapshot;` debe devolver al
menos 1400.

### Qué lee el G7 de los otros grupos

| Grupo | Tabla o vista | Uso en el G7 |
|---|---|---|
| G5 | `v_g5_vigencia_documentos` (migración 007) o `core_document` | Evidencia de políticas y procedimientos, con su vigencia por sede |
| G5 | `core_dpacontract` + `core_dpaassessment` + `core_dpacontrolresult` | Resultado por control de los contratos DPA vigentes (Cumple → implementado, Parcial → parcial) |
| G3 | `core_arcorequest` | Evidencia de A.1.2.6 (derechos ARCO-P) |
| G1, G2, G6, G8 | `core_training`, `core_riskevaluation`, `core_asset`, `core_personaldataoperation`, `core_incident` | Evidencias de la SoA cuando esos grupos publiquen sus datos (hoy esas tablas vienen vacías en el dump) |

Cada consulta va en su propia transacción: si la tabla de un grupo no existe, el G7 sigue leyendo las demás.

### Variables de entorno

| Variable | Uso |
|---|---|
| `G7_DATABASE_URL` / `DATABASE_URL` / `G7_DB_*` / `DB_*` / `PG*` | Conexión al PostgreSQL compartido |
| `G7_DATA_SOURCE` | `auto` (por defecto), `postgres` o `local` |
| `G7_DB_WRITE` | `false` por defecto: el agente **solo lee** el PostgreSQL y guarda sus evaluaciones en el respaldo local. Con `true` también escribe evaluaciones de la SoA |
| `G7_LOCAL_STATE` | Ruta del estado local de la SoA |
| `G7_INDICADORES_DIR` | Carpeta alternativa de los JSON de respaldo |
| `PORT` | Puerto (5007) |

## API

Contrato con el orquestador: `POST /api/controles/ejecutar` responde **siempre HTTP 200** con `datos.soa` y
`datos.resumen`. Operaciones nuevas: `dashboard`, `serie_kpi`, `sedes`, `brecha`, `vencidos`,
`preguntar_indicadores`, `preparar_alertas`. Las operaciones de SoA siguen igual: `generar_soa`, `verificar_control`, etc.

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/api/indicadores/dashboard` | KPIs con semáforo y resumen |
| GET | `/api/indicadores/serie/<kpi>` | Serie mensual, cierres anuales y caídas relevantes |
| GET | `/api/indicadores/sedes` | Comparativa por sede |
| GET | `/api/indicadores/brecha` | Brecha por cláusula y por grupo del Anexo A |
| GET | `/api/indicadores/vencidos` | Brechas vencidas por responsable |
| POST | `/api/indicadores/preguntar` | `{"pregunta": "..."}`: Demo 1, preguntas comparativas |
| POST | `/api/indicadores/alertas` | `{"guardar": true}`: Demo 2, borradores diferenciados en `runtime/alertas/` |
| GET | `/api/controles/catalogo` | 142 controles (health check del orquestador) |
| POST | `/api/controles/exportar-docx` | SoA en Word con la plantilla docente |

## Entregables del avance 3 (`entregables/`)

> La carpeta `entregables/` está en el `.gitignore`: los entregables de la tarea se entregan aparte y no se
> versionan en el repositorio.

| Ítem | Archivo |
|---|---|
| 1. Documentos y registros con datos sintéticos (zip) | `G7_documentos_y_registros.zip`: DOC-G7-01 Lista de requisitos, DOC-G7-02 Informe de indicadores (cl. 9.1), DOC-G7-03 Minutas de revisión por la dirección (cl. 9.3), DOC-G7-04 SoA (cl. 6.1.3) y REG-G7-01..05 (.csv, cabecera + 3 filas) |
| 2. Diagrama de arquitectura técnica | `arquitectura_tecnica_G7.jpg` |
| 3. Estructura del proyecto | `estructura_proyecto_G7.jpg` |
| 4. Capturas de preguntas y respuestas | `Capturas_preguntas_y_respuestas_G7.docx` (imágenes en `capturas/`) |

Los documentos parten de las plantillas docentes (ISO 27001 Forms, carpeta `Contexto/`). Para regenerarlos:

```powershell
.venv\Scripts\python -X utf8 entregables\generar_entregables.py   # documentos, registros, capturas.docx y zip
powershell -File entregables\actualizar_indices.ps1                # índices con Word y zip de nuevo
powershell -File entregables\diagramas\render.ps1                  # diagramas HTML a .jpg
```

Las capturas se toman con el agente en marcha (`python app.py`) y enlaces directos de la pantalla:
`?pregunta=...` (hace la pregunta al cargar), `?tab=tab-brecha-alertas`, `?alertas=1&abrir=sin_avance` y
`?solo=chat|alertas` (muestra solo ese bloque).

## Estructura

```
Agente_controles_soa-Grupo7/
├── bd/                        generadores (seed en database/seeds/g7_01_*.sql) y rol de solo lectura
├── entregables/               documentos y registros con datos sintéticos (avance 3)
└── tif-pims-controles/
    ├── app.py                 API Flask (puerto 5007)
    ├── service.py             orquesta SoA + indicadores (contrato blindado)
    ├── indicadores.py         Indicators, brecha y alertas (lectura SQL con respaldo JSON)
    ├── repository.py          PostgresSoA / LocalSoA / HybridSoA
    ├── knowledge/             catálogo de 142 controles, indicadores/, normativa, políticas
    ├── skills/                generar-soa, verificar-controles, indicadores-pims
    ├── static/                pantalla web (dashboard, brecha y alertas, SoA, RAG)
    └── tests/
```
