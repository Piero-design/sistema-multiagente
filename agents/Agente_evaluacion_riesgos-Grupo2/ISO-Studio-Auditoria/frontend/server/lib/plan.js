// Plan de tratamiento: una fila por acción de tratamiento del registro 2024-2026 (módulo Risks de Gestitel +
// seguimiento propio de G2 en riesgos_g2). Mismos IDs que el Registro y los Avisos (código de riesgo y de plan),
// para que el asistente y las demás pestañas puedan cruzarlos. Los riesgos aceptados (sin acciones) también aparecen,
// como una fila «Aceptado», para que el plan cubra todos los riesgos del registro. Solo lectura.
import {nivelDe, ESCALA_TEXTO} from './escala.js';

export const ESTADOS = Object.freeze({
  cerrado: 'Cerrado', en_curso: 'En curso', pendiente: 'Pendiente', vencido: 'Vencido', reprogramado: 'Reprogramado', aceptado: 'Aceptado',
});
export const TIPOS = Object.freeze({M: 'Mitigar', T: 'Transferir', A: 'Aceptar', E: 'Evitar'});
export const NOTA = 'Datos referenciales y sintéticos. No sustituyen una auditoría profesional.';

// Fecha de hoy en Lima (AAAA-MM-DD): el estado «vencido» depende del día.
export const hoyLima = () => new Date().toLocaleDateString('en-CA', {timeZone: 'America/Lima'});

// Estado mostrado. Orden: aceptado (sin acciones) > cerrado > reprogramado (el riesgo pasó al plan del año siguiente)
// > vencido > en curso > pendiente. Mismo criterio que riesgos_g2.v_actividades, de donde salen los Avisos.
export function estadoAccion(a, hoy = hoyLima()) {
  if (a.aceptado) return 'aceptado';
  if (a.avance >= 100 && a.fecha_cierre) return 'cerrado';
  if (a.reprogramada) return 'reprogramado';
  if (a.fecha_limite && a.fecha_limite < hoy) return 'vencido';
  if (a.avance > 0) return 'en_curso';
  return 'pendiente';
}

const nivel = nivelDe;

// Equivalencia del control con ISO/IEC 27701:2025 (si el catálogo de Gestitel la trae).
function control27701(r) {
  if (!r.control_codigo) return null;
  if (r.control_norma === 'ISO27701_2025') return {codigo: r.control_codigo, nombre: r.control_nombre};
  const eq = (Array.isArray(r.control_equivalentes) ? r.control_equivalentes : []).find((x) => x?.standard === 'ISO27701_2025');
  return eq ? {codigo: eq.code, nombre: eq.name} : null;
}

export function normalizarAccion(r, hoy = hoyLima()) {
  const ini = Number(r.inicial_score), res = Number(r.residual_score);
  const aceptado = Boolean(r.aceptado);
  const a = {
    id: aceptado ? `${r.risk_code}-ACEPTADO` : Number(r.activity_id), aceptado,
    tratamiento: aceptado ? null : r.plan_code, accion: aceptado ? `${r.risk_code}-ACEPTADO` : `${r.plan_code}-A${r.n_accion}`, riesgo: r.risk_code,
    activo: r.activo_codigo || null,
    anio: Number(r.anio), proceso: r.proceso, sede: r.sede, area: r.responsible_area, medida: r.actividad,
    responsable_ejecucion: r.responsible, owner: r.owner, correo: r.correo, tipo: r.tipo || null,
    control: r.control_codigo ? {codigo: r.control_codigo, nombre: r.control_nombre, norma: r.control_norma,
      iso27701: control27701(r), ley29733: Array.isArray(r.ley_articulos) ? r.ley_articulos : []} : null,
    fecha_inicio: r.fecha_inicio, fecha_limite: r.fecha_limite, fecha_cierre: r.fecha_cierre || null,
    avance: Number(r.avance) || 0, reprogramada: Boolean(r.reprogramada),
    costo_estimado: r.costo_estimado == null ? null : Number(r.costo_estimado), costo_real: r.costo_real == null ? null : Number(r.costo_real),
    inicial: {impacto: r.inicial_impacto, probabilidad: r.inicial_probabilidad, nivel: ini, severidad: r.inicial_severidad || nivel(ini)},
    residual: {impacto: r.residual_impacto, probabilidad: r.residual_probabilidad, nivel: res, severidad: r.residual_severidad || nivel(res)},
    evidencia: r.evidencia || null, fecha_verificacion: r.fecha_verificacion || null,
    riesgo_descripcion: r.riesgo_descripcion, amenaza: r.amenaza, vulnerabilidad: r.vulnerabilidad,
  };
  if (aceptado) a.medida = `Aceptación del riesgo sin acciones de tratamiento. ${r.observaciones || ''}`.trim();
  a.estado = estadoAccion(a, hoy);
  a.dias_atraso = a.estado === 'vencido' ? Math.round((Date.parse(hoy) - Date.parse(a.fecha_limite)) / 86400000) : 0;
  return a;
}

