# G4 · Guía de despliegue, demo y video

## Arquitectura

```mermaid
flowchart LR
  UI[Página G4] --> O[Orquestador FastAPI]
  O -->|MCP streamable HTTP| M[agent-g4-mcp]
  O -->|HTTP| A[Agente G4 FastAPI]
  UI -->|sesión Auditor/DPO| B[Puente de decisiones humanas]
  B --> A
  A -->|tool calling| L[Gateway LLM G4]
  A --> K[Skill auditoria-evidencias-pims]
  A --> R[RAG normativo TF-IDF]
  M --> T[Herramientas de lectura]
  A --> T
  T -->|SQL parametrizado · rol agente_g4| D[(PostgreSQL compartido Grupo B · esquema demo)]
  A -->|SMTP| P[Mailpit · bandeja de prueba]
  subgraph VPS del Grupo B
    O
    M
    A
    D
    P
  end
```

| Pieza | Qué hace en el G4 | Archivo |
|---|---|---|
| Orquestador | Recibe la acción de la UI y llama al agente por MCP o HTTP | `backend/adapters/agents.py` (clase `G4`) |
| MCP | 4 herramientas de solo lectura: `consultar_auditorias`, `resumen_responsables`, `comparar_periodos`, `buscar_norma` | `agents/.../mcp_server.py` |
| Tool calling | El modelo elige herramientas **y argumentos** (sede, años, estado, responsable, tema, atrasadas, reincidentes); Pydantic los valida | `audits_actions.py` (`/asistente`, `/citaciones/asistente`) |
| RAG | Recupera cláusulas de ISO/IEC 27701 2019/2025, ISO 19011 y Ley 29733 | `rag.py` + `references/` |
| Skill | Criterios de evidencia y formato de hallazgos | `auditoria-evidencias-pims/SKILL.md` |
| BD | Tablas del docente (`core_audit`, `core_auditfinding`, `core_auditactionplan`, `core_auditchecklistitem`) + extensiones `g4_*` | `database/migrations/003_*`, `004_*` |
| Acción operativa | Una citación por responsable, hora según su estado, copia a jefatura si se escala, envío a Mailpit solo con aprobación humana | `audits_actions.py` |

Sin modelo (gateway caído o en modo simulado), el agente usa un **intérprete determinista** y lo indica en la respuesta. Nunca se presenta como salida de un LLM.

## Despliegue en el VPS

1. En `.env`: `G4_DB_PASSWORD`, `G4_BRIDGE_TOKEN` y una cuenta con rol `Auditor` o `DPO` en `HUMAN_USERS`. `G4_SMTP_HOST=mailpit` ya es el valor por defecto.
2. Inicializar y cargar la semilla (paso 2 de la carga compartida, coordinado con los demás grupos antes del «candado»):

```sh
docker compose up -d postgres
docker compose run --rm db-init            # aplica 003 y 004 y los permisos de agente_g4
docker compose exec -T postgres sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < database/seeds/g4_audits_actions.sql
docker compose up -d --build backend agent-g4 agent-g4-mcp mailpit frontend
```

3. Bandeja de correos: `ssh -L 8025:localhost:8025 usuario@vps` y abrir `http://localhost:8025`.
4. Comprobación: con corte 2026-12-08 deben salir 14 auditorías, 41 no conformidades y 46 acciones.

## Preguntas de la demo (diseño SDD de la data)

La semilla se diseñó para responder estas preguntas. Un LLM sin acceso a la BD no puede contestarlas.

| # | Pregunta | Respuesta esperada (corte 2026-12-08) |
|---|---|---|
| 1 | ¿Cuántas no conformidades acumulamos desde 2024 y cómo evolucionan por año? | 12 → 14 → 15 NC; 41 en total (15 mayores) |
| 2 | ¿Qué sede tiene el peor cumplimiento de acciones? | Camaná, 10 % (1 de 10 acciones cumplidas) |
| 3 | ¿Qué temas reinciden en la misma sede durante los tres años? | Camaná: consentimiento y cuentas genéricas; Central: retención y registros de acceso; Mollendo: ARCO; El Pedregal: retención |
| 4 | ¿Quiénes no hicieron nada y además reinciden? | R06 Pedro Zegarra (Camaná), R08 Hugo Apaza, R12 Miguel Ramos y R03 Mariela Chávez → escalados |
| 5 | ¿Qué NC de 2024 (edición 2019) siguen abiertas con la edición 2025? | Pregunta con «por norma» o «tema retención»: A.7.4.7 (2019) ↔ A.1.4.8 (2025) |
| 6 | ¿Qué concluyó la auditoría de seguimiento de septiembre de 2026? | 4 NC acumuladas siguen sin avance; Camaná, 5 acciones sin avance desde 2024 |
| 7 | ¿Qué cláusula de ISO 19011 regula el seguimiento? (RAG) | 6.7 |

## Demo 2 · orden operativa

En **Acción operativa**, iniciar sesión como Auditor y escribir la orden:

> Revisa las no conformidades acumuladas desde 2024 y cita a todos los responsables con acciones atrasadas: escala a los reincidentes que no hicieron nada.

El agente traduce la orden a filtros (se muestran los argumentos que eligió) y genera una citación por responsable: escalados a las 08:00 con copia a su jefatura, sin avance a las 09:00, a medias a las 11:00 y cumplió a las 15:00 (verificación de eficacia). Después:

- **Enviar ahora**: llegan a Mailpit; mostrar la bandeja con asuntos distintos según el estado.
- **Programar envío a su hora**: cada correo sale a su hora; el planificador revisa cada minuto.
- Registrar el avance de una acción con evidencia y repetir la consulta: el estado del responsable cambia.

## Video técnico de 15 minutos (5 integrantes, ~3 min c/u)

Slides solo con diagramas o infografías (el mermaid de arriba, la tabla de estados y horas y el modelo de datos), sin texto para leer.

| Tiempo | Integrante | Qué mostrar |
|---|---|---|
| 0–3 | 1 · Arquitectura | Diagrama: VPS, orquestador, MCP, tool calling, RAG, skill y PostgreSQL compartido. Decir que todo corre en el **VPS del Grupo B**. |
| 3–6 | 2 · Datos | Modelo `core_audit → core_auditfinding → core_auditactionplan` + extensiones `g4_*`; programa y plan (ISO 19011); numeración 2019 → 2025. Mostrar `psql` en el VPS con los conteos. |
| 6–9 | 3 · Demo 1 | Preguntas 1, 3 y 4 con «Consultar al agente». Mostrar la tabla de herramientas y los argumentos que eligió el modelo. Pregunta 7 con RAG. |
| 9–12 | 4 · Demo 2 | Orden operativa → citaciones diferenciadas → «Enviar ahora» → bandeja Mailpit con 08:00 / 09:00 / 11:00 / 15:00 y la copia a la jefatura. |
| 12–15 | 5 · Seguimiento y control | Registrar un avance con evidencia, repetir la consulta, mostrar el historial. Seguridad: rol `agente_g4` con permisos por columna, MCP de solo lectura, envíos solo con aprobación humana y dominios permitidos. |
