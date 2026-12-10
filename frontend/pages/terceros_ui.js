// G5 · Componentes visuales de la página del Grupo 5 (Gestión Documental y Terceros/DPA).
// Solo presentación: no llama a la API ni cambia datos. Gráficos en SVG sin dependencias (igual que G7),
// tablas con búsqueda, filtros, orden por columna y paginación. Todo el texto entra como nodos de texto
// (nunca innerHTML), así que nada de lo que devuelve el agente se interpreta como HTML.
import { h } from '../components/ui.js';

const NS = 'http://www.w3.org/2000/svg';
const s = (tag, attrs = {}, ...kids) => {
  const el = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) if (v != null && v !== false) el.setAttribute(k, v);
  for (const k of kids.flat()) if (k != null && k !== false) el.append(k.nodeType ? k : document.createTextNode(k));
  return el;
};
const num = (v) => (v == null || v === '' || Number.isNaN(Number(v)) ? null : Number(v));
const fmtN = (v, dec = 0) => (v == null ? '—' : Number(v).toLocaleString('es-PE', { maximumFractionDigits: dec }));
const norm = (t) => String(t ?? '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();

// Paleta: semáforo + colores de la identidad UNSA del rediseño (guinda, dorado, marino).
export const COL = {
  ok: '#16a34a', warn: '#d97706', bad: '#dc2626', mute: '#94a3b8', brand: '#7d1b2b', gold: '#c89a3d', navy: '#123050',
  blue: '#2563eb', teal: '#0d9488', violet: '#7c3aed',
};
export const SERIE = [COL.navy, COL.gold, COL.brand, COL.teal, COL.blue, COL.violet, COL.mute];
export const TONO = { vencido: COL.bad, por_vencer: COL.warn, al_dia: COL.ok, obsoleto: COL.mute, cumplida: COL.ok };
export const BANDA_COL = { 'Riesgo bajo': COL.ok, 'Riesgo medio': COL.warn, 'Riesgo alto': COL.bad };
export const bandaDe = (p) => (p == null ? null : p >= 80 ? 'Riesgo bajo' : p >= 50 ? 'Riesgo medio' : 'Riesgo alto');

// ---------------------------------------------------------------- tooltip compartido
let tipEl = null;
function tip(ev, lines) {
  if (!tipEl) { tipEl = h('div', { class: 'g5-tip', role: 'tooltip' }); document.body.append(tipEl); }
  if (!lines) { tipEl.style.opacity = 0; return; }
  tipEl.replaceChildren(...[].concat(lines).map((l, i) => h('div', i ? {} : { class: 'g5-tip-t' }, l)));
  const x = Math.min(ev.clientX + 14, window.innerWidth - tipEl.offsetWidth - 8);
  const y = Math.max(8, ev.clientY - tipEl.offsetHeight - 10);
  tipEl.style.left = `${x}px`; tipEl.style.top = `${y}px`; tipEl.style.opacity = 1;
}
const conTip = (el, lines) => {
  el.addEventListener('mousemove', (ev) => tip(ev, typeof lines === 'function' ? lines() : lines));
  el.addEventListener('mouseleave', (ev) => tip(ev, null));
  return el;
};

// ---------------------------------------------------------------- bloques de diseño
/** Tarjeta con título, subtítulo opcional y acciones a la derecha. */
export function panel(titulo, sub, acciones, ...cuerpo) {
  return h('section', { class: 'card g5-panel' },
    (titulo || acciones) ? h('div', { class: 'g5-panel-h' },
      h('div', {}, titulo ? h('h3', {}, titulo) : null, sub ? h('p', { class: 'small mute' }, sub) : null),
      acciones ? h('div', { class: 'g5-acciones' }, acciones) : null) : null,
    ...cuerpo);
}
/** Rejilla responsiva: cols = ancho mínimo de cada columna. */
export const grid = (min, ...kids) => h('div', { class: 'g5-grid', style: `--g5-min:${min}px` }, ...kids);

/** Fila de indicadores. items: {label, value, sub, tone, onClick, active, hint} */
export function kpis(items) {
  return h('div', { class: 'g5-kpis' }, items.filter(Boolean).map((k) => {
    const tag = k.onClick ? 'button' : 'div';
    const el = h(tag, {
      class: `g5-kpi${k.tone ? ' t-' + k.tone : ''}${k.active ? ' sel' : ''}${k.onClick ? ' clic' : ''}`,
      type: k.onClick ? 'button' : null, title: k.hint || null, onclick: k.onClick || null, 'aria-pressed': k.onClick ? String(!!k.active) : null,
    },
    h('span', { class: 'g5-kpi-l' }, k.label),
    h('span', { class: 'g5-kpi-v' }, k.value ?? '—', k.unit ? h('small', {}, k.unit) : null),
    k.sub ? h('span', { class: 'g5-kpi-s' }, k.sub) : null,
    k.bar != null ? h('span', { class: 'g5-kpi-bar' }, h('i', { style: `width:${Math.max(0, Math.min(100, k.bar))}%` })) : null);
    return el;
  }));
}

/** Control segmentado (filtro rápido). opciones: [[valor, etiqueta, conteo?]] */
export function chips(opciones, valor, onChange) {
  const box = h('div', { class: 'g5-chips', role: 'group' });
  const pintar = (v) => box.replaceChildren(...opciones.map(([val, txt, n]) => h('button', {
    type: 'button', class: `g5-chip${val === v ? ' on' : ''}`, 'aria-pressed': String(val === v),
    onclick: () => { pintar(val); onChange(val); },
  }, txt, n != null ? h('span', { class: 'g5-chip-n' }, String(n)) : null)));
  pintar(valor);
  box.set = pintar;
  return box;
}

/** Leyenda clicable. items: [{label, color, value}] */
export function leyenda(items, onClick) {
  return h('div', { class: 'g5-ley' }, items.map((it) => h(onClick ? 'button' : 'span', {
    type: onClick ? 'button' : null, class: onClick ? 'clic' : '', onclick: onClick ? () => onClick(it) : null,
  }, h('i', { style: `background:${it.color}` }), it.label, it.value != null ? h('b', {}, ` ${fmtN(it.value)}`) : null)));
}

/** Barra de navegación interna (para páginas largas). secciones: [[id, etiqueta]] */
export function navSecciones(secciones) {
  return h('nav', { class: 'g5-nav' }, secciones.map(([id, t]) => h('a', {
    href: `#${id}`, onclick: (ev) => { ev.preventDefault(); document.getElementById(id)?.scrollIntoView({ behavior: 'smooth', block: 'start' }); },
  }, t)));
}

/** Estado vacío. */
export const vacio = (t) => h('div', { class: 'g5-vacio' }, t);

// ---------------------------------------------------------------- gráficos
/** Dona. datos: [{label, value, color}]; centro: {value, label}; onSelect(item) al hacer clic. */
export function dona(datos, { centro, onSelect, tam = 168, grosor = 26 } = {}) {
  const total = datos.reduce((a, d) => a + (num(d.value) || 0), 0);
  const r = (tam - grosor) / 2, c = tam / 2, L = 2 * Math.PI * r;
  const svg = s('svg', { viewBox: `0 0 ${tam} ${tam}`, class: 'g5-dona', role: 'img', 'aria-label': datos.map((d) => `${d.label}: ${d.value}`).join(', ') });
  svg.append(s('circle', { cx: c, cy: c, r, fill: 'none', stroke: 'var(--line)', 'stroke-width': grosor }));
  let acc = 0;
  datos.forEach((d) => {
    const v = num(d.value) || 0;
    if (!v || !total) return;
    const seg = s('circle', {
      cx: c, cy: c, r, fill: 'none', stroke: d.color, 'stroke-width': grosor,
      'stroke-dasharray': `${(v / total) * L} ${L}`, 'stroke-dashoffset': -(acc / total) * L,
      transform: `rotate(-90 ${c} ${c})`, class: onSelect ? 'seg clic' : 'seg',
    });
    conTip(seg, [d.label, `${fmtN(v)} · ${fmtN((v / total) * 100, 1)} %`]);
    if (onSelect) seg.addEventListener('click', () => onSelect(d));
    svg.append(seg);
    acc += v;
  });
  svg.append(s('text', { x: c, y: c - 2, 'text-anchor': 'middle', class: 'g5-dona-v' }, String(centro?.value ?? fmtN(total))));
  svg.append(s('text', { x: c, y: c + 16, 'text-anchor': 'middle', class: 'g5-dona-l' }, centro?.label ?? 'total'));
  return h('div', { class: 'g5-dona-box' }, svg, leyenda(datos.map((d) => ({ ...d })), onSelect));
}

/** Barras horizontales. filas: [{label, value, color, sub, title}] */
export function barras(filas, { max, fmt = (v) => fmtN(v, 1), onSelect, meta, etiquetaMeta = 'meta' } = {}) {
  const tope = max ?? Math.max(1, ...filas.map((f) => num(f.value) || 0));
  const box = h('div', { class: 'g5-barras' });
  filas.forEach((f) => {
    const v = num(f.value);
    const fila = h(onSelect ? 'button' : 'div', { type: onSelect ? 'button' : null, class: `g5-barra${onSelect ? ' clic' : ''}`, onclick: onSelect ? () => onSelect(f) : null },
      h('span', { class: 'g5-barra-l', title: f.title || f.label }, f.label, f.sub ? h('small', {}, f.sub) : null),
      h('span', { class: 'g5-barra-p' },
        h('i', { style: `width:${v == null ? 0 : Math.max(1.5, (v / tope) * 100)}%;background:${f.color || COL.navy}` }),
        meta != null ? h('b', { class: 'g5-meta', style: `left:${(meta / tope) * 100}%`, title: `${etiquetaMeta} ${fmt(meta)}` }) : null),
      h('span', { class: 'g5-barra-v' }, v == null ? '—' : fmt(v)));
    conTip(fila, [f.title || f.label, v == null ? 'sin dato' : fmt(v)]);
    box.append(fila);
  });
  return box;
}

/** Barras apiladas horizontales. filas: [{label, partes: {clave: n}}]; claves: [[clave, etiqueta, color]] */
export function apiladas(filas, claves, { onSelect, porcentaje = false } = {}) {
  const box = h('div', { class: 'g5-barras' });
  const tope = Math.max(1, ...filas.map((f) => claves.reduce((a, [k]) => a + (num(f.partes[k]) || 0), 0)));
  filas.forEach((f) => {
    const tot = claves.reduce((a, [k]) => a + (num(f.partes[k]) || 0), 0);
    const pista = h('span', { class: 'g5-barra-p stack', style: porcentaje ? '' : `--w:${(tot / tope) * 100}%` });
    claves.forEach(([k, et, col]) => {
      const v = num(f.partes[k]) || 0;
      if (!v) return;
      pista.append(conTip(h('i', { style: `width:${(v / (porcentaje ? tot : tot)) * 100}%;background:${col}` }),
        [`${f.label} · ${et}`, `${fmtN(v)} de ${fmtN(tot)} (${fmtN((v / tot) * 100, 1)} %)`]));
    });
    box.append(h(onSelect ? 'button' : 'div', { type: onSelect ? 'button' : null, class: `g5-barra${onSelect ? ' clic' : ''}`, onclick: onSelect ? () => onSelect(f) : null },
      h('span', { class: 'g5-barra-l', title: f.label }, f.label, f.sub ? h('small', {}, f.sub) : null), pista, h('span', { class: 'g5-barra-v' }, fmtN(tot))));
  });
  return h('div', {}, leyenda(claves.map(([, et, col]) => ({ label: et, color: col }))), box);
}

/** Columnas verticales (histograma). cols: [{label, value, color, title}] */
export function columnas(cols, { alto = 150, onSelect } = {}) {
  const tope = Math.max(1, ...cols.map((c) => num(c.value) || 0));
  return h('div', { class: 'g5-cols', style: `--alto:${alto}px` }, cols.map((c) => {
    const v = num(c.value) || 0;
    const el = h(onSelect ? 'button' : 'div', { type: onSelect ? 'button' : null, class: `g5-col${onSelect ? ' clic' : ''}`, onclick: onSelect ? () => onSelect(c) : null },
      h('span', { class: 'g5-col-v' }, v ? fmtN(v) : ''),
      h('span', { class: 'g5-col-p' }, h('i', { style: `height:${(v / tope) * 100}%;background:${c.color || COL.navy}` })),
      h('span', { class: 'g5-col-l' }, c.label));
    return conTip(el, [c.title || c.label, `${fmtN(v)}`]);
  }));
}

/** Líneas con puntos y guía al pasar el ratón. etiquetas: [x]; series: [{nombre, color, valores, unidad}] */
export function lineas(etiquetas, series, { alto = 220, yMax, yMin = 0, refs = [] } = {}) {
  const W = 640, m = { t: 14, r: 16, b: 30, l: 40 };
  const vals = series.flatMap((x) => x.valores.map(num).filter((v) => v != null)).concat(refs.map((r) => r.valor));
  const hi = yMax ?? Math.max(1, ...vals) * 1.08, lo = yMin;
  const X = (i) => m.l + (i * (W - m.l - m.r)) / Math.max(1, etiquetas.length - 1);
  const Y = (v) => m.t + (1 - (v - lo) / (hi - lo)) * (alto - m.t - m.b);
  const svg = s('svg', { viewBox: `0 0 ${W} ${alto}`, class: 'g5-lineas', role: 'img' });
  for (let k = 0; k <= 4; k++) {
    const v = lo + ((hi - lo) * k) / 4;
    svg.append(s('line', { x1: m.l, x2: W - m.r, y1: Y(v), y2: Y(v), class: 'grid' }));
    svg.append(s('text', { x: m.l - 6, y: Y(v) + 4, 'text-anchor': 'end', class: 'eje' }, fmtN(v)));
  }
  const paso = Math.ceil(etiquetas.length / 10);
  etiquetas.forEach((e, i) => { if (i % paso === 0 || i === etiquetas.length - 1) svg.append(s('text', { x: X(i), y: alto - 8, 'text-anchor': 'middle', class: 'eje' }, e)); });
  refs.forEach((r) => {
    svg.append(s('line', { x1: m.l, x2: W - m.r, y1: Y(r.valor), y2: Y(r.valor), class: 'ref', stroke: r.color || COL.ok }));
    svg.append(s('text', { x: W - m.r, y: Y(r.valor) - 5, 'text-anchor': 'end', class: 'eje', fill: r.color || COL.ok }, r.etiqueta));
  });
  series.forEach((x) => {
    const pts = x.valores.map((v, i) => [X(i), num(v) == null ? null : Y(num(v))]).filter(([, y]) => y != null);
    if (x.area) svg.append(s('path', { d: `M${pts[0][0]},${Y(lo)} ${pts.map(([a, b]) => `L${a},${b}`).join(' ')} L${pts.at(-1)[0]},${Y(lo)} Z`, fill: x.color, 'fill-opacity': 0.1 }));
    svg.append(s('path', { d: pts.map(([a, b], i) => `${i ? 'L' : 'M'}${a.toFixed(1)},${b.toFixed(1)}`).join(''), fill: 'none', stroke: x.color, 'stroke-width': 2.4, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' }));
    pts.forEach(([a, b]) => svg.append(s('circle', { cx: a, cy: b, r: 3.2, fill: x.color, class: 'pt' })));
  });
  const guia = s('line', { y1: m.t, y2: alto - m.b, class: 'guia', opacity: 0 });
  svg.append(guia);
  const zona = s('rect', { x: m.l, y: 0, width: W - m.l - m.r, height: alto, fill: 'transparent' });
  svg.append(zona);
  zona.addEventListener('mousemove', (ev) => {
    const r = svg.getBoundingClientRect(), px = ((ev.clientX - r.left) / r.width) * W;
    const i = Math.max(0, Math.min(etiquetas.length - 1, Math.round(((px - m.l) / (W - m.l - m.r)) * (etiquetas.length - 1))));
    guia.setAttribute('x1', X(i)); guia.setAttribute('x2', X(i)); guia.setAttribute('opacity', 1);
    tip(ev, [etiquetas[i], ...series.map((x) => `${x.nombre}: ${num(x.valores[i]) == null ? '—' : fmtN(x.valores[i], 1)}${x.unidad || ''}`)]);
  });
  zona.addEventListener('mouseleave', (ev) => { guia.setAttribute('opacity', 0); tip(ev, null); });
  return h('div', { class: 'g5-chart' }, leyenda(series.map((x) => ({ label: x.nombre, color: x.color }))), svg);
}

/** Medidor semicircular para el puntaje (0-100) con la banda de color. */
export function medidor(valor, { etiqueta = '/100', banda } = {}) {
  const v = Math.max(0, Math.min(100, num(valor) ?? 0)), col = BANDA_COL[banda || bandaDe(v)] || COL.mute;
  const W = 150, R = 58, cx = 75, cy = 70, a = Math.PI * (1 - v / 100);
  const arco = (a0, a1) => `M${cx + R * Math.cos(a0)},${cy - R * Math.sin(a0)} A${R},${R} 0 0 1 ${cx + R * Math.cos(a1)},${cy - R * Math.sin(a1)}`;
  return h('div', { class: 'g5-medidor' }, s('svg', { viewBox: `0 0 ${W} 84`, role: 'img', 'aria-label': `Puntaje ${valor}` },
    s('path', { d: arco(Math.PI, 0), stroke: 'var(--line)', 'stroke-width': 12, fill: 'none', 'stroke-linecap': 'round' }),
    v > 0 ? s('path', { d: arco(Math.PI, a), stroke: col, 'stroke-width': 12, fill: 'none', 'stroke-linecap': 'round' }) : null,
    s('line', { x1: cx + (R - 9) * Math.cos(Math.PI * 0.2), y1: cy - (R - 9) * Math.sin(Math.PI * 0.2), x2: cx + (R + 9) * Math.cos(Math.PI * 0.2), y2: cy - (R + 9) * Math.sin(Math.PI * 0.2), stroke: COL.ok, 'stroke-width': 2, 'stroke-dasharray': '3 2' }),
    s('text', { x: cx, y: cy - 6, 'text-anchor': 'middle', class: 'g5-med-v', fill: col }, valor == null ? '—' : String(valor)),
    s('text', { x: cx, y: cy + 10, 'text-anchor': 'middle', class: 'g5-med-l' }, etiqueta)));
}

/** Barra de avance frente a una meta (indicadores con meta). */
export function avanceMeta({ valor, meta, sentido = '>=', unidad = '' }) {
  const max = unidad === '%' ? 100 : Math.max(num(valor) || 0, num(meta) || 0) * 1.25 || 1;
  const ok = valor == null ? null : sentido === '<=' ? valor <= meta : valor >= meta;
  return h('div', { class: 'g5-avance' },
    h('span', { class: 'g5-barra-p' }, h('i', { style: `width:${Math.min(100, ((num(valor) || 0) / max) * 100)}%;background:${ok == null ? COL.mute : ok ? COL.ok : COL.bad}` }),
      meta != null ? h('b', { class: 'g5-meta', style: `left:${Math.min(100, (meta / max) * 100)}%`, title: `meta ${sentido} ${meta}` }) : null));
}

/** Mini barra de puntaje dentro de una celda. */
export const pildoraPuntaje = (p, banda) => (p == null ? '—' : h('span', { class: 'g5-pp' },
  h('span', { class: 'g5-pp-n', style: `color:${BANDA_COL[banda || bandaDe(p)] || 'inherit'}` }, String(p)),
  h('span', { class: 'g5-pp-b' }, h('i', { style: `width:${Math.max(2, Math.min(100, p))}%;background:${BANDA_COL[banda || bandaDe(p)] || COL.mute}` }))));

/** Etiqueta de color. */
export const etiqueta = (txt, color) => h('span', { class: 'g5-tag', style: `--c:${color || COL.mute}` }, txt ?? '—');

// ---------------------------------------------------------------- tabla interactiva
/**
 * Tabla con búsqueda, filtros, orden por columna y paginación.
 *  columnas: [{ clave, titulo, render?(fila), orden?: 'num'|'texto'|'fecha'|fn(fila), valor?(fila), ancho?, num? }]
 *  buscar:   claves (o funciones) en las que busca el cuadro de texto
 *  filtros:  [{ clave | valor(fila), titulo, opciones?: [[v, t]], todos?: 'Todos' }]
 *  extra:    nodos para la barra de herramientas (botones de descarga, etc.)
 * Devuelve el elemento; .filtrar(clave, valor) y .buscar(texto) permiten que un gráfico filtre la tabla.
 */
export function tablaInteractiva({ columnas, filas, buscar = [], filtros = [], porPagina = 12, orden, extra, vacioTxt = 'Sin resultados.', placeholder = 'Buscar…', filaClase }) {
  const estado = { q: '', f: Object.fromEntries(filtros.map((f) => [f.clave, f.inicial ?? ''])), orden: orden || null, pag: 0 };
  const val = (f, fila) => (f.valor ? f.valor(fila) : fila[f.clave]);
  const caja = h('div', { class: 'g5-tabla' });
  const q = h('input', { type: 'search', class: 'g5-buscar', placeholder, 'aria-label': placeholder,
    oninput: () => { estado.q = q.value; estado.pag = 0; pintar(); } });
  const selects = filtros.map((f) => {
    const ops = f.opciones || [...new Set(filas.map((x) => val(f, x)).filter((v) => v != null && v !== ''))].sort().map((v) => [v, String(v)]);
    const sel = h('select', { 'aria-label': f.titulo, onchange: () => { estado.f[f.clave] = sel.value; estado.pag = 0; pintar(); } },
      h('option', { value: '' }, `${f.titulo}: ${f.todos || 'todos'}`), ops.map(([v, t]) => h('option', { value: v, selected: String(v) === String(estado.f[f.clave]) }, t)));
    sel.dataset.clave = f.clave;
    return sel;
  });
  const cuenta = h('span', { class: 'small mute g5-cuenta' });
  const barra = h('div', { class: 'g5-toolbar' },
    buscar.length ? q : null, ...selects, cuenta, extra ? h('span', { class: 'g5-toolbar-x' }, extra) : null);
  const tbody = h('tbody'), thead = h('thead'), pie = h('div', { class: 'g5-pag' });
  const tabla = h('div', { class: 'g5-scroll' }, h('table', { class: 'g5-t' }, thead, tbody));

  const ordenar = (lista) => {
    if (!estado.orden) return lista;
    const col = columnas.find((c) => c.clave === estado.orden.clave);
    if (!col) return lista;
    const tipo = col.orden || 'texto';
    const k = typeof tipo === 'function' ? tipo : (x) => (col.valor ? col.valor(x) : x[col.clave]);
    const cmp = (a, b) => {
      const va = k(a), vb = k(b);
      if (va == null || va === '') return 1; if (vb == null || vb === '') return -1;
      if (tipo === 'num' || typeof va === 'number') return Number(va) - Number(vb);
      return String(va).localeCompare(String(vb), 'es', { numeric: true });
    };
    const r = [...lista].sort(cmp);
    return estado.orden.dir === 'desc' ? r.reverse() : r;
  };
  const pasa = (x) => {
    for (const f of filtros) { const v = estado.f[f.clave]; if (v !== '' && String(val(f, x)) !== String(v)) return false; }
    if (estado.q.trim()) {
      const t = norm(estado.q);
      return buscar.some((b) => norm(typeof b === 'function' ? b(x) : x[b]).includes(t));
    }
    return true;
  };
  function pintar() {
    thead.replaceChildren(h('tr', {}, columnas.map((c) => {
      const on = estado.orden && estado.orden.clave === c.clave;
      const puede = c.orden !== false && c.titulo;
      return h('th', { class: `${c.num ? 'num' : ''}${puede ? ' ord' : ''}${on ? ' on' : ''}`, style: c.ancho ? `width:${c.ancho}` : null,
        'aria-sort': on ? (estado.orden.dir === 'asc' ? 'ascending' : 'descending') : null,
        onclick: puede ? () => { estado.orden = on && estado.orden.dir === 'asc' ? { clave: c.clave, dir: 'desc' } : on ? null : { clave: c.clave, dir: 'asc' }; pintar(); } : null },
      c.titulo || '', puede ? h('span', { class: 'g5-flecha' }, on ? (estado.orden.dir === 'asc' ? ' ▲' : ' ▼') : ' ↕') : null);
    })));
    const lista = ordenar(filas.filter(pasa));
    const paginas = Math.max(1, Math.ceil(lista.length / porPagina));
    estado.pag = Math.min(estado.pag, paginas - 1);
    const vista = lista.slice(estado.pag * porPagina, (estado.pag + 1) * porPagina);
    tbody.replaceChildren(...(vista.length ? vista.map((x) => h('tr', { class: filaClase ? filaClase(x) || '' : '' },
      columnas.map((c) => h('td', { class: c.num ? 'num' : '' }, c.render ? c.render(x) : (x[c.clave] ?? '—')))))
      : [h('tr', {}, h('td', { colspan: columnas.length }, vacio(vacioTxt)))]));
    cuenta.textContent = lista.length === filas.length ? `${filas.length} registro(s)` : `${lista.length} de ${filas.length}`;
    pie.replaceChildren(...(paginas > 1 ? [
      h('button', { type: 'button', class: 'ghost', disabled: estado.pag === 0, onclick: () => { estado.pag--; pintar(); } }, '‹ Anterior'),
      h('span', { class: 'small mute' }, `Página ${estado.pag + 1} de ${paginas}`),
      h('button', { type: 'button', class: 'ghost', disabled: estado.pag >= paginas - 1, onclick: () => { estado.pag++; pintar(); } }, 'Siguiente ›'),
      h('select', { 'aria-label': 'Filas por página', onchange: (ev) => { porPagina = Number(ev.target.value); estado.pag = 0; pintar(); } },
        [10, 12, 25, 50, 100].map((n) => h('option', { value: n, selected: n === porPagina }, `${n} por página`))),
    ] : []));
    caja.lista = lista;
  }
  caja.append(barra, tabla, pie);
  caja.filtrar = (clave, valor) => {
    estado.f[clave] = valor ?? ''; estado.pag = 0;
    const sel = selects.find((x) => x.dataset.clave === clave);
    if (sel) sel.value = valor ?? '';
    pintar();
  };
  caja.buscar = (t) => { q.value = t || ''; estado.q = q.value; estado.pag = 0; pintar(); };
  caja.visibles = () => caja.lista || [];
  pintar();
  return caja;
}

// ---------------------------------------------------------------- estilos (prefijo g5-, no tocan a otros grupos)
export const ESTILO_UI = `
.g5-panel{margin-top:14px}.g5-panel h3{margin:0;font-size:15.5px}.g5-panel-h{display:flex;justify-content:space-between;align-items:flex-start;gap:12px;margin-bottom:12px;flex-wrap:wrap}
.g5-panel-h p{margin:2px 0 0}.g5-acciones{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.g5-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(var(--g5-min),100%),1fr));gap:14px;align-items:start}
.g5-grid>.g5-panel{margin-top:0}
.g5-kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}
.g5-kpi{display:flex;flex-direction:column;gap:2px;text-align:left;font:inherit;color:var(--ink);background:var(--panel);border:1px solid var(--line);border-left:4px solid var(--c,var(--navy));border-radius:var(--r);padding:11px 13px;box-shadow:var(--sh);min-width:0}
.g5-kpi.t-ok{--c:#16a34a}.g5-kpi.t-warn{--c:#d97706}.g5-kpi.t-bad{--c:#dc2626}.g5-kpi.t-brand{--c:var(--brand)}.g5-kpi.t-gold{--c:var(--gold)}.g5-kpi.t-mute{--c:#94a3b8}
.g5-kpi.clic{cursor:pointer;transition:transform .12s var(--ease-out),box-shadow .12s}.g5-kpi.clic:hover{transform:translateY(-1px);box-shadow:0 6px 18px rgba(12,32,54,.08)}
.g5-kpi.sel{outline:2px solid var(--c);outline-offset:-1px;background:color-mix(in srgb,var(--c) 7%,var(--panel))}
.g5-kpi-l{font-size:12px;color:var(--mute);line-height:1.3}.g5-kpi-v{font-size:25px;font-weight:750;line-height:1.15;color:var(--c,var(--ink))}.g5-kpi-v small{font-size:13px;font-weight:500;color:var(--mute);margin-left:2px}
.g5-kpi-s{font-size:11.5px;color:var(--mute)}.g5-kpi-bar{height:4px;background:var(--line);border-radius:3px;overflow:hidden;margin-top:5px}.g5-kpi-bar i{display:block;height:100%;background:var(--c)}
.g5-chips{display:flex;flex-wrap:wrap;gap:6px}.g5-chip{font:inherit;font-size:13px;padding:5px 11px;border-radius:99px;border:1px solid var(--line);background:var(--panel);color:var(--ink);cursor:pointer;display:inline-flex;gap:6px;align-items:center}
.g5-chip:hover{border-color:var(--mute)}.g5-chip.on{background:var(--brand);border-color:var(--brand);color:#fff}.g5-chip-n{font-size:11px;padding:0 6px;border-radius:99px;background:var(--bg);color:var(--mute)}.g5-chip.on .g5-chip-n{background:rgba(255,255,255,.2);color:#fff}
.g5-ley{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:12.5px;color:var(--mute);margin:2px 0 8px}.g5-ley>*{display:inline-flex;align-items:center;gap:6px;font:inherit;background:none;border:0;padding:2px 0;color:inherit}
.g5-ley .clic{cursor:pointer}.g5-ley .clic:hover{color:var(--ink)}.g5-ley i{width:10px;height:10px;border-radius:3px;display:inline-block}.g5-ley b{color:var(--ink)}
.g5-nav{position:sticky;top:0;z-index:4;display:flex;gap:4px;flex-wrap:wrap;padding:8px 10px;margin-top:14px;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:blur(6px);border:1px solid var(--line);border-radius:var(--r)}
.g5-nav a{font-size:12.5px;padding:4px 10px;border-radius:99px;color:var(--ink)}.g5-nav a:hover{background:var(--panel);color:var(--brand)}
.g5-vacio{color:var(--mute);text-align:center;padding:22px;font-size:14px}
.g5-dona-box{display:flex;align-items:center;gap:16px;flex-wrap:wrap}.g5-dona{width:150px;height:150px;flex:none}.g5-dona .seg{transition:stroke-width .12s}.g5-dona .seg.clic{cursor:pointer}.g5-dona .seg:hover{stroke-width:32}
.g5-dona-v{font-size:26px;font-weight:750;fill:var(--ink)}.g5-dona-l{font-size:11px;fill:var(--mute)}.g5-dona-box .g5-ley{flex-direction:column;gap:6px;margin:0}
.g5-barras{display:grid;gap:6px}.g5-barra{display:grid;grid-template-columns:minmax(110px,34%) 1fr 52px;gap:10px;align-items:center;font:inherit;font-size:13px;color:var(--ink);background:none;border:0;padding:3px 4px;border-radius:6px;text-align:left}
.g5-barra.clic{cursor:pointer}.g5-barra.clic:hover{background:var(--bg)}.g5-barra-l{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.g5-barra-l small{display:block;font-size:11px;color:var(--mute);overflow:hidden;text-overflow:ellipsis}
.g5-barra-p{position:relative;height:12px;background:var(--line);border-radius:6px;overflow:visible;display:block}.g5-barra-p>i{display:block;height:100%;border-radius:6px;transition:width .4s var(--ease-out)}
.g5-barra-p.stack{display:flex;overflow:hidden;width:var(--w,100%)}.g5-barra-p.stack>i{border-radius:0}.g5-barra-v{text-align:right;font-variant-numeric:tabular-nums;font-weight:600}
.g5-meta{position:absolute;top:-4px;bottom:-4px;width:0;border-left:2px dashed #16a34a}
.g5-cols{display:flex;align-items:flex-end;gap:6px;height:calc(var(--alto) + 40px)}.g5-col{flex:1;display:flex;flex-direction:column;align-items:center;gap:4px;font:inherit;background:none;border:0;padding:0;color:var(--ink);min-width:0}
.g5-col.clic{cursor:pointer}.g5-col-p{height:var(--alto);width:100%;max-width:46px;display:flex;align-items:flex-end;background:var(--bg);border-radius:6px 6px 2px 2px}.g5-col-p i{display:block;width:100%;border-radius:6px 6px 2px 2px;transition:height .4s var(--ease-out)}
.g5-col:hover .g5-col-p i{filter:brightness(1.1)}.g5-col-v{font-size:12px;font-weight:600;min-height:16px}.g5-col-l{font-size:11.5px;color:var(--mute);white-space:nowrap}
.g5-chart{position:relative}.g5-lineas{width:100%;height:auto;display:block}.g5-lineas .grid{stroke:var(--line)}.g5-lineas .eje{fill:var(--mute);font-size:11px}.g5-lineas .ref{stroke-dasharray:5 4;stroke-width:1.5}
.g5-lineas .guia{stroke:var(--mute);stroke-dasharray:3 3}.g5-lineas .pt{stroke:var(--panel);stroke-width:1.5}
.g5-medidor svg{width:150px;height:auto;display:block}.g5-med-v{font-size:28px;font-weight:800}.g5-med-l{font-size:11px;fill:var(--mute)}
.g5-avance{min-width:120px}.g5-avance .g5-barra-p{height:9px}
.g5-pp{display:inline-flex;align-items:center;gap:8px;min-width:96px}.g5-pp-n{font-weight:750;font-variant-numeric:tabular-nums;min-width:22px;text-align:right}.g5-pp-b{flex:1;height:6px;background:var(--line);border-radius:4px;overflow:hidden;min-width:50px}.g5-pp-b i{display:block;height:100%}
.g5-tag{display:inline-flex;align-items:center;gap:5px;padding:1px 9px;border-radius:99px;font-size:12px;font-weight:600;white-space:nowrap;color:var(--c);background:color-mix(in srgb,var(--c) 11%,transparent);border:1px solid color-mix(in srgb,var(--c) 30%,transparent)}
.g5-tag::before{content:"";width:6px;height:6px;border-radius:50%;background:var(--c)}
.g5-toolbar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:10px}.g5-toolbar select{width:auto;max-width:230px;padding:7px 10px;font-size:13px}
.g5-buscar{flex:1 1 220px;max-width:340px;padding:8px 12px 8px 32px;font-size:13.5px;background:var(--panel) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='16' height='16' fill='none' stroke='%235a6a7e' stroke-width='2' stroke-linecap='round'%3E%3Ccircle cx='7' cy='7' r='5'/%3E%3Cpath d='m14 14-3.5-3.5'/%3E%3C/svg%3E") 10px center no-repeat}
.g5-cuenta{margin-left:auto}.g5-toolbar-x{display:flex;gap:8px;flex-wrap:wrap}
.g5-scroll{overflow-x:auto;border:1px solid var(--line);border-radius:10px}.g5-t{width:100%;border-collapse:collapse;font-size:13.5px;margin:0}
.g5-t th{position:sticky;top:0;background:var(--bg);text-align:left;font-size:11.5px;text-transform:uppercase;letter-spacing:.03em;color:var(--mute);padding:9px 10px;border-bottom:1px solid var(--line);white-space:nowrap;user-select:none}
.g5-t th.ord{cursor:pointer}.g5-t th.ord:hover,.g5-t th.on{color:var(--ink)}.g5-flecha{font-size:10px;opacity:.55}.g5-t th.on .g5-flecha{opacity:1;color:var(--brand)}
.g5-t td{padding:9px 10px;border-bottom:1px solid var(--line);vertical-align:top}.g5-t tbody tr:last-child td{border-bottom:0}.g5-t tbody tr:hover td{background:color-mix(in srgb,var(--gold) 6%,transparent)}
.g5-t .num{text-align:right;font-variant-numeric:tabular-nums}.g5-t tr.fila-bad td:first-child{box-shadow:inset 3px 0 0 #dc2626}.g5-t tr.fila-warn td:first-child{box-shadow:inset 3px 0 0 #d97706}
.g5-t .sub{display:block;font-size:12px;color:var(--mute)}
.g5-t td button{padding:5px 10px;font-size:12.5px;white-space:nowrap}.g5-t td .row{flex-wrap:nowrap}
.g5-pag{display:flex;gap:10px;align-items:center;justify-content:flex-end;margin-top:10px;flex-wrap:wrap}.g5-pag select{width:auto;padding:5px 8px;font-size:12.5px}
.g5-tip{position:fixed;z-index:99;pointer-events:none;background:#0f1e32;color:#fff;font-size:12px;padding:6px 9px;border-radius:7px;box-shadow:0 6px 18px rgba(0,0,0,.18);opacity:0;transition:opacity .08s;max-width:320px}.g5-tip-t{font-weight:700}
.g5-grid{margin-top:14px}.g5-nw{white-space:nowrap}
/* The platform styles every <button> as a maroon pill: the chart rows, legends, chips and KPI cards opt out here. */
button.g5-barra,button.g5-col,.g5-ley button,button.g5-chip,.g5-sub button,button.g5-kpi{box-shadow:none;overflow:visible;transform:none}
button.g5-barra:hover:not(:disabled),button.g5-col:hover:not(:disabled),.g5-ley button:hover:not(:disabled){background:none;box-shadow:none;transform:none;color:var(--ink)}
button.g5-barra.clic:hover:not(:disabled){background:var(--bg)}
button.g5-chip:hover:not(:disabled){background:var(--panel);color:var(--ink);border-color:var(--mute);box-shadow:none;transform:none}
button.g5-chip.on,button.g5-chip.on:hover:not(:disabled){background:var(--brand);color:#fff;border-color:var(--brand)}
button.g5-kpi{background:var(--panel);font-weight:400}
button.g5-kpi:hover:not(:disabled){background:var(--panel);color:var(--ink);transform:translateY(-1px);box-shadow:0 6px 18px rgba(12,32,54,.08)}
button.g5-kpi.sel,button.g5-kpi.sel:hover:not(:disabled){background:color-mix(in srgb,var(--c) 7%,var(--panel))}
@media (max-width:760px){.g5-barra{grid-template-columns:1fr 1fr 44px}}
`;
