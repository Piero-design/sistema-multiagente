# bd/ · El Agente 7 sobre la base de datos del PIMS Gestitel

Fases 2 a 7 del plan de migración v2.0 → v3.0, listas y probadas. En la plataforma (Docker) todo esto se aplica solo con `db-init` (`G5_BD_EXTENSION=true`, por defecto)
y n8n usa el rol `agente7`: **auditar** y **aprobar** escriben en Gestitel, y Expedientes, Renovaciones, Chat y
Aprobaciones **leen** los expedientes de Gestitel (ver «Fase 6» al final de este documento).

| Archivo | Qué es |
|---|---|
| `../../../database/gestitel_base_de_datos.sql` | Script del profesor (el único del repositorio): base en blanco (15 tablas en `public`, 58 en `demo`, sin usuarios). `instalar_bd.ps1` lo toma de ahí. |
| `agente7_terceros_dpa.sql` | Extensión del grupo: 6 tablas, 5 vistas, 2 disparadores y **2 funciones de escritura**. Idempotente. |
| `roles_agente7.sql` | Usuarios autores (`agente7`, `dpo`, `legal`) y los roles `agente7` (n8n) y `agente7_lectura` (chat). |
| `migrar_registros.py` | Carga los expedientes ya calculados, sin llamar al modelo. Usa `psql` y no necesita librerías de Python. |
| `instalar_bd.ps1` | Hace todo lo anterior en orden. Pide las contraseñas y no las guarda en disco. |
| `pruebas/02_reglas.sql` | 10 pruebas de las reglas del motor. Corre dentro de una transacción que se revierte. |
| `pruebas/03_ciclo_vida.sql` | 15 pruebas del ciclo de vida del proveedor (§10), con los roles reales `agente7` y `orchestrator_rw`. También se revierte. |

## Instalar

PostgreSQL 17 ya instalado y corriendo (servicio `postgresql-x64-17`):

```powershell
powershell -ExecutionPolicy Bypass -File bd\instalar_bd.ps1
```

Pide la contraseña de `postgres` y dos contraseñas nuevas, una para `agente7` y otra para `agente7_lectura`. Al terminar muestra los conteos, el resultado de la migración y las pruebas de reglas.

## Lo que se verificó (PostgreSQL 17.7, servidor de prueba desechable)

| Comprobación | Resultado |
|---|---|
| Script del profesor | Carga sin errores: `public` 15, `demo` 58, `auth_user` vacío. |
| Extensión ejecutada dos veces | Sin errores; 11 objetos (6 tablas + 5 vistas). |
| Migración de 10 expedientes (2 de `datos/registro` + 8 de referencia) | 10/10 con el mismo puntaje que su JSON, 26 controles cada uno (260 filas) y 8 contratos. Ejecutada dos veces: la segunda no duplica nada. |
| Mapeo al Anexo A | 260/260 controles ligados a `core_annexacontrol`: los 18 A.2 directo y los 8 A.3 por `equivalent_controls`. |
| `pruebas/02_reglas.sql` | 10/10: puntaje 120, rol inválido, estado inválido, Legal antes que el DPO, auditoría duplicada, segunda decisión del DPO, `UPDATE` y `DELETE` de una aprobación se rechazan; DPO → `L` y Legal → `A` funcionan. |
| Permisos | `agente7_lectura` no puede insertar; `agente7` no puede tocar `core_asset`, borrar auditorías ni editar aprobaciones. |

## Correcciones al plan

Al probar el plan contra el JSON real del agente (`assets/esquema_salida.json`) y contra el script del profesor aparecieron estos puntos:

1. **La transacción de §6.2 no funciona en un nodo Postgres de n8n.** Con parámetros (`$1`, `$2`…) el nodo usa el protocolo extendido, que no admite varias sentencias (`BEGIN; INSERT…; COMMIT;`) en una consulta. **Solución:** la transacción vive en la función `agente7_guardar_auditoria(registro jsonb, informe_md text, autor_id int)`, y n8n hace una sola llamada:
   ```sql
   SELECT demo.agente7_guardar_auditoria($1::jsonb, $2, $3);
   ```
   La función es atómica y la usan igual n8n y la migración, así que la traducción a la base está en un solo lugar.
