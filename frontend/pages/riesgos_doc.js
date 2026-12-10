// G2 · Evaluación documental: pestañas «Dashboard de riesgos» y «Matriz de riesgos».
// Ambas leen la MISMA fuente: /api/g2/hallazgos (riesgos que el agente identificó al analizar documentos institucionales
// a través de n8n). No hay datos de ejemplo: sin evaluaciones, se muestra el estado vacío.
import { h, alertBox, spinner, fmtTime } from '../components/ui.js';
import { session, whoami } from '../services/api.js';
import { loginForm } from './revision.js';
import { visionGeneral } from './riesgos_vision.js';

const VACIO = 'Aún no se han identificado riesgos. Ejecute una evaluación documental para visualizar los resultados';
const SEV = { C: 'Crítico', H: 'Alto', M: 'Medio', L: 'Bajo' };
const SEV_ORDEN = ['C', 'H', 'M', 'L'];
// Orden fijo de áreas = orden de colores (el color sigue al área, no a su posición en el ranking).
const AREAS = ['Administración', 'Tecnologías de la información', 'Seguridad informática', 'Área académica', 'Recursos humanos',
  'Gestión documental', 'Investigación', 'Bienestar universitario', 'Otras áreas'];
const ESTADO = { en_curso: 'En curso', completada: 'Completada', con_errores: 'Completada con errores', fallida: 'Fallida' };
const canon = (s) => String(s ?? '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
const SVG = 'http://www.w3.org/2000/svg';
const s = (tag, attrs = {}, ...kids) => {
  const el = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) if (v != null) el.setAttribute(k, v);
  for (const k of kids.flat()) if (k != null) el.append(k.nodeType ? k : document.createTextNode(k));
  return el;
};

async function pedir(url, opts = {}) {
  const headers = opts.form ? {} : { 'content-type': 'application/json' };
  if (opts.auth) headers.Authorization = 'Bearer ' + session.token;
  const r = await fetch(url, { method: opts.method || (opts.body || opts.form ? 'POST' : 'GET'), headers, body: opts.form || (opts.body ? JSON.stringify(opts.body) : undefined) });
  const text = await r.text();
  let data; try { data = JSON.parse(text); } catch { data = { error: text.slice(0, 300) }; }
  if (r.status === 401) { session.token = null; session.user = null; }
  if (!r.ok) throw new Error(data.error || (typeof data.detail === 'string' ? data.detail : `HTTP ${r.status}`));
  return data;
}

// Estado compartido por las dos pestañas: mismos datos y mismos filtros.
export function crearEstadoDoc() {
  return { evaluaciones: null, hallazgos: null, enCurso: false, error: null,
    f: { evaluacion: '', area: '', severidad: '', q: '', orden: 'criticidad' }, sondeo: null };
}

async function cargar(st) {
  try {
    const [ev, ha] = await Promise.all([pedir('/api/g2/evaluaciones'), pedir('/api/g2/hallazgos')]);
    st.evaluaciones = ev.evaluaciones; st.enCurso = ev.enCurso; st.hallazgos = ha.hallazgos; st.error = null;
  } catch (e) { st.error = e.message; }
}

// Opciones con datos: cada filtro ofrece solo valores que tienen riesgos, según lo elegido en los otros dos.
function opciones(st) {
  const hs = st.hallazgos || [];
  const { evaluacion, area, severidad } = st.f;
  const pasa = (x, sin) => (sin === 'evaluacion' || !evaluacion || x.evaluacion_id === evaluacion)
    && (sin === 'area' || !area || x.area === area) && (sin === 'severidad' || !severidad || x.severidad === severidad);
  const con = (sin, campo) => new Set(hs.filter((x) => pasa(x, sin)).map((x) => x[campo]));
  const ev = con('evaluacion', 'evaluacion_id'), ar = con('area', 'area'), se = con('severidad', 'severidad');
  return {
    evaluaciones: (st.evaluaciones || []).filter((e) => ev.has(e.id)),
    areas: AREAS.filter((a) => ar.has(a)),
    niveles: SEV_ORDEN.filter((c) => se.has(c)),
  };
}
// Si una selección se quedó sin datos (p. ej. tras borrar una evaluación), vuelve a «Todas».
function ajustar(st) {
  const o = opciones(st);
  if (st.f.evaluacion && !o.evaluaciones.some((e) => e.id === st.f.evaluacion)) st.f.evaluacion = '';
  if (st.f.area && !o.areas.includes(st.f.area)) st.f.area = '';
  if (st.f.severidad && !o.niveles.includes(st.f.severidad)) st.f.severidad = '';
}

