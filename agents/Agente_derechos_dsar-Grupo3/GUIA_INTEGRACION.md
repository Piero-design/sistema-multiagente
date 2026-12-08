# Guía de integración — Grupo 3 / Agente de Derechos DSAR

Describe cómo usar este agente dentro del sistema de ocho agentes. Es orientativa: el equipo integrador puede adaptar la forma de ejecución, siempre que se respeten las reglas de la sección 5.

## 1. Qué hace y qué no

- **Hace:** registra solicitudes de derechos (información, acceso, portabilidad, rectificación, supresión, oposición), calcula plazos legales (Ley 29733, días hábiles), busca solo los registros del titular, retira datos de terceros, marca qué necesita revisión humana, consulta la norma con citas y prepara el borrador de respuesta.
- **Consulta la base de la UNSA:** lee en PostgreSQL (Gestitel, esquema `demo`) las solicitudes ARCO-P, los consentimientos y su historial de 2024-2026, y responde consultas históricas de plazos, revocaciones y alertas (sección 8).
- **Acción operativa:** prepara borradores de correo distintos para cada responsable según esté atrasado, por vencer o al día.
- **No hace:** aprobar, rechazar, ejecutar cambios ni enviar comunicaciones. Lo decide una persona.

## 2. Instalación

Desde esta carpeta (`agents/Agente_derechos_dsar-Grupo3/`), con Python 3.12 o superior:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
pytest -q tests/core
```

El RAG funciona con BM25 sin más dependencias. Los embeddings densos son opcionales (`pip install -e ".[dense]"`, ver `pyproject.toml`).

## 3. Cómo se usa: servidor MCP

```bash
python -m dsar.mcp.server            # stdio (Claude Code, Claude Desktop, orquestador)
python -m dsar.mcp.server --http     # streamable-http en http://127.0.0.1:8001/mcp
```

El puerto 8001 se puede cambiar con `--port`. El modo HTTP no tiene autenticación: úsalo solo en local.

| Herramienta | Parámetros | Devuelve |
|---|---|---|
| `dsar_crear_caso` | `principal_id`, `request_types`, `policy_id` (`PE-LEY29733`), `received_at`, `identity_status` (`pending`), `identity_reference`, `request_text` | Expediente: estado, plazos, motivos de revisión humana |
| `dsar_estado` | `case_id` | Estado, motivos HITL, aprobador, decisión humana y handoffs |
| `dsar_plazos` | `case_id` | Plazos por derecho |
| `dsar_calcular_plazos` | `request_types`, `received_at`, `policy_id` | Plazos sin crear expediente |
| `dsar_listar` | `status` (opcional) | Expedientes guardados |
| `dsar_borrador` | `case_id` | Borrador al titular (solo expedientes `APPROVED`) |
| `dsar_consultar_norma` | `pregunta`, `top_k` | Fragmentos citables de ISO/IEC 27701, Ley 29733 y política interna |
| `dsar_handoffs` | `case_id` (opcional) | Entregas para otros agentes |
| `dsar_controles` | `case_id` | Controles del Anexo A y cláusulas de ISO/IEC 27701:2025 que evidencia el expediente, cada uno con título y motivo. Solo lectura; tabla fija según el estado del caso |
| `dsar_asistente` | `pregunta`, `case_id` (opcional), `modo` (`guided` o un proveedor configurado, p. ej. `gateway`) | Respuesta del asistente con fuentes. Control de alcance y filtro de evasión antes del modelo; solo hechos minimizados; **nunca devuelve el borrador de un caso** |
| `dsar_hist_solicitudes` | `desde`, `hasta` (AAAA-MM-DD), `sede`, `derecho`, `estado` (todos opcionales; letra o nombre) | Agregados de PostgreSQL: totales por año, derecho, estado, canal y sede; cumplimiento de plazos, promedio de días hábiles y solicitudes abiertas ya vencidas |
| `dsar_hist_consentimientos` | `desde`, `hasta`, `sede` | Agregados de consentimientos: por estado, tasa de revocación, revocaciones en el periodo por finalidad y sede, vigentes por vencer en 90 días |
| `dsar_alertas_plazos` | `dias_aviso` (0-30, por defecto 5) | Casos abiertos por responsable: atrasados, por vencer y al día, con código de caso, derecho, sede y fecha límite |
| `dsar_preparar_recordatorios` | `situacion` (`atrasado`, `por_vencer`, `al_dia`), `responsable`, `dias_aviso` | Crea **borradores** de correo diferenciados por responsable y situación. No envía nada |

Las cuatro herramientas nuevas devuelven solo agregados y códigos de caso: nunca nombre, documento ni correo del titular.

Valores de `request_types`: `information`, `access`, `portability`, `rectification`, `erasure`, `objection`.

## 4. Handoffs: lo que este agente entrega a otros

Cuando una persona decide un expediente, el agente genera un sobre JSON por destinatario; al cerrarlo, genera un sobre más para `evidencia` con el estado final (`CLOSED`, misma acción `archivar_expediente`). Se guardan en la base del agente (tabla `handoffs`, en la misma transacción que la decisión) y se leen con `dsar_handoffs`; el puente interno sirve el sobre original con `GET /handoffs/{case_id}` para que el receptor verifique su SHA-256. No se escriben archivos. **Nunca llevan valores de datos personales**: solo referencias, sistemas, nombres de campos y hashes.

```json
{
  "from_agent": "dsar",
  "to_agent": "evidencia",
  "case_ref": "DSAR-...",
  "control_ref": "A.3.14",
  "action": "archivar_expediente",
  "payload": { "...": "..." },
  "requires_hitl": false,
  "created_at": "2026-11-03T10:00:00Z",
  "sha256": "..."
}
```

| `to_agent` | Agente del repositorio | Cuándo | Acción | Control |
|---|---|---|---|---|
| `evidencia` | Agente_evidencia_auditoria-Grupo4 | Siempre que hay decisión humana | `archivar_expediente` (hash del expediente, controles, quién decidió) | A.3.14 |
| `terceros` | Agente_terceros_dpa-Grupo5 | Rectificación, supresión u oposición aprobadas | `notificar_destinatarios` (sistemas y campos afectados) | A.1.3.8 |
| `inventario` | Agente_inventario_datos-Grupo6 | Sistemas declarados sin registros del titular | `confirmar_cobertura` (procesos UNSA faltantes y encontrados) | A.1.2.9 |

**Contrato con el Grupo 6 (issue #8): procesos UNSA por código.** El sobre `confirmar_cobertura` no lleva los nombres
internos de los sistemas, sino el código de proceso que el G6 guarda en `demo.core_process.code`, según
[`config/procesos_unsa.json`](config/procesos_unsa.json):

| Código | Proceso | Tipo | Sistemas del G3 |
|---|---|---|---|
| `PROC-ADM` | Admisión | core | `crm-demo` |
| `PROC-MAT` | Matrícula | core | — |
| `PROC-NOT` | Notas | core | — |
| `PROC-PAY` | PayUNSA | core | — |
| `PROC-PLA` | Planillas CAS/Docentes | apoyo | `hris-demo` |
| `PROC-BIE` | Bienestar/Centro Médico | apoyo | `benefits-demo` |

- Se usa el **código y no el id**: el id lo asigna la base del G6, el código es estable. Si el G6 publica otros códigos,
  se cambian en el JSON y nada más.
- **La forma del sobre no cambia** (`missing_systems` y `found_systems` siguen siendo listas de texto): el receptor del G6
  valida con `extra="forbid"`. `tests/storage/test_handoff_procesos_g6.py` lo comprueba contra el modelo real del G6.
- **No depende de que el G6 haya cargado sus datos.** Al decidir, el agente busca los códigos en `demo.core_process`
  (rol de solo lectura, solo `code` e `id`) y devuelve `procesos` con `process_id` y `en_bd` como información; si la base
  no responde, la decisión y los sobres siguen igual.
- El sobre de `terceros` conserva los nombres de sistema: el G5 ya los relaciona en `g5_mapa_sistema_tercero`.

Las skills mencionan también al Agente de Incidentes (Grupo 8) y al DPO, pero **el código todavía no genera esos handoffs**.

**Por acordar con los demás grupos:** los nombres de `to_agent` y si los handoffs se leen como archivos, por MCP o desde la base compartida `database/sistema.db`.

## 5. Reglas que la integración no debe romper

1. Sin identidad verificada, cero registros buscados (`IDENTITY_PENDING`).
2. Toda acción queda como propuesta: `executed: false`.
3. Rectificación, supresión y oposición siempre requieren aprobación humana.
4. Los plazos salen del perfil legal; la política de la organización puede acortarlos, nunca alargarlos.
5. `APPROVED` y `REJECTED` solo por decisión de una persona. Ningún modelo ni cliente MCP puede registrarlos.
   Supresión y oposición se aprueban con **dos personas distintas y de roles distintos** (DPO y Asesoría Legal, en cualquier orden); rechazar basta con una.
6. Un modelo en la nube solo recibe hechos minimizados, nunca registros ni el texto del solicitante.
7. Atender y cerrar también los registra una persona, con evidencia: `APPROVED → FULFILLED | PARTIALLY_FULFILLED → CLOSED` y `REJECTED → CLOSED` (cerrar un rechazo exige la evidencia de que se comunicó al titular). El agente guarda la fecha de respuesta y si llegó en plazo; no ejecuta nada.

## 6. Decisión humana en la plataforma

El agente no trae interfaz de decisión: verificar la identidad, decidir, registrar la atención y cerrar existen solo como funciones Python.

- `dsar.services.cases.verify_identity(ctx, case_id, verified_by, method, ...)`
- `dsar.services.decisions.decide(ctx, case_id, reviewer, decision, note, role=None)`: en supresión u oposición, la primera aprobación devuelve `pending_approval` y el caso sigue en `APPROVAL_REQUIRED`, sin handoffs.
- `dsar.services.decisions.fulfill(ctx, case_id, reviewer, outcome, evidence, responded_on, note="")`
- `dsar.services.decisions.close(ctx, case_id, reviewer, note, evidence=None)`

| Ruta del backend (`/api/human/dsar/…`) | Puente G3 | Rol |
|---|---|---|
| `verificar` | `POST /verify` | DPO |
| `decidir` | `POST /decide` (con el rol de la sesión) | DPO; Asesoría Legal solo aprueba o rechaza |
| `atender` | `POST /fulfill` | DPO |
| `cerrar` | `POST /close` | DPO |

La plataforma las expone **solo a una persona con sesión y rol** en `/revision`, mediante un puente interno (`docker/agents/g3_human.py`; las rutas de gestión están en `g3_gestion.py`) que únicamente llama el backend. **No deben exponerse como herramientas MCP**, porque un modelo podría aprobar casos. Por eso «Crear caso» en `/agentes/dsar` siempre registra la identidad como pendiente.

El resto del panel del agente está en la pestaña **Gestión (DPO)** de `/agentes/dsar` (solo DPO; también verifica la identidad y decide), por el mismo puente (rutas `/gestion/*`) y el proxy `/api/human/dsar/gestion/*` del backend, que fija como revisor a la persona con sesión:

| Función | Servicio del agente |
|---|---|
| Expediente completo con controles y cláusulas | `cases.get`, `controls.for_case` |
| Borrador con el asistente (`guided` o `gateway`) y exportación | `drafting.draft`, `export.export_case` |
| Prórroga (art. 71) y reanudación | `decisions.extension_options`, `decisions.extend`, `decisions.resume` |
| Correos entrantes y triaje humano | `intake.synchronize`, `intake.confirm`, `intake.discard`, `intake.load_demo` |
| Bandeja de salida (el envío solo con `DSAR_MAIL_SEND_ENABLED=true`) | `outbox.prepare`, `outbox.edit`, `outbox.send`, `outbox.discard` |
| Recordatorios a responsables: preparar, editar, aprobar, enviar y descartar (el envío solo con `DSAR_MAIL_SEND_ENABLED=true`) | `recordatorios.preparar`, `editar`, `aprobar`, `enviar`, `descartar` |
| Indicadores, política de la organización y auditoría del modelo | `metrics.indicators`, `org_policy.get/save`, `system.llm_log` |

La lectura de correos solo usa un modelo local (Ollama en 127.0.0.1). En el contenedor no hay, así que cada correo queda en triaje para una persona. El worker de correo (`python -m dsar.worker`) corre dentro del contenedor.

## 7. Configuración (variables de entorno, opcionales)

| Variable | Por defecto | Uso |
|---|---|---|
| `DSAR_STORAGE` | `sqlite` | Dónde guarda sus datos: `sqlite` (archivo) o `postgres` (esquema `dsar_g3`). En la plataforma, `postgres` |
| `DSAR_PG_RW_DSN` | — | Conexión de escritura con el rol `agente_g3` al esquema `dsar_g3` (obligatoria con `DSAR_STORAGE=postgres`) |
| `DSAR_DB_PATH` | `data/dsar.sqlite3` | Base SQLite de expedientes (solo con `DSAR_STORAGE=sqlite`) |
| `DSAR_UTC_OFFSET_HOURS` | `-5` | Zona horaria (Perú) |
| `DSAR_MAIL_*` | — | Entrada por correo (`python -m dsar.worker`); opcional |
| `DSAR_GATEWAY_URL` | — | Gateway LLM de la plataforma (API compatible con OpenAI). Activa el modo `gateway`, tratado como nube |
| `DSAR_GATEWAY_MODEL` | `plataforma` | Modelo pedido al gateway (el gateway puede imponer el suyo) |
| `DSAR_ALERT_INTERVAL` | `3600` | Segundos entre revisiones automáticas de plazos (alertas al DPO) |
| `DSAR_PG_DSN` | — | Conexión a PostgreSQL con el rol de solo lectura `agente_g3_lectura`. Sin ella, las herramientas históricas responden que no hay base configurada. Requiere el extra `pg` (`pip install -e ".[pg]"`) |

En la plataforma, `docker-compose.yml` fija estas variables para `agent-g3` y lee del `.env` raíz, todas opcionales: `G3_MAIL_SOURCE` (`folder` o `imap`), `G3_MAIL_IMAP_HOST`, `G3_MAIL_USER`, `G3_MAIL_PASSWORD`, `G3_MAIL_SMTP_HOST`, `G3_MAIL_ALLOWED_SENDERS` (por defecto `*@example.test`) y `G3_MAIL_SEND_ENABLED` (por defecto `false`). Sin ellas, el buzón es una carpeta del volumen y no se envía ningún correo.

Las rutas son relativas a esta carpeta. No guardes claves ni datos reales en el repositorio.

## 8. Datos en PostgreSQL (Gestitel)

El agente guarda **sus propios registros en PostgreSQL** (esquema `dsar_g3`, rol `agente_g3`: expedientes, decisiones, handoffs, exportaciones, correos, alertas y recordatorios) y **lee** el histórico institucional de tres tablas del esquema `demo`:
`core_arcorequest` (solicitudes), `core_consent` (consentimientos) y `core_consenthistory` (cambios de estado), además de
`core_process` (solo código e id) para enlazar el handoff con el Grupo 6.

**Por qué `dsar_g3` y no `demo` para los expedientes (decisión del Grupo 3, issue #12).** El agente sí escribe en el
PostgreSQL compartido y en `demo` publica su histórico (el seed del G3). Sus expedientes de trabajo van en el esquema propio
`dsar_g3` de la misma base porque:

1. `demo.core_arcorequest` exige nombre, documento, dirección y correo del solicitante, y el agente está diseñado para **no
   guardar datos personales del titular** (minimización, ISO/IEC 27701 A.1.4.2): trabaja con `principal_id`, referencias y hashes.
2. El expediente del agente tiene estados, motivos HITL, plazos con prórroga y suspensión, decisiones y sobres con SHA-256
   que no existen en las tablas de Gestitel; meterlos en columnas de texto inventaría códigos que el modelo Django no define.
3. Un esquema propio con un rol dueño (`agente_g3`) cumple el mínimo privilegio: sobre `demo` el agente solo lee.

Así el agente **no usa SQLite ni archivos propios** en la plataforma: expedientes, sobres y exportaciones están en `dsar_g3`
(el buzón de correo de demostración es la única carpeta, y en producción se reemplaza por IMAP).

| Pieza | Dónde | Qué hace |
|---|---|---|
| Generador | `bd/generar_datos_g3.py` | Crea datos sintéticos y anonimizados 2024-2026 (190 solicitudes, 120 consentimientos, 177 eventos) de la sede central y de Camaná, Mollendo y El Pedregal. Es determinista y cuenta los plazos en días hábiles sin los feriados del perfil `PE-LEY29733`, igual que el agente |
| Datos | [`database/seeds/g3_01_arco_consentimientos.sql`](../../database/seeds/g3_01_arco_consentimientos.sql) | Seed del Grupo 3 (issue #5: un script por grupo, Paso 2). Rango de ids propio **3001-3999** y usuario sintético `g3.demo`. Idempotente: las filas del G3 se reconocen por su código y se actualizan; una base cargada con la versión anterior (ids 1-190, usuario `g3_demo`) se migra sola. `G3_SEED_DATA=false` lo omite. No se edita la base del profesor |
| Rol | `bd/rol_lectura_g3.sql` | Rol `agente_g3_lectura`: solo `SELECT` sobre esas 3 tablas y `core_process`, sesión de solo lectura; sin acceso a `auth_user` |
| Carga | `docker/scripts/db-init.sh` | `docker compose run --rm db-init` crea los roles y carga los seeds en dos pasos (G6 y G5 primero, luego el resto). `G3_SEED_DATA=false` omite los datos del G3 |
| Lectura | `src/dsar/bd/` | `store.py` consulta solo columnas no personales; `analysis.py` calcula plazos (días hábiles), revocaciones y alertas; `codes.py` traduce las letras de Django |

Códigos (Django no los guarda en la BD): derecho A Acceso, R Rectificación, C Cancelación, O Oposición, P Portabilidad;
estado de solicitud P Pendiente, T En trámite, A Atendida, D Denegada; consentimiento V Vigente, R Revocado, E Expirado.
Plazos: 20 días hábiles para acceso y portabilidad, 10 para rectificación, cancelación y oposición.

**Alertas automáticas al DPO:** el worker del agente (`python -m dsar.worker`) revisa los plazos en PostgreSQL cada `DSAR_ALERT_INTERVAL` segundos. Si hay casos atrasados o por vencer, deja una alerta en la pestaña **Alertas** de Gestión DPO (una por día y situación, sin repetirse) y prepara los borradores de recordatorio. Nada se envía solo: aprobar y enviar sigue siendo humano. El DPO también puede pulsar «Revisar plazos ahora».

**Almacenamiento en PostgreSQL:** `src/dsar/storage/postgres.py` (`PgRepository`) implementa la misma interfaz que SQLite y reutiliza sus consultas, traduciendo el dialecto; así ambos almacenes se comportan igual. El rol `agente_g3` es dueño del esquema `dsar_g3` y, sobre las tablas del PIMS (`demo`), solo tiene `SELECT`; `auth_user` está vedada. `docker compose run --rm db-init` crea el rol y el esquema, y el agente crea sus tablas al arrancar.
Para pasar los datos de un SQLite existente: `python bd/migrar_sqlite_a_postgres.py /data/dsar.sqlite3` (no borra el SQLite). Se hace sobre `dsar_g3` vacío: si ya tiene datos se detiene sin copiar nada, porque los ids chocarían y esas filas se perderían (`--force` lo permite). `G3_STORAGE=sqlite` vuelve al archivo.
Pruebas contra PostgreSQL real: `DSAR_TEST_PG_DSN=postgresql://... pytest -q` (crea y borra un esquema temporal por prueba).

Efecto en otros agentes: el agente 7 lee `core_arcorequest` para su evidencia, así que verá estas solicitudes.

## 9. Entregables y demo

Carpeta [`docs/entregables/grupo3/`](../../docs/entregables/grupo3/base_documental.md) (issue #6): base documental, un ejemplar lleno por tipo de documento (D1-D10), registros con cabecera y 3 filas (R1-R6),
`preguntas_demo.md` con las dos demos (consulta histórica y acción operativa) y sus cifras reales.
