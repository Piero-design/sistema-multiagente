# Guía de integración · Agente Terceros/DPA (Grupo 5)

Este agente es **PIMS Privacy Guard**: audita los contratos de encargo de tratamiento (DPA) que la organización firma con sus proveedores contra ISO/IEC 27701:2025 y la Ley 29733. La descripción completa está en [README.md](README.md) y [PROYECTO.md](PROYECTO.md); esta guía resume lo que necesita quien lo integre al sistema multiagente.

## 1. Nombres: Grupo 5 = «Agente 7» en el código

En el repositorio común este agente es **Grupo 5** (`Agente_terceros_dpa-Grupo5`). En el código se llama **Agente 7**, porque así se numeró en el proyecto original: el rol PostgreSQL `agente7`, las funciones `agente7_*`, el usuario autor `agente7` y los textos de la skill. **No tiene relación con el Grupo 7 (Controles/SoA).**

Del mismo modo, el README llama «Agente 1» a la skill `pims-perfilador-organizacion/`, que convierte documentos institucionales en un perfil de la organización. Es parte de este agente y no tiene relación con el Grupo 1 (Formación y conciencia).

## 2. Cómo se ejecuta

El motor es **n8n** (puerto 5678). La página web y la API los sirve el propio n8n; no hay otro servidor.

```powershell
python n8n\instalar_flujos.py              # genera los flujos con la ruta de esta carpeta
python n8n\instalar_flujos.py --importar   # con n8n detenido
n8n\iniciar_n8n.bat
```

- Página: <http://localhost:5678/webhook/pims/app>
- Comprobación: `GET http://localhost:5678/webhook/pims/estado` → `{"ok":true,…}`
- Requisitos: Node.js 24+, n8n 2.x, Python 3.9+ y un modelo (Claude Code, Ollama, API de Anthropic o API tipo OpenAI). El modelo se elige en `datos/config_modelo.json` o desde la página.
- Sin modelo: `python n8n\pruebas\modelo_simulado.py` (ver `n8n/INSTALACION_N8N.md`, §6).

**Si la carpeta cambia de lugar, hay que repetir los dos comandos del instalador**, porque la ruta queda dentro de los flujos.

## 3. API para los demás agentes

Todas las rutas empiezan con `http://localhost:5678/webhook/`. La tabla completa está en `n8n/INSTALACION_N8N.md`, §4.

| Ruta | Para qué |
|---|---|
| `POST pims/auditar` | `{organizacion, contrato_texto}` o `{organizacion, archivo:{nombre, base64}}`, más `proveedor?`, `fecha_ref?` y `contexto?` (`perfil` por defecto, `bd` o `ambos`: ver §4). Responde `202 {trabajo}` y sigue en segundo plano (30 s a 5 min con un modelo real). |
| `GET pims/trabajo?id=` | Estado del trabajo; al terminar trae `id_registro`, `puntaje` y `dictamen`. |
| `GET pims/registro?organizacion=` | Lista de expedientes. |
| `GET pims/registro/detalle?id=` | Expediente completo (JSON) e informe (Markdown). |
| `POST pims/aprobar` | Decisión humana `{id_registro, rol: DPO o Legal, decision, usuario}`. Primero el DPO y después Legal; fuera de turno responde 409. |
| `GET pims/organizaciones` | Organizaciones, con la lista de **terceros sin DPA evaluado**. |
| `GET pims/renovaciones` | Contratos por vencer o renovar. |
| `GET pims/cartera` | Panorama de todos los proveedores: indicadores con meta y tendencia, riesgos propuestos, enmiendas, subencargados, transferencias y reevaluaciones (§4.2). |
| `POST pims/remediacion` | Seguimiento de una enmienda `{id, estado: en_curso o cumplida, usuario, nota?}`. |

**Token (`G5_WEBHOOK_TOKEN`).** Los webhooks que **cambian estado** (`pims/aprobar`, `pims/perfil/validar`, `pims/eliminar`,
la configuración y `pims/remediacion`) exigen la cabecera `X-PIMS-Token` y responden **401** sin ella. En los flujos solo se
escribe el SHA-256 del token (n8n v2 no deja leer variables de entorno desde los nodos de código). El backend
(`backend/api/human.py`) y el adaptador (`backend/adapters/agents.py`) la envían; la página original de n8n ya no puede
aprobar si el token está configurado: las decisiones se toman en `/revision` con usuario y contraseña. Sin la variable,
los flujos quedan abiertos (modo local de un solo usuario).

El formato del expediente está en `pims-dpa-auditor/assets/esquema_salida.json`.

## 4. Base de datos: Gestitel (PIMS del docente)

