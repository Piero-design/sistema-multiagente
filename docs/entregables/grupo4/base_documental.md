# G4 · Base documental del agente Audits + Actions

Datos **sintéticos** de la UNSA (sede central, Camaná, Mollendo y El Pedregal) para 2024–2026. Los ejemplares se generan desde el PostgreSQL compartido del Grupo B con [`generar_entregables.py`](generar_entregables.py), así que coinciden con lo que consulta el agente.

Formato: el de las plantillas del docente (portada, control del documento, historial de modificaciones, secciones numeradas y validez), adaptado a ISO/IEC 27701:2025 e ISO 19011:2018. Antes de subirlos, péguenlos en las plantillas en blanco originales del ingeniero si les exige su maquetación exacta.

## Documentos con los que trabaja el agente (1 ejemplar lleno por tipo)

| Código | Documento | Norma | Ejemplar | Dónde vive en la BD |
|---|---|---|---|---|
| G4-DOC-01 | Programa de auditoría interna del PIMS | ISO 19011 5.2–5.7 · 27701:2025 9.2 | [PAI-PIMS-2026](documentos/G4-DOC-01_Programa_auditoria_2026.docx) | `demo.g4_audit_program` (2024, 2025, 2026) |
| G4-DOC-02 | Plan de auditoría con lista de verificación | ISO 19011 6.3.2 | [AUD-2026-CAM-01](documentos/G4-DOC-02_Plan_auditoria_AUD-2026-CAM-01.docx) | `demo.core_audit` + `demo.core_auditchecklistitem` (14 planes) |
| G4-DOC-03 | Informe de auditoría | ISO 19011 6.4.7, 6.4.8 y 6.5 | [AUD-2026-CAM-01](documentos/G4-DOC-03_Informe_auditoria_AUD-2026-CAM-01.docx) | `demo.core_auditfinding` + `demo.g4_finding_context` |
| G4-DOC-04 | Informe de seguimiento de acciones correctivas | ISO 19011 6.7 · 27701:2025 10.2 | [Septiembre 2026](documentos/G4-DOC-04_Informe_seguimiento_acciones.docx) | `demo.core_auditactionplan` + `demo.g4_action_history` |
| G4-DOC-05 | Citación de seguimiento | ISO 19011 6.7 | [Escalada · R06](documentos/G4-DOC-05_Citacion_escalada_R06.docx) | `demo.g4_notice` |

## Registros (cabecera + 3 filas; el volumen completo está en PostgreSQL)

Todos están en [G4_Registros_muestra.xlsx](registros/G4_Registros_muestra.xlsx), una hoja por registro.

| Código | Registro | Filas en la BD | Tabla |
|---|---|---|---|
| G4-REG-01 | Registro de auditorías | 14 | `demo.core_audit` + `g4_audit_context` |
| G4-REG-02 | Lista de verificación de auditoría | 41 | `demo.core_auditchecklistitem` |
| G4-REG-03 | Registro de no conformidades | 41 (15 mayores) | `demo.core_auditfinding` + `g4_finding_context` |
| G4-REG-04 | Registro de acciones correctivas y seguimiento | 46 | `demo.core_auditactionplan` + `g4_action_context` |
| G4-REG-05 | Historial de avance de acciones | 61 | `demo.g4_action_history` |
| G4-REG-06 | Registro de citaciones | según las demos | `demo.g4_notice` |

Tablas de apoyo: `demo.g4_responsible` (12 responsables ficticios con jefatura) y `demo.g4_audit_program` (3 programas).

## Numeración normativa

- Auditorías 2024 y 2025: **ISO/IEC 27701:2019** (por ejemplo A.7.2.4 consentimiento, A.7.3.9 solicitudes, 5.5.5 información documentada). La edición 2025 se publicó en octubre de 2025.
- Auditorías 2026: **ISO/IEC 27701:2025** (A.1.2.5, A.1.3.10, 7.5.3, 10.2…).
- Ciclo de auditoría: **ISO 19011:2018** (5.4 programa, 6.3.2 plan, 6.4.7 hallazgos, 6.5 informe, 6.7 seguimiento).
- Equivalencias en [`iso19011_y_equivalencias.md`](../../../agents/Agente_evidencia_auditoria-Grupo4/auditoria-evidencias-pims/references/iso19011_y_equivalencias.md). Los resúmenes son de redacción propia: verifiquen la numeración con su copia oficial de las normas antes de la entrega.

## Regenerar

```sh
python3 database/seeds/generar_g4_seed.py > database/seeds/g4_audits_actions.sql   # semilla
G4_DB_HOST=... G4_DB_PASSWORD=... python3 docs/entregables/grupo4/generar_entregables.py   # documentos y registros
```
