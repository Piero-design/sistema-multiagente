# Guía Grupo 1 — Agente de Formación y Concientización

Tiempo sugerido: **6–8 min** (1 intro, 2 arquitectura, 3 demo, 1 cierre).

## 1–2. Objetivo y responsabilidad
Apoyar la formación y concientización en privacidad (ISO/IEC 27701): consultar capacitaciones, evaluar y medir la concientización del personal. En la plataforma es el agente de las **personas**.

## 3. Arquitectura y tecnologías originales
Backend FastAPI (`backend/main.py`) con autenticación JWT, orquestación con LangGraph, RAG sobre ChromaDB, almacén propio SQLite (usuarios, conversaciones, formaciones, evaluaciones) y servidor MCP propio. Frontend propio en `frontend/`. Base de conocimiento en `knowledge_base/`.

## 4. Skills y funcionalidad
Skill `formacion-conciencia-iso27701` (en `.agents/skills/`). Endpoints nativos: `/chat` (SSE con eventos `token`, `approval_required`, `done`), `/chat/approve`, `/dashboard/estado`, `/dashboard/brechas`, `/dashboard/heatmap`, `/dashboard/radar` y calendario de eventos.

## 5–6. Conocimiento y ejecución paso a paso
1. El usuario inicia sesión (JWT) y crea una conversación. 2. Envía un mensaje a `/chat`. 3. LangGraph clasifica la intención, valida la entrada y consulta el RAG. 4. Si la acción requiere confirmación, emite `approval_required` y espera la decisión humana. 5. Responde por flujo SSE.