export function filtrarPlan(lista, {anio, area, estado, owner, tipo, q} = {}) {
  const t = String(q || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().trim();
  return lista.filter((a) => (!anio || a.anio === Number(anio)) && (!area || a.area === area) && (!estado || a.estado === estado)
    && (!owner || a.owner === owner) && (!tipo || a.tipo === tipo)
    && (!t || [a.accion, a.riesgo, a.activo, a.tratamiento, a.area, a.medida, a.owner, a.control?.codigo, a.control?.iso27701?.codigo, a.proceso]
      .join(' ').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().includes(t)));
}

// Indicadores. La reducción se calcula por riesgo (no por acción) para no contar dos veces un riesgo con varias acciones.
export function resumenPlan(lista) {
  const por = Object.fromEntries(Object.keys(ESTADOS).map((k) => [k, 0]));
  for (const a of lista) por[a.estado]++;
  // Avance y reducción solo sobre acciones de tratamiento: un riesgo aceptado no se trata (residual = inicial).
  const tratadas = lista.filter((a) => !a.aceptado);
  const riesgos = new Map();
  for (const a of tratadas) if (a.inicial.nivel > 0) riesgos.set(a.riesgo, a);
  const reducciones = [...riesgos.values()].map((a) => (a.inicial.nivel - a.residual.nivel) / a.inicial.nivel);
  return {
    acciones: tratadas.length, aceptados: lista.length - tratadas.length, planes: new Set(tratadas.map((a) => a.tratamiento)).size,
    riesgos: new Set(lista.map((a) => a.riesgo)).size, por_estado: por,
    avance_promedio: tratadas.length ? Math.round(tratadas.reduce((s, a) => s + a.avance, 0) / tratadas.length) : 0,
    reduccion_promedio: reducciones.length ? Math.round((100 * reducciones.reduce((s, x) => s + x, 0)) / reducciones.length) : 0,
  };
}

// Avance por año: acciones del plan de cada año según su estado actual.
export function avancePorAnio(lista) {
  const anios = [...new Set(lista.map((a) => a.anio))].sort();
  return anios.map((anio) => {
    const del = lista.filter((a) => a.anio === anio);
    const por = Object.fromEntries(Object.keys(ESTADOS).map((k) => [k, del.filter((a) => a.estado === k).length]));
    return {anio, total: del.length, por_estado: por, cerradas_pct: del.length ? Math.round((100 * por.cerrado) / del.length) : 0};
  });
}

// Riesgo inicial vs. residual por área (promedio por riesgo distinto).
export function reduccionPorArea(lista) {
  const areas = new Map();
  for (const a of lista.filter((x) => !x.aceptado)) {
    if (!areas.has(a.area)) areas.set(a.area, new Map());
    areas.get(a.area).set(a.riesgo, a);
  }
  return [...areas].map(([area, m]) => {
    const rs = [...m.values()];
    const prom = (f) => Math.round((10 * rs.reduce((s, a) => s + f(a), 0)) / rs.length) / 10;
    return {area, riesgos: rs.length, inicial: prom((a) => a.inicial.nivel), residual: prom((a) => a.residual.nivel)};
  }).sort((x, y) => y.inicial - x.inicial);
}

export const controlTexto = (c) => !c ? 'Sin control asociado'
  : `${c.codigo} ${c.nombre}${c.norma === 'ISO27701_2025' ? '' : c.iso27701 ? ` (equivale a ${c.iso27701.codigo} de ISO/IEC 27701:2025)` : ' (ISO/IEC 27001:2022, sin equivalente directo en ISO/IEC 27701:2025)'}`;

// Documento para exportar (PDF o Word) con el mismo filtro que la pantalla.
export function planMarkdown(lista, {filtros = ''} = {}) {
  const r = resumenPlan(lista);
  const md = [
    `${r.acciones} acción(es) de ${r.planes} plan(es) de tratamiento y ${r.aceptados} riesgo(s) aceptado(s), sobre ${r.riesgos} riesgo(s)${filtros ? ` · filtros: ${filtros}` : ''}.`,
    `Cerradas ${r.por_estado.cerrado}, en curso ${r.por_estado.en_curso}, pendientes ${r.por_estado.pendiente}, vencidas ${r.por_estado.vencido}, reprogramadas ${r.por_estado.reprogramado}, aceptados ${r.por_estado.aceptado}. `
      + `Avance promedio ${r.avance_promedio} %. Reducción promedio del riesgo (inicial a residual) ${r.reduccion_promedio} %.`,
    `Escala: ${ESCALA_TEXTO}.`, '',
    '| Acción | Riesgo | Estado | Fecha límite | Riesgo inicial | Riesgo residual |', '|---|---|---|---|---|---|',
    ...lista.map((a) => `| ${a.accion} | ${a.riesgo} | ${ESTADOS[a.estado]} | ${a.fecha_limite || '—'} | ${a.inicial.nivel} | ${a.residual.nivel} |`), '',
  ];
  for (const a of lista) {
    md.push(`## ${a.accion} · ${a.riesgo}`, '',
      `- Medida: ${a.medida}`, `- Control: ${controlTexto(a.control)}${a.control?.ley29733?.length ? `; Ley 29733: ${a.control.ley29733.join(', ')}` : ''}`,
      `- Tipo de tratamiento: ${TIPOS[a.tipo] || 'No indicado'}`, `- Área: ${a.area} · Proceso: ${a.proceso} (${a.sede})${a.activo ? ` · Activo: ${a.activo}` : ''}`,
      `- Risk Owner: ${a.owner} · Ejecuta: ${a.responsable_ejecucion || '—'}`,
      `- Fechas: inicio ${a.fecha_inicio || '—'}, límite ${a.fecha_limite || '—'}, cierre ${a.fecha_cierre || '—'}`,
      `- Estado: ${ESTADOS[a.estado]} (avance ${a.avance} %)${a.dias_atraso ? `, ${a.dias_atraso} días de atraso` : ''}`,
      `- Riesgo inicial ${a.inicial.nivel} (I${a.inicial.impacto} × P${a.inicial.probabilidad}); residual ${a.residual.nivel} (I${a.residual.impacto} × P${a.residual.probabilidad})`,
      `- Evidencia: ${a.evidencia ? `${a.evidencia}${a.fecha_verificacion ? ` (verificada ${a.fecha_verificacion})` : ''}` : 'Sin evidencia registrada'}`, '');
  }
  md.push(NOTA);
  return md.join('\n');
}

export function createPlan({query} = {}) {
  if (typeof query !== 'function') return null;
  async function listar() {
    const {rows} = await query(`
      SELECT v.activity_id, v.plan_code, v.risk_code, v.anio, v.proceso, v.sede, v.owner, v.correo, v.actividad,
             v.responsible_area, v.responsible, v.start_date::text AS fecha_inicio, v.end_date::text AS fecha_limite,
             v.avance, v.fecha_cierre::text AS fecha_cierre, v.costo_estimado, v.costo_real, v.estado = 'reprogramada' AS reprogramada,
             row_number() OVER (PARTITION BY v.plan_code ORDER BY v.start_date, v.activity_id) AS n_accion,
             e.response_strategy AS tipo, e.description AS riesgo_descripcion, e.threat AS amenaza, e.vulnerability AS vulnerabilidad,
             e.controlled_impact AS inicial_impacto, e.controlled_probability AS inicial_probabilidad, e.controlled_score AS inicial_score,
             e.controlled_severity AS inicial_severidad, e.residual_impact, e.residual_probability, e.residual_score, e.residual_severity,
             e.evidence AS evidencia, e.verification_date::text AS fecha_verificacion,
             ac.code AS control_codigo, ac.name AS control_nombre, ac.source_standard AS control_norma,
             ac.equivalent_controls AS control_equivalentes, ac.law_29733_articles AS ley_articulos,
             c.activo_codigo, false AS aceptado, NULL::text AS observaciones
      FROM riesgos_g2.v_actividades v
      JOIN demo.core_riskevaluation e ON e.id = v.evaluation_id
      JOIN riesgos_g2.contexto c ON c.evaluation_id = v.evaluation_id
      LEFT JOIN demo.core_risktreatment t ON t.id = v.treatment_id
      LEFT JOIN demo.core_annexacontrol ac ON ac.id = t.annex_a_control_id
      UNION ALL
      -- Riesgos aceptados: sin plan ni acciones; una fila por riesgo para que el plan cubra todo el registro.
      SELECT NULL, NULL, e.risk_code, c.anio, c.proceso, c.sede, e.risk_owner, o.correo, NULL,
             o.area, e.risk_owner, e.created_at::date::text, NULL, 0, NULL, NULL, NULL, false, 1,
             e.response_strategy, e.description, e.threat, e.vulnerability,
             e.controlled_impact, e.controlled_probability, e.controlled_score, e.controlled_severity,
             e.residual_impact, e.residual_probability, e.residual_score, e.residual_severity,
             e.evidence, e.verification_date::text, NULL, NULL, NULL, NULL, NULL,
             c.activo_codigo, true, e.observations
      FROM demo.core_riskevaluation e
      JOIN riesgos_g2.contexto c ON c.evaluation_id = e.id
      LEFT JOIN riesgos_g2.owners o ON o.nombre = e.risk_owner
      WHERE NOT e.is_deleted AND e.response_strategy = 'A'
        AND NOT EXISTS (SELECT 1 FROM demo.core_risktreatment t WHERE t.evaluation_id = e.id)
      ORDER BY anio, plan_code NULLS LAST, n_accion, risk_code`);
    const hoy = hoyLima();
    return rows.map((r) => normalizarAccion({...r, residual_impacto: r.residual_impact, residual_probabilidad: r.residual_probability,
      residual_score: r.residual_score, residual_severidad: r.residual_severity}, hoy));
  }
  return {listar};
}
