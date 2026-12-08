# Comunicación a titulares — {{ID}}

| Campo | Valor |
|---|---|
| Organización | {{organizacion}} |
| Código | G8-INC-TIT-{{ID}} |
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

**Objetivo.** Preparar el borrador de la comunicación a las personas cuyos datos fueron afectados, en lenguaje sencillo y claro, según el art. 34.3.

**Alcance.** Aplica al incidente {{ID}} de {{organizacion}} cuando corresponde comunicar a los titulares (art. 34.3). Es un borrador: el agente no envía nada.

**Usuarios.** Oficial de Datos Personales y áreas de comunicación y atención de {{organizacion}}.

## 2. Documentos de referencia

- Ley N.° 29733, Ley de Protección de Datos Personales.
- Reglamento de la Ley N.° 29733, D.S. N.° 016-2024-JUS (art. 34.3 y 34.4).
- ISO/IEC 27001 e ISO/IEC 27002:2022 (control 5.26).
- ISO/IEC 27701 (6.13.1.5).
- ISO/IEC 27035 (fase «Responder»).
- Política de seguridad de la información de {{organizacion}}: {{nombre y versión del documento, según el contexto; NO INDICADO si no figura}}.
- Procedimiento para control de documentos y registros (formato, aprobación y registros de este documento).

## 3. Comunicación a los titulares

**Medio sugerido:** {{correo / carta / SMS / aviso en la web}} — **Fecha límite (48 h, art. 34.3):** {{fecha y hora}}
**Destinatarios:** {{categoría de titulares y número aproximado}}

---

**Asunto:** Aviso importante sobre la seguridad de sus datos personales

Estimado(a) {{nombre del titular}}:

**¿Qué pasó?**
{{Explicación en 2–3 frases sencillas, con la fecha.}}

**¿Qué datos suyos estuvieron involucrados?**
{{Lista concreta. Si no se sabe aún, decirlo.}}

**¿Qué hemos hecho?**
{{Medidas tomadas para detener el problema y proteger sus datos.}}

**¿Qué le recomendamos hacer?**
- {{Acción concreta 1}}
- {{Acción concreta 2}}
- Desconfíe de llamadas, mensajes o correos que le pidan datos o pagos mencionando este incidente.

**¿Dónde puede consultar?**
{{Oficial de Datos Personales / canal de atención — correo y teléfono}}

Lamentamos lo ocurrido. Usted puede ejercer sus derechos sobre sus datos personales y, si lo considera necesario, acudir a la Autoridad Nacional de Protección de Datos Personales.

{{Organización}}

---

### 3.1 Revisión de claridad (no se envía)
- [ ] Sin tecnicismos ni siglas sin explicar.
- [ ] Dice qué puede hacer la persona.
- [ ] No minimiza ni promete lo que no se sabe.
- [ ] Incluye un contacto real.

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

- comunicaciones enviadas dentro de las 48 h
- claridad del texto según la lista de revisión
- cantidad de consultas de titulares que no se pudieron atender con el contacto indicado

Oficial de Datos Personales

{{nombre y apellido según el contexto; NO INDICADO si no figura}}

_________________________

(firma pendiente)
