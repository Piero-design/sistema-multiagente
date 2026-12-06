# Entregable de plantillas — Grupo 8 (Incidentes y Brechas de Datos Personales, 48 h)

Regla "para muestra un botón": se adjunta **un ejemplar lleno por tipo de documento** y **registros con cabecera + 3 filas**. Las 50 incidencias, 127 acciones y 233 eventos de historial completos están en PostgreSQL (`database/seeds/g8_incidentes.sql`), no aquí.

> Las plantillas son las del propio agente (`.claude/skills/*/plantilla-*.md`), basadas en el art. 34 del Reglamento de la Ley 29733 e ISO/IEC 27035 / 27701. **No se adaptaron a las plantillas en blanco del ingeniero porque no estaban en el repositorio**: si el grupo las tiene, falta trasladar estos campos a ese formato.

## 1. Base documental (con qué trabaja el agente)
| Tipo | Plantilla del agente | Ejemplar lleno de muestra |
|---|---|---|
| Ficha de incidente (triaje y reloj de 48 h) | `brecha-triaje/plantilla-ficha.md` | `documentos/ficha-incidente.md` |
| Evaluación de severidad (ENISA) y decisión de notificar | `brecha-evaluacion-severidad/plantilla-severidad.md` | `documentos/evaluacion-severidad.md` |
| Notificación a la ANPD | `brecha-notificacion/plantilla-notificacion-anpd.md` | `documentos/notificacion-anpd.md` |
| Comunicación a los titulares | `brecha-notificacion/plantilla-comunicacion-titulares.md` | `documentos/comunicacion-titulares.md` |
| Aviso al CNSD | `brecha-notificacion/` | `documentos/aviso-cnsd.md` |
| Informe de respuesta y cierre (causa raíz, lecciones, controles) | `brecha-respuesta-cierre/plantilla-informe-cierre.md` | `documentos/informe-cierre.md` |
| Base de conocimiento | `knowledge/` (marco normativo, severidad, taxonomía, estándares) | — (referencia) |
| Contexto de la organización | `demo/unsa-base/` (inventario de activos, contactos, plan de respuesta) | — (referencia) |

Los ejemplares de muestra salen de un mismo expediente simulado (`pruebas/evidencias/2026-10-14-unsa/INC-20261006-alteracion-notas-sra/`).

## 2. Registros (cabecera + 3 filas; exportados de PostgreSQL)
| Registro | Tabla | Archivo |
|---|---|---|
| Registro de incidentes y brechas | `demo.core_incident` | `registros/registro_incidentes.csv` |
| Acciones de contención / correctivas | `demo.core_incidentaction` | `registros/registro_acciones_correctivas.csv` |
| Historial del incidente (reloj de 48 h) | `demo.core_incidenthistory` | `registros/registro_historial_incidente.csv` |

Códigos de columnas (`tipo`, `severidad`, `estado`…): `database/seeds/README.md`.
