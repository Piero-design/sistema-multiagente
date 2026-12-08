# Informe del incidente — {{ID}}

| Campo | Valor |
|---|---|
| Organización | {{organizacion}} |
| Código | G8-INC-INF-{{ID}} |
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

**Objetivo.** Resumir en un solo documento el estado del incidente, el reloj de 48 horas, las decisiones que debe tomar una persona y los entregables del expediente.

**Alcance.** Aplica al incidente {{ID}} de {{organizacion}}. Es el primer documento que lee el Oficial de Datos Personales; remite a los demás documentos del expediente.

**Usuarios.** Oficial de Datos Personales, responsable de seguridad de la información y dirección de {{organizacion}}.

## 2. Documentos de referencia

- Ley N.° 29733, Ley de Protección de Datos Personales.
- Reglamento de la Ley N.° 29733, D.S. N.° 016-2024-JUS (arts. 34 a 36).
- ISO/IEC 27001 e ISO/IEC 27002:2022 (controles 5.24 a 5.28).
- ISO/IEC 27701 (6.13.1.5).
- ISO/IEC 27035 (ciclo completo).
- Política de seguridad de la información de {{organizacion}}: {{nombre y versión del documento, según el contexto; NO INDICADO si no figura}}.
- Procedimiento para control de documentos y registros (formato, aprobación y registros de este documento).
- `knowledge/estandares-incidentes.md` (trazabilidad paso → norma → control).

## 3. Informe del incidente

### 3.1 Estado y reloj

| Concepto | Valor |
|---|---|
| Clasificación | {{evento / incidente / brecha de datos personales; tipo y categoría}} |
| Prioridad | {{P1–P4}} |
| Severidad | {{Baja / Media / Alta / Muy alta}} (SE = {{valor}}) |
| Toma de conocimiento | {{AAAA-MM-DD HH:MM}} |
| **Hora límite 48 h** | **{{AAAA-MM-DD HH:MM (-05:00)}}** |
| Tiempo restante | {{x h}} / **VENCIDO** |

### 3.2 Resumen ejecutivo
{{Máximo 5 líneas.}}

### 3.3 Decisiones que debe tomar un humano
1. {{Decisión más urgente, p. ej. aprobar y enviar la notificación a la ANPD antes de la hora límite}}

### 3.4 Entregables
| Documento | Código | Archivo |
|---|---|---|
| Ficha de incidente | G8-INC-FIC | `01-ficha-incidente.md` |

### 3.5 Trazabilidad normativa
| Paso | ISO/IEC 27035 | ISO/IEC 27002 | D.S. 016-2024-JUS |
|---|---|---|---|
| {{paso}} | | | |

### 3.6 Información pendiente
-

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

- decisiones humanas pendientes resueltas antes de la hora límite de 48 h
- cantidad de elementos de «Información pendiente» al cerrar
- coincidencia entre el informe y los documentos del expediente

Oficial de Datos Personales

{{nombre y apellido según el contexto; NO INDICADO si no figura}}

_________________________

(firma pendiente)
