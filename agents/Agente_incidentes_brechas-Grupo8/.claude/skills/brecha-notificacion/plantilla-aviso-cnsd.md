# Aviso al CNSD — {{ID}}

| Campo | Valor |
|---|---|
| Organización | {{organizacion}} |
| Código | G8-INC-CNSD-{{ID}} |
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

**Objetivo.** Preparar el borrador del aviso al Centro Nacional de Seguridad Digital (CNSD) para el Registro Nacional de Incidentes de Seguridad Digital cuando el incidente se desarrolla en el entorno digital (art. 34.5).

**Alcance.** Aplica al incidente {{ID}} de {{organizacion}} cuando hubo entorno digital. Va además de la notificación a la ANPD. Es un borrador: el agente no envía nada.

**Usuarios.** Oficial de Datos Personales y OTI/OUIS de {{organizacion}}.

## 2. Documentos de referencia

- Ley N.° 29733, Ley de Protección de Datos Personales.
- Reglamento de la Ley N.° 29733, D.S. N.° 016-2024-JUS (art. 34.5).
- ISO/IEC 27001 e ISO/IEC 27002:2022 (control 5.26).
- ISO/IEC 27701 (6.13.1.5).
- ISO/IEC 27035 (fase «Responder»).
- Política de seguridad de la información de {{organizacion}}: {{nombre y versión del documento, según el contexto; NO INDICADO si no figura}}.
- Procedimiento para control de documentos y registros (formato, aprobación y registros de este documento).
- D.U. N.° 007-2020, Marco de Confianza Digital (Registro Nacional de Incidentes de Seguridad Digital).

## 3. Aviso al Centro Nacional de Seguridad Digital

**Destinatario:** Centro Nacional de Seguridad Digital (CNSD) — Registro Nacional de Incidentes de Seguridad Digital
**Fundamento:** art. 34.5 del Reglamento de la Ley N.° 29733 (D.S. N.° 016-2024-JUS) y D.U. N.° 007-2020
**Canal:** formulario de reporte de incidentes `[VERIFICAR enlace vigente y si un solo formulario cubre ANPD y CNSD]`
**Plazo de referencia:** {{hora límite de 48 h de la ficha}}

### 3.1 Datos del incidente

| Campo | Contenido |
|---|---|
| Entidad | {{razón social de la organización}} |
| Contacto | {{Oficial de Datos Personales}} — {{correo}} — {{teléfono}}. Contacto técnico: {{OTI/OUIS}} |
| Tipo de incidente | {{tipo y categoría de la ficha}} |
| Sistema afectado | {{sistema o activo}} |
| Inicio del hecho | {{fecha y hora}} |
| Fin de la actividad | {{fecha y hora o NO INDICADO}} |
| Conocimiento | {{fecha y hora de toma de conocimiento}} |
| Indicadores técnicos | {{cuentas, IP, hashes, nombres de proceso; sin datos personales de afectados}} |
| Impacto | {{confidencialidad / integridad / disponibilidad}} |
| Estado | {{contenido / en análisis / recuperado}} |
| Causa preliminar | {{hecho o inferencia, marcada}} |
| Datos personales | {{Sí/No}} — se notifica en paralelo a la ANPD: {{Sí/No}} |

### 3.2 Revisión humana
- [ ] Datos técnicos validados por la OTI/OUIS
- [ ] Enlace y campos del formulario verificados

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

- avisos al CNSD hechos junto con la notificación a la ANPD
- datos técnicos validados por la OTI/OUIS antes del envío
- vigencia del canal de reporte verificada

Oficial de Datos Personales

{{nombre y apellido según el contexto; NO INDICADO si no figura}}

_________________________

(firma pendiente)