2. **El nodo «Preparar parámetros» de §6.3 deja de hacer falta.** Además, sus nombres no existen en el JSON real. La función ya usa los campos verdaderos:

   | Plan | JSON real del agente |
   |---|---|
   | `r.proveedor.nombre`, `.ruc`, `.pais` | `tercero.nombre`; no hay RUC ni país del proveedor (el tercero se identifica por nombre) |
   | `r.objeto`, `r.rol` | `tercero.servicio`, `tercero.rol` (no existe «Rol invertido») |
   | `c.id`, `c.critico`, `c.cita`, `c.clausula` | `control`, criticidad según la lista fija de 9 controles, `evidencia`, `clausula_dpa` |
   | `c.fuente`: Norma / Ley / Política | `fuente_requisito`: ISO 27701 / Ley aplicable / Ley 29733/Reglamento / Política interna / **Mixta** |
   | `severidad` B/M/A/C | además «Ninguna», que se guarda como `NULL` |
   | `r.contrato.codigo`, `.inicio`, `.fin`, `.preaviso_dias` | `contrato.id_contrato` (casi siempre `null`), `fecha_vigencia_inicio`, `fecha_vigencia_fin`, `preaviso_terminacion_dias` |
   | `r.puntaje`, `r.puntaje_base`, `r.puntaje_por_seccion` | `puntaje_proveedor.valor`, `.base`, `.por_dimension` (con nombres de sección: la función los guarda como `A.2.2`…`A.3`) |
   | `r.alertas_renovacion` | alertas con `tipo = 'Renovación'` dentro de `alertas` |
   | `r.id` | `_registro.id_registro` (`id_evaluacion` se repite entre corridas del mismo contrato) |
   | `r.modelo.*`, `r.trazabilidad.hash_contrato` | `_registro.proveedor`/`.modelo`, `contrato.hash_documento_sha256` |
3. **`requirement_source` no admitía «Mixta»**, que el agente usa en uno de cada cinco controles. Ahora el `CHECK` acepta `'M'`.
4. **Código del contrato:** como `id_contrato` casi siempre viene vacío, la función usa `H-` + los primeros 16 caracteres del SHA-256 del texto. Dos auditorías del mismo texto quedan en el mismo contrato; por ejemplo, NubeAndina migrado y NubeAndina auditado en n8n.
5. **Fase 7:** `datos/registro/` no tiene los 8 casos (está en `.gitignore` y solo tiene lo que se audita en cada equipo). La migración toma los 8 casos de `pims-dpa-auditor_pruebas/resultados/` y `unsa/esperado/`, y además lo que haya en `datos/registro/`.
6. **Versión de PostgreSQL:** el script del profesor lo generó `pg_dump 18.4` y usa `\restrict`, así que necesita **psql 17.6+ o 16.10+** (o 18). Un PostgreSQL 16 anterior a 16.10, que es lo que recomienda la fase 1, falla en la primera línea. `instalar_bd.ps1` comprueba la versión antes de empezar.
7. **Laboratorio clínico (UNSA 02):** `esperado_unsa_02_laboratorio_clinico.json` da **44**, pero README y PROYECTO dicen **46**. La migración guarda 44, que es lo que dice el JSON. Hay que revisar cuál es el valor correcto.
8. Detalles menores: la extensión crea 6 tablas, no 5 (§0); `GRANT SELECT ON ALL TABLES` solo cubre las tablas que ya existen, así que hay que repetirlo cuando otros grupos agreguen tablas.

## Fases 5 y 6: n8n escribe en la base

Con **n8n detenido**:

```powershell
python n8n\instalar_flujos.py --importar   # 14 flujos (incluye «PIMS · Base de datos»)
python n8n\configurar_bd.py                # pide la contraseña de agente7, crea la credencial y activa la base
n8n\iniciar_n8n.bat
```

`configurar_bd.py` comprueba que `agente7` entra a la base. Después crea en n8n la credencial **PIMS Postgres**, que n8n guarda cifrada con un id fijo, y pone `"activo": true` en `datos/config_bd.json`. Para volver a trabajar solo con archivos: `python n8n\configurar_bd.py --desactivar`.

