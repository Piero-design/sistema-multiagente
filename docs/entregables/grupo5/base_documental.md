# G5 · Base documental del agente (issue #6)

> Con qué **documentos** y **registros** trabaja el agente de Gestión Documental y Terceros (DPA), dónde está cada uno
> en PostgreSQL y qué plantilla del entregable le corresponde. Un ejemplar lleno por tipo; el volumen está en la BD.
> Plantillas base: formularios del Ing. (ISO 27001:2013, estilo Advisera) adaptados a **ISO/IEC 27701:2025** y al
> formato de la **Directiva N.° 008-2026-UM-OPPM/UNSA** (DIR.PE2-001).

## A. Documentos (información documentada que se mantiene)

| Código | Documento | Requisito ISO/IEC 27701:2025 | Revisión | En la BD | Plantilla / ejemplar |
|---|---|---|---|---|---|
| LIN.PS4-001 | Alcance del PIMS (v1.00 2019 → v3.10 2026) | 4.3 | 12 meses | `core_document` + 4 versiones con texto por sección | `documentos/LIN.PS4-001_Alcance_PIMS_v3.10.docx` (lleno) · `plantillas/Plantilla_Alcance_PIMS.docx` |
| DIR.PS5-002 | Procedimiento de control de la información documentada | 7.5.2, 7.5.3 | 24 meses | 2 versiones | `documentos/DIR.PS5-002_Control_Informacion_Documentada_v2.00.docx` · `plantillas/Plantilla_Procedimiento_Control_Documentos.docx` |
| DIR.PS1-001-F01 | Modelo de cláusulas de encargo de tratamiento (DPA) | A.1.2.7, A.2.5.7-9, A.3.10 | con DIR.PS1-001 | 1 versión | `documentos/DIR.PS1-001-F01_Modelo_Clausulas_DPA_v1.00.docx` |
| POL.PS4-001 | Política de protección de datos personales | 5.2 | 12 meses | 3 versiones con texto | (en BD; la redacta el grupo de Política/Alcance si se reasigna) |
| DIR.PS4-002 / -F01 | Directiva ARCO y formulario | A.1.3.9 | 24 meses | 2 + 1 versiones | (BD; el flujo ARCO es de G3) |
| DIR.PS4-003 | Directiva de incidentes y brechas (v2.00 en revisión) | A.3.11, A.3.12 | 24 meses | 2 versiones (una R) | (BD; incidentes son de G8) |
| 29 más | Reglamentos, planes, protocolos e instructivos de sede central y filiales | ver `referencias_iso` | según tipo | `v_g5_vigencia_documentos` | lista maestra |

## B. Registros (evidencia; cabecera + 3-4 filas en `registros/`, el resto en PostgreSQL)

| Registro | Contenido | En la BD | Archivo |
|---|---|---|---|
| R-01 Lista maestra de documentos (DIR.PS5-002-F01) | Columnas del Anexo II de la Directiva 008 + proceso, sede, clasificación, próxima revisión, responsable | `v_g5_vigencia_documentos`, `v_g5_versiones` · acción `lista_maestra` | `registros/R01_Lista_maestra.xlsx` |
| R-02 Control de cambios | Sección / descripción / versión / fecha / responsable (hoja de control de cambios de la Directiva 008) | `core_documentversion.change_summary` + `g5_documentversion_detail` | `registros/R02_Control_de_cambios.xlsx` |
| R-03 Registro de terceros y contratos DPA | Tercero, servicio, rol PIMS, riesgo PII, transferencia internacional, vigencia, responsable | `core_thirdparty`, `core_dpacontract`, `g5_contract_control` | `registros/R03_Terceros_contratos_DPA.xlsx` |
| R-04 Evaluaciones y aprobaciones DPA | Puntaje, banda, dictamen, decisión DPO → Legal | `core_dpaassessment`, `core_dpaapproval` | `registros/R04_Evaluaciones_aprobaciones_DPA.xlsx` |
| R-05 Registro de citaciones | Responsable, estado, pendientes, fecha/hora, plazo | se **calcula** (acción `citaciones`); oficios en `datos/citaciones/` | `registros/R05_Citaciones.xlsx` |

## C. Tablas que agrega G5 (prefijo `g5_`, sin tocar las comunes)

| Tabla / vista | Para qué |
|---|---|
| `g5_document_control` | Lo que `core_document` no tiene: tipo (Directiva 008), proceso, unidad, sede, responsable (usuario), clasificación, resolución, periodo y **fecha de próxima revisión**, documento padre, cláusulas ISO, fuente real |
| `g5_documentversion_detail` | Estado de cada versión (A aprobada / R en revisión), resolución y aprobador |
| `g5_documentversion_section` | Texto por secciones de cada versión (para comparar) |
| `g5_contract_control` | Responsable, sede y proceso de cada contrato DPA (en la extensión del Agente 7) |
| `g5_mapa_sistema_tercero` | Qué tercero opera cada sistema que nombra el G3 (`crm-demo`, `payunsa`, …) |
| `g5_handoff_recibido` | Sobres `notificar_destinatarios` recibidos del G3: hash verificado, terceros afectados, borrador y decisión humana |
| `v_g5_vigencia_documentos`, `v_g5_vigencia_contratos`, `v_g5_versiones` | Situación calculada con `current_date` (vencido / por vencer / al día) |

Las tablas documentales y del receptor están en `database/migrations/007_g5_gestion_documental.sql`; los permisos, en
`database/roles/05_g5_documental.sql` (los demás agentes leen las tablas `g5_`; solo `agente7` escribe, y únicamente
en sus tablas y en `g5_handoff_recibido`). Terceros, contratos, evaluaciones, controles y aprobaciones usan la
**extensión propia del Agente 7** (`agents/Agente_terceros_dpa-Grupo5/bd/agente7_terceros_dpa.sql`), activa por defecto
(`G5_BD_EXTENSION=true`).
