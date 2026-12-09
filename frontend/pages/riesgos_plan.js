// G2 · Pestaña «Plan de tratamiento». Lee /api/g2/plan: acciones del registro 2024-2026 (Gestitel + seguimiento de G2).
// Mismos IDs que el Registro y los Avisos (código de riesgo G2-R… y de plan G2-PT…). Solo lectura.
import { h, alertBox, spinner } from '../components/ui.js';
import { SEV, NOTA, ESCALA_TXT, enlace } from './riesgos_comun.js';

const ESTADOS = { cerrado: 'Cerrado', en_curso: 'En curso', pendiente: 'Pendiente', vencido: 'Vencido', reprogramado: 'Reprogramado', aceptado: 'Aceptado' };
const ORDEN_ESTADOS = ['vencido', 'pendiente', 'en_curso', 'reprogramado', 'cerrado', 'aceptado'];
const APILADO = ['cerrado', 'en_curso', 'pendiente', 'vencido', 'reprogramado', 'aceptado'];
const TIPOS = { M: 'Mitigar', T: 'Transferir', A: 'Aceptar', E: 'Evitar' };
const canon = (s) => String(s ?? '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
const pct = (n, d) => (d ? Math.round((100 * n) / d) : 0);

const estadoPill = (e) => h('span', { class: `g2-sev g2-st-${e}` }, h('i'), ESTADOS[e]);
const nivelTxt = (r) => h('span', { class: `g2-sev g2-sev-${r.severidad}` }, h('i'), `${r.nivel} ${SEV[r.severidad] || ''}`);
const controlTxt = (c) => !c ? 'Sin control asociado'
  : `${c.codigo} ${c.nombre}${c.norma === 'ISO27701_2025' ? '' : c.iso27701 ? ` (≈ ${c.iso27701.codigo} ISO/IEC 27701)` : ' (ISO/IEC 27001:2022)'}`;

// Mismos cálculos que el servidor (server/lib/plan.js), sobre la lista ya filtrada.
function resumen(lista) {
  const por = Object.fromEntries(Object.keys(ESTADOS).map((k) => [k, 0]));
  for (const a of lista) por[a.estado]++;
  // Avance y reducción solo sobre acciones de tratamiento: un riesgo aceptado no se trata.
  const tratadas = lista.filter((a) => !a.aceptado);
  const riesgos = new Map();
  for (const a of tratadas) if (a.inicial.nivel > 0) riesgos.set(a.riesgo, a);
  const red = [...riesgos.values()].map((a) => (a.inicial.nivel - a.residual.nivel) / a.inicial.nivel);
  return { acciones: tratadas.length, aceptados: lista.length - tratadas.length, planes: new Set(tratadas.map((a) => a.tratamiento)).size, por,
    avance: tratadas.length ? Math.round(tratadas.reduce((s, a) => s + a.avance, 0) / tratadas.length) : 0,
    reduccion: red.length ? Math.round((100 * red.reduce((s, x) => s + x, 0)) / red.length) : 0 };
}

function filtrar(acciones, f, { sin } = {}) {
  const t = canon(f.q).trim();
  return acciones.filter((a) => (sin === 'anio' || !f.anio || a.anio === Number(f.anio)) && (sin === 'area' || !f.area || a.area === f.area)
    && (sin === 'estado' || !f.estado || a.estado === f.estado) && (sin === 'owner' || !f.owner || a.owner === f.owner)
    && (sin === 'tipo' || !f.tipo || a.tipo === f.tipo)
    && (sin === 'q' || !t || canon([a.accion, a.riesgo, a.activo, a.tratamiento, a.area, a.medida, a.owner, a.control?.codigo, a.control?.iso27701?.codigo, a.proceso].join(' ')).includes(t)));
}

// ---------------------------------------------------------------- gráficos
function porEstado(lista) {
  const total = lista.length;
  return h('div', { class: 'g2-barras' }, ...ORDEN_ESTADOS.map((e) => {
    const n = lista.filter((a) => a.estado === e).length;
    return h('div', { class: 'g2-barra g2-barra-corta', tabindex: 0, title: `${ESTADOS[e]}: ${n} acción(es), ${pct(n, total)} %` },
      h('span', { class: 'g2-barra-lbl' }, estadoPill(e)),
      h('span', { class: 'g2-barra-pista' }, h('i', { class: `g2-stfill-${e}`, style: `width:${pct(n, total)}%` })),
      h('span', { class: 'g2-barra-val' }, h('b', {}, String(n)), ` · ${pct(n, total)} %`));
  }));
}

function porAnio(lista) {
  const anios = [...new Set(lista.map((a) => a.anio))].sort();
  return h('div', { class: 'g2-anios' },
    ...anios.map((anio) => {
      const del = lista.filter((a) => a.anio === anio);
      const cerr = del.filter((a) => a.estado === 'cerrado').length;
      return h('div', { class: 'g2-anio' },
        h('div', { class: 'row', style: 'justify-content:space-between' }, h('b', {}, `Plan ${anio}`),
          h('span', { class: 'small mute' }, `${cerr} de ${del.length} cerradas (${pct(cerr, del.length)} %)`)),
        h('div', { class: 'g2-apilada', role: 'img', 'aria-label': `Plan ${anio}: ` + ORDEN_ESTADOS.map((e) => `${ESTADOS[e]} ${del.filter((a) => a.estado === e).length}`).join(', ') },
          ...APILADO.map((e) => {
            const n = del.filter((a) => a.estado === e).length;
            return n ? h('i', { class: `g2-stfill-${e}`, style: `flex:${n}`, title: `${anio} · ${ESTADOS[e]}: ${n}` }) : null;
          })));
    }),
    h('div', { class: 'row small mute g2-leyenda-linea' }, ...APILADO.filter((e) => lista.some((a) => a.estado === e)).map(estadoPill)));
}

function inicialResidual(lista) {
  const areas = new Map();
  for (const a of lista.filter((x) => !x.aceptado)) { if (!areas.has(a.area)) areas.set(a.area, new Map()); areas.get(a.area).set(a.riesgo, a); }
  const filas = [...areas].map(([area, m]) => {
    const rs = [...m.values()];
    const prom = (f) => Math.round((10 * rs.reduce((s, a) => s + f(a), 0)) / rs.length) / 10;
    return { area, n: rs.length, ini: prom((a) => a.inicial.nivel), res: prom((a) => a.residual.nivel) };
  }).sort((x, y) => y.ini - x.ini);
  const barra = (v, cls, lbl) => h('div', { class: 'g2-barra g2-barra-par', title: `${lbl}: ${v} / 16` },
    h('span', { class: 'small mute' }, lbl), h('span', { class: 'g2-barra-pista' }, h('i', { class: cls, style: `width:${(v / 16) * 100}%` })),
    h('span', { class: 'g2-barra-val' }, h('b', {}, String(v))));
  return h('div', {},
    h('div', { class: 'row small g2-leyenda-linea' }, h('span', { class: 'g2-sev' }, h('i', { class: 'g2-area-1' }), 'Riesgo inicial'),
      h('span', { class: 'g2-sev' }, h('i', { class: 'g2-area-0' }), 'Riesgo residual'), h('span', { class: 'mute' }, 'Promedio por riesgo, escala 1-16')),
    ...filas.map((f) => h('div', { class: 'g2-par', tabindex: 0 },
      h('div', { class: 'row', style: 'justify-content:space-between' }, h('b', {}, f.area),
        h('span', { class: 'small mute' }, `${f.n} riesgo(s) · −${pct(f.ini - f.res, f.ini)} %`)),
      barra(f.ini, 'g2-area-1', 'Inicial'), barra(f.res, 'g2-area-0', 'Residual'))));
}

// ---------------------------------------------------------------- detalle
function detalle(a, ir) {
  return h('div', { class: 'g2-detalle' },
    a.estado === 'vencido' ? h('p', {}, h('strong', {}, 'Aviso. '), 'Esta acción está vencida: genera un borrador de aviso para su Risk Owner en ',
      ir ? h('button', { type: 'button', class: 'g2-link', onclick: () => ir('avisos') }, '«Avisos a Risk Owners»') : '«Avisos a Risk Owners»', '.') : null,
    h('p', {}, h('strong', {}, 'Riesgo. '), enlace(ir, 'panel', a.riesgo, a.riesgo, 'Ver el riesgo en el Registro'), `: ${a.riesgo_descripcion || '—'}`),
    a.activo ? h('p', {}, h('strong', {}, 'Activo. '), enlace(ir, 'inventario', a.activo, a.activo, 'Ver el activo en el Inventario')) : null,
    a.amenaza || a.vulnerabilidad ? h('p', {}, h('strong', {}, 'Amenaza y vulnerabilidad. '), [a.amenaza, a.vulnerabilidad].filter(Boolean).join(' · ')) : null,
    h('p', {}, h('strong', {}, a.aceptado ? 'Decisión. ' : 'Medida. '), a.medida),
    h('p', {}, h('strong', {}, 'Control. '), controlTxt(a.control),
      a.control?.ley29733?.length ? ` · Ley 29733: ${a.control.ley29733.join(', ')}` : ''),
    h('p', {}, h('strong', {}, 'Responsables. '), `Risk Owner: ${a.owner}${a.correo ? ` (${a.correo})` : ''} · Ejecuta: ${a.responsable_ejecucion || '—'}`),
    h('p', {}, h('strong', {}, 'Proceso. '), `${a.proceso} · sede ${a.sede} · plan ${a.anio}`),
    h('p', {}, h('strong', {}, 'Avance. '), `${a.avance} %`, a.dias_atraso ? ` · ${a.dias_atraso} días de atraso` : '',
      a.estado === 'reprogramado' ? ' · el riesgo pasó al plan del año siguiente' : ''),
    h('p', {}, h('strong', {}, 'Riesgo inicial → residual. '),
      `${a.inicial.nivel} (I${a.inicial.impacto} × P${a.inicial.probabilidad}) → ${a.residual.nivel} (I${a.residual.impacto} × P${a.residual.probabilidad})`),
    a.costo_estimado != null ? h('p', {}, h('strong', {}, 'Costo. '), `estimado S/ ${a.costo_estimado.toLocaleString('es-PE')}`,
      a.costo_real != null ? ` · real S/ ${a.costo_real.toLocaleString('es-PE')}` : '') : null,
    h('p', {}, h('strong', {}, 'Evidencia. '), a.evidencia ? `${a.evidencia}${a.fecha_verificacion ? ` (verificada ${a.fecha_verificacion})` : ''}` : 'Sin evidencia registrada.'));
}

// ---------------------------------------------------------------- pestaña
export async function planTratamiento({ ir, preset } = {}) {
  const root = h('div');
  root.append(h('div', { class: 'card' }, spinner('Cargando el plan de tratamiento…')));
  let acciones;
  try {
    const r = await fetch('/api/g2/plan');
    const d = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(d.error || d.detail || `HTTP ${r.status}`);
    acciones = d.acciones || [];
  } catch (e) {
    root.replaceChildren(alertBox('bad', `El plan de tratamiento no está disponible: ${e.message}`));
    return root;
  }
  if (!acciones.length) {
    root.replaceChildren(h('div', { class: 'card g2-vacio' }, h('p', {}, 'Aún no hay acciones de tratamiento registradas.')));
    return root;
  }
  const f = { anio: '', area: '', estado: '', owner: '', tipo: '', q: preset?.q || '' };
  const abiertos = new Set();
  const tablaBox = h('div');
  const cuerpo = h('div');

  const opciones = (campo, clave, etiqueta = (v) => v) => {
    const vals = [...new Set(filtrar(acciones, f, { sin: clave }).map((a) => a[campo]).filter((v) => v != null && v !== ''))];
    return vals.sort((x, y) => String(x).localeCompare(String(y), 'es')).map((v) => [String(v), etiqueta(v)]);
  };
  const sel = (clave, label, ops, todos = 'Todos') => {
    if (f[clave] && !ops.some(([v]) => v === f[clave])) f[clave] = '';
    return h('label', { class: 'g2-filtro' }, h('span', { class: 'small mute' }, label),
      h('select', { onchange: (e) => { f[clave] = e.target.value; pintar(); } },
        h('option', { value: '' }, todos), ...ops.map(([v, t]) => h('option', { value: v, selected: f[clave] === v }, t))));
  };
  const exportar = (fmt) => {
    const p = new URLSearchParams(Object.entries(f).filter(([, v]) => v));
    location.href = `/api/g2/plan/exportar/${fmt}?${p}`;
  };

  function pintarTabla() {
    const lista = filtrar(acciones, f).sort((a, b) => ORDEN_ESTADOS.indexOf(a.estado) - ORDEN_ESTADOS.indexOf(b.estado)
      || b.dias_atraso - a.dias_atraso || b.inicial.nivel - a.inicial.nivel || a.accion.localeCompare(b.accion));
    if (!lista.length) { tablaBox.replaceChildren(h('div', { class: 'card g2-vacio' }, h('p', {}, 'Ninguna acción coincide con la búsqueda o los filtros.'))); return; }
    const corto = (t, n = 90) => (t && t.length > n ? t.slice(0, n) + '…' : t || '—');
    const filas = lista.flatMap((a) => {
      const ver = abiertos.has(a.id);
      return [h('tr', { class: a.estado === 'vencido' ? 'g2-fila-vencida' : '' },
        h('td', { class: 'g2-nowrap' }, h('b', {}, a.aceptado ? 'Aceptación' : a.accion), a.aceptado ? null : h('div', { class: 'small mute' }, enlace(ir, 'plan', a.tratamiento, a.tratamiento, 'Ver todas las acciones de este plan'))),
        h('td', { class: 'g2-nowrap' }, enlace(ir, 'panel', a.riesgo, a.riesgo, 'Ver el riesgo en el Registro')),
        h('td', { class: 'g2-nowrap' }, a.activo ? enlace(ir, 'inventario', a.activo, a.activo, 'Ver el activo en el Inventario') : '—'),
        h('td', {}, a.area), h('td', {}, corto(a.medida)),
        h('td', {}, a.control ? h('span', { title: controlTxt(a.control) }, a.control.codigo, a.control.iso27701 && a.control.norma !== 'ISO27701_2025'
          ? h('div', { class: 'small mute' }, `≈ ${a.control.iso27701.codigo}`) : null) : '—'),
        h('td', {}, TIPOS[a.tipo] || '—'), h('td', {}, a.owner), h('td', {}, a.fecha_inicio || '—'), h('td', {}, a.fecha_limite || '—'),
        h('td', {}, a.fecha_cierre || '—'),
        h('td', {}, estadoPill(a.estado), a.dias_atraso ? h('div', { class: 'small mute' }, `${a.dias_atraso} días`) : !['cerrado', 'aceptado'].includes(a.estado) ? h('div', { class: 'small mute' }, `${a.avance} %`) : null),
        h('td', {}, nivelTxt(a.inicial)), h('td', {}, nivelTxt(a.residual)),
        h('td', {}, a.evidencia ? corto(a.evidencia, 40) : h('span', { class: 'mute' }, '—')),
        h('td', {}, h('button', { class: 'ghost', 'aria-expanded': String(ver), onclick: () => { ver ? abiertos.delete(a.id) : abiertos.add(a.id); pintarTabla(); } }, ver ? 'Ocultar' : 'Ver detalle'))),
      ver ? h('tr', { class: 'g2-fila-detalle' }, h('td', { colspan: 16 }, detalle(a, ir))) : null].filter(Boolean);
    });
    tablaBox.replaceChildren(h('p', { class: 'small mute' }, `${lista.length} acción(es). Primero las vencidas y pendientes.`),
      h('div', { class: 'g2-table g2-matriz' }, h('table', {},
        h('thead', {}, h('tr', {}, ...['ID del tratamiento', 'ID del riesgo', 'Activo', 'Área', 'Medida o control', 'Control de la norma', 'Tipo',
          'Risk Owner', 'Inicio', 'Fecha límite', 'Cierre', 'Estado', 'Riesgo inicial', 'Riesgo residual', 'Evidencia', ''].map((t) => h('th', {}, t)))),
        h('tbody', {}, ...filas))));
  }

  // La búsqueda filtra también indicadores y gráficos; el campo se crea una sola vez para no perder el foco al repintar.
  let espera;
  const buscar = h('input', { type: 'search', value: f.q, placeholder: 'ID, medida, control, responsable…', oninput: (e) => {
    f.q = e.target.value; clearTimeout(espera);
    espera = setTimeout(() => { const pos = buscar.selectionStart; pintar(); buscar.focus(); buscar.setSelectionRange(pos, pos); }, 250);
  } });
  function pintar() {
    const filtros = h('div', { class: 'row g2-filtros' },
      sel('anio', 'Año', opciones('anio', 'anio')),
      sel('area', 'Área', opciones('area', 'area')),
      sel('estado', 'Estado', opciones('estado', 'estado', (v) => ESTADOS[v])),
      sel('owner', 'Responsable (Risk Owner)', opciones('owner', 'owner')),
      sel('tipo', 'Tipo de tratamiento', opciones('tipo', 'tipo', (v) => TIPOS[v] || v)),
      h('label', { class: 'g2-filtro', style: 'flex:1;min-width:200px' }, h('span', { class: 'small mute' }, 'Buscar'), buscar));
    const lista = filtrar(acciones, f);
    if (!lista.length) { cuerpo.replaceChildren(filtros, h('div', { class: 'card g2-vacio' }, h('p', {}, 'Ninguna acción coincide con los filtros seleccionados.'))); return; }
    const r = resumen(lista);
    const kpi = (label, valor, extra, cls = '') => h('div', { class: `card g2-kpi ${cls}` }, h('span', { class: 'small mute' }, label), h('strong', {}, valor), extra ? h('span', { class: 'small mute' }, extra) : null);
    cuerpo.replaceChildren(filtros,
      h('div', { class: 'g2-kpis' },
        kpi('Acciones de tratamiento', String(r.acciones), `${r.planes} plan(es)${r.aceptados ? ` · ${r.aceptados} riesgo(s) aceptado(s)` : ''}`),
        kpi(estadoPill('cerrado'), String(r.por.cerrado), `${pct(r.por.cerrado, r.acciones)} %`),
        kpi(estadoPill('en_curso'), String(r.por.en_curso)),
        kpi(estadoPill('pendiente'), String(r.por.pendiente)),
        h('div', { class: `card g2-kpi ${r.por.vencido ? 'g2-kpi-alerta' : ''}` }, h('span', { class: 'small mute' }, estadoPill('vencido')), h('strong', {}, String(r.por.vencido)),
          r.por.reprogramado ? h('span', { class: 'small mute' }, `${r.por.reprogramado} reprogramada(s) al año siguiente`) : null,
          r.por.vencido && ir ? h('button', { type: 'button', class: 'g2-link small', onclick: () => ir('avisos') }, 'Generan avisos a sus Risk Owners') : null),
        kpi('Avance promedio', `${r.avance} %`),
        kpi('Reducción promedio del riesgo', `${r.reduccion} %`, 'de inicial a residual')),
      h('div', { class: 'grid g2', style: 'margin-top:14px;align-items:start' },
        h('div', { class: 'card' }, h('h2', {}, 'Tratamientos por estado'), porEstado(lista)),
        h('div', { class: 'card' }, h('h2', {}, 'Avance por año'), h('p', { class: 'small mute' }, 'Acciones de cada plan anual según su estado actual.'), porAnio(lista)),
        h('div', { class: 'card' }, h('h2', {}, 'Riesgo inicial vs. residual por área'), inicialResidual(lista))),
      h('div', { class: 'row', style: 'justify-content:space-between;margin-top:14px' }, h('h2', { style: 'margin:0' }, 'Acciones del plan'),
        h('div', { class: 'row' }, h('button', { type: 'button', onclick: () => exportar('pdf') }, 'Exportar a PDF'),
          h('button', { type: 'button', class: 'ghost', onclick: () => exportar('docx') }, 'Exportar a Word'))),
      tablaBox);
    pintarTabla();
  }

  root.replaceChildren(
    h('p', { class: 'small mute' }, 'Qué se hace con cada riesgo del registro 2024-2026: medida, control, responsable, plazos y estado. '
      + `Una acción con fecha límite pasada y sin cierre se muestra como vencida; los riesgos aceptados aparecen como «Aceptado». ${ESCALA_TXT}.`),
    preset?.q ? h('p', { class: 'g2-preset small' }, `Mostrando lo relacionado con ${preset.q}.`,
      h('button', { type: 'button', class: 'g2-link', onclick: (e) => { f.q = ''; buscar.value = ''; e.target.parentElement.remove(); pintar(); } }, 'Ver todo el plan')) : null,
    cuerpo, h('p', { class: 'small mute', style: 'margin-top:14px' }, NOTA));
  pintar();
  return root;
}