## 7. Demostración en la interfaz unificada
`/agentes/formacion` tiene dos pestañas:
- **Orquestación (MVP)**: "Consultar al asistente" con la pregunta precargada (datos de demostración). El adaptador inicia sesión con la cuenta de demostración del propio agente, crea la conversación y entrega el texto. Si el agente pide aprobación, la plataforma **no la aprueba**: la muestra como pendiente. Queda en el historial de ejecuciones del orquestador.
- **Panel completo G1 (aislado)**: la app Vue del grupo servida en `/g1-app/` (también se abre en pestaña completa). Login propio con 5 roles (`admin/admin`; docente `juan.perez/juan123`; administrativo `carlos.ruiz/carlos123`; auditor `elena.vargas/elena123`; resto de cuentas `<id>/demo123`), chat con HITL, Matriz de Brechas 2024–2026 por sede y Docentes vs CAS, Mapa de Calor, Radar, evaluaciones nominales con refuerzo adaptativo, calendario (.ics, Jitsi, asistencia), exportables (Plan #09 DOCX, REG-PIMS-7.2, informe PDF) e integración PIMS. Habla con el agente por `/api/g1/*`, **fuera del orquestador**.
- Enlace nominal de examen (sin login): `http://localhost:8080/g1-app/evaluacion/<formId>?token=<token>`.

## 8. Entradas y salidas de ejemplo
Entrada: "¿Qué capacitaciones de protección de datos debería completar el personal administrativo?" Salida: texto basado en su base de conocimiento y en las formaciones de su base; eventos `token` y `done`.

## 9. Interfaz original frente a la integrada
La original (`frontend/`, Vue 3) ahora se compila dentro de la imagen del frontend con `VITE_BASE=/g1-app/` y `VITE_API_BASE=/api/g1`, así que **todas** sus pestañas están en la plataforma, detrás del puerto único. El chat MVP del orquestador sigue igual.

## 10. Conexión al gateway LLM
Por su propia rama `ollama` (`LLM_PROVIDER=ollama`, `OLLAMA_HOST` = gateway). Embeddings con `OLLAMA_EMBED_MODEL`. Sin tocar su código.

## 11. PostgreSQL
**Modelo híbrido (issue #10).** La historia de capacitación 2024–2026 está en el PostgreSQL compartido: `demo.auth_user` + `core_userprofile` (personas con sede y modalidad Docente/CAS), `core_training` (curso por año), `core_trainingassignment` y `core_trainingexamattempt` (notas pre/post). Las analíticas (brechas, radar, mapa de calor) y las dos demos leen de ahí (`G1_TRAINING_SOURCE=demo`). Lo que `demo` no modela (chat, evidencias, correos, formularios nominales, calendario, campañas) sigue en el esquema privado `formacion_g1` (migración 004), dueño `agente_g1`. El agente escribe en sus tablas y la base de datos lo publica en `demo` con triggers (migración 005), siempre dentro del rango de ids del Grupo 1 (1001–1999 y 1000001–1999999). `agente_g1` no tiene escritura directa en `demo` ni lee contraseñas. El RAG también está en PostgreSQL: `formacion_g1.rag_fragmentos` (migración 006, `G1_RAG_ENGINE=postgres`), con los mismos embeddings ONNX locales (0 tokens) y la misma distancia que ChromaDB; devuelve los mismos fragmentos en el mismo orden. Solo los archivos de evidencia siguen en el volumen `g1data`. Rollback: `G1_TRAINING_SOURCE=local`, `G1_RAG_ENGINE=chroma` o `G1_DB_ENGINE=sqlite`.

## 12. Integración con otros agentes
El flujo del orquestador `incidente_a_formacion` lleva las lecciones aprendidas de G8 (sin datos personales) al chat de G1. Además, en su panel, la pestaña «Integración PIMS» recibe eventos JSON sin PII (`/integracion/evento-pims`), propone un plan de capacitación y prepara una campaña que se despacha solo con confirmación humana.

## 13. Problemas técnicos y soluciones
- `pywin32` (solo Windows) rompía la instalación → se filtra al construir la imagen.
- La base queda vacía al arrancar → `g1_bootstrap.py` ejecuta su `init_db.py` una vez si no hay usuarios, y `ingesta.py` si el RAG está vacío.
- Tiempo de espera del LLM de 30 s frente a los reintentos del gateway → `LLM_HTTP_TIMEOUT=120`.
- Correos reales durante las pruebas → `G1_MAIL_SEND_ENABLED=false` (solo registro con SHA-256).
- Enlaces de examen a `localhost:5173` → `PUBLIC_FORMS_BASE_URL=http://localhost:8080/g1-app`.
- Dependencias pesadas (ChromaDB, que aporta el modelo ONNX de embeddings, y fastmcp): la imagen tarda en construirse.

## Base normativa (según el conocimiento del agente)
- **ISO/IEC 27701:2025** y su skill `formacion-conciencia-iso27701`, que se apoya en el control **A.3.17 (Concienciación y formación)** y menciona A.3.11. Su `knowledge_base/normativas/iso/` incluye transcripciones de ISO/IEC 27001, 27002, 27701 y 29100.
- **Ley N.° 29733** y **D.S. 016-2024-JUS** (Reglamento), más material «GDPR-ready», en `normativas/peru/`.
- Reglamentos de la UNSA (ROF, MOF, directiva 001-2025, reglamento de protección de datos de estudiantes, CSIRT) en `normativas/reglamentos_unsa/`.
- *Qué decir:* «las capacitaciones que propone salen de esos documentos». *Cuidado:* son las fuentes que cargó el grupo; no se validó que las transcripciones coincidan con las ediciones oficiales.

## 14. Guion natural
"Nuestro agente acompaña a las personas: responde dudas de formación con base en la norma y en las capacitaciones de la organización. Aquí lo vemos desde la plataforma común: preguntamos qué debe estudiar el personal administrativo y el agente contesta con su propio conocimiento. Cuando una acción necesita confirmación, el agente la pide y no se ejecuta sola."

## 15. Preguntas probables
- *¿Por qué el login con una cuenta fija?* Son cuentas de demostración del propio agente; en producción se gestionarían con la autenticación de la plataforma.
- *¿Dónde se guardan las conversaciones?* En su SQLite privada.
- *¿Qué modelo usa?* El del gateway; el agente no lo elige.

## 16. Conclusiones
El agente se integró sin cambiar su código ni su base de conocimiento; sus tableros y la aprobación de acciones siguen en su interfaz original.
