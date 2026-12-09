# Entregable de plantillas — Grupo 8 (Incidentes y Brechas de Datos Personales, 48 h)

Regla "para muestra un botón": se adjunta **un ejemplar lleno por tipo de documento** y **registros con cabecera + 3 filas**. Las 50 incidencias, 127 acciones y 233 eventos de historial completos están en PostgreSQL (`database/seeds/g8_incidentes.sql`), no aquí.

> Los documentos siguen las plantillas en blanco del ingeniero (`agents/Agente_incidentes_brechas-Grupo8/docs/plantillas-ingeniero/`): `Plantilla_en_blanco.docx` fija la estructura y `Procedimiento_para_control_de_documentos_y_registros_ES.docx`, las reglas de formato y de registros. El agente las llena en Markdown (`.claude/skills/*/plantilla-*.md`) y el exportador (`web/docx-export.js`) genera el `.docx` copiando la plantilla del ingeniero, de modo que se conservan encabezado, pie, estilos, numeración y carátula. El contenido sigue el art. 34 del Reglamento de la Ley 29733 e ISO/IEC 27035 / 27701.

## 1. Base documental (con qué trabaja el agente)
| Tipo | Código base | Plantilla del agente | Ejemplar de muestra (`.md` y `.docx`) |
|---|---|---|---|
| Ficha de incidente (triaje y reloj de 48 h) | G8-INC-FIC | `brecha-triaje/plantilla-ficha.md` | `documentos/ficha-incidente` |
| Evaluación de severidad (ENISA) y decisión de notificar | G8-INC-SEV | `brecha-evaluacion-severidad/plantilla-severidad.md` | `documentos/evaluacion-severidad` |
| Notificación a la ANPD | G8-INC-ANPD | `brecha-notificacion/plantilla-notificacion-anpd.md` | `documentos/notificacion-anpd` |
| Comunicación a los titulares | G8-INC-TIT | `brecha-notificacion/plantilla-comunicacion-titulares.md` | `documentos/comunicacion-titulares` |
| Aviso al CNSD | G8-INC-CNSD | `brecha-notificacion/plantilla-aviso-cnsd.md` | `documentos/aviso-cnsd` |
| Informe de respuesta y cierre (causa raíz, lecciones, controles) | G8-INC-CIE | `brecha-respuesta-cierre/plantilla-informe-cierre.md` | `documentos/informe-cierre` |
| Informe del incidente (resumen y decisiones humanas; no se incluye muestra) | G8-INC-INF | `knowledge/plantilla-informe-incidente.md` | — |
| Códigos, carátula y registros del agente | — | `knowledge/codigos-documentos.md` | — (referencia) |
| Base de conocimiento | — | `knowledge/` (marco normativo, severidad, taxonomía, estándares) | — (referencia) |
| Contexto de la organización | — | `demo/unsa-base/` (inventario de activos, contactos, plan de respuesta) | — (referencia) |

El código final es `código base + ID del incidente` (p. ej. `G8-INC-FIC-INC-20261006-alteracion-notas-sra`).

### Mapeo: plantilla del ingeniero → documento del agente
| Parte de `Plantilla_en_blanco.docx` | Dónde sale en el documento del agente |
|---|---|
| Encabezado `[organización] \| [confidencialidad]` | Fila «Organización» y «Nivel de confidencialidad» de la tabla de metadatos |
| Carátula: logo, organización, título | Organización del contexto (`inventario/contactos.md`); título = `# Título — ID`; logo: `[VERIFICAR]` (no hay logo en el contexto) |
| Tabla Código / Versión / Fecha / Creado por / Aprobado por / Confidencialidad | Tabla de metadatos al inicio del `.md` (creado por «Agente de incidentes (borrador)», aprobado por «Pendiente») |
| Historial de modificaciones | `## Historial de modificaciones` (versión 0.1, creación del borrador) |
| 1. Objetivo, alcance y usuarios | `## 1.` propio de cada documento |
| 2. Documentos de referencia | `## 2.` Ley 29733, D.S. 016-2024-JUS, ISO/IEC 27001, 27002, 27701, 27035, política de seguridad de la organización, más los propios de cada documento |
| 3. [sección principal] | `## 3.` con **todo** el contenido anterior de la plantilla del skill, como subsecciones 3.1, 3.2… |
| Gestión de registros guardados en base a este documento | `## 4.` con los registros reales: `demo.core_incident`, `demo.core_incidentaction`, `demo.core_incidenthistory` y `salidas/<ID>/` |
| Validez y gestión de documentos | `## 5.` válido hasta (fecha + 1 año), propietario (Oficial de Datos Personales), criterios de efectividad y firma pendiente |
| Pie `título \| ver. X del fecha \| Página N de M` | Título y fecha del documento; los números de página son campos de Word |
| Calibri 11; títulos 14 negrita / 12 negrita / 11 negrita cursiva | Estilos Título 1, 2 y 3 de la plantilla (`##`, `###`, `####` en el `.md`) |

### Pendientes `[VERIFICAR]` que quedan a propósito
- **Tiempo de retención** de los cuatro registros: el reglamento citado en `knowledge/` obliga a documentar (art. 35) pero no fija plazo.
- **Nivel de confidencialidad:** falta la política de manejo de información clasificada de la organización.
- **Logo** de la organización y **nombre de la política de seguridad** (si el contexto no la trae, `NO INDICADO`).
- Respaldos, cifrado y control de acceso de la base y de `salidas/` (a confirmar con la OTI/OUIS).
- Enlaces del formulario ANPD/CNSD y los demás `[VERIFICAR]` propios del contenido de cada caso.
- La tabla de contenido del `.docx` sale sin números de página: en Word, clic derecho → «Actualizar campo».

Los ejemplares de muestra salen de un mismo expediente simulado (`pruebas/evidencias/2026-10-14-unsa/INC-20261006-alteracion-notas-sra/`).

## 2. Registros (cabecera + 3 filas; exportados de PostgreSQL)
| Registro | Tabla | Archivo |
|---|---|---|
| Registro de incidentes y brechas | `demo.core_incident` | `registros/registro_incidentes.csv` |
| Acciones de contención / correctivas | `demo.core_incidentaction` | `registros/registro_acciones_correctivas.csv` |
| Historial del incidente (reloj de 48 h) | `demo.core_incidenthistory` | `registros/registro_historial_incidente.csv` |

Códigos de columnas (`tipo`, `severidad`, `estado`…): `database/seeds/README.md`.
