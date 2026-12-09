# Aviso al CNSD — INC-20261006-alteracion-notas-sra

| Campo | Valor |
|---|---|
| Organización | Universidad Nacional de San Agustín (simulado) |
| Código | G8-INC-CNSD-INC-20261006-alteracion-notas-sra |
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

**Objetivo.** Preparar el borrador del aviso al Centro Nacional de Seguridad Digital (CNSD) para el Registro Nacional de Incidentes de Seguridad Digital cuando el incidente se desarrolla en el entorno digital (art. 34.5).

**Alcance.** Aplica al incidente INC-20261006-alteracion-notas-sra de Universidad Nacional de San Agustín (simulado) cuando hubo entorno digital. Va además de la notificación a la ANPD. Es un borrador: el agente no envía nada.

**Usuarios.** Oficial de Datos Personales y OTI/OUIS de Universidad Nacional de San Agustín (simulado).

## 2. Documentos de referencia

- Ley N.° 29733, Ley de Protección de Datos Personales.
- Reglamento de la Ley N.° 29733, D.S. N.° 016-2024-JUS (art. 34.5).
- ISO/IEC 27001 e ISO/IEC 27002:2022 (control 5.26).
- ISO/IEC 27701 (6.13.1.5).
- ISO/IEC 27035 (fase «Responder»).
- Política de seguridad de la información de Universidad Nacional de San Agustín (simulado): NO INDICADO.
- Procedimiento para control de documentos y registros (formato, aprobación y registros de este documento).
- D.U. N.° 007-2020, Marco de Confianza Digital (Registro Nacional de Incidentes de Seguridad Digital).

## 3. Aviso al Centro Nacional de Seguridad Digital

> **BORRADOR NO ENVIADO.** ESCENARIO SIMULADO. Aplica porque el incidente ocurrió en un entorno digital (SRA). Va **además** de la ANPD, con el mismo plazo de referencia: **2026-10-14 11:20 (-05:00)**.
> Canal: `https://reporte.cnsd.gob.pe/home/minjus` `[VERIFICAR vigencia y si un solo formulario cubre ANPD y CNSD]`. Marco: D.U. N.° 007-2020.

| Campo | Contenido |
|---|---|
| Entidad | Universidad Nacional de San Agustín (simulado) |
| Contacto | Dra. Mariela Quispe Huamaní — odp@unsa.example — 054-555-0301. Contacto técnico: Ing. Rodrigo Mamani Cáceres (OTI) — oti@unsa.example |
| Tipo de incidente | Acceso no autorizado con credenciales de cuenta inactiva (INT) y alteración de datos (ALT) |
| Sistema afectado | Sistema de Registro Académico (SRV-SRA-APP / SRV-SRA-DB) |
| Inicio del hecho | 2026-10-06 22:41 |
| Fin de la actividad | 2026-10-07 00:41 |
| Conocimiento | 2026-10-12 11:20 `[VERIFICAR]` |
| Indicadores técnicos | Cuenta `rgutierrez`; IP interna 10.20.5.33; 23 UPDATE de notas; sesión de 2 h |
| Impacto | Integridad de 23 registros académicos; confidencialidad no descartada |
| Estado | Cuenta bloqueada; contención y análisis en curso |
| Causa preliminar | Cuenta de docente jubilado sin baja, sin MFA; posible uso interno |
| Datos personales | Sí (estudiantes); se notifica en paralelo a la ANPD |

Revisión humana: [ ] datos técnicos validados por OTI · [ ] enlace y campos del formulario verificados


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

- avisos al CNSD hechos junto con la notificación a la ANPD
- datos técnicos validados por la OTI/OUIS antes del envío
- vigencia del canal de reporte verificada

Oficial de Datos Personales

Dra. Mariela Quispe Huamaní

_________________________

(firma pendiente)
