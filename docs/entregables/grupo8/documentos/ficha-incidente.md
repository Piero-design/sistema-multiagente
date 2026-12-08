# Ficha de incidente — INC-20261006-alteracion-notas-sra

| Campo | Valor |
|---|---|
| Organización | Universidad Nacional de San Agustín (simulado) |
| Código | G8-INC-FIC-INC-20261006-alteracion-notas-sra |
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

**Objetivo.** Registrar el reporte de un evento o incidente de seguridad, determinar si es una brecha de datos personales, clasificarla y calcular la hora límite de notificación de 48 horas.

**Alcance.** Aplica al incidente INC-20261006-alteracion-notas-sra de Universidad Nacional de San Agustín (simulado). Cubre las fases «Detectar y reportar» y «Evaluar y decidir» de ISO/IEC 27035-1; no cubre la evaluación de severidad ni las notificaciones.

**Usuarios.** Oficial de Datos Personales, responsable de seguridad de la información y OTI/OUIS de Universidad Nacional de San Agustín (simulado).

## 2. Documentos de referencia

- Ley N.° 29733, Ley de Protección de Datos Personales.
- Reglamento de la Ley N.° 29733, D.S. N.° 016-2024-JUS (art. III num. 16 y art. 34.1).
- ISO/IEC 27001 e ISO/IEC 27002:2022 (controles 6.8 y 5.25).
- ISO/IEC 27701 (6.13.1.5).
- ISO/IEC 27035 (fase «Evaluar y decidir»).
- Política de seguridad de la información de Universidad Nacional de San Agustín (simulado): NO INDICADO.
- Procedimiento para control de documentos y registros (formato, aprobación y registros de este documento).
- `knowledge/taxonomia-incidentes.md` (tipos, categorías y prioridad).
- `knowledge/marco-normativo-peru.md` (criterio de las 48 horas).

## 3. Ficha del incidente (triaje y reloj de 48 h)

> ESCENARIO SIMULADO (TIF). BORRADOR para revisión del Oficial de Datos Personales y del responsable de seguridad. Nada de lo aquí descrito ha sido notificado ni enviado.

### 1. Reloj (primero)
| Dato | Valor | Fuente |
|---|---|---|
| Toma de conocimiento (lectura adoptada, la más temprana comprobable) | **2026-10-12 11:20** (OTI bloquea la cuenta tras revisar la auditoría) | `demo/unsa-notas/logs/sra-auditoria-notas.log:8` |
| Referencia posterior | 2026-10-12 12:00, correo de la Jefa de Registros al ODP | `salidas/_entradas/job1791983366976.md:7` |
| Lectura aún más temprana (NO CONFIRMADA) | Fecha/hora del reclamo del estudiante y de la revisión de auditoría: **no indicadas**. Si fueron antes del 12/10 11:20, la hora límite es anterior | Reporte, línea 9 |
| **Hora límite 48 h** | **2026-10-14 11:20 (-05:00)** | art. 34.1 |
| Hora actual indicada | 2026-10-13 09:00 (-05:00) | comando del usuario |
| **Tiempo restante** | **26 h 20 min** | cálculo |
| Aviso | El entorno marca como fecha del día 2026-10-14. Si fuera esa, quedaría menos tiempo (verificar). Con 14/10 09:00 quedarían 2 h 20 min | — |

