# Preguntas de la demo · Agente 3 (DSAR + Consentimientos)

Las dos demos obligatorias. Las cifras son las reales de la base cargada (datos sintéticos 2024-2026) con fecha de
referencia **2026-12-06**; las de «casos abiertos» cambian con la fecha del día. Los datos son los del seed
`database/seeds/g3_01_arco_consentimientos.sql` y los plazos se cuentan en días hábiles sin los feriados nacionales
del perfil `PE-LEY29733` (verificado con PostgreSQL el 2026-12-08: las cifras no cambian al descontar feriados).
Cómo ejecutarlas: página del agente (`/agentes/dsar`) → acción indicada, o Gestión DPO → Recordatorios.

## Demo 1 · Consulta compleja que solo se responde leyendo la base de la UNSA

| # | Pregunta | Herramienta y parámetros | Respuesta real |
|---|---|---|---|
| 1 | ¿Cuántas solicitudes de **cancelación** de 2025 vencieron su plazo, y en qué sedes? | `dsar_hist_solicitudes` · desde 2025-01-01, hasta 2025-12-31, derecho Cancelación | 12 solicitudes; **2 fuera de plazo** (Camaná 1, Mollendo 1); cumplimiento 83,3 % |
| 2 | ¿Qué **finalidades** acumulan más revocaciones de consentimiento en 2026? | `dsar_hist_consentimientos` · desde 2026-01-01, hasta 2026-12-31 → `revocaciones_en_periodo` | 11 revocaciones: Empleabilidad 3, Imagen 2, Mejora del servicio 2, Comunicaciones 2, Marketing 1, Salud 1; 8 son de Arequipa |
| 3 | ¿Cómo cumple la universidad los plazos, por sede, en todo 2024-2026? | `dsar_hist_solicitudes` · sin filtros | 190 solicitudes (48 / 70 / 72 por año); **84,3 %** atendidas en plazo; 10,3 días hábiles de respuesta promedio; fuera de plazo: Arequipa 8, Mollendo 8, Camaná 8, El Pedregal 4 |
| 4 | ¿Cuántas solicitudes **siguen abiertas y ya vencidas**, y dónde? | `dsar_hist_solicitudes` · sin filtros → `abiertas_vencidas` | 5 vencidas: Arequipa 3, Mollendo 2 |
| 5 | En la sede Camaná, ¿qué porcentaje de consentimientos se revocó? | `dsar_hist_consentimientos` · sede Camaná | 19 consentimientos (13 vigentes, 4 expirados, 2 revocados): **10,5 %** |

**Por qué un asistente genérico no puede:** las cifras salen de leer 190 solicitudes y 120 consentimientos en PostgreSQL
y calcular plazos en días hábiles. El agente solo devuelve agregados; nunca nombres ni correos de titulares.

## Demo 2 · Acción operativa automática (tool calling)

**Orden al agente:** «Avisa a los responsables según cómo van sus solicitudes de derechos».

1. `dsar_alertas_plazos` lee PostgreSQL y **filtra a los responsables por estatus** (atrasados / a medias / al día):
   - **Atrasado:** tiene al menos un caso con el plazo vencido.
   - **A medias:** no tiene vencidos, pero sí casos que vencen en 5 días hábiles o menos.
   - **Al día:** todos sus casos tienen margen.

   12 casos abiertos (5 vencidos, 3 por vencer, 4 con margen) → **3 responsables atrasados, 2 a medias, 2 al día**.
   Con el parámetro `estatus` (`atrasado`, `a_medias`, `al_dia`) la herramienta devuelve solo esos responsables.

   | Responsable | Estatus | Casos vencidos | Por vencer | Con margen |
   |---|---|---|---|---|
   | Oficial de Datos - Sede Central | Atrasado | 2 | 1 | 0 |
   | Responsable Sede Mollendo | Atrasado | 2 | 0 | 1 |
   | Soporte TI | Atrasado | 1 | 0 | 0 |
   | Responsable Sede Camaná | A medias | 0 | 1 | 1 |
   | Mesa de Partes | A medias | 0 | 1 | 0 |
   | Responsable Sede El Pedregal | Al día | 0 | 0 | 1 |
   | Asesoría Legal | Al día | 0 | 0 | 1 |

2. `dsar_preparar_recordatorios` redacta **correos diferenciados**: «URGENTE» con escalación al DPO para casos vencidos,
   aviso preventivo para los que están por vencer y seguimiento informativo para los que tienen margen. Un correo por
   responsable y situación; con `estatus` se prepara solo para un grupo (por ejemplo, `estatus=atrasado` → 3 responsables).
3. Gestión DPO → **Recordatorios**: la persona revisa, edita el destinatario, **aprueba** y **envía**.
4. Garantías: el agente nunca envía solo; el envío real está desactivado por defecto y solo llega a la lista blanca;
   los correos contienen códigos de caso, derecho, sede y fecha, nunca datos del titular.

**Para repetir la demo:** descarta los borradores de la bandeja y vuelve a pulsar «Preparar borradores».
