# G5 · Preguntas de la demo con sus respuestas verificadas

> Cifras obtenidas con `documental.py` sobre una base recién creada con `db-init.sh` (migración 007, extensión v2.1 del Agente 7 + seeds `g5_0*`),
> con **fecha de corte 08/12/2026**. La situación (vencido / por vencer / al día) se calcula con `current_date`: si la
> demo se graba otro día, las cifras de vigencias y citaciones pueden cambiar. Las de versiones y puntajes no cambian.
> Desde la v2.1 (ciclo de vida del proveedor), Vigencias y Citaciones incluyen también las reevaluaciones y las
> enmiendas de los contratos DPA, y la lista maestra suma los registros de las evaluaciones aprobadas.

Todas se piden con `POST /webhook/pims/documental {"accion": ..., "entrada": {...}}` (o desde `/agentes/terceros` →
«Gestión documental»). El modelo solo elige la herramienta; los datos los calcula SQL.

## Demo 1 — Consulta compleja sobre la BD (evolución, sedes, responsables)

| # | Pregunta | Acción y parámetros | Respuesta esperada |
|---|---|---|---|
| 1.1 | «¿Qué cambió en el Alcance del PIMS entre la versión 2.00 y la 3.10?» | `comparar` · `{"codigo": "LIN.PS4-001", "desde": "2.00", "hasta": "3.10"}` | Cambian las **9 secciones**. Versiones: 1.00 (16/12/2019, RR 1874-2019), 2.00 (22/08/2022, RR 0912-2022), 3.00 (27/10/2025, RCU 0688-2025), 3.10 (18/05/2026, RCU 0331-2026) |
| 1.1b | «¿Y entre la 3.00 y la 3.10?» | `comparar` · `{"codigo": "LIN.PS4-001", "desde": "3.00", "hasta": "3.10"}` | **4 secciones**: 3 Procesos, 4 Unidades, 5 Ubicaciones y 9 Exclusiones (entran la Escuela de Posgrado y la investigación; queda excluida solo la investigación con financiamiento externo, A.1.2.8) |
| 1.2 | «¿Qué está vencido o por vencer en la filial Camaná?» | `vigencias` · `{"sede": "Camaná"}` (acepta `CAMANA`, `CAM`) | Propios de Camaná vencidos: **PT.PM1-002**, el contrato **C-2025-015** y una enmienda de ese contrato; con lo institucional, 57 vencidos, 13 por vencer y 42 al día |
| 1.3 | «¿Cómo está todo el PIMS?» | `vigencias` · `{}` | **71 vencidos, 14 por vencer, 45 al día** (130 ítems: 34 documentos, 25 contratos, 20 reevaluaciones y 51 enmiendas abiertas) |
| 1.4 | «¿Cómo evolucionó el cumplimiento de los proveedores?» | pestañas del Agente 7 (`core_dpaassessment`) | Puntaje DPA medio: 2024 = **67,1** (12 evaluaciones), 2025 = **75,5** (11), 2026 = **84,5** (6) |
| 1.5 | «¿Qué requisitos de la 27701 no tienen evidencia vigente?» | `cobertura` | 19 cubiertos, **5 con evidencia vencida** (A.1.2.4, A.3.9, A.3.11, A.3.12, A.3.24), 0 sin evidencia |
| 1.6 | «Muéstrame la lista maestra» | `lista_maestra` | **59**: los 35 documentos (59 versiones) y 24 registros `DIR.PS1-001-EV-*` de evaluaciones aprobadas; columnas del Anexo II de la Directiva 008-2026 |

## Demo 2 — Acción operativa (tool calling)

**«¿A quién hay que citar mañana?»** → `preguntar` elige `citaciones` · `{"fecha": "2026-12-09"}`

| Estado | Cantidad | Hora | Responsables (cargo) |
|---|---|---|---|
| No hizo nada | **10** | desde 08:00, presencial | Dir. Bienestar, Jefe OTI, Dir. Admisión, Dir. Formación Académica, Coord. Mollendo, Coord. Camaná, Jefa RR.HH., Jefe Servicios Generales, Jefa Archivo Central, Secretaria General |
| A medias | **4** | desde 11:20, virtual | Jefe Trámite Documentario, Oficial de Seguridad, Coord. El Pedregal, Coord. Comité de Gobierno Digital |
| Por vencer | **0** | 15:00 aviso | |
| Cumplió | **5** | desde 17:00, reconocimiento | Jefa OPPM, Jefe Abastecimiento, Jefe Modernización, DPO, Oficial de IA |

Con `"generar": true` escribe un oficio `.md` por responsable en `datos/citaciones/2026-12-09/`. No envía correos.

## Ciclo de vida del proveedor (v2.1)

| Qué | Dónde | Cifra en la base recién creada |
|---|---|---|
| Riesgos propuestos (dictamen «No recomendable» o banda «Riesgo alto») | Cartera; flujo `terceros_a_riesgos` → G2 | **3** propuestos (2 de nivel alto, 1 crítico). G2 responde 423 mientras no habilite su alcance (`G2_SCOPE_N8N_REVIEWED`) |
| Enmiendas con plazo (Alta 30 / Media 60 / Baja 90 días) | Cartera (botones «En curso» / «Cumplida»), Vigencias, Citaciones | 51 abiertas (30 pendientes, 21 en curso) y 92 cumplidas |
| Subencargados | Cartera | 7; uno nuevo sin aviso garantizado (A.2.5.9) en G5-2026-0005 → alerta Alta |
| Evaluación aprobada por Legal → registro controlado | Lista maestra | 24 registros `DIR.PS1-001-EV-<contrato>` |
| Acciones que cambian datos (aprobar, eliminar, enmiendas) | `X-PIMS-Token` (`G5_WEBHOOK_TOKEN`) | Sin el token responden **401**; la plataforma lo envía |

## Receptor del G3 (`notificar_destinatarios`, A.1.3.8)

| Paso | Acción | Resultado verificado |
|---|---|---|
| Recibir el sobre | `recibir_handoff` · `{"sobre": {...}}` | Verifica el `sha256` (mismo cálculo que `envelope()` del G3), cruza `source_systems` con `g5_mapa_sistema_tercero` → `core_thirdparty` → contrato DPA vigente, y guarda el caso en `pendiente_humano` con un borrador de comunicación |
| Sobre repetido | `recibir_handoff` | No crea otra fila (único por `sha256`) |
| Sobre alterado | `recibir_handoff` | Rechazado: el hash no coincide |
| Listar | `handoffs` | Ejemplo: un sobre con `crm-demo` señala **TER-008 sin contrato DPA vigente** (hallazgo) |

Datos útiles: 26 terceros, 32 contratos (26 vigentes, 8 con transferencia internacional), 29 evaluaciones, aprobaciones
A 25 · D 2 · L 1 · R 1.
