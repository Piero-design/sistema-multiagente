# Base documental del Grupo 3 · Agente de Derechos ARCO-P (DSAR) y Consentimientos

**Organización:** Universidad Nacional de San Agustín de Arequipa (UNSA): sede central (Arequipa) y filiales Camaná, Mollendo y El Pedregal.
**Norma de referencia:** ISO/IEC 27701:2025 (segunda edición, sistema de gestión de privacidad independiente).
**Requisito local:** Ley N.º 29733, Ley de Protección de Datos Personales, y su Reglamento (D.S. N.º 016-2024-JUS).
**Rol de la UNSA:** **responsable del tratamiento** (PII controller). Por eso aplican los controles de la **Tabla A.1** del Anexo A (y de la A.3, común a responsables y encargados); la Tabla A.2 (encargados) no aplica a este ámbito.
**Alcance del agente:** atención de solicitudes de derechos de los titulares (acceso, rectificación, cancelación/supresión, oposición y portabilidad, ARCO-P) y gestión del consentimiento (obtención, registro, modificación y revocación).

> Datos sintéticos y anonimizados. En PostgreSQL (esquema `demo`) hay 190 solicitudes, 120 consentimientos y 177 cambios de estado de consentimiento (2024-2026). Aquí va **1 ejemplar lleno por tipo de documento** y **registros con cabecera y 3 filas**.

---

## 1. Documentos (información documentada que se MANTIENE)

| Código | Documento | Cláusula / control ISO/IEC 27701:2025 | Requisito Ley 29733 | Responsable UNSA | Estado | Ejemplar |
|---|---|---|---|---|---|---|
| D1 | Formato de solicitud de ejercicio de derechos ARCO-P | A.1.3.7 Acceso, rectificación o supresión · A.1.3.6 Mecanismo de oposición · A.1.3.9 Copia de los datos tratados · A.1.3.10 Gestión de solicitudes | Datos mínimos de la solicitud y acreditación de identidad o representación | Oficial de Datos Personales (DPO) | Existe | [D1](documentos/D1_solicitud_derechos_arcop.md) |
| D2 | Carta de respuesta al titular | A.1.3.7 (informar qué se cambió o por qué no) · A.1.3.9 (copia en formato estructurado y de uso común) · A.1.3.10 | Respuesta motivada dentro del plazo legal | DPO y área responsable del tratamiento | Existe | [D2](documentos/D2_respuesta_al_titular.md) |
| D3 | Constancia de consentimiento | A.1.2.4 Cuándo y cómo obtener el consentimiento · A.1.2.5 Obtener y registrar el consentimiento | Consentimiento previo, libre, expreso, informado e inequívoco | Área que recoge los datos | Existe | [D3](documentos/D3_constancia_consentimiento.md) |
| D4 | Formato de modificación o revocación del consentimiento | A.1.3.5 Mecanismo para modificar o retirar el consentimiento | Revocación en cualquier momento, sin efecto retroactivo | DPO | Existe | [D4](documentos/D4_formato_revocacion_consentimiento.md) |
| D5 | Aviso de privacidad | A.1.2.2 Finalidad · A.1.2.3 Base legal · A.1.3.3 Información para los titulares · A.1.3.4 Entrega de información a los titulares | Deber de informar al titular al recoger sus datos | DPO / Asesoría Legal | Existe | [D5](documentos/D5_aviso_de_privacidad.md) |
| D6 | Recordatorio de plazo al responsable | A.1.3.10 (atender dentro de los tiempos definidos) · 9.1 Seguimiento y medición | Cumplimiento de plazos de respuesta | DPO (lo aprueba y envía) | Existe | [D6](documentos/D6_recordatorio_de_plazo_al_responsable.md) |
| D7 | Procedimiento de atención de derechos ARCO-P y del consentimiento | A.1.3.2 Obligaciones con los titulares · A.1.3.10 Gestión de solicitudes · A.1.3.7 · A.1.3.5 · 8.1 Planificación y control operacional | Procedimiento, plazos y canales de atención | DPO | Existe; ampliar (ver § 4) | [D7](documentos/D7_procedimiento_atencion_arcop.md) |
| D8 | Comunicación a terceros destinatarios de una rectificación, supresión, oposición o revocación | A.1.3.8 Obligación de informar a terceros · A.1.5.4 Registros de transferencia | Comunicar la rectificación o cancelación a quienes recibieron los datos | DPO, con el Agente de Terceros (G5) | Nuevo | [D8](documentos/D8_comunicacion_a_terceros.md) |
| D9 | Constancia de supresión o anonimización de datos | A.1.4.6 Desidentificación y supresión al final del tratamiento · A.1.4.9 Eliminación | Ejecución de la cancelación aceptada | Área responsable + Soporte TI | Nuevo | [D9](documentos/D9_constancia_de_supresion.md) |
| D10 | Declaración sobre decisiones automatizadas en la atención de derechos | A.1.3.11 Toma de decisiones automatizada | Derecho a no ser objeto de decisiones basadas solo en tratamiento automatizado | DPO | Nuevo | [D10](documentos/D10_declaracion_decisiones_automatizadas.md) |

**Por qué D10 importa en este proyecto:** el Agente 3 es un sistema de IA. La norma pide identificar las obligaciones que surgen de decisiones basadas *únicamente* en tratamiento automatizado y poder demostrar cómo se cumplen. El diseño del agente ya lo resuelve: **verificar la identidad y decidir la solicitud son acciones exclusivamente humanas** (el agente solo registra, calcula plazos y redacta borradores). D10 deja eso por escrito como evidencia.

## 2. Registros (información documentada que se CONSERVA)

