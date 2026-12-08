# Seeds de datos sintéticos por grupo

Cada grupo carga aquí su historial 2024-2026 de la UNSA (sede central y filiales Camaná, Mollendo y El Pedregal) en el PostgreSQL compartido (esquema `demo`). Ver el plan general en el issue "[BD] PostgreSQL compartido del Grupo B".

## Cómo se ejecutan
- `docker/scripts/db-init.sh` corre todos los `database/seeds/*.sql` en orden alfabético, **después** del esquema y de los roles, como superusuario. Basta `docker compose up db-init` (o `up`).
- Cada script debe ser **idempotente** (`ON CONFLICT DO NOTHING` / `WHERE NOT EXISTS`): se ejecuta en cada arranque.
- Los agentes **no escriben** en estas tablas: leen con su rol `agente_gN` (solo SELECT). La carga es solo por seed.
- Orden de dependencias: los seeds de G6 (`core_process`, `core_asset`, `core_personaldataoperation`) y G5 (`core_document*`) deben ir primero. Nombrar los archivos con prefijo numérico cuando haga falta (`10_g6_…`, `20_g5_…`; los de paso 2 sin prefijo se ejecutan después).
- Los scripts generados llevan en la cabecera el comando para regenerarlos; **no se editan a mano**.

## Grupo 8 — `g8_incidentes.sql`
Generado por `generadores/g8_incidentes.py` (determinista). Carga 50 incidentes (14 en 2024, 17 en 2025, 19 en 2026), 127 acciones, 233 eventos de historial y 7 destinatarios (`core_incidentrecipient`). Crea un usuario técnico `seed_g8` (sin acceso: clave inutilizable, `is_active = false`) porque `created_by_id` es obligatorio y la tabla `auth_user` viene vacía.

### Preguntas que debe poder responder el agente (SDD: el dato se diseñó para esto)
1. ¿Cuántos eventos bloqueados, incidentes y brechas hubo por año? ¿Subieron las brechas?
2. ¿Qué porcentaje de brechas se notificó a la ANPD dentro de las 48 h cada año? (2024: 5 de 7; 2025: 8 de 9; 2026: 9 de 10)
3. ¿Qué filial tiene más fugas accidentales por correo, y cómo evolucionó frente a la sede central?
4. ¿Qué tipo de incidente es más recurrente por sede? (central: fraude/phishing e indisponibilidad; Camaná y El Pedregal: fugas accidentales, 4 y 3 casos; Mollendo: pérdida física e indisponibilidad)
5. ¿Cuánto tardamos en resolver incidentes de severidad alta, por año?
6. ¿Qué acciones de contención o prevención están vencidas o por vencer esta semana, y de quién?
7. **Acción operativa:** ¿quién no hizo nada, quién va a medias y quién está al día? Redacta un correo distinto para cada uno.

### Convenciones (ver "Suposiciones")
| Columna | Códigos |
|---|---|
| `incident_type` (2) | MA código malicioso · IN intrusión · FR fraude / ingeniería social · FU fuga accidental · FI pérdida o robo físico · IS uso indebido interno · PR proveedor · DI indisponibilidad · AL alteración de datos · OT otro (taxonomía de `agents/Agente_incidentes_brechas-Grupo8/knowledge/taxonomia-incidentes.md`, 2 letras) |
| `status` (1) | **B** evento bloqueado (sin incidente) · **A** abierto · **C** contenido · **R** resuelto · **X** cerrado |
| `severity` / `impact` (1) | **B** baja · **M** media · **A** alta · **V** muy alta (escala ENISA del agente) |
| Brecha de datos personales | `involves_personal_data = true` y `status <> 'B'` |
| `core_incidentaction.action_type` (1) | C contención · E erradicación · R recuperación · N notificación · P prevención |
| Acción pendiente | `evidence IS NULL`; `action_date` es la fecha compromiso (vencida si es anterior a hoy) |
| `core_incidenthistory.event_type` | CREADO · CLASIFICADO · CONTENCION · NOTIFICADO_ANPD · NOTIFICADO_TITULARES · RESUELTO · CERRADO |
| Plazo de 48 h | `NOTIFICADO_ANPD.changed_at` frente a `detection_date + detection_time` (zona `America/Lima`) |
| Responsables | `core_incidentaction.responsible` coincide con `core_incidentrecipient.label` (así se obtiene el correo) |
| Sede | `entity_name` / `entity_district` (Arequipa, Camaná, Mollendo, Majes para El Pedregal) |

### Suposiciones que hay que confirmar
El dump del docente **no trae los códigos de las listas de valores** (`status`, `severity`, `incident_type`, `action_type`, `measure_*`, `entity_type`): viven en los modelos Django de Gestitel. Los códigos de arriba los definió el Grupo 8, no vienen de ahí. Si la aplicación Gestitel de la UNSA usa otros, hay que cambiar `generadores/g8_incidentes.py` y las constantes de `agents/Agente_incidentes_brechas-Grupo8/web/autonomia/historico.js`. También se asumió `S`/`N` para `measure_*` y `P` (público) para `entity_type`.

Los casos con pendientes están fijados a fechas de 2026 (octubre a diciembre) y su estado "vencida / por vencer" se calcula contra `CURRENT_DATE`: con la fecha de la demo cerca de diciembre de 2026 hay de los tres tipos; si la demo es mucho después, casi todo aparecerá vencido.
