# G5 · Definiciones previas (enfoque SDD): preguntas de la demo, base documental, codificación y vigencias

> Grupo 5 — **Gestión Documental (con Alcance/Scope) + Terceros y DPA** · Issue #9 · Datos UNSA sintéticos.
> Este documento se escribió **antes** de poblar la BD (decisión 2 del Ing. Zárate): primero las preguntas, luego los
> datos que las hacen respondibles. Las respuestas verificadas están en [`preguntas_demo.md`](preguntas_demo.md). Todo lo que aquí se define está implementado en
> `database/seeds/g5/datos_unsa.py` (fuente única de datos) y en `pims-gestion-documental/scripts/documental.py`.

## 1. Preguntas de la demo

Cada pregunta indica **qué la hace imposible para un LLM genérico** (depende de nuestra BD) y **qué consulta ejecuta el agente**.

### Demo 1 — Consulta compleja sobre la BD UNSA (evolución, sedes, responsables)

| # | Pregunta (lenguaje natural) | Acción del agente | Por qué necesita nuestro PostgreSQL |
|---|---|---|---|
| 1.1 | **«¿Qué cambió en el Alcance del PIMS entre la versión 2.00 (2022) y la 3.10 (2026)?»** | `comparar` sobre `LIN.PS4-001` | El texto de cada versión está por secciones en `g5_documentversion_section`; el agente hace el *diff* sección por sección y lo cruza con el control de cambios (`core_documentversion.change_summary`) y la resolución que aprobó cada versión. |
| 1.2 | «¿Qué documentos y contratos DPA están vencidos o por vencer en la **filial Camaná**?» | `vigencias` con `sede=Camaná` | La vigencia no existe en Gestitel: se calcula con `g5_document_control.fecha_proxima_revision` (regla §4) y `core_dpacontract.end_date − notice_days`. Lo institucional se incluye en cada sede. |
| 1.3 | «¿Cómo evolucionó el cumplimiento de los proveedores entre 2024 y 2026?» | consulta en `core_dpaassessment` (pestañas del agente 7) | Puntaje medio 2024 → 2026 (67,1 → 75,5 → 84,5) calculado con la fórmula de `criterios_semaforo.md`; se explica por la DIR.PS1-001 v2.00 (2025), que exigió cláusulas DPA mínimas. |
| 1.4 | «¿Qué requisitos de ISO/IEC 27701:2025 no tienen un documento **vigente** que los evidencie?» | `cobertura` | Cruza `g5_document_control.referencias_iso` con la situación de cada documento. |
| 1.5 | «Muéstrame la lista maestra con su resolución de aprobación y la última modificación» | `lista_maestra` | Columnas del Anexo II de la Directiva 008-2026 armadas desde el historial de versiones. |

### Demo 2 — Acción operativa (tool calling): responsables por estado y citaciones diferenciadas

**«Prepara las citaciones de mañana para los responsables de documentos y contratos según cómo van.»**
→ herramienta `citaciones` (el modelo la elige; en modo `mock` la elige un enrutador por palabras clave y la respuesta lo dice).

| Estado del responsable | Regla (sobre sus documentos y contratos DPA) | Acción y horario |
|---|---|---|
| **No hizo nada** | Tiene algo **vencido** y **no** inició la revisión (no hay versión en estado R) ni la renovación (no hay contrato B del mismo tercero) | Citación **presencial 08:00**, copia al DPO y al jefe inmediato, plazo **5 días hábiles** |
| **A medias** | Tiene una revisión/renovación **iniciada pero no aprobada** sobre algo vencido o por vencer | Recordatorio **10:00**, plazo **15 días** |
| **Por vencer** | Nada vencido; algo vence en **≤ 60 días** sin revisión iniciada | Aviso preventivo **15:00** (plazo = fecha de vencimiento) |
| **Cumplió** | Todo lo suyo está al día | Reconocimiento **17:00** |

Los turnos son secuenciales (20/15/10/10 min) para que ningún bloque se cruce. Con `generar: true` el agente escribe un
oficio Markdown por responsable en `datos/citaciones/<fecha>/` y un `resumen.json`. **No envía correos**: el DPO revisa y firma.
Resultado con los datos al 08/12/2026 (citación el 09/12/2026): 5 presenciales (OTI, RR.HH., Archivo Central, filial Camaná,
Secretaría General), 5 recordatorios (UTDAU, filial El Pedregal, Gobierno Digital, Oficial de Seguridad, Bienestar),
2 avisos (Servicios Generales, Admisión) y 7 reconocimientos.

## 2. Base documental: qué documentos y registros maneja el agente

Detalle con ubicación en BD y plantilla: [`base_documental.md`](base_documental.md). Resumen:

- **Documentos (35 en BD, 59 versiones 2016–2026)**: Alcance del PIMS, Política de protección de datos, directivas
  (ARCO, incidentes, control de la información documentada, contratación de encargados, IA), reglamentos, planes,
  protocolos e instructivos por sede, y sus formatos. 16 se basan en **documentos reales** de la UNSA
  (`fuente_real`, PDFs en `documentos-proyecto/unsa-documentos/`); el resto es sintético y lo dice (`es_sintetico`).
