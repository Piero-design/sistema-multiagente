# Notificación de incidente de seguridad de datos personales — {{ID}}

| Campo | Valor |
|---|---|
| Organización | {{organizacion}} |
| Código | G8-INC-ANPD-{{ID}} |
| Versión | 0.1 (borrador) |
| Fecha de la versión | {{AAAA-MM-DD}} |
| Creado por | Agente de incidentes (borrador) |
| Aprobado por | Pendiente — Oficial de Datos Personales |
| Nivel de confidencialidad | Confidencial [VERIFICAR nivel según la Política para manejo de información clasificada] |

## Historial de modificaciones

| Fecha | Versión | Creado por | Descripción de la modificación |
|---|---|---|---|
| {{AAAA-MM-DD}} | 0.1 | Agente de incidentes (borrador) | Creación del borrador a partir del reporte del incidente {{ID}} |

## 1. Objetivo, alcance y usuarios

**Objetivo.** Preparar el borrador de la notificación de un incidente de seguridad de datos personales a la Autoridad Nacional de Protección de Datos Personales, con el contenido mínimo del art. 34.2.

**Alcance.** Aplica al incidente {{ID}} de {{organizacion}} cuando la evaluación de severidad (G8-INC-SEV) concluye que hay que notificar. Es un borrador: el agente no envía nada.

**Usuarios.** Oficial de Datos Personales y titular del banco de datos / responsable del tratamiento de {{organizacion}}.

## 2. Documentos de referencia

- Ley N.° 29733, Ley de Protección de Datos Personales.
- Reglamento de la Ley N.° 29733, D.S. N.° 016-2024-JUS (art. 34.1 a 34.3).
- ISO/IEC 27001 e ISO/IEC 27002:2022 (control 5.26).
- ISO/IEC 27701 (6.13.1.5).
- ISO/IEC 27035 (fase «Responder»).
- Política de seguridad de la información de {{organizacion}}: {{nombre y versión del documento, según el contexto; NO INDICADO si no figura}}.
- Procedimiento para control de documentos y registros (formato, aprobación y registros de este documento).
- `knowledge/marco-normativo-peru.md` (contenido mínimo, art. 34.2).

## 3. Notificación a la ANPD

**Destinatario:** Autoridad Nacional de Protección de Datos Personales (ANPD) — Ministerio de Justicia y Derechos Humanos
**Fundamento:** art. 34 del Reglamento de la Ley N.° 29733 (D.S. N.° 016-2024-JUS)
**Tipo de notificación:** ☐ Inicial ☐ Complementaria ☐ Única
**Canal:** formulario de reporte de incidentes `[VERIFICAR enlace vigente]`

### 3.1 Datos del responsable
- **Titular del banco de datos / responsable del tratamiento:** {{razón social, RUC}}
- **Banco(s) de datos afectado(s):** {{nombre; código de inscripción si existe}}
- **Encargado del tratamiento involucrado (si aplica):** {{nombre}}

### 3.2 Punto de contacto (art. 34.2 num. 2)
- **Oficial de Datos Personales / contacto:** {{nombre}} — {{correo}} — {{teléfono}}

### 3.3 Cronología
- Ocurrencia: {{fecha y hora}}
- Toma de conocimiento: {{fecha y hora}}
- Notificación: {{fecha y hora}} — ☐ Dentro de 48 h ☐ Fuera de plazo (ver 3.8)

### 3.4 Naturaleza del incidente (art. 34.2 num. 1)
- **Descripción:**
- **Tipo:** confidencialidad / integridad / disponibilidad
- **Categorías de datos afectados:** {{indicar si hay datos sensibles}}
- **Categorías y número aproximado de titulares:**
- **Entorno digital:** {{Sí/No}} — reportado también al CNSD: {{Sí/No}}

### 3.5 Posibles consecuencias (art. 34.2 num. 3)
-

### 3.6 Medidas adoptadas y propuestas (art. 34.2 num. 4)
| Medida | Estado (adoptada/propuesta) | Fecha |
|---|---|---|
| | | |

### 3.7 Comunicación a los titulares (art. 34.3)
☐ Se comunicó / se comunicará el {{fecha}} por {{medio}} ☐ No corresponde (art. 34.4) — motivo:

### 3.8 Motivos de la demora (solo si se notifica después de 48 h)
-

### 3.9 Información pendiente (para notificación complementaria)
-

---
*Borrador para revisión del Oficial de Datos Personales. No enviar sin aprobación.*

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

- notificaciones enviadas dentro de las 48 h desde la toma de conocimiento
- elementos del art. 34.2 completos en el primer envío
- cantidad de notificaciones complementarias necesarias

Oficial de Datos Personales

{{nombre y apellido según el contexto; NO INDICADO si no figura}}

_________________________

(firma pendiente)
