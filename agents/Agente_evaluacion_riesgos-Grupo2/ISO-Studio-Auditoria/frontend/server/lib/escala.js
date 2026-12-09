// Escala de riesgo: fuente única para todas las pestañas de G2 (Registro, Plan, Inventario, Dashboard, Matriz) y para
// las exportaciones. La pestaña «Metodología y fuentes» la muestra desde /api/riesgos/escala.
export const ESCALA = Object.freeze({
  nombre: 'Matriz 4x4 de Gestitel',
  formula: 'Nivel = impacto × probabilidad',
  impacto: Object.freeze({min: 1, max: 4}),
  probabilidad: Object.freeze({min: 1, max: 4}),
  niveles: Object.freeze([
    Object.freeze({clave: 'L', nombre: 'Bajo', min: 1, max: 3, criterio: 'Aceptable: se puede aceptar con registro de la decisión.'}),
    Object.freeze({clave: 'M', nombre: 'Medio', min: 4, max: 7, criterio: 'Tratar en el plan anual o aceptar con justificación del Risk Owner.'}),
    Object.freeze({clave: 'H', nombre: 'Alto', min: 8, max: 11, criterio: 'Tratar con prioridad; requiere plan de tratamiento con fecha límite.'}),
    Object.freeze({clave: 'C', nombre: 'Crítico', min: 12, max: 16, criterio: 'Tratar de inmediato; seguimiento del DPO.'}),
  ]),
});

export const SEVERIDAD = Object.freeze(Object.fromEntries(ESCALA.niveles.map((n) => [n.clave, n.nombre])));
export const SEV_ORDEN = Object.freeze(['C', 'H', 'M', 'L']);
export const nivelDe = (score) => {
  const s = Number(score);
  return (ESCALA.niveles.find((n) => s >= n.min && s <= n.max) || (s > 16 ? ESCALA.niveles[3] : ESCALA.niveles[0])).clave;
};
export const ESCALA_TEXTO = `${ESCALA.nombre}: ${ESCALA.formula.toLowerCase()} (${ESCALA.niveles.map((n) => `${n.nombre} ${n.min}-${n.max}`).join(', ')})`;