- **Registros**: lista maestra (Anexo II), control de cambios, registro de terceros y contratos DPA, registro de
  evaluaciones y aprobaciones DPO→Legal, registro de citaciones.

¿Por qué esta selección? ISO/IEC 27701:2025 **§7.5** exige controlar la información documentada que el propio
sistema define (§4.3 Alcance, §5.2 Política, §6 planificación) y la que piden los controles del Anexo A que aplican
a la UNSA como responsable (A.1), encargada (A.2) y en seguridad (A.3). Cada documento lleva en `referencias_iso`
la cláusula o control que evidencia, y la acción `cobertura` lo verifica.

## 3. Codificación (Directiva N.° 008-2026-UM-OPPM/UNSA, código DIR.PE2-001, §8.2.3)

`TIPO.P<proceso>-NNN` — por ejemplo **`LIN.PS4-001`** = Lineamiento del proceso S4 (Gestión de TI), correlativo 001.

| Parte | Valores |
|---|---|
| TIPO | DIR Directiva · GT Guía técnica · INS Instructivo · LIN Lineamiento · MN Manual · PT Protocolo · RG Reglamento (Directiva 008) + **POL** Política, **PLN** Plan (tipos de gestión que usa el PIMS) |
| P<proceso> | Mapa de Procesos (RCU N.° 0103-2026): E1–E6 estratégicos, M1–M4 misionales, S1–S6 de soporte (p. ej. S5 Atención al Ciudadano y Gestión Documental) |
| NNN | Correlativo por tipo y proceso |
| Formatos | Código del documento que los aprueba + `-F01`, `-F02` (p. ej. `DIR.PS5-002-F01` Lista maestra) |
| Versión | `numeric(5,2)` de Gestitel: **x.00** cambio mayor aprobado por resolución, **x.10** ajuste |

La categoría de Gestitel (`core_document.category`) usa el catálogo `DOCUMENT_CATEGORY` que **ya trae** el script del
profesor (PO Política, PR Procedimiento, IN Instructivo, FO Formato, RE Registro); el tipo fino de la Directiva 008 va
en `g5_document_control.tipo_normativo`. Así no se toca el catálogo común.

## 4. Periodos de revisión y vigencia

| Qué | Periodo | Fuente |
|---|---|---|
| Documentos normativos (DIR, RG, LIN, MN, PT, GT, INS) | **≤ 24 meses** desde la última aprobación | Directiva 008-2026 §7.6 |
| Política y Alcance del PIMS | **12 meses** | Plantillas del curso («al menos una vez al año») y ISO/IEC 27701:2025 §9.3 (revisión por la dirección) |
| Planes (PEI, POI, PATA) | Lo fija el propio plan (`fecha_proxima_revision` explícita o 12 meses) | Periodo del plan |
| Formatos (`-F01`) | Igual que su documento padre | Se aprueban con él |
| Contratos DPA | `end_date − notice_days` (preaviso) | Contrato |
| Reevaluación de un tercero | Al renovar y **al menos cada 3 años** (anual si el riesgo PII es Alto) | Referencia de 3 años del docente para auditorías; el ciclo de auditoría en sí es de G4 |
| Ventana «por vencer» | **60 días** | Igual a `v_dpa_vencimientos` del Agente 7 |

Gestitel no tiene fecha de vencimiento en `core_document` (ver `documentos-proyecto/bd/LEEME.md`), por eso G5 agrega
`demo.g5_document_control` (1:1 con `core_document`) sin modificar las tablas comunes. La **situación** (vencido / por
vencer / al día) no se guarda: se calcula en la vista `v_g5_vigencia_documentos` con `current_date`, igual que Gestitel
deriva el estado de los consentimientos.

## 5. Alcance de los datos sintéticos

- **Periodo**: documentos 2016–2026 (los reales tienen su fecha real); terceros, contratos y evaluaciones **2022–2026**,
  con evaluaciones 2024, 2025 y 2026 para mostrar evolución.
- **Sedes**: etiquetas comunes del Grupo B (`Central`, `Camaná`, `Mollendo`, `El Pedregal`, como G2, G4 y G6);
  `Institucional` = aplica en todas. El agente acepta alias (`CAMANA`, `CAM`, `Majes` → El Pedregal).
- **Personas**: 21 responsables identificados **solo por su cargo** (sin nombres de personas): usuario `g5.<clave>`,
  inactivo y sin contraseña utilizable; correos `@unsa.example` (dominio reservado, no llega a nadie). Se cargan con
  `g5_00_usuarios_provisional.sql` hasta que exista el seed común (#5).
- **Fechas fijas**: ningún seed usa `now()`; la situación se calcula con `current_date` en las vistas.
- **Terceros**: 21 empresas ficticias (RUC de prueba `206000000xx`) y 5 entidades públicas reales con las que la UNSA
  tiene convenios (RENIEC, SUNEDU, EsSalud, Banco de la Nación, MINEDU).
- **Reproducible**: `python database/seeds/g5/generar_seeds.py` regenera los tres `.sql`; la matriz de 26 controles sale
  de una semilla fija y el puntaje con la fórmula real del Agente 7.
