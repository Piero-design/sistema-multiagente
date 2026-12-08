# Modificaciones a los agentes

## Integración original: agentes conservados; ampliación G4 en rama `agente4`

La integración original conservó los archivos de los agentes. En la rama `agente4`, G4 añade `audit_modes.py` y registra su router en `app_dashboard.py` para ofrecer M1. La skill, referencias y evaluación M2 se conservan. M3 consolida en el backend los resultados persistidos. El frontend común incorpora los tres modos, casos y carga de texto. Ver `GRUPO4_M1_M3.md`.

## Adaptaciones de despliegue (por agente)

| Grupo | Adaptación | Dónde | Por qué |
|---|---|---|---|
| 1 | `LLM_PROVIDER=ollama`, `OLLAMA_HOST` y `OLLAMA_MODEL` apuntan al gateway (`/g1`, clave `LLM_API_KEY_G1`); `LLM_HTTP_TIMEOUT` = `LLM_TIMEOUT_SECONDS` | `docker-compose.yml` | Rama `ollama` del propio agente; mismo presupuesto de espera que el gateway. |
| 1 | `DB_ENGINE=postgres`: datos operativos en el esquema privado `formacion_g1` con el rol `agente_g1` (Chroma y evidencias siguen en el volumen `g1data`) | `docker-compose.yml`, `database/migrations/004_g1_formacion_schema.sql`, `database/roles/01_g1_formacion.sql`, `docker/scripts/db-init.sh` | Persistencia centralizada sin tocar `demo` ni `orchestrator`. Rollback: `G1_DB_ENGINE=sqlite`. |
| 1 | `G1_TRAINING_SOURCE=demo`: historia 2024–2026 publicada en `demo.core_training*` + `auth_user`/`core_userprofile` (rango de ids del Grupo 1) y leída por brechas, radar, mapa de calor, Demo 1 y Demo 2 | `database/migrations/005_g1_training_demo.sql`, `database/roles/01_g1_formacion.sql`, `docker/agents/g1_bootstrap.py`, `docker-compose.yml`; en el agente: `db.fuente()` en `brechas.py`, `radar.py`, `heatmap.py`, `mcp_server.py`, `agente.py`, `exportador.py` | Issue #10: el módulo Training debe vivir en el PostgreSQL compartido. Verificado: los resultados son idénticos byte a byte leyendo de `demo` o de las tablas propias. |
| 1 | `G1_RAG_ENGINE=postgres`: el RAG pasa de ChromaDB (archivos en `g1data`) a `formacion_g1.rag_fragmentos`, mismos embeddings ONNX locales y distancia L2 | `database/migrations/006_g1_rag_postgres.sql`, `docker-compose.yml`, `docker/agents/g1_bootstrap.py`; en el agente: `rag.py` (`PostgresVectorCollection`), `config.py`, `sql/rag_postgres.sql` | Issue #10: «migrar rag.py a PostgreSQL con rol agente_g1». Verificado: 48 de 48 consultas devuelven los mismos fragmentos, en el mismo orden y con el mismo score que ChromaDB. |
| 1 | `pywin32` filtrado; `psycopg[binary]` + `psycopg-pool` instalados; modelo ONNX de ChromaDB precargado en la imagen; `.dockerignore` propio del agente | `docker/agents/g1.Dockerfile`, `agents/Agente_formacion_conciencia-Grupo1/.dockerignore` | Paquete solo de Windows; driver PostgreSQL; arranque sin internet y RAG con 0 tokens; ni `.env` ni bases locales entran en la imagen. |
| 1 | Arranque idempotente: espera a PostgreSQL, `init_schema()`, `init_db.py` solo si `usuarios` está vacía, `ingesta.py` solo si una colección RAG está vacía | `docker/agents/g1_entrypoint.sh`, `docker/agents/g1_bootstrap.py` | Sin esto no hay cuentas ni corpus normativo (antes el RAG arrancaba vacío). |
| 1 | `G1_MAIL_SEND_ENABLED=false`, `PUBLIC_FORMS_BASE_URL=http://localhost:8080/g1-app` | `docker-compose.yml` | Modo seguro de correo (como G3) y enlaces nominales al puerto único. |
| 1 | Proxy aislado `/api/g1/*` (lista blanca, SSE, descargas) y app Vue propia en `/g1-app/`; página `/agentes/formacion` con pestañas «Orquestación (MVP)» y «Panel completo G1 (aislado)» | `backend/api/formacion_ui.py`, `backend/api/main.py`, `docker/frontend/Dockerfile`, `docker/frontend/nginx.conf`, `frontend/pages/formacion.js`, `frontend/app.js` | Todas las funciones del grupo en la plataforma sin acoplarlas al orquestador (ver abajo). |
| 3 | Wrapper que fija `HTTP_HOST="0.0.0.0"` antes de llamar a `server.main()` | `docker/agents/g3_run.py` | El servidor MCP escucha solo en 127.0.0.1 por constante del módulo. |
| 3 | Puente interno de decisión humana (`g3_human.py`, puerto 8002) junto al servidor MCP, que sigue igual | `docker/agents/g3_human.py`, `g3_start.sh` | `verify_identity` y `decide` existen solo como funciones; la interfaz de decisión no se entregó. El puente no es una herramienta de modelo: solo lo llama el backend para una persona autenticada. |
| 3 | Rutas `/gestion/*` en el mismo puente y proxy `/api/human/dsar/gestion/*` (solo DPO) con la pestaña «Gestión (DPO)» de `/agentes/dsar` (página propia del G3; las herramientas siguen en la página genérica) | `g3_gestion.py` (añade las rutas a la app de `g3_human.py`, que no cambia), `backend/api/human.py`, `frontend/pages/dsar.js` | El resto del panel del agente (expediente, borrador, prórroga, exportación, correos, salida, indicadores, política). El backend fija `reviewer` = persona con sesión y audita cada acción. |
| 3 | Worker de correo del propio agente en el contenedor; buzón en el volumen; `DSAR_GATEWAY_URL` para el modo `gateway` del asistente | `g3_start.sh`, `docker-compose.yml` | Sin Ollama local, cada correo queda en triaje humano; el envío sigue desactivado (`G3_MAIL_SEND_ENABLED`). |
| 4 | M1 nativo añadido en `audit_modes.py`; M3 en `backend/services/audit_modes.py`. El adaptador envía `proveedor=ollama` y `url_base` del gateway en cada petición | `backend/adapters/agents.py` | El agente elige proveedor por petición. |
| 5 | `datos/config_modelo.json` se parchea al iniciar (`proveedor=openai`, `url_openai`=gateway); los flujos se regeneran con `instalar_flujos.py --importar` dentro del contenedor | `docker/agents/g5_entrypoint.sh` | Rutas absolutas dentro de los flujos. |
| 5 | Modo Gestitel nativo del grupo: `db-init` aplica su extensión y roles (sin modificarlos) y el contenedor crea la credencial «PIMS Postgres» y activa `config_bd.json` | `docker/scripts/db-init.sh`, `docker/agents/g5_entrypoint.sh` | Es lo que hace a mano su `configurar_bd.py`, de forma no interactiva. |
| 7 | `OLLAMA_URL`, `OLLAMA_MODEL`, `OLLAMA_EMBED_MODEL`, `OLLAMA_TIMEOUT` apuntan al gateway; se instala `python-docx` | compose y `g7.Dockerfile` | El agente importa `docx` pero no lo declara en su `requirements.txt`. |
| 8 | `GROQ_API_KEY=gateway-managed`, `GROQ_BASE_URL`=gateway; no se define clave de Gemini ni Anthropic | `docker-compose.yml` | `groq-sdk` lee `GROQ_BASE_URL`; así el agente solo puede elegir el proveedor ligado al gateway. Se usa el `Dockerfile` original del grupo. |
| 2 | Copias adaptadas de los workflows (ver abajo) | `docker/agents/g2_adapt_workflows.py` | Los originales están atados a Gemini. |
| 2 | Reenvío TCP 4318 → 127.0.0.1:4317 | `g2_entrypoint.sh` | Express escucha solo en loopback por código. |

