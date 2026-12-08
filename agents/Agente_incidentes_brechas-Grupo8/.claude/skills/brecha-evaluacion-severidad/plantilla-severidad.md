# Evaluación de severidad — {{ID}}

| Campo | Valor |
|---|---|
| Organización | {{organizacion}} |
| Código | G8-INC-SEV-{{ID}} |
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

**Objetivo.** Evaluar la severidad de la brecha para los titulares con la metodología ENISA (SE = DPC × EI + CB) y decidir, con fundamento, a quién hay que notificar o comunicar.

**Alcance.** Aplica al incidente {{ID}} de {{organizacion}}. Parte de la ficha de incidente (G8-INC-FIC) y alimenta las notificaciones y el plan de respuesta.

**Usuarios.** Oficial de Datos Personales, responsable de seguridad de la información y Asesoría Jurídica de {{organizacion}}.

## 2. Documentos de referencia

- Ley N.° 29733, Ley de Protección de Datos Personales.
- Reglamento de la Ley N.° 29733, D.S. N.° 016-2024-JUS (arts. 34, 35 y 133 num. 12).
- ISO/IEC 27001 e ISO/IEC 27002:2022 (control 5.25).
- ISO/IEC 27701 (6.13.1.5).
- ISO/IEC 27035 (fase «Evaluar y decidir»).
- Política de seguridad de la información de {{organizacion}}: {{nombre y versión del documento, según el contexto; NO INDICADO si no figura}}.
- Procedimiento para control de documentos y registros (formato, aprobación y registros de este documento).
- `knowledge/metodologia-severidad.md` (metodología ENISA, 2013).

## 3. Evaluación de severidad y decisión de notificación

- **Insumo:** {{salidas/<ID>/01-ficha-incidente.md}}
- **Metodología:** ENISA (2013), SE = DPC × EI + CB — ver `knowledge/metodologia-severidad.md`

### 3.1 Cálculo

| Factor | Valor | Justificación |
|---|---|---|
| DPC base | | Dato más delicado afectado: |
| Ajuste de contexto | ±0/1 | |
| **DPC final** | | |
| **EI** | | |
| CB — confidencialidad | | |
| CB — integridad | | |
| CB — disponibilidad | | |
| CB — intención maliciosa | | |
| **CB total** | | |

**SE = {{DPC}} × {{EI}} + {{CB}} = {{SE}} → Severidad {{Baja / Media / Alta / Muy alta}}**

### 3.2 Consecuencias probables para los titulares
| Consecuencia | Probabilidad (baja/media/alta) | Motivo |
|---|---|---|
| | | |

### 3.3 Decisión de notificación (D.S. 016-2024-JUS)

| Obligación | Supuesto evaluado | ¿Se cumple? | Fundamento |
|---|---|---|---|
| Notificar a la ANPD (art. 34.1) | Datos sensibles | Sí / No / Duda | |
| | Grandes volúmenes (cantidad o tipo) | | |
| | Gran número de personas | | |
| | Perjuicio evidente a derechos o libertades | | |
| **Resultado ANPD** | | **Notificar / No notificar** | |
| Comunicar a titulares (art. 34.3 / 34.4) | Afectación a otros derechos del titular | | |
| Notificar al CNSD (art. 34.5) | Entorno digital | | |
| Documentar (art. 35) | Siempre | **Sí** | |

### 3.4 Plazos
- **Toma de conocimiento:** {{fecha y hora}}
- **Hora límite (48 h):** {{fecha y hora}} — Tiempo restante: {{x h}} / **VENCIDO** (incluir motivos de la demora)

### 3.5 Nota aparte: impacto para la organización
{{Riesgo de infracción grave (art. 133 num. 12) si no se notifica cuando corresponde, reputación, continuidad. No mezclar con la severidad para el titular.}}

### 3.6 Supuestos e información pendiente
-

---
*Borrador de apoyo. La decisión de notificar la toma el responsable del tratamiento con el Oficial de Datos Personales.*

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

- coincidencia entre la severidad calculada y la decisión final del Oficial de Datos Personales
- decisiones de notificar tomadas dentro de la hora límite de 48 h
- cantidad de supuestos marcados «Duda» que quedan sin resolver

Oficial de Datos Personales

{{nombre y apellido según el contexto; NO INDICADO si no figura}}

_________________________

(firma pendiente)