function aplicar(st, { conTexto = false } = {}) {
  ajustar(st);
  const { evaluacion, area, severidad, q, orden } = st.f;
  const t = canon(q).trim();
  const lista = (st.hallazgos || []).filter((x) => (!evaluacion || x.evaluacion_id === evaluacion) && (!area || x.area === area)
    && (!severidad || x.severidad === severidad)
    && (!conTexto || !t || canon([x.codigo, x.area, x.riesgo, x.descripcion, x.activo, x.causa, x.clausula, x.control_codigo, x.tratamiento].join(' ')).includes(t)));
  const crit = (a, b) => b.nivel - a.nivel || b.impacto - a.impacto || b.probabilidad - a.probabilidad || a.codigo.localeCompare(b.codigo);
  return lista.sort(orden === 'criticidad_asc' ? (a, b) => -crit(a, b) : orden === 'id' ? (a, b) => a.codigo.localeCompare(b.codigo) : crit);
}

function filtros(st, onCambio, { conTexto = false } = {}) {
  const sel = (key, label, opciones) => h('label', { class: 'g2-filtro' }, h('span', { class: 'small mute' }, label),
    h('select', { onchange: (e) => { st.f[key] = e.target.value; onCambio(); } },
      ...opciones.map(([v, t]) => h('option', { value: v, selected: st.f[key] === v }, t))));
  ajustar(st);
  const o = opciones(st);
  return h('div', { class: 'row g2-filtros' },
    sel('evaluacion', 'Fecha de evaluación', [['', 'Todas'], ...o.evaluaciones.map((e) => [e.id, `${e.fecha_evaluacion} · ${e.titulo}`])]),
    sel('area', 'Área institucional', [['', 'Todas'], ...o.areas.map((a) => [a, a])]),
    sel('severidad', 'Nivel de riesgo', [['', 'Todos'], ...o.niveles.map((c) => [c, SEV[c]])]),
    conTexto ? sel('orden', 'Orden', [['criticidad', 'Más crítico primero'], ['criticidad_asc', 'Menos crítico primero'], ['id', 'Por ID']]) : null,
    conTexto ? h('label', { class: 'g2-filtro', style: 'flex:1;min-width:200px' }, h('span', { class: 'small mute' }, 'Buscar'),
      h('input', { type: 'search', value: st.f.q, placeholder: 'ID, riesgo, activo, control…', oninput: (e) => { st.f.q = e.target.value; onCambio({ soloTabla: true }); } })) : null);
}

const sevPill = (c) => h('span', { class: `g2-sev g2-sev-${c}` }, h('i'), SEV[c]);

