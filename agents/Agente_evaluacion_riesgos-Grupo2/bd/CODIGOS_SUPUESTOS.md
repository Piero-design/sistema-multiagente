# Grupo 2 · Base de datos del módulo Risks: archivos y supuestos

## Archivos

| Archivo | Qué hace |
|---|---|
| `rol_esquema_g2.sql` | Da login al rol `agente_g2` (solo lectura sobre `demo`, sin `auth_user`) y crea el esquema privado `riesgos_g2`: `contexto` (proceso, sede y escenario de cada riesgo), `owners` (Risk Owners ficticios con correo `@example.invalid`), `seguimiento` (avance y costos en S/ de cada actividad), `avisos` (borradores de aviso; el agente solo puede insertar y registrar la decisión) y la vista `v_actividades`. Idempotente. |
| `generar_datos_g2.py` | Genera `datos_g2_riesgos_2024_2026.sql` de forma determinista (semilla fija). No se edita el SQL a mano. |
| `datos_g2_riesgos_2024_2026.sql` | Datos SINTÉTICOS 2024-2026 en `demo.core_riskperiod`, `core_riskevaluation`, `core_riskevaluationasset`, `core_riskcontrol` (+ controles del Anexo A), `core_risktreatment`, `core_risktreatmentactivity` y `core_personaldataimpactassessment`. Idempotente: se puede ejecutar varias veces. |

`docker/scripts/db-init.sh` los ejecuta al final (después del resto de grupos) para poder enlazar los activos del Grupo 6. `G2_SEED_DATA=false` omite los datos.

## Qué se carga

- 3 periodos `G2 · Periodo 2024/2025/2026` (2024 y 2025 cerrados, 2026 abierto). **No se activan**: Gestitel admite un solo periodo activo y ese es del docente.
- 105 evaluaciones `G2-R<año>-<nnn>`: 36 en 2024, 35 en 2025 y 34 en 2026. 37 son **recurrentes**: el riesgo no se cerró y pasa al año siguiente enlazado con `carried_from_id` (27 cadenas de escenario).
- Cada riesgo se enlaza al activo del Grupo 6 `G6-A-<proceso>-<sede>` (8 procesos × 4 sedes). Si G6 aún no cargó sus activos, los riesgos se cargan igual y los enlaces se completan al volver a ejecutar el script.
- 91 planes de tratamiento `G2-PT<año>-<nnn>` con su control del Anexo A, 125 actividades con responsable, fechas, avance y costos en soles.
- Las actividades de 2026 quedan, al 2026-12-08, en una mezcla de completadas, atrasadas, a medias y al día. La disciplina varía por sede (Mollendo y Camaná se atrasan más) para que la Demo 2 tenga casos de las tres situaciones.

## Supuestos sobre los códigos de una letra de Gestitel

No se cuenta con los modelos Django del sistema del docente. Los códigos se **deducen** de los nombres de columna y de los datos existentes; se documentan aquí para poder corregirlos en un solo lugar (`generar_datos_g2.py`) si el docente indica otros.

| Columna | Código | Significado supuesto | Base de la deducción |
|---|---|---|---|
| `core_riskevaluation.status` | `O` | Abierto (identificado, sin tratamiento iniciado) | *Open* |
| | `T` | En tratamiento | *Treatment* |
| | `C` | Cerrado (tratamiento eficaz o riesgo aceptado) | *Closed* |
| `core_riskevaluation.response_strategy` | `M` | Mitigar (reducir) | *Mitigate* |
| | `T` | Transferir (p. ej., a un proveedor con contrato) | *Transfer* |
| | `E` | Evitar (eliminar la actividad que origina el riesgo) | *Evitar* / *Eliminate* |
| | `A` | Aceptar | *Accept* |
| `core_riskevaluation.is_effective` | `S` / `P` / `N` | Sí / Parcial / No (eficacia del tratamiento verificada) | Columna en español, `varchar(1)` |
| `controlled_severity`, `residual_severity` | `L` / `M` / `H` / `C` | Bajo / Medio / Alto / Crítico | Coinciden con `core_riskrange.level` de la matriz activa |
| `core_riskcontrol.control_type` | `P` / `D` / `C` | Preventivo / Detectivo / Correctivo | Clasificación habitual de controles |
| `core_riskperiod.status` | `O` / `C` | Abierto / Cerrado | Columna `closed_at` |

Escala: la **matriz activa** de Gestitel (`Matriz 4x4`): probabilidad e impacto de 1 a 4, nivel = probabilidad × impacto; rangos L 1-3, M 4-7, H 8-11, C 12-16. `controlled_*` es el riesgo con los controles existentes; `residual_*`, después del tratamiento. Criterio de aceptación usado: solo se aceptan riesgos L (y algunos M de forma justificada).

## Evaluaciones de impacto (DPIA / EIPD)

`core_personaldataimpactassessment.asset_id` es único: un activo solo admite una evaluación. El seed del Grupo 6 crea una evaluación **provisional** para cada uno de sus activos (conclusión `G6-SYN: … pendiente de evaluación`) y la usa para enlazar su ROPA. Por eso el script de G2 **no inserta ni modifica** evaluaciones de activos que ya tienen una: solo inserta en activos sin evaluación y, al final, informa cuántas dejó sin tocar. Completar las evaluaciones de los activos sensibles (MED, BIE, PAY, CAS, DOC) requiere acordarlo con el Grupo 6.

## Datos personales

Todo es ficticio: nombres inventados, correos `@example.invalid` (dominio reservado que no entrega correo) y sin DNI ni datos reales. Los avisos son **borradores**: el agente no envía correos; el DPO los aprueba o rechaza desde la plataforma y la decisión queda registrada con su usuario.
