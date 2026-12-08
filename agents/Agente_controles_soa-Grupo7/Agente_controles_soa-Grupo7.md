# Agente G7: Indicadores / Dashboard del PIMS + Brecha y SoA (Grupo 7)

**Responsabilidad:** medir el desempeño del PIMS (módulo **Indicators**), calcular la brecha normativa frente a
ISO/IEC 27701:2025 (cláusulas 4 a 10 y Anexo A) y mantener la Declaración de Aplicabilidad (SoA).

Lee del PostgreSQL compartido (esquema `demo`) los KPIs y sus metas (`core_dashboardtarget`), los cierres mensuales
2024-2026 (`core_dashboardsnapshot`), los requisitos (`core_gaprequirement`) y la madurez de los 142 controles
(`core_gapannexaassessment`). Responde preguntas comparativas (por año, sede y cláusula) y prepara borradores de
correo diferenciados para los responsables con KPIs fuera de meta: citación si no avanzaron, recordatorio si van a
medias y reconocimiento si están al día.

## Skills
- `indicadores-pims/`: dashboard de KPIs, series 2024-2026, comparativa por sede y alertas a responsables
- `generar-soa/`: aplicabilidad por rol de los 142 controles y documento SoA oficial
- `verificar-controles/`: estado probatorio de un control según las evidencias

Detalle técnico, API y carga de datos: [README.md](README.md).