// ---------------------------------------------------------------- Ejecutar una evaluación documental
function panelEvaluacion(st, recargar) {
  const box = h('div', { class: 'card' });
  const pintar = async () => {
    const me = session.token ? await whoami().catch(() => null) : null;
    const lista = st.evaluaciones || [];
    const cab = h('div', { class: 'row', style: 'justify-content:space-between' }, h('h2', { style: 'margin:0' }, 'Evaluación documental'),
      me ? h('span', { class: 'small mute' }, `${me.user} · ${me.role} `, h('button', { class: 'ghost', onclick: () => { session.token = null; session.user = null; pintar(); } }, 'Cerrar sesión')) : null);
    const intro = h('p', { class: 'small mute' }, 'Sube documentos institucionales de la UNSA (PDF, Word, Excel o texto). El agente de riesgos los analiza por secciones mediante n8n, ',
      'con la norma ISO/IEC 27701:2025 de su base de conocimiento, y registra cada riesgo con su evidencia. Una cita solo se marca como verificada si aparece textualmente en el documento.');
    let form;
    if (!me) {
      form = h('div', {}, h('p', { class: 'small' }, 'Para ejecutar una evaluación inicia sesión (usa la clave de Gemini del equipo G2).'));
      loginForm(form, pintar);
    } else {
      const out = h('div');
      const hoy = new Date().toLocaleDateString('en-CA', { timeZone: 'America/Lima' });
      form = h('form', { class: 'g2-eval-form' },
        h('label', {}, 'Título', h('input', { name: 'titulo', required: true, maxlength: 120, placeholder: 'Ej.: Documentos de riesgos UNSA 2026' })),
        h('label', {}, 'Fecha de evaluación (corte)', h('input', { name: 'fecha', type: 'date', required: true, value: hoy })),
        h('label', {}, 'Documentos (hasta 15, 8 MB c/u)', h('input', { name: 'documentos', type: 'file', multiple: true, required: true, accept: '.pdf,.docx,.xlsx,.txt,.md,.csv' })),
        h('button', { type: 'submit', disabled: st.enCurso }, st.enCurso ? 'Hay una evaluación en curso…' : 'Ejecutar evaluación documental'), out);
      form.addEventListener('submit', async (ev) => {
        ev.preventDefault();
        const files = form.elements.documentos.files;
        if (files.length > 15) { out.replaceChildren(alertBox('bad', 'Se admiten hasta 15 documentos.')); return; }
        const fd = new FormData();
        fd.append('titulo', form.elements.titulo.value.trim());
        fd.append('fecha', form.elements.fecha.value);
        for (const f of files) fd.append('documentos', f, f.name);
        out.replaceChildren(spinner('Subiendo y leyendo documentos…'));
        try {
          const r = await pedir('/api/g2/evaluaciones', { auth: true, form: fd });
          st.enCurso = true;
          out.replaceChildren(alertBox('info', `Evaluación iniciada: ${r.secciones} sección(es) de ${r.documentos.length} documento(s). Puede tardar varios minutos; esta pestaña se actualiza sola.`));
          seguir(r.id);
        } catch (e) { out.replaceChildren(alertBox('bad', e.message)); }
      });
    }
    const filas = lista.map((e) => {
      const pct = e.secciones_total ? Math.round((100 * e.secciones_hechas) / e.secciones_total) : 0;
      return h('tr', {},
        h('td', {}, e.fecha_evaluacion), h('td', {}, e.titulo, h('div', { class: 'small mute' }, `${e.documentos.length} documento(s) · ${e.creado_por} · ${fmtTime(e.creado)}`)),
        h('td', {}, e.estado === 'en_curso'
          ? h('div', {}, h('div', { class: 'g2-progreso' }, h('i', { style: `width:${pct}%` })), h('span', { class: 'small' }, `${e.secciones_hechas}/${e.secciones_total} secciones`))
          : ESTADO[e.estado] || e.estado),
        h('td', {}, String(e.hallazgos)), h('td', {}, e.errores ? `${e.errores} sección(es) con error` : '—'),
        h('td', {}, me?.role === 'DPO' && e.estado !== 'en_curso' ? h('button', { class: 'ghost', onclick: async () => {
          if (!confirm(`¿Eliminar la evaluación «${e.titulo}» y sus ${e.hallazgos} riesgo(s)?`)) return;
          try { await pedir(`/api/g2/evaluaciones/${e.id}`, { auth: true, method: 'DELETE' }); await recargar(); } catch (x) { alert(x.message); }
        } }, 'Eliminar') : ''));
    });
    box.replaceChildren(cab, intro, form, lista.length
      ? h('div', { class: 'g2-table', style: 'margin-top:14px' }, h('table', {}, h('thead', {}, h('tr', {}, ...['Fecha', 'Evaluación', 'Estado', 'Riesgos', 'Errores', ''].map((t) => h('th', {}, t)))), h('tbody', {}, ...filas)))
      : null);
  };
  const seguir = (id) => {
    clearInterval(st.sondeo);
    st.sondeo = setInterval(async () => {
      if (!box.isConnected) { clearInterval(st.sondeo); return; }
      try {
        const d = await pedir(`/api/g2/evaluaciones/${id}`);
        if (d.estado !== 'en_curso') { clearInterval(st.sondeo); await recargar(); return; }
        await cargar(st); pintar();
      } catch { clearInterval(st.sondeo); }
    }, 5000);
  };
  const activa = (st.evaluaciones || []).find((e) => e.estado === 'en_curso');
  if (activa) seguir(activa.id);
  pintar();
  return box;
}

