# Base documental del Grupo 2 · Agente de Evaluación de Riesgos (ISO Studio)

**Organización:** Universidad Nacional de San Agustín de Arequipa (UNSA): sede central (Arequipa) y filiales Camaná, Mollendo y El Pedregal.
**Norma de referencia:** ISO/IEC 27701:2025 (sistema de gestión de privacidad independiente).
**Requisito local:** Ley N.º 29733, Ley de Protección de Datos Personales, y su Reglamento.
**Alcance del agente:** identificación, evaluación, tratamiento y seguimiento de riesgos de información y privacidad sobre los procesos y activos del inventario (Grupo 6), y avisos de seguimiento a los Risk Owners.
**Plantillas de base:** «Metodología de evaluación y tratamiento de riesgos» (con sus apéndices 1, 2 y 3) y «Plan de tratamiento del riesgo» del paquete de formularios del curso. Se usan como guía de estructura, adaptadas a la privacidad y a la matriz 4x4 de Gestitel.

> Datos **sintéticos**. En PostgreSQL (módulo Risks de Gestitel, esquema `demo`) hay 105 evaluaciones 2024-2026 (37 recurrentes), 91 planes de tratamiento y 125 actividades, enlazados a los activos `G6-A-*`. Aquí va **1 ejemplar lleno por tipo de documento** y **registros con cabecera y 3 filas**. Supuestos sobre los códigos de Gestitel: [`CODIGOS_SUPUESTOS.md`](../../../agents/Agente_evaluacion_riesgos-Grupo2/bd/CODIGOS_SUPUESTOS.md).

---

## 1. Documentos (información documentada que se MANTIENE)

| Código | Documento | Cláusula / control ISO/IEC 27701:2025 | Plantilla del curso | Responsable UNSA | Ejemplar |
|---|---|---|---|---|---|
| D1 | Metodología de evaluación y tratamiento de riesgos de privacidad | 6.1.2 · 6.1.3 · 8.2 · 8.3 | Metodología de evaluación y tratamiento de riesgos | CISO | [D1](documentos/D1_metodologia_evaluacion_tratamiento_riesgos.md) |
| D2 | Plan de tratamiento del riesgo | 6.1.3 · 8.3 | Plan de tratamiento del riesgo | Risk Owner + CISO | [D2](documentos/D2_plan_tratamiento_riesgo.md) |
| D3 | Informe sobre evaluación y tratamiento de riesgos (por periodo) | 8.2 · 8.3 · 9.1 | Apéndice 3: Informe sobre evaluación y tratamiento | CISO | [D3](documentos/D3_informe_evaluacion_tratamiento_2026.md) |
| D4 | Evaluación de impacto en la privacidad (EIPD) | A.1.2.6 | — (campos de Gestitel) | DPO | [D4](documentos/D4_evaluacion_impacto_privacidad.md) |
| D5 | Aviso al Risk Owner sobre actividades de tratamiento | 8.3 · 9.1 | — (Demo 2) | DPO (aprueba) | [D5](documentos/D5_aviso_risk_owner.md) |
| D6 | Aceptación formal del riesgo residual | 6.1.3 · 8.3 | — (criterio de D1 § 3.3) | Risk Owner + CISO | [D6](documentos/D6_aceptacion_riesgo_residual.md) |

## 2. Registros (información documentada que se CONSERVA)

| Código | Registro | Cláusula / control | Origen en la base de datos | Muestra |
|---|---|---|---|---|
| R1 | Cuadro de evaluación de riesgos (Apéndice 1) | 8.2 | `demo.core_riskevaluation` + `core_riskevaluationasset` + `riesgos_g2.contexto` | [R1](registros/R1_cuadro_evaluacion_riesgos.csv) |
| R2 | Cuadro de tratamiento de riesgos (Apéndice 2) | 8.3 | `demo.core_risktreatment` + campos residuales de la evaluación | [R2](registros/R2_cuadro_tratamiento_riesgos.csv) |
| R3 | Seguimiento de actividades de tratamiento | 9.1 | `demo.core_risktreatmentactivity` + `riesgos_g2.seguimiento` (vista `v_actividades`) | [R3](registros/R3_seguimiento_actividades.csv) |
| R4 | Registro de avisos a Risk Owners y decisión del DPO | 9.1 | `riesgos_g2.avisos` | [R4](registros/R4_registro_avisos_risk_owners.csv) |
| R5 | Riesgos recurrentes | 9.1 · 10.1 | cadenas `carried_from_id` | [R5](registros/R5_riesgos_recurrentes.csv) |
| R6 | Costos de mitigación por periodo | 6.1.3 · 9.1 | `riesgos_g2.seguimiento` | [R6](registros/R6_costos_mitigacion.csv) |

## 3. Consultas y demos en la plataforma

| Pedido del issue | Dónde se ve | Cómo se calcula |
|---|---|---|
| Riesgos recurrentes | Pestaña «Registro 2024-2026» y chat («¿Qué riesgos son recurrentes…?») | Mismo escenario, proceso y sede en más de un periodo (`carried_from_id`) |
| Costos de mitigación | Pestaña «Registro 2024-2026» y chat | Suma de costo estimado y ejecutado (S/) por año y proceso; desviación de lo cerrado |
| Risk Owners atrasados | Pestaña «Registro 2024-2026» y chat | Actividad atrasada = pasó su fecha de fin sin completarse; a medias = en plazo con avance parcial; al día = en plazo sin avance |
| Demo 2: avisos según estado | Pestaña «Avisos a Risk Owners» (requiere sesión de DPO) | Un borrador por Risk Owner. El DPO lo aprueba o rechaza; no se envía ningún correo |

El chat de ISO Studio recibe estas cifras como **datos** (marcadas como sintéticas y separadas del texto de la norma) cuando la pregunta trata sobre el registro de riesgos.

## 4. Pendientes

1. **EIPD de activos sensibles:** el Grupo 6 ya creó una evaluación provisional para cada activo y Gestitel admite una sola por activo. G2 no la sobrescribe. Falta acordar con G6 cómo completarlas (D4 es el contenido propuesto para `G6-A-MED-CEN`).
2. **Confirmar con el docente** los códigos de una letra (estado, estrategia, eficacia) supuestos en `CODIGOS_SUPUESTOS.md`.
3. Pasar D1 a D6 a la plantilla en blanco del docente (encabezado, código, versión y aprobación).

## 5. Relación con los demás agentes

- **G6 (Inventario):** aporta los procesos y activos (`G6-P-*`, `G6-A-*`) a los que se enlazan los riesgos.
- **G7 (Controles y SoA):** lee `core_riskcontrol` y sus controles del Anexo A para la declaración de aplicabilidad.
- **G5 (Terceros):** los riesgos con estrategia T (transferir) remiten al contrato de encargo (A.1.2.7).
- **G4 (Evidencia y auditoría):** puede usar D3 y los registros R1 a R6 como evidencia del proceso de riesgos.

---
*Las referencias citan el número y el título del control (como figuran en `demo.core_annexacontrol`); no reproducen el texto de la norma.*
