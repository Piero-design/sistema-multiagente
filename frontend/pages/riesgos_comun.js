// G2 · Piezas comunes de las pestañas de riesgos: escala (la misma que sirve /api/g2/riesgos/escala y muestra
// «Metodología y fuentes») y enlaces entre pestañas con los mismos IDs (activo G6-A-…, riesgo G2-R…, plan G2-PT…).
import { h } from '../components/ui.js';

export const SEV = { C: 'Crítico', H: 'Alto', M: 'Medio', L: 'Bajo' };
export const SEV_ORDEN = ['C', 'H', 'M', 'L'];
export const ESCALA_TXT = 'Escala 4x4 de Gestitel (Bajo 1-3, Medio 4-7, Alto 8-11, Crítico 12-16)';
export const NOTA = 'Datos referenciales y sintéticos. No sustituyen una auditoría profesional.';

// Enlace a otra pestaña: ir(vista, {q}) abre la pestaña con la búsqueda ya puesta.
export const enlace = (ir, vista, codigo, texto = codigo, titulo) => (ir
  ? h('button', { type: 'button', class: 'g2-link', title: titulo || `Abrir ${codigo}`, onclick: (e) => { e.stopPropagation(); ir(vista, { q: codigo }); } }, texto)
  : h('span', {}, texto));

export const enlaces = (ir, vista, codigos, titulo) => codigos.flatMap((c, i) => [i ? ', ' : null, enlace(ir, vista, c, c, titulo)]).filter((x) => x != null);
