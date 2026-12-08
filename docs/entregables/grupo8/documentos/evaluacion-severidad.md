# Evaluación de severidad — INC-20261006-alteracion-notas-sra

| Campo | Valor |
|---|---|
| Organización | Universidad Nacional de San Agustín (simulado) |
| Código | G8-INC-SEV-INC-20261006-alteracion-notas-sra |
| Versión | 0.1 (borrador) |
| Fecha de la versión | 2026-10-13 |
| Creado por | Agente de incidentes (borrador) |
| Aprobado por | Pendiente — Oficial de Datos Personales |
| Nivel de confidencialidad | Confidencial [VERIFICAR nivel según la Política para manejo de información clasificada] |

## Historial de modificaciones

| Fecha | Versión | Creado por | Descripción de la modificación |
|---|---|---|---|
| 2026-10-13 | 0.1 | Agente de incidentes (borrador) | Creación del borrador a partir del reporte del incidente INC-20261006-alteracion-notas-sra |

## 1. Objetivo, alcance y usuarios

**Objetivo.** Evaluar la severidad de la brecha para los titulares con la metodología ENISA (SE = DPC × EI + CB) y decidir, con fundamento, a quién hay que notificar o comunicar.

**Alcance.** Aplica al incidente INC-20261006-alteracion-notas-sra de Universidad Nacional de San Agustín (simulado). Parte de la ficha de incidente (G8-INC-FIC) y alimenta las notificaciones y el plan de respuesta.

**Usuarios.** Oficial de Datos Personales, responsable de seguridad de la información y Asesoría Jurídica de Universidad Nacional de San Agustín (simulado).

## 2. Documentos de referencia

- Ley N.° 29733, Ley de Protección de Datos Personales.
- Reglamento de la Ley N.° 29733, D.S. N.° 016-2024-JUS (arts. 34, 35 y 133 num. 12).
- ISO/IEC 27001 e ISO/IEC 27002:2022 (control 5.25).
- ISO/IEC 27701 (6.13.1.5).
- ISO/IEC 27035 (fase «Evaluar y decidir»).
- Política de seguridad de la información de Universidad Nacional de San Agustín (simulado): NO INDICADO.
- Procedimiento para control de documentos y registros (formato, aprobación y registros de este documento).
- `knowledge/metodologia-severidad.md` (metodología ENISA, 2013).

## 3. Evaluación de severidad y decisión de notificación

> ESCENARIO SIMULADO. BORRADOR para revisión del ODP. Metodología: ENISA (2013) + art. 34.1 (`knowledge/metodologia-severidad.md`).

### 1. Puntuación SE = DPC × EI + CB
| Componente | Valor | Justificación |
|---|---|---|
| **DPC** | **2** | Base 1 (datos académicos simples). **+1** por contexto: una nota alterada afecta aprobación, grado/título y la reputación académica del titular, con relación de dependencia con la universidad. Entre los ~28 000 activos hay ~900 menores (`activos-y-datos.md:22`); no se sabe si hay menores entre los 23 |
| **EI** | **1** | El SRA vincula cada nota con nombre y DNI del estudiante (identificación directa) |
| **CB integridad** | +0,25 | Alteradas, posiblemente usadas (un estudiante ya reclamó, el acta difiere); recuperables con actas firmadas (S-02) y respaldo del 04/10 `[VERIFICAR integridad del respaldo; nunca se probó la restauración]` |
| **CB confidencialidad** | +0,25 | Acceso por persona no autorizada (número limitado, desde un equipo conocido). Lectura no verificable (solo se auditan modificaciones). Valor prudente |
| **CB disponibilidad** | 0 | Sin indicios de indisponibilidad |
| **CB intención maliciosa** | +0,5 | Uso deliberado de una cuenta ajena, de madrugada, para subir notas (uso indebido intencional) |
| **CB total** | **1,0** | |

**SE = 2 × 1 + 1,0 = 3,0 → ALTA** (3 a < 4).
Sensibilidad: sin el +0,25 de confidencialidad, SE = 2,75 (Media). Si se comprobara el acceso a otras escuelas o la extracción de datos, el valor sube (más titulares y CB). Se mantiene Alta por prudencia.

### 2. Decisión sobre el art. 34.1
| Supuesto | ¿Se cumple? | Razón |
|---|---|---|
| Grandes volúmenes (cantidad o tipo) | **Duda** | Confirmados 23 registros, pero la cuenta pudo acceder a un banco de 89 000 titulares (28 000 + 61 000) y no hay log de lectura |
| Gran número de personas | **Duda** | Alcance no delimitado: solo se revisó una cuenta y no se sabe de otras escuelas |
| Datos sensibles | No | Datos académicos. [VERIFICAR] si en el SRA hay datos de discapacidad u otros sensibles accesibles con ese perfil |
| Perjuicio evidente a otros derechos o libertades | **Probable** | Notas fraudulentas pueden invalidar aprobaciones, grados o títulos y perjudicar a quienes no se beneficiaron. SE = 3 se trata como "perjuicio evidente" probable (criterio de apoyo) |

