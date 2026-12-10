// G2 · Tabla «Riesgos del registro» (pestaña Registro 2024-2026). Lee /api/g2/riesgos/lista: una fila por riesgo con su
// activo (enlace al Inventario) y sus planes (enlace al Plan de tratamiento). Solo lectura.
import { h, alertBox, spinner } from '../components/ui.js';
import { SEV, SEV_ORDEN, enlace, enlaces } from './riesgos_comun.js';

const SITUACION = { vigente: 'Vigente', reemplazado: 'Reemplazado', tratado: 'Tratado' };
const ESTRATEGIA = { M: 'Mitigar', T: 'Transferir', A: 'Aceptar', E: 'Evitar' };
const NIVELES = [['CH', 'Alto y crítico'], ['C', 'Crítico'], ['H', 'Alto'], ['M', 'Medio'], ['L', 'Bajo']];
// Columnas con su ancho (%): la tabla entra completa en la pantalla, sin desplazamiento horizontal.
const COLS = [['ID del riesgo', 9], ['Año', 5], ['Proceso · sede', 10], ['Descripción del riesgo', 15], ['Activo', 10], ['Risk Owner', 10],
  ['Riesgo inicial', 8], ['Riesgo residual', 8], ['Estrategia', 7], ['Situación', 9], ['Tratamiento', 9]];
const canon = (s) => String(s ?? '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
const pill = (r) => h('span', { class: `g2-sev g2-sev-${r.severidad}` }, h('i'), `${r.nivel} ${SEV[r.severidad]}`);

function filtrar(lista, f) {
  const t = canon(f.q).trim();
  return lista.filter((r) => (!f.anio || r.anio === Number(f.anio)) && (!f.nivel || f.nivel.includes(r.inicial.severidad))
    && (!f.situacion || r.situacion === f.situacion)
    && (!t || canon([r.codigo, r.activo, r.activo_nombre, r.proceso, r.sede, r.owner, r.amenaza, r.descripcion, ...r.planes].join(' ')).includes(t)));
}

export async function tablaRegistro({ ir, preset } = {}) {
  const card = h('div', { class: 'card', style: 'margin-top:14px' }, spinner('Cargando riesgos…'));
  let riesgos;
  try {
    const r = await fetch('/api/g2/riesgos/lista');
    const d = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(d.error || d.detail || `HTTP ${r.status}`);
    riesgos = d.riesgos || [];
  } catch (e) {
    card.replaceChildren(alertBox('bad', `La lista de riesgos no está disponible: ${e.message}`));
    return card;
  }
  // Por defecto: riesgos altos y críticos vigentes (los que exigen tratamiento). Desde otra pestaña: el riesgo pedido.
  const f = preset?.q ? { anio: '', nivel: '', situacion: '', q: preset.q } : { anio: '', nivel: 'CH', situacion: 'vigente', q: '' };
  const box = h('div');
  const sel = (clave, label, ops, todos) => h('label', { class: 'g2-filtro' }, h('span', { class: 'small mute' }, label),
    h('select', { onchange: (e) => { f[clave] = e.target.value; pintar(); } },
      h('option', { value: '' }, todos), ...ops.map(([v, t]) => h('option', { value: v, selected: f[clave] === v }, t))));
  const presentes = (g) => new Set(riesgos.map(g));
  const anios = [...presentes((r) => r.anio)].sort().map((a) => [String(a), String(a)]);
  const niveles = NIVELES.filter(([k]) => [...k].some((x) => presentes((r) => r.inicial.severidad).has(x)));
  const situaciones = Object.entries(SITUACION).filter(([k]) => presentes((r) => r.situacion).has(k));

  function pintar() {
    const lista = filtrar(riesgos, f).sort((a, b) => SEV_ORDEN.indexOf(a.inicial.severidad) - SEV_ORDEN.indexOf(b.inicial.severidad)
      || b.inicial.nivel - a.inicial.nivel || a.codigo.localeCompare(b.codigo));
    const sinPlan = lista.filter((r) => ['C', 'H'].includes(r.inicial.severidad) && r.situacion === 'vigente' && !r.planes.length && r.estrategia !== 'A');
    box.replaceChildren(
      h('p', { class: 'small mute' }, `${lista.length} riesgo(s).`, sinPlan.length ? h('strong', {}, ` ${sinPlan.length} alto(s) o crítico(s) vigente(s) sin plan de tratamiento.`) : ''),
      lista.length ? h('div', { class: 'g2-table g2-matriz g2-matriz-ajustada' }, h('table', {},
        h('colgroup', {}, ...COLS.map(([, w]) => h('col', { style: `width:${w}%` }))),
        h('thead', {}, h('tr', {}, ...COLS.map(([t]) => h('th', {}, t)))),
        h('tbody', {}, ...lista.map((r) => h('tr', {},
          h('td', { class: 'g2-nowrap' }, h('b', {}, r.codigo), r.previo ? h('div', { class: 'small mute' }, `continúa ${r.previo}`) : null),
          h('td', {}, String(r.anio)), h('td', {}, `${r.proceso} · ${r.sede}`),
          h('td', { class: 'g2-desc' }, r.descripcion || [r.amenaza, r.vulnerabilidad].filter(Boolean).join(' por ') || '—'),
          h('td', { class: 'g2-nowrap' }, r.activo ? enlace(ir, 'inventario', r.activo, r.activo, `Ver ${r.activo_nombre || r.activo} en el Inventario`) : '—'),
          h('td', {}, r.owner), h('td', {}, pill(r.inicial)), h('td', {}, pill(r.residual)),
          h('td', {}, ESTRATEGIA[r.estrategia] || '—'), h('td', {}, SITUACION[r.situacion]),
          h('td', { class: 'g2-nowrap' }, r.planes.length ? h('span', {}, ...enlaces(ir, 'plan', r.planes, 'Ver el plan de tratamiento'))
            : r.estrategia === 'A' ? enlace(ir, 'plan', r.codigo, 'Aceptado', 'Ver la aceptación en el Plan de tratamiento')
              : h('span', { class: 'g2-sin-dueno' }, 'Sin plan')))))))
        : h('div', { class: 'g2-vacio' }, h('p', {}, 'Ningún riesgo coincide con los filtros.')));
  }

  card.replaceChildren(
    h('h2', { style: 'margin:0' }, 'Riesgos del registro'),
    h('p', { class: 'small mute' }, 'Cada riesgo con su activo (Inventario) y su tratamiento (Plan). Vigente: sigue abierto o es del año en curso; '
      + 'reemplazado: lo continúa un riesgo del año siguiente; tratado: es de un año anterior y todas sus acciones están cerradas.'),
    h('div', { class: 'row g2-filtros' },
      sel('anio', 'Año', anios, 'Todos'), sel('nivel', 'Nivel inicial', niveles, 'Todos'), sel('situacion', 'Situación', situaciones, 'Todas'),
      h('label', { class: 'g2-filtro', style: 'flex:1;min-width:200px' }, h('span', { class: 'small mute' }, 'Buscar'),
        h('input', { type: 'search', value: f.q, placeholder: 'ID de riesgo, activo, plan, responsable…', oninput: (e) => { f.q = e.target.value; pintar(); } }))),
    box);
  pintar();
  if (preset?.q) setTimeout(() => card.scrollIntoView({ behavior: 'smooth', block: 'start' }), 400);
  return card;
}