| Flujo | Qué hace con la base |
|---|---|
| **PIMS · Base de datos** (nuevo subflujo) | Lee `datos/config_bd.json`. Si está activo, llama a la función que corresponde con los valores como parámetros. Nunca detiene al flujo que lo llama. |
| **Auditar contrato** | Después del cálculo: `agente7_guardar_auditoria(registro, informe, autor)`. El trabajo queda con `"bd": "guardado"`, o con `"bd": "error"` y una advertencia; los archivos se escriben siempre. |
| **Aprobaciones** | Después de guardar el JSON: `agente7_registrar_decision(...)`. La respuesta incluye `bd: {ok}` o el error del motor. |

Sin base configurada (o con `"activo": false`) todo funciona como en la v2.0. Los flujos se publican aunque la credencial no exista, así que quien no tenga PostgreSQL puede instalarlos igual.

**Probado con n8n 2.43.4 y un PostgreSQL 17.7 de prueba:**
- Una auditoría de UNSA 01 quedó en la base con 50 puntos, 26 controles, el informe y `agente7` como autor.
- La aprobación del DPO y el rechazo de Legal quedaron en `core_dpaapproval`, y el estado pasó a `R`.
- Con la base caída, la auditoría termina igual, con la advertencia «No se guardó en la base de datos: Connection refused».
- `n8n/pruebas/probar_flujos.py` da **29/29** con la base activa y los expedientes leídos de Gestitel (30/30 con el proveedor `claude_code` simulado). Ahora crea solas las organizaciones de prueba `altiplano_perfil` y `altiplano_docs` y ya no supone que la UNSA no tiene perfil. En Docker se corre dentro del contenedor (comparte `RAIZ = /app/g5` con n8n); usar una pila de prueba aparte, porque crea expedientes y organizaciones:

  ```powershell
  $env:LLM_MODE='mock'; docker compose -p g5test up -d --build agent-g5 backend frontend
  docker compose -p g5test exec -d -w /app/g5 agent-g5 python3 n8n/pruebas/modelo_simulado.py --puerto 11435 --log /tmp/simulado.log
  docker compose -p g5test exec -T -w /app/g5 agent-g5 python3 n8n/pruebas/probar_flujos.py --raiz /app/g5 --n8n http://localhost:5678 --simulado http://127.0.0.1:11435 --sin-claude --log /tmp/simulado.log
  docker compose -p g5test down -v      # borra la pila de prueba (nunca -v sobre la pila principal)
  ```

### Fase 6: los expedientes se leen de Gestitel

Con `"activo": true`, todo lo que lee expedientes pasa por el subflujo **«Leer registros»** (`07_registros.json`), que
tiene la misma entrada y salida que «Leer archivos», así que los flujos que lo usan no cambiaron su lógica:

1. Pide a «Base de datos» la operación `leer_registros` (consulta `sql_registros()` de `n8n/construir_flujos.py`, solo
   `SELECT`, con el rol `agente7`).
2. Las rutas `datos/registro/*.json`, `<id>.json` e `<id>.md` se responden con las filas de la base; el resto (copia del
   contrato, chats) y los expedientes que no estén en la base salen de los archivos. Cada archivo lleva `fuente: bd | archivo`.
3. Las auditorías del agente salen de `result_json` (la salida completa). Las 29 del seed no lo tienen: se reconstruyen
   desde las columnas y los 26 controles (`reconstruido: true`).
4. El estado de aprobación y el historial salen **siempre** de `core_dpaapproval` y `approval_status` (inmutables, con
   disparadores): la base manda sobre el archivo.

Lo usan Expedientes (`pims/registro`, `pims/registro/detalle`), Organizaciones, Renovaciones (cuenta solo la evaluación
más reciente de cada contrato), Chat y Aprobaciones. Al eliminar un expediente, el DPO también lo da de baja en la base
(`marcar_eliminado`: baja lógica con `is_deleted`; la fila y sus aprobaciones se conservan como evidencia).

**Probado (Docker, `docker compose -p g5test`):** Expedientes lista los 29 del seed desde la base; el detalle trae 26
controles y las decisiones en la sección 10 del informe; Renovaciones da 13 contratos con alertas, sin repetidos; el chat
responde sobre un expediente que solo está en la base; aprobar uno que solo está en la base pasa `D → L`; Legal antes que
el DPO se rechaza; eliminar marca `is_deleted` y el total baja; con `"activo": false` vuelve a leer solo los archivos.
Pruebas unitarias: `tests/unit/test_g5_documental.py` (cableado de los flujos y consulta de solo lectura).

