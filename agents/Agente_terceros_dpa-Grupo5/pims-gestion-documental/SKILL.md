---
name: pims-gestion-documental
description: Control de la información documentada del PIMS de la UNSA (ISO/IEC 27701:2025 §7.5 y §4.3) sobre PostgreSQL Gestitel — vigencias por sede, historial y comparación de versiones (Alcance), lista maestra (Anexo II de la Directiva 008-2026), cobertura de requisitos y citaciones diferenciadas a responsables. Las consultas solo leen; lo único que escribe es el registro de los sobres del G3 (g5_handoff_recibido).
---

# Gestión documental del PIMS (Agente G5)

Complementa al auditor de contratos DPA (`pims-dpa-auditor`): aquel evalúa **contratos**; este controla **documentos y
vencimientos** (documentos y contratos) y prepara la **acción operativa** de la demo 2.

## Cómo se ejecuta

`scripts/documental.py <accion> <json %-codificado>` — lo llama el flujo n8n **PIMS · Gestión documental**
(`POST /webhook/pims/documental {accion, entrada}`) y, desde la plataforma, el adaptador G5 (`backend/adapters/agents.py`).
Conexión: variables `G5_DB_*` del contenedor o `G5_DSN`. Por defecto la plataforma usa el rol `agente7`, que lee todo
el esquema `demo` pero solo puede escribir en sus tablas (terceros/DPA y `g5_handoff_recibido`): no puede modificar
`core_document` ni `core_documentversion`, que carga el seed. Con `G5_DB_USER=agente_g5_lectura` (sesiones de solo
lectura) todo funciona igual, salvo registrar sobres del G3, que responde que el modo es de solo lectura.

| Acción | Entrada | Qué devuelve |
|---|---|---|
| `vigencias` | `sede?`, `proceso?`, `responsable?`, `situacion?` | Documentos y contratos con situación vencido / por vencer (60 d) / al día, resumen por sede |
| `consultar` | `codigo` | Metadatos, versiones (estado, resolución, aprobador) y texto vigente por secciones |
| `comparar` | `codigo`, `desde?`, `hasta?` | Cambios por sección (agregada / eliminada / modificada + diff palabra a palabra) y control de cambios |
| `citaciones` | `sede?`, `fecha?`, `generar?` | Estado de cada responsable (no hizo nada / a medias / por vencer / cumplió), cita y plazo; con `generar` escribe oficios en `datos/citaciones/` (no envía nada) |
| `lista_maestra` | — | Columnas del Anexo II de la DIR.PE2-001 + campos PIMS |
| `cobertura` | — | Requisitos ISO/IEC 27701:2025 con evidencia vigente, vencida o sin evidencia |
| `asistente` | `pregunta` | El modelo (gateway) elige la herramienta; sin tool calls (mock) un enrutador por palabras clave elige y lo declara en `motor` |

## Reglas (fuente: `docs/entregables/grupo5/00_definiciones.md`)

- Revisión: documentos normativos ≤ 24 meses (Directiva 008-2026 §7.6); Política y Alcance 12 meses; formatos con su padre.
- Contratos DPA: vencen en `end_date − notice_days`; una renovación en trámite es un contrato `B` del mismo tercero.
- La situación no se almacena: se calcula con `current_date` en `v_g5_vigencia_documentos` / `v_g5_vigencia_contratos`.
- El agente **no** escribe en la BD ni envía correos: propone; el DPO decide y firma.