// ---------------------------------------------------------------- Dashboard
function kpis(lista) {
  const n = (c) => lista.filter((x) => x.severidad === c).length;
  const tile = (label, valor, c) => h('div', { class: 'card g2-kpi' }, h('span', { class: 'small mute' }, c ? sevPill(c) : label), h('strong', {}, String(valor)));
  return h('div', { class: 'g2-kpis' }, tile('Total de riesgos identificados', lista.length), ...SEV_ORDEN.map((c) => tile(SEV[c], n(c), c)));
}

function barras(lista) {
  let todos = false;
  const box = h('div');
  const pintar = () => {
    const vista = todos ? lista : lista.slice(0, 15);
    box.replaceChildren(
      h('div', { class: 'g2-barras', role: 'list' }, ...vista.map((x) => h('div', { class: 'g2-barra', role: 'listitem', tabindex: 0,
        title: `${x.codigo} · ${x.riesgo}\nÁrea: ${x.area}\nImpacto ${x.impacto} × probabilidad ${x.probabilidad} = ${x.nivel} (${SEV[x.severidad]})` },
        h('span', { class: 'g2-barra-lbl' }, h('b', {}, x.codigo), ' ', x.riesgo),
        h('span', { class: 'g2-barra-pista' }, h('i', { class: `g2-fill-${x.severidad}`, style: `width:${(x.nivel / 16) * 100}%` })),
        h('span', { class: 'g2-barra-val' }, `I${x.impacto} × P${x.probabilidad} = `, h('b', {}, String(x.nivel)), ' ', sevPill(x.severidad))))),
      lista.length > 15 ? h('button', { class: 'ghost', style: 'margin-top:8px', onclick: () => { todos = !todos; pintar(); } }, todos ? 'Ver solo los 15 más críticos' : `Ver los ${lista.length} riesgos`) : null);
  };
  pintar();
  return box;
}

function dona(lista) {
  const total = lista.length;
  const datos = AREAS.map((a, i) => ({ a, i, n: lista.filter((x) => x.area === a).length })).filter((d) => d.n);
  const max = Math.max(...datos.map((d) => d.n));
  const R = 80, r = 52, C = 100;
  const punto = (ang, rad) => [C + rad * Math.sin(ang), C - rad * Math.cos(ang)];
  let ang = 0;
  const arcos = datos.map((d) => {
    const a0 = ang, a1 = ang + (2 * Math.PI * d.n) / total; ang = a1;
    const lbl = `${d.a}: ${d.n} riesgo(s), ${((100 * d.n) / total).toFixed(1)} %`;
    if (datos.length === 1) return s('g', {}, s('title', {}, lbl), s('circle', { cx: C, cy: C, r: (R + r) / 2, fill: 'none', 'stroke-width': R - r, class: `g2-area-${d.i}` }));
    const big = a1 - a0 > Math.PI ? 1 : 0;
    const [x0, y0] = punto(a0, R), [x1, y1] = punto(a1, R), [x2, y2] = punto(a1, r), [x3, y3] = punto(a0, r);
    return s('path', { d: `M${x0} ${y0}A${R} ${R} 0 ${big} 1 ${x1} ${y1}L${x2} ${y2}A${r} ${r} 0 ${big} 0 ${x3} ${y3}Z`, class: `g2-area-${d.i} g2-arco` }, s('title', {}, lbl));
  });
  const svg = s('svg', { viewBox: '0 0 200 200', class: 'g2-dona', role: 'img', 'aria-label': 'Distribución de riesgos por área institucional' },
    ...arcos, s('text', { x: C, y: C - 2, 'text-anchor': 'middle', class: 'g2-dona-total' }, String(total)),
    s('text', { x: C, y: C + 16, 'text-anchor': 'middle', class: 'g2-dona-sub' }, 'riesgos'));
  const leyenda = h('ul', { class: 'g2-leyenda' }, ...[...datos].sort((a, b) => b.n - a.n).map((d) => h('li', { class: d.n === max ? 'g2-top' : '' },
    h('i', { class: `g2-area-${d.i}` }), h('span', {}, d.a), h('b', {}, String(d.n)), h('span', { class: 'small mute' }, `${((100 * d.n) / total).toFixed(1)} %`),
    d.n === max ? h('span', { class: 'badge b-parcial' }, 'Concentra más riesgos') : null)));
  return h('div', { class: 'g2-dona-box' }, svg, leyenda);
}

