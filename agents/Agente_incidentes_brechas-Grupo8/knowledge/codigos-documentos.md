# Códigos y formato de los documentos del agente (Grupo 8)

> Único lugar donde se definen los códigos de documento, los datos fijos de la carátula y los registros que gestiona el agente. Lo leen el agente (para llenar los metadatos) y el exportador `.docx` (`web/docx-export.js`, para completar los documentos que no traigan la estructura).
> El formato sale de las plantillas del ingeniero (`docs/plantillas-ingeniero/`): `Plantilla_en_blanco.docx` define la estructura y `Procedimiento_para_control_de_documentos_y_registros_ES.docx`, las reglas de formato y de registros.

## Códigos

Código final del documento = **código base + `-` + ID del incidente**. Ejemplo: `G8-INC-FIC-INC-20261006-alteracion-notas-sra`.

| Archivo | Código base | Título | Plantilla | Aprobado por (pendiente) |
|---|---|---|---|---|
| 00-informe.md | G8-INC-INF | Informe del incidente | `knowledge/plantilla-informe-incidente.md` | Oficial de Datos Personales |
| 01-ficha-incidente.md | G8-INC-FIC | Ficha de incidente | `.claude/skills/brecha-triaje/plantilla-ficha.md` | Oficial de Datos Personales |
| 02-evaluacion-severidad.md | G8-INC-SEV | Evaluación de severidad | `.claude/skills/brecha-evaluacion-severidad/plantilla-severidad.md` | Oficial de Datos Personales |
| 03-notificacion-anpd.md | G8-INC-ANPD | Notificación a la ANPD | `.claude/skills/brecha-notificacion/plantilla-notificacion-anpd.md` | Oficial de Datos Personales |
| 03-comunicacion-titulares.md | G8-INC-TIT | Comunicación a titulares | `.claude/skills/brecha-notificacion/plantilla-comunicacion-titulares.md` | Oficial de Datos Personales |
| 03-aviso-cnsd.md | G8-INC-CNSD | Aviso al CNSD | `.claude/skills/brecha-notificacion/plantilla-aviso-cnsd.md` | Oficial de Datos Personales |
| 04-respuesta-y-cierre.md | G8-INC-CIE | Respuesta y cierre | `.claude/skills/brecha-respuesta-cierre/plantilla-informe-cierre.md` | Oficial de Datos Personales y responsable de seguridad |

## Datos fijos de la carátula

| Campo | Valor |
|---|---|
| Versión | `0.1 (borrador)`; sube a `1.0` solo cuando una persona apruebe el documento |
| Fecha de la versión | Fecha actual indicada en el mensaje (AAAA-MM-DD) |
| Creado por | `Agente de incidentes (borrador)` |
| Aprobado por | `Pendiente — <cargo de la tabla>` (nunca afirmes que está aprobado) |
| Nivel de confidencialidad | `Confidencial` (contiene hechos sobre datos personales). `[VERIFICAR nivel según la Política para manejo de información clasificada de la organización]` |
| Nombre de la organización | Del contexto (`inventario/contactos.md` o título del contexto). Si no hay contexto: `NO INDICADO` |
| Válido hasta | Fecha de la versión + 1 año (el procedimiento exige revisión anual como mínimo) |
| Propietario del documento | Oficial de Datos Personales (nombre del contexto; si no figura, `NO INDICADO`) |
| Logo | No hay logo en el contexto: `[VERIFICAR] logo de la organización` |

Cargos y nombres salen **solo** del contexto de la organización. Lo que no esté va como `NO INDICADO` o `[VERIFICAR]`.

## Registros que gestiona el agente

Tabla de «Gestión de registros guardados en base a este documento» (igual en todos los documentos; el último registro cambia con el ID).

| Nombre del registro | Ubicación de archivo | Persona responsable del archivo | Controles para la protección del registro | Tiempo de retención |
|---|---|---|---|---|
| Registro de incidentes y brechas | PostgreSQL compartido, tabla `demo.core_incident` | Oficial de Datos Personales (propietario); OTI/OUIS administra la base | Acceso por cuenta de base de datos; el agente solo consulta (transacción de solo lectura, métricas de catálogo cerrado); `[VERIFICAR]` respaldos y cifrado con la OTI/OUIS | `[VERIFICAR]` — el art. 35 del D.S. 016-2024-JUS obliga a documentar todo incidente pero no fija plazo (`knowledge/marco-normativo-peru.md`) |
| Registro de acciones correctivas | PostgreSQL compartido, tabla `demo.core_incidentaction` | Oficial de Datos Personales; cada acción tiene su responsable | Igual que el registro de incidentes | `[VERIFICAR]` — igual que el registro de incidentes |
| Historial del incidente | PostgreSQL compartido, tabla `demo.core_incidenthistory` | Oficial de Datos Personales | Igual que el registro de incidentes | `[VERIFICAR]` — igual que el registro de incidentes |
| Expediente del incidente (este documento y sus anexos) | `salidas/<ID>/` del agente (`.md`, `.docx`, `acciones-propuestas.json`) | Oficial de Datos Personales | El agente solo escribe en `salidas/`; todo es borrador y no se envía sin aprobación; el contexto de la organización es de solo lectura; `[VERIFICAR]` control de acceso a la carpeta | `[VERIFICAR]` — igual que el registro de incidentes |

Sobre el tiempo de retención: **no se inventa**. En `knowledge/marco-normativo-peru.md` solo hay un plazo, el del art. 46.3 (registros de interacción con los datos, mínimo 2 años), que no es el de estos registros. Si más adelante se fija uno, se cita aquí con su artículo.

## Documentos de referencia comunes

- Ley N.° 29733, Ley de Protección de Datos Personales.
- Reglamento de la Ley N.° 29733, D.S. N.° 016-2024-JUS.
- ISO/IEC 27001 (SGSI), ISO/IEC 27002:2022 (controles), ISO/IEC 27701 (SGPI) e ISO/IEC 27035 (gestión de incidentes).
- Política de seguridad de la información de la organización (nombre y versión del contexto; si no figura, `NO INDICADO`).
- Procedimiento para control de documentos y registros (formato, aprobación y registros).

## Reglas de formato

- Un documento = `# Título — <ID>`, tabla de metadatos, **Historial de modificaciones**, y las secciones `## 1. Objetivo, alcance y usuarios`, `## 2. Documentos de referencia`, `## 3. <sección principal>`, `## 4. Gestión de registros guardados en base a este documento`, `## 5. Validez y gestión de documentos`.
- `##` es título de nivel 1 en Word (14 negrita), `###` nivel 2 (12 negrita) y `####` nivel 3 (11 negrita cursiva). Word numera los títulos solo: el exportador quita el número escrito a mano, así que los números del `.md` son para quien lo lee en pantalla.
- Calibri 11. Encabezado: organización y confidencialidad. Pie: título, versión y fecha, página.