| Código | Registro | Cláusula / control ISO/IEC 27701:2025 | Origen en la BD | Estado | Archivo |
|---|---|---|---|---|---|
| R1 | Registro de solicitudes ARCO-P (con verificación de identidad, plazo, respuesta y si se atendió en plazo) | A.1.3.10 · A.1.3.6 (conservar registro de quienes ejercen la oposición) · A.1.2.9 Registros del tratamiento · A.3.14 Protección de registros | `demo.core_arcorequest` | Actualizado: fecha límite y columna `atendida_en_plazo` | [CSV](registros/registro_solicitudes_arcop.csv) |
| R2 | Registro de consentimientos (fecha y hora, identificación del titular, texto o finalidad consentida, medio, vigencia) | A.1.2.5 | `demo.core_consent` | Existe | [CSV](registros/registro_consentimientos.csv) |
| R3 | Historial de cambios del consentimiento (modificaciones y revocaciones) | A.1.3.5 (registrar la revocación igual que el consentimiento) | `demo.core_consenthistory` | Existe | [CSV](registros/historial_consentimientos.csv) |
| R4 | Registro de recordatorios y alertas de plazo al DPO | 9.1 Evidencia de seguimiento · A.1.3.10 | `dsar_g3.reminders`, `dsar_g3.dpo_alerts` (PostgreSQL) | Existe (origen corregido: PostgreSQL) | [CSV](registros/registro_recordatorios.csv) |
| R5 | Registro de comunicaciones a terceros y acuses de recibo | A.1.3.8 (seguimiento del acuse) · A.1.5.5 Registros de divulgaciones a terceros | Handoff `notificar_destinatarios` del agente hacia G5 | Nuevo | [CSV](registros/registro_comunicaciones_terceros.csv) |
| R6 | Bitácora de auditoría de cada expediente (eventos, actor humano, decisión, hash del paquete) | A.3.25 Registro de eventos (logging) · A.3.14 | `dsar_g3.cases` (audit_trail) y handoff `archivar_expediente` hacia G4 | Nuevo (muestra) | [CSV](registros/bitacora_expedientes.csv) |

## 3. Aporte del Grupo 3 a la documentación general del PIMS (cláusulas 4 a 10)

Estos documentos son de todo el PIMS (los consolida el equipo de integración), pero G3 debe aportar su parte:

| Cláusula | Información documentada | Aporte del Grupo 3 |
|---|---|---|
| 5.2 Política de privacidad | Política disponible como información documentada | Los **tiempos de respuesta** a los titulares deben estar en la política (lo indica la guía B.1.3.10): acceso 20 días hábiles; rectificación, cancelación y oposición 10 días hábiles. |
| 6.1.3 e) Declaración de aplicabilidad | Controles necesarios, justificación e implementación | Fila de justificación y estado para A.1.2.4, A.1.2.5, A.1.3.2 a A.1.3.11 (insumo para el Agente de Controles, G7). |
| 6.2 Objetivos de privacidad | Objetivos medibles y documentados | Ej.: ≥ 95 % de solicitudes ARCO-P atendidas dentro del plazo legal por año y sede. |
| 9.1 Seguimiento y medición | Evidencia de resultados | Indicadores de la Demo 1: plazo promedio por sede y año, % vencidas, revocaciones por año. |
| 9.2 Auditoría interna | Evidencia del programa y resultados | Paquete de evidencia por expediente (handoff `archivar_expediente` hacia G4). |
| 10.2 No conformidad y acción correctiva | Naturaleza de la no conformidad y resultado de la acción | Cada solicitud atendida fuera de plazo es una no conformidad candidata. |
| 7.5.2 / 7.5.3 Creación y control | Identificación, versión, aprobación, retención | Cada documento D1 a D10 lleva código, versión, fecha, autor y aprobador. |

## 4. Pendientes

Ya están hechos: D8, D9 y D10, las muestras R5 y R6, la corrección de R4 y la columna `atendida_en_plazo` de R1. Cada documento lleva su cuadro de control (7.5.2). Queda:

1. **Pasar D1 a D10 a las plantillas en blanco del docente** (encabezado, código, versión, aprobación). El contenido ya está; solo cambia el formato.
2. **Ampliar D7** con:
   - la matriz de obligaciones con los titulares y el punto de contacto (A.1.3.2);
   - la gestión de discrepancias sobre la exactitud de los datos (guía B.1.3.7);
   - el aviso al titular cuando haya demora;
   - la difusión de la revocación a los sistemas y a terceros (guía B.1.3.5);
   - la regla de no reidentificar a un titular solo para atender una solicitud (guía B.1.3.9).
3. **Verificar en el D.S. 016-2024-JUS** el plazo de la portabilidad y la posibilidad de prórroga antes de fijarlos en D2, D5, D7 y la política.
4. Los casos de R1 son buenos ejemplos para la Demo 1: `G3-ARCO-2024-0044` se atendió fuera de plazo y `G3-ARCO-2026-0186` (el mismo de D1) venció el 2026-12-04 y sigue en trámite.

## 5. Relación con los demás agentes

- **G5 (Terceros):** recibe la comunicación a destinatarios (D8 / R5) cuando se aprueba una rectificación, supresión u oposición.
- **G6 (Inventario):** el handoff `confirmar_cobertura` confirma que los sistemas consultados coinciden con los procesos y activos del inventario (A.1.2.9).
- **G4 (Evidencia y auditoría):** recibe el paquete de cada expediente decidido (R6).
- **G7 (Controles y SoA):** usa este listado para las filas A.1.2.x y A.1.3.x de la declaración de aplicabilidad.

---
*Las referencias a cláusulas y controles citan el número y el título del control (traducido) de ISO/IEC 27701:2025; no reproducen el texto de la norma.*