**Cartera de proveedores.** `GET pims/cartera` (pestaña del mismo nombre en la plataforma) devuelve en una sola consulta (`sql_cartera()`, solo `SELECT`) el panorama de todos los terceros con las vistas de explotación de §7 de la extensión: resumen por banda, dictamen y aprobación; la última evaluación de cada contrato ordenada de mayor a menor riesgo; los 10 controles más incumplidos; los contratos vencidos o por vencer y los terceros activos sin auditar. Necesita la base activa (si no, responde 409).

El plan de migración queda completo.

## v2.1 · Ciclo de vida del proveedor (sección 10 de la extensión)

Hasta v2.0 el agente **evaluaba** el contrato y ahí terminaba. Con la sección 10, lo que pasa **después** queda en la base,
calculado con reglas fijas dentro de la misma transacción que guarda la auditoría (`agente7_guardar_auditoria` llama a
`g5_derivar_ciclo`): si algo falla, no se guarda nada.

| Qué | Objeto | Regla | ISO/IEC 27701:2025 |
|---|---|---|---|
| Riesgo propuesto | `g5_riesgo_propuesto` | Dictamen «No recomendable» o banda «Riesgo alto». Probabilidad por críticos sin garantizar (≥ 3 Alta, ≥ 1 Media); impacto = riesgo PII; nivel = P × I. G5 **propone**: el registro de riesgos es de G2 (flujo `terceros_a_riesgos`). | 6.1.2 |
| Enmiendas | `g5_remediacion`, `v_g5_remediacion` | Del plan de remediación (o de los controles si no hay plan). Plazo Alta 30 / Media 60 / Baja 90 días. Una reevaluación sustituye (`X`) las abiertas. Seguimiento con `agente7_actualizar_remediacion` (pendiente → en curso → cumplida). Las vencidas entran a Citaciones. | 10.1, A.3.10 |
| Subencargados | `g5_subencargado`, `v_g5_subencargados` | Lo que el modelo extrae del contrato. Uno nuevo en una reevaluación es un cambio: alerta **Alta** si A.2.5.9 no garantiza el aviso previo; Media si es extranjero sin garantías. | A.2.5.7–A.2.5.9 |
| Transferencias | `v_g5_transferencias` | Países del contrato y de los subencargados, con el estado de A.2.5.3. | A.2.5.3 |
| Expediente en la lista maestra | `g5_registrar_expediente` + disparador `trg_g5_dpa_a_documento` | Cuando **Legal** aprueba (AFTER INSERT en `core_dpaapproval`), la evaluación pasa a `core_document` como `DIR.PS1-001-EV-<contrato>` (categoría RE, una versión por evaluación aprobada) y se guarda en `approved_document_id`. Contrato terminado → documento obsoleto. | 7.5, A.1.2.7 |
| Reevaluación | `v_g5_reevaluaciones` | 36 meses desde la aprobación de Legal; 12 si el riesgo PII es Alto (`00_definiciones.md` §4). Entra a Vigencias y Citaciones. | A.3.10 |
| Indicadores con meta | `g5_meta_indicador` | 8 metas que fija el DPO; `sql_cartera` calcula el valor y si se cumple, más la tendencia por trimestre. | 9.1 |

`g5_registrar_expediente` es `SECURITY DEFINER` con `search_path` fijo y **sin** `EXECUTE` para nadie: solo la llama el
disparador, así que `agente7` sigue sin poder escribir en `core_document`. `orchestrator_rw` solo puede actualizar 4
columnas de `g5_riesgo_propuesto` (estado, respuesta de G2, id del flujo y fecha).

**Probado (`docker compose -p g5test`):** `pruebas/03_ciclo_vida.sql` 15/15 y `02_reglas.sql` 10/10; `probar_flujos.py`
30/30 con `G5_WEBHOOK_TOKEN` (incluye 401 sin la cabecera); la cartera desde la plataforma trae las 7 secciones nuevas y una
enmienda se marcó «en curso» desde el adaptador. El seed deja 2 riesgos propuestos, 7 subencargados (uno nuevo en
G5-2026-0005) y 20 reevaluaciones programadas (6 vencidas o por vencer).
