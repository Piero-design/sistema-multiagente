// Registro de riesgos 2024-2026: una fila por riesgo, con su activo (Inventario) y sus planes (Plan de tratamiento).
// También arma la «Visión general» del Dashboard a partir de las MISMAS tablas que Registro, Plan e Inventario.
import {nivelDe, SEV_ORDEN, ESCALA} from './escala.js';
import {resumenPlan} from './plan.js';

export const SITUACION = Object.freeze({vigente: 'Vigente', reemplazado: 'Reemplazado por el riesgo del año siguiente', tratado: 'Tratado (acciones cerradas)'});
export const ESTRATEGIAS = Object.freeze({M: 'Mitigar', T: 'Transferir', A: 'Aceptar', E: 'Evitar'});

// Situación de un riesgo (e = core_riskevaluation, anio = año del registro). Fuente única para Registro e Inventario:
//   reemplazado: pasó al periodo siguiente (otro riesgo lo continúa con carried_from_id);
//   tratado: es de un año anterior y todas sus acciones están cerradas;
//   vigente: el resto (incluye los aceptados y los del año en curso).
export const situacionSql = (e = 'e', anio = 'c.anio') => `CASE
  WHEN EXISTS (SELECT 1 FROM demo.core_riskevaluation n WHERE n.carried_from_id = ${e}.id AND NOT n.is_deleted) THEN 'reemplazado'
  WHEN ${anio} < (SELECT max(anio) FROM riesgos_g2.contexto)
       AND EXISTS (SELECT 1 FROM riesgos_g2.v_actividades va WHERE va.evaluation_id = ${e}.id)
       AND NOT EXISTS (SELECT 1 FROM riesgos_g2.v_actividades va WHERE va.evaluation_id = ${e}.id AND va.avance < 100) THEN 'tratado'
  ELSE 'vigente' END`;

export function normalizarRiesgo(r) {
  const ini = Number(r.inicial_score), res = Number(r.residual_score);
  return {
    codigo: r.codigo, anio: Number(r.anio), proceso: r.proceso, sede: r.sede, area: r.area || null, owner: r.owner,
    activo: r.activo_codigo || null, activo_nombre: r.activo_nombre || null, amenaza: r.amenaza, vulnerabilidad: r.vulnerabilidad,
    descripcion: r.descripcion || null,
    estrategia: r.estrategia || null, previo: r.previo || null,
    inicial: {nivel: ini, severidad: r.inicial_severidad || nivelDe(ini)}, residual: {nivel: res, severidad: r.residual_severidad || nivelDe(res)},
    situacion: SITUACION[r.situacion] ? r.situacion : 'vigente', planes: Array.isArray(r.planes) ? r.planes.filter(Boolean) : [],
  };
}

export function filtrarRegistro(lista, {anio, nivel, situacion, q} = {}) {
  const t = String(q || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().trim();
  const niveles = nivel ? String(nivel).split('') : null;
  return lista.filter((r) => (!anio || r.anio === Number(anio)) && (!niveles || niveles.includes(r.inicial.severidad))
    && (!situacion || r.situacion === situacion)
    && (!t || [r.codigo, r.activo, r.activo_nombre, r.proceso, r.sede, r.owner, r.amenaza, ...r.planes]
      .join(' ').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().includes(t)));
}

const cuenta = (lista, f) => Object.fromEntries(SEV_ORDEN.map((k) => [k, lista.filter((x) => f(x) === k).length]));
const prom = (xs) => (xs.length ? Math.round((10 * xs.reduce((s, x) => s + x, 0)) / xs.length) / 10 : 0);

// Visión general del Dashboard: registro por año y nivel, tratamientos por estado, inicial vs. residual e inventario.
export function visionGeneral({riesgos = [], acciones = [], activos = []} = {}) {
  const anios = [...new Set(riesgos.map((r) => r.anio))].sort();
  const vigentes = riesgos.filter((r) => r.situacion === 'vigente');
  const plan = resumenPlan(acciones);
  return {
    escala: ESCALA.nombre,
    riesgos: {
      total: riesgos.length, vigentes: vigentes.length,
      vigentes_por_nivel: cuenta(vigentes, (r) => r.inicial.severidad),
      sin_tratamiento: vigentes.filter((r) => ['C', 'H'].includes(r.inicial.severidad) && !r.planes.length && r.estrategia !== 'A').length,
      por_anio: anios.map((anio) => {
        const del = riesgos.filter((r) => r.anio === anio);
        return {anio, total: del.length, por_nivel: cuenta(del, (r) => r.inicial.severidad),
          inicial: prom(del.map((r) => r.inicial.nivel)), residual: prom(del.map((r) => r.residual.nivel))};
      }),
    },
    tratamientos: {acciones: plan.acciones, aceptados: plan.aceptados, por_estado: plan.por_estado, avance_promedio: plan.avance_promedio,
      reduccion_promedio: plan.reduccion_promedio},
    inventario: {activos: activos.length, sensibles: activos.filter((a) => a.tipo_dato === 'sensible').length,
      sin_responsable: activos.filter((a) => !a.owner).length,
      con_riesgo_alto: activos.filter((a) => ['C', 'H'].includes(a.severidad_max)).length},
  };
}

export function createRegistro({query} = {}) {
  if (typeof query !== 'function') return null;
  async function listar() {
    const {rows} = await query(`
      SELECT e.risk_code AS codigo, c.anio, c.proceso, c.sede, c.activo_codigo, a.name AS activo_nombre, e.risk_owner AS owner, o.area,
             e.threat AS amenaza, e.vulnerability AS vulnerabilidad, e.description AS descripcion, e.response_strategy AS estrategia, prev.risk_code AS previo,
             e.controlled_score AS inicial_score, e.controlled_severity AS inicial_severidad,
             e.residual_score, e.residual_severity, ${situacionSql()} AS situacion, p.planes
      FROM riesgos_g2.contexto c
      JOIN demo.core_riskevaluation e ON e.id = c.evaluation_id AND NOT e.is_deleted
      LEFT JOIN demo.core_asset a ON a.code = c.activo_codigo AND NOT a.is_deleted
      LEFT JOIN riesgos_g2.owners o ON o.nombre = e.risk_owner
      LEFT JOIN demo.core_riskevaluation prev ON prev.id = e.carried_from_id
      LEFT JOIN LATERAL (SELECT jsonb_agg(t.plan_code ORDER BY t.plan_code) AS planes
                         FROM demo.core_risktreatment t WHERE t.evaluation_id = e.id) p ON true
      ORDER BY c.anio, e.risk_code`);
    return rows.map(normalizarRiesgo);
  }
  return {listar};
}