### 2. Hechos en tres niveles
| Hecho | Nivel | Evidencia |
|---|---|---|
| Cuenta `rgutierrez` (docente inactiva desde 2024) inició sesión el 06/10 22:41 y cerró a las 00:41 del 07/10 | **Verificado** | `sra-auditoria-notas.log:1,6` |
| 23 modificaciones de notas, escuela de Ingeniería de Sistemas | **Verificado** (3 detalladas + 20 resumidas) | `sra-auditoria-notas.log:2-5` |
| Cambios que suben la nota (ej. 08→14, 07→13, 09→15) | **Verificado** | `sra-auditoria-notas.log:2-4` |
| Todas desde la IP 10.20.5.33 | **Verificado** | `sra-auditoria-notas.log:1-6` |
| IP corresponde a un equipo de la secretaría de la escuela | **Reportado** (el log solo muestra IP; no hay inventario IP→equipo) | Reporte, línea 9 |
| Fuera de horario laboral | **Verificado** (22:41–00:41) | log |
| Cuenta de docente jubilado nunca dada de baja | **Verificado** (el documento de seguridad confirma que no hay procedimiento de baja) | `documento-seguridad-extracto.md:4.4`; `activos-y-datos.md:31` |
| Cuenta bloqueada el 12/10 11:20 | **Verificado** | `sra-auditoria-notas.log:8` |
| Acta firmada con 08 vs. sistema con 14 | **Reportado** (no hay copia del acta en el contexto) | Reporte, línea 9 |
| Hubo venta de notas o favores | **Supuesto** (sospecha de la reportante) | Reporte, línea 11 |
| Cambios en otras escuelas | **Desconocido**: el log del contexto solo cubre esta cuenta | Reporte, línea 11 |
| Consulta/extracción de datos de otros estudiantes | **Desconocido**: "solo se auditan modificaciones" | `sra-auditoria-notas.log:7` |
| El jefe de secretaría "no sabe nada" | **Reportado** (dato a investigar, no concluyente) | Reporte, línea 11 |

Contradicciones: ninguna con el contexto. El log respalda el reporte.

### 3. Clasificación
- **¿Evento o incidente?** Incidente: se vulneró el control de acceso y se alteró información.
- **¿Datos personales?** Sí: notas, identificación y situación académica de estudiantes (banco "Estudiantes y egresados", S-01; ~28 000 activos y 61 000 históricos; ~900 activos son menores) — `activos-y-datos.md:9,22`.
- **Tipo (CID):** Integridad (confirmada). Confidencialidad: **no descartada** (sin logs de lectura). Disponibilidad: sin afectación conocida.
- **Categorías (taxonomía):** ALT (alteración de datos) + INT (uso de cuenta no autorizada) + INS (posible uso indebido interno).
- **Definición art. III num. 16:** "alteración ilícita de los datos personales" → **brecha de datos personales**.
- **Prioridad:** **P2 Alta** (brecha confirmada con datos personales, reloj de 48 h corriendo).
- **Rol de la UNSA:** responsable del banco de datos (no es encargado) → la obligación de notificar es suya (art. 34).
- **Entorno digital:** sí (SRA) → aplica el art. 34.5 (CNSD).

### 4. Alcance conocido y desconocido
- Afectados confirmados: **23 titulares** (estudiantes de una escuela), más las notas ya alteradas en el SRA.
- Alcance potencial: la cuenta pudo consultar o modificar otros registros. Los logs solo auditan modificaciones y se conservan 60 días (`activos-y-datos.md:33`).
- Los registros del 06–07/10 caducan hacia el **2026-12-05** [VERIFICAR el cálculo con OTI]: preservarlos ya.

### 5. Acciones inmediatas (mismo día)
1. Conservar copia íntegra del log de auditoría del SRA y registrar hash (ISO/IEC 27037).
2. Aislar y preservar el equipo asociado a 10.20.5.33 sin apagarlo ni reinstalarlo hasta decidir con OTI.
3. Revisar en el SRA todas las modificaciones de los últimos 60 días en todas las escuelas, y todas las cuentas inactivas y compartidas.
4. Reunir las actas firmadas (S-02) de los cursos afectados.
5. Decidir la notificación a la ANPD antes de la hora límite (ver `02-evaluacion-severidad.md`).

### 6. Pendientes críticos
- Fecha/hora del reclamo del estudiante y de la revisión del log (define la hora de toma de conocimiento).
- Quién tuvo acceso físico al equipo y las credenciales de la cuenta.
- Qué otros datos se pudieron consultar con esa cuenta (perfil de permisos).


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

- cumplimiento de la hora límite de 48 h calculada en la ficha
- cantidad de campos que quedan como NO INDICADO o [VERIFICAR] al momento de la revisión
- coincidencia entre la clasificación de la ficha y la decisión final del Oficial de Datos Personales

Oficial de Datos Personales

Dra. Mariela Quispe Huamaní

_________________________

(firma pendiente)
