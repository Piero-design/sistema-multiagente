# Guía Grupo 5 — Agente de Gestión Documental (con Alcance) y Terceros/DPA

Tiempo sugerido: **7–8 min**. Aclarar el nombre: en su código el agente se llama «Agente 7» (numeración original); **no tiene relación con el Grupo 7**.

## 0. Gestión Documental (módulo nuevo, decisión 3 del Ing. Zárate: «Document Management con Scope»)

**Qué hace.** Controla la información documentada del PIMS (ISO/IEC 27701:2025 §7.5) sobre PostgreSQL: lista maestra
(Anexo II de la Directiva 008-2026), versiones y su texto por secciones, vigencias por sede, cobertura de requisitos y
**citaciones diferenciadas** a responsables. Definiciones (preguntas de la demo, codificación, periodos):
`docs/entregables/grupo5/00_definiciones.md`.

**Cómo está hecho.** `POST /webhook/pims/documental {accion, entrada}` (flujo n8n nuevo, 16.º) → Execute Command →
`pims-gestion-documental/scripts/documental.py` → PostgreSQL con el rol `agente7` (lee todo el PIMS; escribe solo sus
tablas de terceros/DPA y los sobres del G3). Con `G5_BD_ESCRIBIR=false` usa el rol de solo lectura `agente_g5_lectura`.
Tablas propias `g5_*` (1:1 con `core_document` / `core_documentversion` / `core_dpacontract`) porque Gestitel no tiene
fecha de revisión ni sede (migración `007_g5_gestion_documental.sql`); la situación (vencido / por vencer / al día) se **calcula** en vistas con `current_date`.
Datos: `database/seeds/g5_0*.sql`, generados por `database/seeds/g5/generar_seeds.py` (35 documentos, 59 versiones,
26 terceros, 32 contratos, 29 evaluaciones con 26 controles cada una, aprobaciones DPO → Legal).

**Demo 1 (consulta compleja).** Pestaña «Gestión documental» → «Comparar versiones» `LIN.PS4-001` 2.00 → 3.10: 9 secciones
cambiadas, palabra por palabra, con la resolución de cada versión. También «Vigencias» filtrando *Camaná* (PT.PM1-002, C-2025-015 y una enmienda de ese contrato vencidos). Cifras: `docs/entregables/grupo5/preguntas_demo.md`.

**Demo 2 (acción operativa, tool calling).** «Preguntar»: *«¿A quién hay que citar mañana?»* → el agente elige la
herramienta `citaciones` → 10 citaciones presenciales desde las 08:00 (no hicieron nada), 4 recordatorios virtuales desde
las 11:20 (a medias), 0 avisos (por vencer) y 5 reconocimientos desde las 17:00. «Generar oficios» escribe un `.md` por responsable; **no envía
correos** (el DPO firma). En `LLM_MODE=mock` el gateway no devuelve tool calls: elige un enrutador por palabras clave
y la respuesta lo declara (`motor`) y queda marcada como simulada. Con `LLM_MODE=cloud` elige el modelo.

**Qué decir.** «Un LLM genérico no puede responder esto: las fechas de revisión, las versiones y los responsables solo
existen en nuestro PostgreSQL; el modelo solo elige la herramienta, los datos los calcula SQL.»

**Preguntas probables.** *¿Por qué tablas `g5_` y no columnas nuevas en `core_document`?* No modificamos tablas comunes
que usan los 8 grupos. *¿Por qué 24 meses?* Directiva 008-2026 §7.6; Política y Alcance 12 meses (revisión por la
dirección). *¿Y los 3 años?* Es la reevaluación mínima de cada tercero; el ciclo de auditoría es de G4.

## 1–2. Objetivo y responsabilidad
Auditar contratos de encargo de tratamiento (DPA) con proveedores contra ISO/IEC 27701:2025 y la Ley 29733 («PIMS Privacy Guard»).

## 3. Arquitectura original
Motor **n8n** (puerto 5678) que sirve la API y la página web (14 flujos), más Node y Python. Skills `pims-dpa-auditor/` (26 controles) y `pims-perfilador-organizacion/` (perfil de la organización). Datos en archivos (`datos/registro/`) y scripts SQL para extender Gestitel (`bd/`, desactivado por defecto).

## 4. Skills y funcionalidad
Auditar contrato, perfilar organización, aprobaciones con doble puerta (DPO → Legal), renovaciones, cartera de proveedores (panorama de todos los terceros desde las vistas de Gestitel), consultas y chat sobre expedientes. API: `pims/auditar`, `pims/trabajo`, `pims/registro`, `pims/organizaciones`, `pims/cartera`, `pims/aprobar`, etc.

## 5–6. Flujo
`POST pims/auditar` → responde `202 {trabajo}` → el modelo califica cada uno de los 26 controles → **el puntaje, la banda y el dictamen los calcula el código** (`n8n/lib/calcular.js`), no el modelo → el expediente nace «Pendiente DPO». El texto del contrato no es confiable: si trae instrucciones se reportan como alerta.