export async function dashboardRiesgos(st, irAMatriz, ir) {
  const root = h('div');
  const recargar = async () => { await cargar(st); pintar(); };
  const pintar = () => {
    if (st.error) { root.replaceChildren(alertBox('bad', `La evaluación documental no está disponible: ${st.error}`)); return; }
    const lista = aplicar(st);
    const hay = (st.hallazgos || []).length > 0;
    const graficos = !hay ? h('div', { class: 'card g2-vacio' }, h('p', {}, VACIO))
      : !lista.length ? h('div', { class: 'card g2-vacio' }, h('p', {}, 'Ningún riesgo coincide con los filtros seleccionados.'))
        : h('div', {},
          kpis(lista),
          h('div', { class: 'grid g2', style: 'margin-top:14px;align-items:start' },
            h('div', { class: 'card' }, h('h2', {}, 'Riesgos según impacto y criticidad'),
              h('p', { class: 'small mute' }, 'De más a menos peligroso. Nivel = impacto × probabilidad en la matriz 4x4 (Bajo 1-3, Medio 4-7, Alto 8-11, Crítico 12-16).'),
              barras(lista), h('button', { class: 'ghost', style: 'margin-top:10px', onclick: irAMatriz }, 'Ver el detalle en la Matriz de riesgos')),
            h('div', { class: 'card' }, h('h2', {}, 'Distribución de riesgos por área'),
              h('p', { class: 'small mute' }, 'Cantidad y porcentaje de riesgos por área institucional de la UNSA.'), dona(lista))));
    root.replaceChildren(hay ? filtros(st, pintar) : '', graficos, h('div', { style: 'margin-top:14px' }, panelEvaluacion(st, recargar)));
  };
  root.append(h('div', { class: 'card' }, spinner('Cargando resultados del agente…')));
  const [general] = await Promise.all([visionGeneral({ ir }), cargar(st)]);
  pintar();
  // Arriba la visión general (registro, plan e inventario); abajo los resultados de la evaluación documental del agente.
  return h('div', {}, general,
    h('h2', { style: 'margin:22px 0 4px' }, 'Evaluación documental'),
    h('p', { class: 'small mute', style: 'margin-top:0' }, 'Riesgos que el agente identificó al analizar documentos institucionales (la misma fuente que la Matriz de riesgos).'),
    root);
}

// ---------------------------------------------------------------- Matriz
// Columnas de la Matriz con su ancho (%): la tabla entra completa en la pantalla, sin desplazamiento horizontal.
const COLS = [['ID', 8], ['Área', 11], ['Riesgo identificado', 12], ['Activo', 10], ['Causa', 12],
  ['Nivel', 8], ['Cláusula y control', 11], ['Evidencia documental', 12], ['Tratamiento', 11], ['', 5]];

function detalle(x) {
  return h('div', { class: 'g2-detalle' },
    h('p', {}, h('strong', {}, 'Descripción completa. '), x.descripcion),
    h('p', {}, h('strong', {}, `Relación con ISO/IEC 27701:2025 (cláusula ${x.clausula}${x.control_codigo ? `, control ${x.control_codigo} ${x.control_nombre || ''}` : ''}). `), x.justificacion),
    h('p', {}, h('strong', {}, 'Tratamiento recomendado. '), x.tratamiento),
    h('div', {}, h('strong', {}, 'Evidencia documental'), (x.evidencias || []).length
      ? h('ul', {}, ...x.evidencias.map((e) => h('li', {}, `«${e.cita}» `, h('span', { class: 'small mute' }, `${e.documento} · ${e.seccion} `),
        h('span', { class: `badge ${e.verificada ? 'b-ok' : 'b-parcial'}` }, e.verificada ? 'Cita verificada en el documento' : 'Cita no encontrada textualmente'))))
      : h('p', { class: 'small mute' }, 'El agente no citó evidencia.')),
    x.valoracion_documento ? h('p', { class: 'small' }, `Valoración del propio documento (otra escala): ${x.valoracion_documento}`) : null,
    h('p', { class: 'small mute' }, `Evaluación: ${x.evaluacion} · ${x.fecha_evaluacion}`));
}

