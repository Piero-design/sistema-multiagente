# Comunicación a titulares — INC-20261006-alteracion-notas-sra

| Campo | Valor |
|---|---|
| Organización | Universidad Nacional de San Agustín (simulado) |
| Código | G8-INC-TIT-INC-20261006-alteracion-notas-sra |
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

**Objetivo.** Preparar el borrador de la comunicación a las personas cuyos datos fueron afectados, en lenguaje sencillo y claro, según el art. 34.3.

**Alcance.** Aplica al incidente INC-20261006-alteracion-notas-sra de Universidad Nacional de San Agustín (simulado) cuando corresponde comunicar a los titulares (art. 34.3). Es un borrador: el agente no envía nada.

**Usuarios.** Oficial de Datos Personales y áreas de comunicación y atención de Universidad Nacional de San Agustín (simulado).

## 2. Documentos de referencia

- Ley N.° 29733, Ley de Protección de Datos Personales.
- Reglamento de la Ley N.° 29733, D.S. N.° 016-2024-JUS (art. 34.3 y 34.4).
- ISO/IEC 27001 e ISO/IEC 27002:2022 (control 5.26).
- ISO/IEC 27701 (6.13.1.5).
- ISO/IEC 27035 (fase «Responder»).
- Política de seguridad de la información de Universidad Nacional de San Agustín (simulado): NO INDICADO.
- Procedimiento para control de documentos y registros (formato, aprobación y registros de este documento).

## 3. Comunicación a los titulares

> **BORRADOR NO ENVIADO.** ESCENARIO SIMULADO. Requiere decisión previa de la ODP, Asesoría Jurídica y la autoridad académica (ver cautela abajo). Plazo orientativo: 48 h, sin dilación indebida.
> **Destinatarios:** los 23 estudiantes cuyas notas fueron modificadas, una vez confirmada la lista con las actas. Envío individual por correo institucional (no por lista conjunta, para no revelar a otros afectados).

**Cautela de envío:** el mensaje no debe presumir culpabilidad del estudiante ni de terceros. Asesoría Jurídica debe validar el texto y el momento. `[VERIFICAR]` cómo se compatibiliza con la investigación y con el plazo de 48 h.

---

**Asunto:** Aviso importante sobre su registro de notas en el Sistema de Registro Académico

Estimado(a) estudiante:

La Universidad Nacional de San Agustín detectó que, entre el 6 y el 7 de octubre de 2026, una cuenta del Sistema de Registro Académico fue usada sin autorización para modificar notas de estudiantes de su escuela profesional. **Su registro está entre los revisados** y una o más notas suyas pudieron ser modificadas.

**Qué datos están involucrados:** sus notas y datos académicos del registro (nombres, DNI, curso, escuela). Hasta ahora no hay constancia de que se hayan divulgado sus datos fuera de la universidad.

**Qué puede significar para usted:** sus notas oficiales podrían diferir de las que consten en actas firmadas. Estamos verificando cada caso con las actas, y su situación académica **se corregirá según el registro válido**.

**Qué hemos hecho:** bloqueamos la cuenta usada, preservamos los registros del sistema y comenzamos la verificación nota por nota y la revisión de otras cuentas. El incidente se reportó a la autoridad de protección de datos personales `[VERIFICAR: confirmar solo si ya se envió]`.

**Qué le pedimos:**
- Revise sus notas en el portal y compárelas con sus actas o constancias. Si encuentra diferencias, contáctenos.
- Conserve cualquier comunicación relacionada con su registro académico.
- Si recibe pedidos de dinero o favores relacionados con notas, repórtelos.

**Contacto:** Oficial de Datos Personales, Dra. Mariela Quispe Huamaní — odp@unsa.example — 054-555-0301.
Puede ejercer sus derechos sobre sus datos personales (acceso, rectificación, etc.) mediante ese contacto.

Atentamente,
Universidad Nacional de San Agustín (simulado)

---
Revisión humana: [ ] lista de 23 confirmada con actas · [ ] texto validado por Asesoría Jurídica · [ ] fecha de envío definida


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

- comunicaciones enviadas dentro de las 48 h
- claridad del texto según la lista de revisión
- cantidad de consultas de titulares que no se pudieron atender con el contacto indicado

Oficial de Datos Personales

Dra. Mariela Quispe Huamaní

_________________________

(firma pendiente)