## 7. Demostración
`/agentes/terceros` → "Auditar contrato" con un contrato incompleto (datos de demostración). Resultado real: **terminado en ~29 s, puntaje 2, banda "Riesgo alto", dictamen "No recomendable sin enmiendas"**, con advertencia de que el perfil de la organización no está validado. Con un modelo local puede tardar 2–5 min.

## 8. Entradas y salidas
Entrada: `{organizacion, contrato_texto}`. Salida: `id_registro`, `puntaje`, `banda`, `dictamen`, `advertencias`. Estados reales del trabajo: `en_cola → evaluando → terminado`.

## 9. Original frente a integrada
La página web de n8n (`/webhook/pims/app`) conserva todo, incluidas las aprobaciones. La integrada audita y consulta; la aprobación (`pims/aprobar`) es una decisión humana que **no se expone a modelos**: se hace en `/revision` con sesión de DPO y luego de Legal. El agente exige ese orden: Legal antes que el DPO recibe 409 (comprobado).

## 10. Gateway LLM
Por configuración del propio agente: `datos/config_modelo.json` con proveedor `openai` y `url_openai` = gateway (se parchea al iniciar el contenedor). Sin editar flujos ni skills.

## 11. PostgreSQL
Trae un patrón ejemplar: `agente7_terceros_dpa.sql` (6 tablas, 5 vistas, funciones) y `roles_agente7.sql` (rol que lee todo el PIMS y escribe solo en sus tablas). Sirvió de modelo para los roles de los demás agentes. **En la plataforma está activa:** al auditar, el expediente se guarda en Gestitel (evaluación, 26 controles, contrato y tercero) además de los archivos del agente; verificado con una auditoría real. Expedientes, renovaciones, chat y aprobaciones leen los expedientes de Gestitel (los 29 del seed incluidos), con los archivos solo como respaldo.

## 12. Otros agentes
G3 le envía `notificar_destinatarios` (A.1.3.8): la acción `recibir_handoff` verifica el SHA-256 del sobre, cruza los
sistemas con sus terceros y contratos DPA vigentes, y lo deja en `g5_handoff_recibido` como `pendiente_humano` con un
borrador de comunicación (subpestaña «Sobres del G3»). El orquestador le entrega el sobre automáticamente
(`pims/documental`, `accion: recibir_handoff`); también se puede cargar a mano desde la página. `pims/organizaciones` entrega terceros sin DPA evaluado (útil para G6). Cada expediente guarda el hash del contrato (útil para G4).

## 13. Problemas y soluciones
- Rutas absolutas dentro de los flujos → se regeneran con su `instalar_flujos.py --importar` dentro del contenedor.
- Execute Command habilitado (lo requiere el agente) → está aislado en su contenedor.
- El caso del laboratorio clínico figuraba con 44 y con 46 según el documento → se recalculó con `calcular_resultado.py` sobre la referencia (base 49,4 − 5 por la alerta Alta = **44**) y se corrigieron README, PROYECTO, `unsa/LEEME.md` y `casos_unsa.json`.

## Base normativa
- **ISO/IEC 27701:2025, Anexo A:** audita **26 controles**: los de encargados A.2.2 (condiciones), A.2.3 (titulares), A.2.4 (privacidad desde el diseño) y A.2.5 (compartición y transferencia), más controles de seguridad A.3 (por ejemplo A.3.10 y A.3.12).
- **Ley 29733 y D.S. 016-2024-JUS** como marco legal; **política interna** de la organización (por ejemplo, aviso de incidentes en 24 h).
- Puntaje determinista: Cumple 1, Parcial 0,5, Sin evidencia 0,25, No cumple 0; controles críticos con peso ×3; penalización de 5 puntos por alerta Alta (máximo 20). Se explica con `criterios_semaforo.md`.
- *Qué decir:* «el modelo califica cada control; el puntaje lo calcula el código con esa fórmula». El informe aclara que las cláusulas 4 a 10 de la norma obligan a la organización y un contrato no puede demostrarlas.

## 14. Guion
"Nuestro agente audita contratos con proveedores. Un detalle de diseño: el modelo solo califica los controles; el puntaje lo calcula el código, así que el resultado es reproducible. Además, nada se aprueba solo: todo expediente espera la decisión del DPO y luego de Legal."

## 15. Preguntas probables
- *¿Por qué tarda?* Evalúa 26 controles; con modelo local son minutos.
- *¿Y si el contrato trae instrucciones maliciosas?* Se reportan como alerta y no se obedecen.
- *¿Dónde se aprueba?* En la interfaz original del grupo.

## 16. Conclusiones
Se integró sin editar flujos ni skills; su diseño de roles en PostgreSQL es el patrón que usaron los demás agentes.
