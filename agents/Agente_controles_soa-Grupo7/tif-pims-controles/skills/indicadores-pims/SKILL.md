---
name: indicadores-pims
version: 1.0.0
author: Escuela Profesional de Ingeniería de Sistemas - UNSA (Grupo 7)
category: auditoria-sistemas-pims
standard: ISO/IEC 27701:2025 cláusula 9.1 (seguimiento, medición, análisis y evaluación); ISO/IEC 27001:2022
description: >
  Módulo Indicators del PIMS de la UNSA. Lee del PostgreSQL compartido (esquema demo) los KPIs, sus metas y los
  cierres mensuales 2024-2026. Responde preguntas comparativas (por año, sede, cláusula y grupo del Anexo A),
  calcula la brecha normativa y prepara borradores de correo diferenciados para los responsables según su avance.
tools:
  - fuente_indicadores_sql (solo lectura, respaldo JSON)
  - semaforo_kpi
  - detector_intencion
  - redactor_alertas_eml
---

# SKILL-03: Indicadores / Dashboard del PIMS y alertas a responsables

## 1. Ficha
- **Identificador:** `SKILL-PIMS-CONTROLES-003`
- **Requisito normativo:** ISO/IEC 27701:2025, cláusula 9.1 (la organización determina qué medir, cómo, cuándo y
  quién analiza los resultados); cláusula 9.3 (entradas para la revisión por la dirección); cláusula 10.2 (acción correctiva).
- **Alcance:** sede central (Arequipa) y filiales de Camaná, Mollendo y El Pedregal, de enero de 2024 a noviembre de 2026.
- **Datos:** sintéticos. Los responsables se identifican solo por cargo (catálogo común del G5) y los correos (`@unsa.example`, dominio reservado) son ficticios.

## 2. Activación
- Orquestador: `POST /api/controles/ejecutar` con `operacion` ∈ {`dashboard`, `serie_kpi`, `sedes`, `brecha`,
  `vencidos`, `preguntar_indicadores`, `preparar_alertas`}.
- Pantalla web: pestañas "Dashboard de Indicadores" y "Brecha normativa y alertas" (`/api/indicadores/*`).
- **No se activa** para generar la SoA (`generar-soa`) ni para verificar un control puntual (`verificar-controles`).

## 3. Entrada

```json
{ "operacion": "preguntar_indicadores", "pregunta": "¿Qué sede está más rezagada?" }
{ "operacion": "serie_kpi", "kpi": "clause_9_compliance" }
{ "operacion": "preparar_alertas", "guardar": true, "solo": ["sin_avance"] }
```

## 4. Procedimiento

```
[Paso 1: Cargar datos (caché de 60 s)]
  ├── SELECT de solo lectura sobre demo.core_dashboardtarget, core_dashboardsnapshot,
  │   core_gaprequirement y core_gapannexaassessment ⋈ core_annexacontrol.
  └── Si una tabla no responde o el seed del G7 no está cargado ➔ respaldo knowledge/indicadores/*.json
      (se informa en datos.fuente_datos; nunca HTTP 500).
[Paso 2: Semáforo de cada KPI]
  ├── direccion = up:   valor ≥ meta ➔ verde; valor ≥ alerta ➔ ámbar; si no ➔ rojo.
  └── direccion = down: valor ≤ meta ➔ verde; valor ≤ alerta ➔ ámbar; si no ➔ rojo.
[Paso 3: Detectar la intención de la pregunta (Demo 1)]
  └── alertas | vencidos | sedes | serie | clausulas | anexo | fuera_de_meta | dashboard
      (coincidencia al inicio de palabra: "capacitación" no activa "citación").
[Paso 4: Responder con cifras]
  ├── serie: cierre anual 2024/2025/2026, variación y caídas mensuales relevantes.
  ├── sedes: último valor y mejora desde 2024 por sede.
  ├── clausulas / anexo: promedio del cumplimiento de los requisitos (nivel actual / nivel objetivo) y madurez CMMI (0 a 5) por grupo.
  └── vencidos: acciones con target_date < hoy y status ≠ C, agrupadas por responsable.
[Paso 5: Alertas diferenciadas (Demo 2)]
  ├── Por responsable: vencidas sin avance (P), vencidas en curso (E), por vencer y KPIs fuera de meta.
  ├── sin_avance ➔ CITACIÓN a reunión el siguiente día hábil 09:00 (envío programado 08:00).
  ├── a_medias   ➔ recordatorio con la lista de pendientes (10:30).
  ├── al_dia     ➔ reconocimiento (16:00).
  └── Copia al Oficial de Datos Personales (DPO). Se guardan como .eml en runtime/alertas/<marca>/. NO se envían.
[Paso 6: Contrato]
  └── Respuesta estándar con datos.soa y datos.resumen (contrato del orquestador), fuentes = tablas consultadas,
      requiere_revision_humana = true para las alertas.
```

## 5. Salida (extracto)

```json
{
  "agente": "controles", "operacion": "preparar_alertas", "estado": "ok",
  "respuesta": "12 borradores preparados: 3 citaciones (sin avance), 4 recordatorios (a medias) y 5 reconocimientos (al día). ...",
  "datos": {
    "conteo": { "sin_avance": 3, "a_medias": 4, "al_dia": 5 },
    "alertas": [ { "responsable": "...", "estado": "sin_avance", "correo": { "para": "g7.<cargo>@unsa.example",
                   "asunto": "CITACIÓN ...", "tipo": "citación", "envio_programado": "2026-12-09T08:00:00-05:00" } } ],
    "soa": [], "resumen": { }
  },
  "requiere_revision_humana": true
}
```

## 6. Gobernanza
- El agente **no escribe** en el PostgreSQL compartido (rol `agente_g7` con `default_transaction_read_only`).
  Los datos 2024-2026 se cargan con `database/seeds/g7_01_indicadores_2024_2026.sql`.
- Ningún correo sale del sistema: el DPO revisa y envía los borradores.