| Todos (gateway) | El gateway conserva y reinyecta la `thought_signature` de Gemini en las llamadas a herramientas | `llm-gateway/gateway.py` | Los clientes OpenAI de n8n la descartan y Gemini 3 responde 400. |
| 2 | El adaptador envía `webMode: off` | `backend/adapters/agents.py` | Evita la búsqueda web (Tavily) y que los datos salgan de la plataforma. |

## Grupo 1: integración completa (rama `feature/g1-integracion-completa`)

El código del agente se sincronizó con su repositorio independiente (`agente-formacion-conciencia-iso27701`). Los
ajustes que necesitaba la plataforma se hicieron **en ese repositorio** y son retrocompatibles con su modo standalone
(por defecto todo se comporta como antes):

1. `backend/db.py`: motor dual `DB_ENGINE=sqlite|postgres`. En PostgreSQL usa un pool `psycopg_pool`, `search_path=formacion_g1`, traduce `?`→`%s` sin tocar literales, `LIKE`→`ILIKE` (en SQLite LIKE no distingue mayúsculas), ejecuta cada sentencia en un `SAVEPOINT` (un error capturado no aborta la transacción, igual que en SQLite) y convierte `numeric`→`float`, `bool`→`0/1`, `datetime`→texto ISO. Ningún otro módulo cambió sus consultas.
2. `backend/sql/schema_postgres.sql`: las 17 tablas en PostgreSQL (copiado tal cual en la migración 004).
3. `backend/scripts/migrar_sqlite_a_postgres.py`: migración `agente.db` → `formacion_g1` en orden topológico, `ON CONFLICT (id) DO NOTHING`, sincronía de secuencias, `--dry-run` y `--verify` (conteos, hashes SHA-256 e invariantes de `seed_data._validate()`).
4. `config.py`: `DB_ENGINE`, `PG_*`, `LLM_HTTP_TIMEOUT` (antes 30 s fijos), `G1_MAIL_SEND_ENABLED`, `G1_REQUIRE_CHROMA`.
5. `llm_service.py`: tiempo de espera configurable y, si el gateway responde JSON completo a una petición `stream=true`, entrega ese texto en lugar de una respuesta vacía.
6. `mcp_externos/correo_mock.py`: con `G1_MAIL_SEND_ENABLED=false` registra el correo y su hash sin salida SMTP/Resend.
7. `rag.py` y `/health`: `G1_REQUIRE_CHROMA` y estado del RAG (motor y conteos) y del motor de base de datos.
8. Frontend Vue: `VITE_BASE` (`/g1-app/`), `VITE_API_BASE` (`/api/g1`) y sesión propia `g1_pims_token` (no choca con `pims_token` de la revisión humana).

