# G4 · Auditorías y seguimiento de acciones correctivas

Muestras sintéticas para la UNSA. El caso conductor es **G4-SYN-2026-01**, auditoría interna de la sede Central, del 1 al 15 de marzo de 2026. La semilla conserva dos acciones por hallazgo. Las referencias de posición dentro de cada expediente permiten encontrar las filas aunque PostgreSQL les asigne identificadores diferentes en cada instalación.

## Documentos de la muestra

- [Programa de auditoría](documentos/programa.md) — establece la cobertura anual de las cuatro sedes y los criterios.
- [Plan de auditoría](documentos/plan.md) — concreta el alcance, la muestra y las actividades de Central.
- [Informe de auditoría](documentos/informe.md) — vincula criterio, evidencia, hallazgo y seguimiento.
- [Citación de seguimiento](documentos/citacion.md) — ejemplifica el borrador que se obtiene al filtrar una acción sin avance.

## Registros

[Registros de muestra](registros/muestras.md) contiene tres filas por registro: auditorías, hallazgos, acciones y citaciones. El historial de avance registra porcentaje, sustento, autor y fecha. Se incluye también una muestra de tres movimientos. La carga completa está en la [semilla PostgreSQL](../../../database/seeds/g4_audits_actions.sql).

Los ejemplos se prepararon con los campos del esquema Gestitel y los formatos de G4. Falta cotejar su maquetación con los originales en blanco del docente. Para reproducir las dos demostraciones, consulta la [guía técnica y del video](guia.md).
