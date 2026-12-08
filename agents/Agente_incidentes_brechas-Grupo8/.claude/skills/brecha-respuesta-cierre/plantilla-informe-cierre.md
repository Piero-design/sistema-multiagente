# Respuesta y cierre — {{ID}}

| Campo | Valor |
|---|---|
| Organización | {{organizacion}} |
| Código | G8-INC-CIE-{{ID}} |
| Versión | 0.1 (borrador) |
| Fecha de la versión | {{AAAA-MM-DD}} |
| Creado por | Agente de incidentes (borrador) |
| Aprobado por | Pendiente — Oficial de Datos Personales y responsable de seguridad |
| Nivel de confidencialidad | Confidencial [VERIFICAR nivel según la Política para manejo de información clasificada] |

## Historial de modificaciones

| Fecha | Versión | Creado por | Descripción de la modificación |
|---|---|---|---|
| {{AAAA-MM-DD}} | 0.1 | Agente de incidentes (borrador) | Creación del borrador a partir del reporte del incidente {{ID}} |

## 1. Objetivo, alcance y usuarios

**Objetivo.** Definir el plan de contención, preservación de evidencia, erradicación y recuperación, analizar la causa raíz, proponer controles y dejar el registro del incidente (art. 35) listo para el cierre.

**Alcance.** Aplica al incidente {{ID}} de {{organizacion}}. Usa la ficha (G8-INC-FIC), la evaluación (G8-INC-SEV) y las notificaciones como insumos.

**Usuarios.** Oficial de Datos Personales, responsable de seguridad de la información, OTI/OUIS y Rectorado o dirección de {{organizacion}}.

## 2. Documentos de referencia

- Ley N.° 29733, Ley de Protección de Datos Personales.
- Reglamento de la Ley N.° 29733, D.S. N.° 016-2024-JUS (arts. 35 y 48).
- ISO/IEC 27001 e ISO/IEC 27002:2022 (controles 5.26, 5.27, 5.28 y 8.13).
- ISO/IEC 27701 (6.13.1.5).
- ISO/IEC 27035 (fases «Responder» y «Lecciones aprendidas») e ISO/IEC 27037 (preservación de evidencia).
- Política de seguridad de la información de {{organizacion}}: {{nombre y versión del documento, según el contexto; NO INDICADO si no figura}}.
- Procedimiento para control de documentos y registros (formato, aprobación y registros de este documento).

## 3. Respuesta y cierre del incidente

- **Estado:** ☐ En contención ☐ En recuperación ☐ Listo para cierre
- **Insumos:** {{archivos de salidas/<ID>/}}

### 3.1 Plan de respuesta

#### 3.1.1 Contención
| # | Acción | Plazo (inmediata / corto / largo) | Responsable sugerido | ¿Afecta evidencia? |
|---|---|---|---|---|
| C1 | | | | |

#### 3.1.2 Preservación de evidencia (ISO/IEC 27037; ISO/IEC 27002 5.28)
| Evidencia | Fuente | Método de preservación | Hash / integridad | Custodio |
|---|---|---|---|---|
| | | | | |

**Registro de cadena de custodia:** quién recolectó, fecha/hora, ubicación, traspasos.

#### 3.1.3 Erradicación
-

#### 3.1.4 Recuperación (ISO/IEC 27002 8.13; art. 48 del reglamento)
- **Fuente de restauración:**
- **Verificación de integridad:**
- **Criterio para volver a operación normal:**

### 3.2 Análisis de causa raíz (5 porqués)
| Por qué | Respuesta | Hecho / inferencia |
|---|---|---|
| 1 | | |

- **Causa técnica:**
- **Causa de proceso:**
- **Causa humana:**

### 3.3 Lecciones aprendidas (ISO/IEC 27002 5.27)
- **Qué funcionó:**
- **Qué falló:**
- **Qué cambiaremos:**

### 3.4 Controles propuestos
| Control ISO/IEC 27002:2022 | Medida concreta | Causa que ataca | Prioridad | Responsable sugerido |
|---|---|---|---|---|
| | | | | |

### 3.5 Registro del incidente (art. 35, D.S. 016-2024-JUS; ISO/IEC 27701 6.13.1.5)
| Campo | Valor |
|---|---|
| Descripción | |
| Periodo del incidente | |
| Datos y titulares afectados | |
| Efectos / consecuencias | |
| Quién reportó y cuándo | |
| Notificación ANPD (fecha / no corresponde y por qué) | |
| Comunicación a titulares (fecha / no corresponde y por qué) | |
| Notificación CNSD (fecha / no corresponde) | |
| Medidas adoptadas | |

### 3.6 Criterios de cierre
- [ ] Incidente contenido
- [ ] Causa erradicada
- [ ] Servicios y datos recuperados
- [ ] Notificaciones realizadas o descartadas con fundamento
- [ ] Acciones correctivas asignadas con fecha
- [ ] Registro del art. 35 completo

---
*Borrador de apoyo. El cierre formal lo aprueban el responsable de seguridad y el Oficial de Datos Personales.*

## 4. Gestión de registros guardados en base a este documento

| Nombre del registro | Ubicación de archivo | Persona responsable del archivo | Controles para la protección del registro | Tiempo de retención |
|---|---|---|---|---|
| Registro de incidentes y brechas | PostgreSQL compartido, tabla `demo.core_incident` | Oficial de Datos Personales (propietario); OTI/OUIS administra la base | Acceso por cuenta de base de datos; el agente solo consulta (transacción de solo lectura); [VERIFICAR] respaldos y cifrado con la OTI/OUIS | [VERIFICAR] — el art. 35 del D.S. 016-2024-JUS obliga a documentar todo incidente pero no fija plazo |
| Registro de acciones correctivas | PostgreSQL compartido, tabla `demo.core_incidentaction` | Oficial de Datos Personales; cada acción tiene su responsable | Igual que el registro de incidentes | [VERIFICAR] — igual que el registro de incidentes |
| Historial del incidente | PostgreSQL compartido, tabla `demo.core_incidenthistory` | Oficial de Datos Personales | Igual que el registro de incidentes | [VERIFICAR] — igual que el registro de incidentes |
| Expediente del incidente (este documento y sus anexos) | `salidas/{{ID}}/` (`.md`, `.docx`, `acciones-propuestas.json`) | Oficial de Datos Personales | El agente solo escribe en `salidas/`; todo es borrador y no se envía sin aprobación; el contexto de la organización es de solo lectura; [VERIFICAR] control de acceso a la carpeta | [VERIFICAR] — igual que el registro de incidentes |

## 5. Validez y gestión de documentos

Este documento es válido hasta el {{AAAA-MM-DD + 1 año}}.

El propietario de este documento es el Oficial de Datos Personales ({{nombre según el contexto; NO INDICADO si no figura}}), que debe verificar, y si es necesario actualizar, el documento por lo menos una vez al año.

Al evaluar la efectividad y adecuación de este documento, es necesario tener en cuenta los siguientes criterios:

- tiempo entre la toma de conocimiento y la contención
- cantidad de acciones correctivas vencidas sin responsable ni fecha
- cantidad de incidentes recurrentes con la misma causa raíz

Oficial de Datos Personales

{{nombre y apellido según el contexto; NO INDICADO si no figura}}

_________________________

(firma pendiente)
