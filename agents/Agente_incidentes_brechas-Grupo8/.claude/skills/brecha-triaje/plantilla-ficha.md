# Ficha de incidente — {{ID}}

| Campo | Valor |
|---|---|
| Organización | {{organizacion}} |
| Código | G8-INC-FIC-{{ID}} |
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

**Objetivo.** Registrar el reporte de un evento o incidente de seguridad, determinar si es una brecha de datos personales, clasificarla y calcular la hora límite de notificación de 48 horas.

**Alcance.** Aplica al incidente {{ID}} de {{organizacion}}. Cubre las fases «Detectar y reportar» y «Evaluar y decidir» de ISO/IEC 27035-1; no cubre la evaluación de severidad ni las notificaciones.

**Usuarios.** Oficial de Datos Personales, responsable de seguridad de la información y OTI/OUIS de {{organizacion}}.

## 2. Documentos de referencia

- Ley N.° 29733, Ley de Protección de Datos Personales.
- Reglamento de la Ley N.° 29733, D.S. N.° 016-2024-JUS (art. III num. 16 y art. 34.1).
- ISO/IEC 27001 e ISO/IEC 27002:2022 (controles 6.8 y 5.25).
- ISO/IEC 27701 (6.13.1.5).
- ISO/IEC 27035 (fase «Evaluar y decidir»).
- Política de seguridad de la información de {{organizacion}}: {{nombre y versión del documento, según el contexto; NO INDICADO si no figura}}.
- Procedimiento para control de documentos y registros (formato, aprobación y registros de este documento).
- `knowledge/taxonomia-incidentes.md` (tipos, categorías y prioridad).
- `knowledge/marco-normativo-peru.md` (criterio de las 48 horas).

## 3. Ficha del incidente (triaje y reloj de 48 h)

- **Organización (responsable del tratamiento):** {{nombre}}
- **Reportado por:** {{rol / área / proveedor}} — ¿Es encargado del tratamiento? {{Sí/No}}
- **Canal de reporte:** {{correo, llamada, alerta, etc.}}

### 3.1 Línea de tiempo

| Hito | Fecha y hora | Fuente / certeza |
|---|---|---|
| Ocurrencia del incidente | | Hecho / Estimado / NO INDICADO |
| **Toma de conocimiento** (inicia el plazo) | | |
| Reporte al responsable | | |
| **Hora límite de notificación (48 h, art. 34.1)** | | Calculada |

### 3.2 Descripción de lo ocurrido
{{Resumen factual en 3–6 líneas. Marcar inferencias con (inferencia).}}

### 3.3 Decisión de triaje
- **Resultado:** ☐ Evento sin incidente ☐ Incidente de seguridad (sin datos personales) ☐ **Incidente de seguridad de datos personales (brecha)**
- **Fundamento** (art. III num. 16, D.S. 016-2024-JUS; ISO/IEC 27035-1, fase "Evaluar y decidir"):

### 3.4 Clasificación
- **Tipo:** ☐ Confidencialidad ☐ Integridad ☐ Disponibilidad
- **Categoría:** {{código y nombre}}
- **Entorno digital:** {{Sí/No}} → notificación adicional al CNSD (art. 34.5): {{Sí/No}}
- **Prioridad:** {{P1–P4}} — {{motivo}}

### 3.5 Datos y titulares afectados

| Categoría de datos | ¿Sensible? | Categoría de titulares | ¿Menores? | N.° aprox. de titulares | Certeza |
|---|---|---|---|---|---|
| | | | | | |

### 3.6 Sistemas, activos y terceros involucrados
-

### 3.7 Medidas ya adoptadas (según el reporte)
-

### 3.8 Acciones inmediatas sugeridas
| # | Acción | Objetivo (contener / preservar evidencia / informar) | Responsable sugerido |
|---|---|---|---|
| 1 | | | |

### 3.9 Preguntas pendientes
1.

### 3.10 Siguiente paso
☐ Cerrar como evento ☐ Pasar a `brecha-evaluacion-severidad`

---
*Borrador de apoyo. Debe validarlo el Oficial de Datos Personales / responsable de seguridad.*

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

- cumplimiento de la hora límite de 48 h calculada en la ficha
- cantidad de campos que quedan como NO INDICADO o [VERIFICAR] al momento de la revisión
- coincidencia entre la clasificación de la ficha y la decisión final del Oficial de Datos Personales

Oficial de Datos Personales

{{nombre y apellido según el contexto; NO INDICADO si no figura}}

_________________________

(firma pendiente)