**Zona inmutable (MVP de orquestación), sin cambios:** `backend/adapters/agents.py` (G1 expone solo `chat`),
`backend/orchestrator/`, `frontend/services/agents-config.js` y el flujo `incidente_a_formacion`. El proxy `/api/g1/*`
no importa el orquestador, no crea filas en `orchestrator.*` ni en `demo.core_securitylog` y reenvía solo la lista
blanca de rutas que usa la app Vue. Las decisiones HITL de G1 (aprobar correos, matrículas, formularios) ocurren
dentro de su propia interfaz con su propio login y nunca se exponen como capacidades del adaptador.

## Grupo 2: cambios en las copias de los workflows (los JSON originales quedan intactos)

1. Nodo de chat `lmChatGoogleGemini` → `lmChatOpenAi`, con `baseURL` del gateway y `LLM_MODEL`.
2. Dos nodos `embeddingsGoogleGemini` (ingesta y recuperación) → `embeddingsOpenAi` con `LLM_EMBED_MODEL`.
3. Los nombres de nodo (incluido "Google Gemini Chat Model"), conexiones, prompts, herramientas y memoria no cambian.
4. Credenciales de Qdrant y del gateway se crean al iniciar (`n8n import:credentials`).
5. Defectos de las plantillas reconstruidas, corregidos solo en la copia: nodo `If` v2.4 → v2.3 (no existe en n8n 2.35); ids estables para los subflujos y re-enlace de los `toolWorkflow`; `webhookId` para el formulario de ingesta.
6. `embeddingBatchSize` de la ingesta 200 → 50.
7. Se mantiene `GEMINI_VISION_API_KEY` vacío: la visión de Gemini evita el gateway y queda desactivada.
8. `SCOPE_N8N_REVIEWED` **no** se activa por defecto (control humano del grupo). Se activa con `G2_SCOPE_N8N_REVIEWED=true` en `.env`.

## Hallazgos que no son modificaciones

- El servidor MCP de G3 es determinista y no llama a ningún LLM; la regla "la nube solo recibe hechos minimizados" afecta a su capa `assistant/llm`, que ese servidor no usa.
- Se desconoce si las plantillas de G2 se corresponden con el export real del grupo.
