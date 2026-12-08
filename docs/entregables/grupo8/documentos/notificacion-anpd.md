# Notificación de incidente de seguridad de datos personales — INC-20261006-alteracion-notas-sra

| Campo | Valor |
|---|---|
| Organización | Universidad Nacional de San Agustín (simulado) |
| Código | G8-INC-ANPD-INC-20261006-alteracion-notas-sra |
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

**Objetivo.** Preparar el borrador de la notificación de un incidente de seguridad de datos personales a la Autoridad Nacional de Protección de Datos Personales, con el contenido mínimo del art. 34.2.

**Alcance.** Aplica al incidente INC-20261006-alteracion-notas-sra de Universidad Nacional de San Agustín (simulado) cuando la evaluación de severidad (G8-INC-SEV) concluye que hay que notificar. Es un borrador: el agente no envía nada.

**Usuarios.** Oficial de Datos Personales y titular del banco de datos / responsable del tratamiento de Universidad Nacional de San Agustín (simulado).

## 2. Documentos de referencia

- Ley N.° 29733, Ley de Protección de Datos Personales.
- Reglamento de la Ley N.° 29733, D.S. N.° 016-2024-JUS (art. 34.1 a 34.3).
- ISO/IEC 27001 e ISO/IEC 27002:2022 (control 5.26).
- ISO/IEC 27701 (6.13.1.5).
- ISO/IEC 27035 (fase «Responder»).
- Política de seguridad de la información de Universidad Nacional de San Agustín (simulado): NO INDICADO.
- Procedimiento para control de documentos y registros (formato, aprobación y registros de este documento).
- `knowledge/marco-normativo-peru.md` (contenido mínimo, art. 34.2).

## 3. Notificación a la ANPD

> **BORRADOR NO ENVIADO.** ESCENARIO SIMULADO. Debe revisarlo y enviarlo el Oficial de Datos Personales **antes del 2026-10-14 11:20 (-05:00)**.
> Canal: formulario de reporte de incidentes `https://reporte.cnsd.gob.pe/home/minjus` `[VERIFICAR vigencia del enlace]`.
> Usa los mismos datos para el CNSD (ver `03-aviso-cnsd.md`).

**Responsable del banco de datos:** Universidad Nacional de San Agustín (simulado).
**Banco de datos afectado:** Estudiantes y egresados (Sistema de Registro Académico, S-01).
**Tipo de notificación:** inicial, a completar con información adicional [VERIFICAR si el formulario permite ampliarla].

### 1. Naturaleza del incidente (art. 34.2 num. 1)
- **Descripción:** entre el 06/10/2026 22:41 y el 07/10/2026 00:41 se usó una cuenta de docente jubilado en 2024, nunca dada de baja, para modificar **23 notas** de estudiantes de la escuela profesional de Ingeniería de Sistemas en el SRA. Las acciones se hicieron fuera del horario laboral, desde un equipo de la red interna asociado a la secretaría de esa escuela.
- **Tipo:** alteración ilícita de datos personales (integridad). La confidencialidad no puede descartarse porque el SRA solo audita modificaciones.
- **Fecha de toma de conocimiento:** 12/10/2026 11:20 (bloqueo de la cuenta tras revisar la auditoría) `[VERIFICAR fecha/hora del reclamo del estudiante, que podría ser anterior]`.
- **Datos afectados:** nombres, DNI, escuela, notas y situación académica.
- **Titulares afectados:** 23 confirmados. Alcance en revisión: se verifican otras escuelas y la posible consulta de datos. El banco completo tiene ~28 000 activos y ~61 000 históricos (incluye ~900 menores activos).
- **Datos sensibles:** no identificados hasta ahora [VERIFICAR].

### 2. Punto de contacto (art. 34.2 num. 2)
Dra. Mariela Quispe Huamaní, Oficial de Datos Personales — odp@unsa.example — 054-555-0301 / 999 000 301 (datos ficticios del contexto).

### 3. Posibles consecuencias (art. 34.2 num. 3)
- Registros académicos falsos: aprobaciones indebidas, efectos en grados y títulos.
- Perjuicio para estudiantes que no participaron (cuestionamiento de su rendimiento, sanciones indebidas) y daño a la fe pública de los registros.
- Posible acceso a datos de otros estudiantes (en investigación).
- Riesgo de que los hechos se repitan con otras cuentas inactivas o compartidas.

### 4. Medidas adoptadas o propuestas (art. 34.2 num. 4)
**Adoptadas (verificado):** bloqueo de la cuenta el 12/10/2026 11:20.
**En curso / propuestas (pendientes de confirmar su ejecución):**
- Preservar logs, el equipo implicado y las actas firmadas; contrastar notas del SRA con actas y con el respaldo del 04/10.
- Revisar modificaciones de todas las escuelas y bloquear cuentas inactivas y compartidas.
- Restaurar las notas alteradas a su valor válido, con aprobación académica.
- Activar MFA, un procedimiento de baja de cuentas, ampliar la auditoría a consultas y aumentar la retención a 2 años.
- Investigación disciplinaria con Asesoría Jurídica.
- Comunicación a los titulares afectados.

### 5. Justificación (si se supera el plazo)
Solo si se envía después del 14/10 11:20: indicar los motivos y adjuntar sustento (art. 34.1). `[VERIFICAR]`

### Revisión humana antes de enviar
- [ ] Confirmar la hora de toma de conocimiento.
- [ ] Verificar la cifra (23) y si hay más titulares.
- [ ] Verificar que las medidas escritas como "adoptadas" lo estén realmente.
- [ ] Aprobación del ODP y de la Alta Dirección.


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

- notificaciones enviadas dentro de las 48 h desde la toma de conocimiento
- elementos del art. 34.2 completos en el primer envío
- cantidad de notificaciones complementarias necesarias

Oficial de Datos Personales

Dra. Mariela Quispe Huamaní

_________________________

(firma pendiente)
