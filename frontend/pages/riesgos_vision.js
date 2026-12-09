// G2 · «Visión general» del Dashboard: resume el registro 2024-2026, el plan de tratamiento y el inventario a partir de
// /api/g2/riesgos/vision, que lee las MISMAS tablas que las pestañas Registro, Plan e Inventario. Solo lectura.
import { h, alertBox, spinner } from '../components/ui.js';
import { SEV, SEV_ORDEN, ESCALA_TXT } from './riesgos_comun.js';

const ESTADOS = { cerrado: 'Cerrado', en_curso: 'En curso', pendiente: 'Pendiente', vencido: 'Vencido', reprogramado: 'Reprogramado', aceptado: 'Aceptado' };
const pct = (n, d) => (d ? Math.round((100 * n) / d) : 0);
const sevPill = (k) => h('span', { class: `g2-sev g2-sev-${k}` }, h('i'), SEV[k]);
const estPill = (e) => h('span', { class: `g2-sev g2-st-${e}` }, h('i'), ESTADOS[e]);

function porAnioNivel(por_anio) {
  return h('div', { class: 'g2-anios' },
    ...por_anio.map((a) => h('div', { class: 'g2-anio' },
      h('div', { class: 'row', style: 'justify-content:space-between' }, h('b', {}, `Registro ${a.anio}`),
        h('span', { class: 'small mute' }, `${a.total} riesgo(s) · ${a.por_nivel.C + a.por_nivel.H} alto(s) o crítico(s)`)),
      h('div', { class: 'g2-apilada', role: 'img', 'aria-label': `${a.anio}: ` + SEV_ORDEN.map((k) => `${SEV[k]} ${a.por_nivel[k]}`).join(', ') },
        ...SEV_ORDEN.map((k) => (a.por_nivel[k] ? h('i', { class: `g2-fill-${k}`, style: `flex:${a.por_nivel[k]}`, title: `${a.anio} · ${SEV[k]}: ${a.por_nivel[k]}` }) : null))))),
    h('div', { class: 'row small mute g2-leyenda-linea' }, ...SEV_ORDEN.map(sevPill)));
}

function porEstado(t) {
  const total = Object.values(t.por_estado).reduce((s, n) => s + n, 0);
  return h('div', { class: 'g2-barras' }, ...Object.keys(ESTADOS).filter((e) => t.por_estado[e]).map((e) =>
    h('div', { class: 'g2-barra g2-barra-corta', tabindex: 0, title: `${ESTADOS[e]}: ${t.por_estado[e]}, ${pct(t.por_estado[e], total)} %` },
      h('span', { class: 'g2-barra-lbl' }, estPill(e)),
      h('span', { class: 'g2-barra-pista' }, h('i', { class: `g2-stfill-${e}`, style: `width:${pct(t.por_estado[e], total)}%` })),
      h('span', { class: 'g2-barra-val' }, h('b', {}, String(t.por_estado[e])), ` · ${pct(t.por_estado[e], total)} %`))));
}

function inicialResidual(por_anio) {
  const barra = (v, cls, lbl) => h('div', { class: 'g2-barra g2-barra-par', title: `${lbl}: ${v} / 16` },
    h('span', { class: 'small mute' }, lbl), h('span', { class: 'g2-barra-pista' }, h('i', { class: cls, style: `width:${(v / 16) * 100}%` })),
    h('span', { class: 'g2-barra-val' }, h('b', {}, String(v))));
  return h('div', {},
    h('div', { class: 'row small g2-leyenda-linea' }, h('span', { class: 'g2-sev' }, h('i', { class: 'g2-area-1' }), 'Riesgo inicial'),
      h('span', { class: 'g2-sev' }, h('i', { class: 'g2-area-0' }), 'Riesgo residual'), h('span', { class: 'mute' }, 'Promedio por riesgo, escala 1-16')),
    ...por_anio.map((a) => h('div', { class: 'g2-par', tabindex: 0 },
      h('div', { class: 'row', style: 'justify-content:space-between' }, h('b', {}, String(a.anio)),
        h('span', { class: 'small mute' }, `−${pct(a.inicial - a.residual, a.inicial)} %`)),
      barra(a.inicial, 'g2-area-1', 'Inicial'), barra(a.residual, 'g2-area-0', 'Residual'))));
}

export async function visionGeneral({ ir } = {}) {
  const box = h('div', {}, h('div', { class: 'card' }, spinner('Cargando la visión general…')));
  let v;
  try {
    const r = await fetch('/api/g2/riesgos/vision');
    v = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(v.error || v.detail || `HTTP ${r.status}`);
  } catch (e) {
    box.replaceChildren(alertBox('bad', `La visión general no está disponible: ${e.message}`));
    return box;
  }
  if (!v.riesgos?.total) {
    box.replaceChildren(h('div', { class: 'card g2-vacio' }, h('p', {}, 'Aún no hay riesgos en el registro 2024-2026.')));
    return box;
  }
  const ver = (vista, texto) => (ir ? h('button', { type: 'button', class: 'g2-link small', onclick: () => ir(vista) }, texto) : null);
  const kpi = (label, valor, extra, accion, cls = '') => h('div', { class: `card g2-kpi ${cls}` }, h('span', { class: 'small mute' }, label),
    h('strong', {}, valor), extra ? h('span', { class: 'small mute' }, extra) : null, accion);
  const R = v.riesgos, T = v.tratamientos, I = v.inventario;
  const altos = R.vigentes_por_nivel.C + R.vigentes_por_nivel.H;
  box.replaceChildren(
    h('h2', { style: 'margin:0 0 4px' }, 'Visión general'),
    h('p', { class: 'small mute', style: 'margin-top:0' }, 'Registro 2024-2026, plan de tratamiento e inventario de activos: las mismas tablas que sus pestañas. '
      + `Nivel inicial según la ${ESCALA_TXT}.`),
    h('div', { class: 'g2-kpis' },
      kpi('Riesgos registrados', String(R.total), `${R.vigentes} vigente(s)`, ver('panel', 'Ver el Registro')),
      kpi('Altos y críticos vigentes', String(altos), R.sin_tratamiento ? `${R.sin_tratamiento} sin plan de tratamiento` : 'todos con tratamiento', ver('panel', 'Ver cuáles'), R.sin_tratamiento ? 'g2-kpi-alerta' : ''),
      kpi('Acciones vencidas', String(T.por_estado.vencido || 0), `de ${T.acciones} acciones · avance medio ${T.avance_promedio} %`, ver('plan', 'Ver el Plan'), T.por_estado.vencido ? 'g2-kpi-alerta' : ''),
      kpi('Reducción promedio del riesgo', `${T.reduccion_promedio} %`, 'de inicial a residual'),
      kpi('Activos con datos sensibles', String(I.sensibles), `de ${I.activos} · ${I.sin_responsable} sin responsable`, ver('inventario', 'Ver el Inventario'))),
    h('div', { class: 'grid g2', style: 'margin-top:14px;align-items:start' },
      h('div', { class: 'card' }, h('h2', {}, 'Riesgos por año y nivel'), h('p', { class: 'small mute' }, 'Nivel inicial de cada riesgo del registro anual.'), porAnioNivel(R.por_anio)),
      h('div', { class: 'card' }, h('h2', {}, 'Tratamientos por estado'), h('p', { class: 'small mute' }, `${T.acciones} acción(es) y ${T.aceptados} riesgo(s) aceptado(s).`), porEstado(T)),
      h('div', { class: 'card' }, h('h2', {}, 'Riesgo inicial vs. residual por año'), inicialResidual(R.por_anio))));
  return box;
}