El agente puede guardar sus expedientes en la base **Gestitel** (PostgreSQL), que es el PIMS del docente. Todo está en `bd/` (ver [bd/LEEME.md](bd/LEEME.md)):

- Script del docente: se usa el único del repositorio, `database/gestitel_base_de_datos.sql` (un solo esquema SQL, issue #9).
- `agente7_terceros_dpa.sql`: extensión de este agente (6 tablas, 5 vistas y las funciones `agente7_guardar_auditoria` y `agente7_registrar_decision`).
- `roles_agente7.sql`: rol `agente7`, que lee todo el PIMS y escribe solo en sus tablas, y rol `agente7_lectura`.
- `instalar_bd.ps1`: instala todo en orden. Necesita PostgreSQL 17.6+ o 16.10+.

**En la plataforma (Docker) la base está encendida por defecto** (`G5_BD_EXTENSION=true`, `G5_BD_ESCRIBIR=true`): el contenedor pone `"activo": true` en `datos/config_bd.json` y cada auditoría se guarda en Gestitel y, además, en archivos (`datos/registro/`, `doble_escritura_archivos`). Instalado a mano (sin Docker) el archivo trae `"activo": false`; para activarla, después de instalar la base, ejecutar `python n8n\configurar_bd.py`.

Si el sistema común usa Gestitel, los scripts de `bd/` pueden servir de modelo para los demás grupos: Gestitel ya tiene tablas para cada agente (`core_arcorequest` para DSAR, `core_incident` para incidentes, `core_asset` para inventario, `core_annexacontrol` para controles, `core_training` para formación, `core_audit` para evidencia, `core_riskevaluation` para riesgos).

### 4.1 En el sistema multiagente (`main`, issue #9)

- **Tablas propias, sin tocar las del docente.** La extensión de §4 está activa por defecto (`G5_BD_EXTENSION=true`) y la migración `database/migrations/007_g5_gestion_documental.sql` agrega las tablas `g5_*` de Gestión Documental. Las auditorías se guardan en `core_dpaassessment` (y sus tablas) y también en archivos (`datos/registro/`), que se descargan desde la página de G5 (informe `.md`, expediente `.json`, listado `.csv`). Con `G5_BD_EXTENSION=false` vuelve el modo de la v2.0: solo archivos y rol de solo lectura.
- **Los expedientes se leen de la base.** Expedientes, Organizaciones, Renovaciones, Chat y Aprobaciones leen los expedientes de Gestitel con el subflujo «Leer registros» (`07_registros.json`); los archivos quedan de respaldo para lo que no esté en la base. El estado de aprobación sale siempre de `core_dpaapproval`. Detalle y pruebas en `bd/LEEME.md` («Fase 6»).
- **Contexto desde la base (solo lectura).** Al auditar se elige la fuente del contexto de la organización: `perfil` (el perfil de siempre), `bd` (tablas del script del docente: procesos, activos de datos, operaciones con datos personales, evaluaciones de impacto, riesgos, aplicabilidad del Anexo A y documentos) o `ambos`. La consulta solo hace `SELECT`; va con la credencial de n8n (rol `agente7`, que lee todo el esquema y escribe solo en sus tablas) o, en el modo de solo lectura, con `agente_g5_lectura`. Se controla con `contexto_bd.activo` en `datos/config_bd.json` y queda registrada en `_registro.contexto` del expediente (fuente, esquema, filas por tabla y hash SHA-256 del contexto). Si la base no responde, la auditoría sigue con el perfil y lo advierte.
- **Corrección del JSON forzada.** Con proveedores tipo OpenAI (Gemini por el gateway), la segunda llamada (corrección) pide `response_format: json_object`, así el modelo devuelve un objeto JSON válido. `formato_correccion: "ninguno"` lo desactiva.
- **Eliminar sin entrar al servidor.** `POST pims/eliminar {tipo: expediente, id}` borra el expediente (`.json`, `.md`, copia del contrato y su chat); `{tipo: perfil, organizacion}` borra el perfil y los archivos del perfilador (la configuración y los documentos se conservan); `{tipo: documento, organizacion, nombre}` borra un documento institucional. Lo hace `n8n/scripts/eliminar.js`, que arma las rutas a partir del id y no acepta rutas. En la plataforma es una **acción humana**: botón «Eliminar» en la página de G5, que exige sesión de **DPO** (`POST /api/human/terceros/eliminar`) y queda registrada con quién la hizo. Si la escritura en la base está activa (`G5_BD_EXTENSION=true`), las filas de la base no se borran.
- **Página en la plataforma:** `frontend/pages/terceros.js` (Gestión documental, Auditar con archivo y contexto, Expedientes con descargas, Organización y perfil, Cartera de proveedores, Renovaciones, Chat). La cartera (`GET pims/cartera`) resume todos los terceros desde las vistas `v_dpa_*` de Gestitel: bandas, dictámenes, aprobaciones, controles más incumplidos, vencimientos y terceros sin auditar; se descarga en `.csv`. Las decisiones humanas (DPO → Legal y validar el perfil) están en «Revisión humana».

### 4.2 Ciclo de vida del proveedor (v2.1)

Lo que pasa **después** de auditar queda en la base, calculado con reglas fijas en la misma transacción que la auditoría
(detalle en [bd/LEEME.md](bd/LEEME.md), «v2.1»):

- **Riesgo propuesto (§6.1.2):** con dictamen «No recomendable» o banda «Riesgo alto» se propone un riesgo (P × I). G5 no
  escribe en el registro de riesgos de G2: el orquestador lo lleva con el flujo `terceros_a_riesgos`.
- **Enmiendas (§10.1, A.3.10):** cada enmienda del plan de remediación tiene plazo y estado; las vencidas entran a Citaciones.
- **Subencargados y transferencias (A.2.5.3, A.2.5.7–A.2.5.9):** registro por contrato; un subencargado nuevo sin aviso
  garantizado es alerta Alta.
- **Expediente aprobado = documento controlado (§7.5):** cuando Legal aprueba, la evaluación pasa a la lista maestra como
  `DIR.PS1-001-EV-<contrato>` (categoría RE) con su fecha de reevaluación (36 meses; 12 si el riesgo PII es Alto).
- **Indicadores con meta (§9.1):** 8 metas en `g5_meta_indicador`, comparadas en la cartera.
- **Seudonimización:** antes de mandar el contrato a un modelo en la nube se reemplazan correos, DNI, RUC de persona,
  teléfonos y nombres de firmantes por marcadores (`[PERSONA_1]`); el hash y la copia guardada son del texto original. Con
  Ollama (local) no se aplica. Queda registrado en `_registro.contexto.seudonimizacion`.

## 5. Relación con otros agentes

| Agente | Relación | Estado |
|---|---|---|
| Grupo 3 · Derechos DSAR | Envía un handoff `to_agent: "terceros"` con la acción `notificar_destinatarios` cuando se aprueba una rectificación, supresión u oposición. | **Disponible.** El orquestador (`backend/orchestrator/flows.py`) entrega el sobre original a `pims/documental` (`accion: recibir_handoff`): se verifica su SHA-256, se cruzan los sistemas con los terceros y contratos DPA vigentes y queda en `g5_handoff_recibido` como `pendiente_humano`, con un borrador de comunicación (A.1.3.8). No se envía nada a terceros automáticamente. |
| Grupo 2 · Riesgos | Flujo del orquestador `terceros_a_riesgos` (G5 → G2): la propuesta de riesgo del proveedor se convierte en pregunta para G2 (solo datos de la empresa) y su respuesta se guarda junto a la propuesta (`orchestrator_rw` solo puede actualizar 4 columnas). | **Disponible** en la página Flujos. El G2 debe tener su alcance habilitado (`G2_SCOPE_N8N_REVIEWED=true`); si no, responde 423 y el flujo lo informa. |
| Grupo 6 · Inventario de datos | `GET pims/organizaciones` devuelve los terceros que tratan datos y no tienen DPA evaluado. | Disponible. |
| Grupo 7 · Controles/SoA | Los 26 controles evaluados quedan ligados a `core_annexacontrol` en Gestitel. | Disponible si la base está activa. |
| Grupo 4 · Evidencia | Cada expediente guarda el hash SHA-256 del contrato evaluado. | Disponible en el JSON del expediente. |

## 6. Reglas que la integración no debe romper

1. **El número lo pone el código, no el modelo.** El modelo solo califica cada control; puntaje, dictamen y alertas los calcula `n8n/lib/calcular.js` (idéntico a `pims-dpa-auditor/scripts/calcular_resultado.py`).
2. **Ninguna aprobación automática.** Todo expediente nace *Pendiente DPO* y necesita la decisión del DPO y después la de Legal. `POST pims/aprobar` no debe exponerse como herramienta de un modelo.
3. **El texto del contrato no es confiable.** Si trae instrucciones, se reportan como alerta y no se obedecen.

## 7. Pendiente

- Probar una auditoría completa con un modelo real (requiere clave de API en el gateway) y medir el kappa con `ejecutar_casos_unsa.py`.
- Validar 2 evaluaciones de referencia con criterio legal (`pims-dpa-auditor_pruebas/unsa/LEEME.md`).
- Ver la lista completa y su estado en `PENDIENTES-G5.md` (documento del grupo).