export async function matrizRiesgos(st) {
  const root = h('div');
  const tablaBox = h('div');
  const abiertos = new Set();
  const exportar = (fmt) => {
    const p = new URLSearchParams();
    for (const k of ['evaluacion', 'area', 'severidad', 'q']) if (st.f[k]) p.set(k, st.f[k]);
    location.href = `/api/g2/hallazgos/exportar/${fmt}?${p}`;
  };
  const pintarTabla = () => {
    const lista = aplicar(st, { conTexto: true });
    if (!lista.length) { tablaBox.replaceChildren(h('div', { class: 'card g2-vacio' }, h('p', {}, 'Ningún riesgo coincide con la búsqueda o los filtros.'))); return; }
    const corto = (t, n = 110) => (t && t.length > n ? t.slice(0, n) + '…' : t);
    const filas = lista.flatMap((x) => {
      const ver = abiertos.has(x.id);
      const ev = x.evidencias?.[0];
      return [h('tr', {},
        h('td', {}, h('b', {}, x.codigo)), h('td', {}, x.area), h('td', {}, x.riesgo), h('td', {}, corto(x.activo)), h('td', {}, corto(x.causa)),
        h('td', {}, sevPill(x.severidad), h('div', { class: 'small mute' }, `${x.impacto} × ${x.probabilidad} = ${x.nivel} / 16`)),
        h('td', {}, h('div', {}, `Cláusula ${x.clausula}`), x.control_codigo ? h('div', { class: 'small' }, `${x.control_codigo} ${x.control_nombre || ''}`) : h('div', { class: 'small mute' }, 'Sin control respaldado')),
        h('td', {}, ev ? h('span', {}, `«${corto(ev.cita, 90)}» `, h('span', { class: `badge ${x.evidencia_verificada ? 'b-ok' : 'b-parcial'}` }, x.evidencia_verificada ? 'Verificada' : 'No verificada')) : h('span', { class: 'mute' }, '—')),
        h('td', {}, corto(x.tratamiento)),
        h('td', {}, h('button', { class: 'ghost g2-ver', title: ver ? 'Ocultar detalle' : 'Ver detalle', 'aria-expanded': String(ver), onclick: () => { ver ? abiertos.delete(x.id) : abiertos.add(x.id); pintarTabla(); } }, ver ? 'Ocultar' : 'Ver'))),
      ver ? h('tr', { class: 'g2-fila-detalle' }, h('td', { colspan: COLS.length }, detalle(x))) : null].filter(Boolean);
    });
    tablaBox.replaceChildren(h('p', { class: 'small mute' }, `${lista.length} riesgo(s).`),
      h('div', { class: 'g2-table g2-matriz g2-matriz-ajustada' }, h('table', {}, h('colgroup', {}, ...COLS.map(([, w]) => h('col', { style: `width:${w}%` }))),
        h('thead', {}, h('tr', {}, ...COLS.map(([c]) => h('th', {}, c)))), h('tbody', {}, ...filas))));
  };
  const pintar = (o = {}) => {
    if (o.soloTabla) { pintarTabla(); return; }
    if (st.error) { root.replaceChildren(alertBox('bad', `La evaluación documental no está disponible: ${st.error}`)); return; }
    if (!(st.hallazgos || []).length) { root.replaceChildren(h('div', { class: 'card g2-vacio' }, h('p', {}, VACIO))); return; }
    root.replaceChildren(
      h('div', { class: 'row', style: 'justify-content:space-between;align-items:flex-end' }, filtros(st, pintar, { conTexto: true }),
        h('div', { class: 'row' }, h('button', { type: 'button', onclick: () => exportar('xlsx') }, 'Exportar a Excel'),
          h('button', { type: 'button', class: 'ghost', onclick: () => exportar('pdf') }, 'Exportar a PDF'))),
      tablaBox);
    pintarTabla();
  };
  root.append(h('div', { class: 'card' }, spinner('Cargando la matriz…')));
  await cargar(st);
  pintar();
  return root;
}