#### Recomendación (ante la duda, notificar)
1. **Notificar a la ANPD** dentro de las 48 h (art. 34.1). Se presenta con la información disponible y se complementa después. Si se pasa de la hora límite, justificar la demora. La obligación existe aunque la cuenta ya esté bloqueada.
2. **Notificar al CNSD** (art. 34.5): ocurrió en el SRA, un entorno digital.
3. **Comunicar a los titulares** (art. 34.3). SE ≥ 3 activa el criterio de perjuicio evidente.
   - Públicos: los 23 estudiantes. Se amplía si la revisión descubre más.
   - Cautela: antes de enviar, Asesoría Legal y la autoridad competente deben decidir cómo y cuándo, para no perjudicar la investigación disciplinaria ni afectar a quien no participó. `[VERIFICAR]` compatibilidad con el plazo de 48 h.
   - La excepción del art. 34.4 **no aplica**: no se ha superado totalmente la afectación; la restauración de las notas no está hecha.
4. **Documentar** (art. 35) en cualquier caso.

### 3. Factores que agravan la lectura
- Cuenta de jubilado sin baja y sin MFA (`activos-y-datos.md:31`; `documento-seguridad-extracto.md:4.1, 4.4`).
- Cuentas de secretaría compartidas (4.1): dificulta atribuir la autoría.
- Retención de logs de 60 días frente a los 2 años del art. 46.3 (`activos-y-datos.md:33`).
- El documento de seguridad dice que no hay procedimiento de notificación a la ANPD ni responsable definido (`documento-seguridad-extracto.md:5.3`).
- Detección tardía: 5 días entre el hecho (06–07/10) y el bloqueo (12/10); la detección vino de un reclamo, no de una alerta.

### 4. Supuestos y límites
- No existe un umbral oficial de "grandes volúmenes" ni de "gran número"; los lineamientos de la ANPD quedan `[VERIFICAR si se publicaron]`.
- Puntuación basada solo en el reporte y un log resumido (20 de las 23 modificaciones no están detalladas).


## 4. Gestión de registros guardados en base a este documento

| Nombre del registro | Ubicación de archivo | Persona responsable del archivo | Controles para la protección del registro | Tiempo de retención |
|---|---|---|---|---|
| Registro de incidentes y brechas | PostgreSQL compartido, tabla `demo.core_incident` | Oficial de Datos Personales (propietario); OTI/OUIS administra la base | Acceso por cuenta de base de datos; el agente solo consulta (transacción de solo lectura); [VERIFICAR] respaldos y cifrado con la OTI/OUIS | [VERIFICAR] — el art. 35 del D.S. 016-2024-JUS obliga a documentar todo incidente pero no fija plazo |
| Registro de acciones correctivas | PostgreSQL compartido, tabla `demo.core_incidentaction` | Oficial de Datos Personales; cada acción tiene su responsable | Igual que el registro de incidentes | [VERIFICAR] — igual que el registro de incidentes |
| Historial del incidente | PostgreSQL compartido, tabla `demo.core_incidenthistory` | Oficial de Datos Personales | Igual que el registro de incidentes | [VERIFICAR] — igual que el registro de incidentes |
| Expediente del incidente (este documento y sus anexos) | `salidas/INC-20261006-alteracion-notas-sra/` (`.md`, `.docx`, `acciones-propuestas.json`) | Oficial de Datos Personales | El agente solo escribe en `salidas/`; todo es borrador y no se envía sin aprobación; el contexto de la organización es de solo lectura; [VERIFICAR] control de acceso a la carpeta | [VERIFICAR] — igual que el registro de incidentes |

## 5. Validez y gestión de documentos

Este documento es válido hasta el 2027-10-13.

El propietario de este documento es el Oficial de Datos Personales (Dra. Mariela Quispe Huamaní), que debe verificar, y si es necesario actualizar, el documento por lo menos una vez al año.

Al evaluar la efectividad y adecuación de este documento, es necesario tener en cuenta los siguientes criterios:

- coincidencia entre la severidad calculada y la decisión final del Oficial de Datos Personales
- decisiones de notificar tomadas dentro de la hora límite de 48 h
- cantidad de supuestos marcados «Duda» que quedan sin resolver

Oficial de Datos Personales

Dra. Mariela Quispe Huamaní

_________________________

(firma pendiente)
