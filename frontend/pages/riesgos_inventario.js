// G2 · Pestaña «Inventario de activos y datos personales». Lee /api/g2/inventario: activos del inventario de G6 con la
// ficha de privacidad de G2 y los riesgos del registro 2024-2026 asociados. Mismos códigos de activo (G6-A-…) y de riesgo
// (G2-R…) que el Registro y el Plan de tratamiento. Solo lectura.
import { h, alertBox, spinner } from '../components/ui.js';
import { SEV, NOTA, ESCALA_TXT, enlace, enlaces } from './riesgos_comun.js';

const TIPO = { comun: 'Común', sensible: 'Sensible' };
const canon = (s) => String(s ?? '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
const pct = (n, d) => (d ? Math.round((100 * n) / d) : 0);
const si = (b) => (b ? 'Sí' : 'No');

const nivelPill = (a) => a.severidad_max
  ? h('span', { class: `g2-sev g2-sev-${a.severidad_max}` }, h('i'), `${a.nivel_max} ${SEV[a.severidad_max]}`)
  : h('span', { class: 'mute' }, a.riesgos.length ? 'Sin riesgos vigentes' : 'Sin riesgos');
const tipoPill = (t) => t ? h('span', { class: `g2-sev g2-tipo-${t}` }, h('i'), TIPO[t]) : h('span', { class: 'mute' }, '—');

function filtrar(activos, f, { sin } = {}) {
  const t = canon(f.q).trim();
  return activos.filter((a) => (sin === 'area' || !f.area || a.area === f.area) && (sin === 'tipo' || !f.tipo || a.tipo_dato === f.tipo)
    && (sin === 'titular' || !f.titular || a.titulares.includes(f.titular)) && (sin === 'base' || !f.base || a.base_legal === f.base)
    && (sin === 'q' || !t || canon([a.codigo, a.nombre, a.area, a.sede, a.owner, a.finalidad, ...a.datos, ...a.titulares, ...a.terceros,
      ...a.riesgos.map((x) => x.codigo), ...a.planes].join(' ')).includes(t)));
}

// ---------------------------------------------------------------- gráficos
const barra = (lbl, n, total, fill, titulo) => h('div', { class: 'g2-barra', tabindex: 0, title: titulo || `${lbl}: ${n} activo(s), ${pct(n, total)} %` },
  h('span', { class: 'g2-barra-lbl' }, lbl),
  h('span', { class: 'g2-barra-pista' }, h('i', { class: fill, style: `width:${pct(n, total)}%` })),
  h('span', { class: 'g2-barra-val' }, h('b', {}, String(n)), ` · ${pct(n, total)} %`));

function porArea(lista) {
  const m = new Map();
  for (const a of lista) m.set(a.area, (m.get(a.area) || 0) + 1);
  const filas = [...m].sort((x, y) => y[1] - x[1] || x[0].localeCompare(y[0], 'es'));
  return h('div', { class: 'g2-barras' }, ...filas.map(([area, n]) => barra(area, n, lista.length, 'g2-area-0')));
}

function porTipo(lista) {
  const conFicha = lista.filter((a) => a.tipo_dato);
  return h('div', { class: 'g2-barras' },
    barra(tipoPill('comun'), conFicha.filter((a) => a.tipo_dato === 'comun').length, lista.length, 'g2-tipofill-comun', 'Activos que solo tratan datos comunes'),
    barra(tipoPill('sensible'), conFicha.filter((a) => a.tipo_dato === 'sensible').length, lista.length, 'g2-tipofill-sensible',
      'Activos con al menos un dato sensible (salud, ingresos económicos, etc.; Ley 29733, art. 2)'),
    lista.length > conFicha.length ? barra(h('span', { class: 'mute' }, 'Sin ficha de privacidad'), lista.length - conFicha.length, lista.length, 'g2-fill-none') : null);
}

function porNivel(lista) {
  return h('div', { class: 'g2-barras' },
    ...['C', 'H', 'M', 'L'].map((k) => barra(h('span', { class: `g2-sev g2-sev-${k}` }, h('i'), SEV[k]),
      lista.filter((a) => a.severidad_max === k).length, lista.length, `g2-fill-${k}`)),
    barra(h('span', { class: 'mute' }, 'Sin riesgos vigentes'), lista.filter((a) => !a.severidad_max).length, lista.length, 'g2-fill-none'));
}

// ---------------------------------------------------------------- detalle
function detalle(a, ir) {
  const datos = a.datos.length ? a.datos.map((d) => (a.datos_sensibles.includes(d) ? `${d} (sensible)` : d)).join(', ') : 'Sin ficha de privacidad registrada.';
  return h('div', { class: 'g2-detalle' },
    a.origen === 'G2' ? h('p', { class: 'small' }, h('strong', {}, 'Activo complementario. '),
      'Lo propone G2 porque trata datos personales y aún no figura en el inventario de G6; queda pendiente de registrarlo allí y de asignarle un Risk Owner.') : null,
    h('p', {}, h('strong', {}, 'Responsable. '), a.owner ? `${a.owner}${a.cargo ? `, ${a.cargo}` : ''}${a.correo ? ` (${a.correo})` : ''}` : 'Sin Risk Owner asignado.'),
    h('p', {}, h('strong', {}, 'Finalidad. '), a.finalidad || '—'),
    h('p', {}, h('strong', {}, 'Datos personales. '), datos),
    a.categorias.length ? h('p', {}, h('strong', {}, 'Categorías en el inventario de G6. '), a.categorias.join(', ')) : null,
    h('p', {}, h('strong', {}, 'Titulares. '), a.titulares.join(', ') || '—'),
    h('p', {}, h('strong', {}, 'Base legal. '), a.base_legal_detalle || '—'),
    h('p', {}, h('strong', {}, 'Plazo de conservación. '), a.plazo_conservacion || '—'),
    h('p', {}, h('strong', {}, 'Terceros con acceso. '), a.terceros.join(', ') || 'Ninguno'),
    h('p', {}, h('strong', {}, 'Transferencia fuera del país. '), a.transferencia_internacional ? `Sí, ${a.pais_destino}` : 'No'),
    h('div', {}, h('strong', {}, 'Riesgos asociados (registro 2024-2026). '),
      a.riesgos.length ? h('ul', {}, ...a.riesgos.map((x) => h('li', {}, enlace(ir, 'panel', x.codigo, x.codigo, 'Ver el riesgo en el Registro'), ` · ${x.anio} · `,
        h('span', { class: `g2-sev g2-sev-${x.severidad}` }, h('i'), `${x.nivel} ${SEV[x.severidad]}`),
        x.planes.length ? h('span', {}, ' · plan ', ...enlaces(ir, 'plan', x.planes, 'Ver el plan de tratamiento')) : x.estrategia === 'A' ? ' · aceptado' : '',
        x.vigente ? '' : h('span', { class: 'small mute' }, x.estado === 'tratado' ? ' · tratado: todas sus acciones están cerradas' : ' · reemplazado por el riesgo del año siguiente'))))
        : h('span', {}, 'Ninguno registrado.')),
    a.planes.length || a.aceptados.length ? h('p', {}, h('strong', {}, 'Tratamientos. '),
      `${a.planes.length} plan(es)${a.aceptados.length ? ` y ${a.aceptados.length} riesgo(s) aceptado(s)` : ''} · `,
      enlace(ir, 'plan', a.codigo, 'Ver todas sus acciones en el Plan de tratamiento')) : null,
    a.actualizado ? h('p', { class: 'small mute' }, `Ficha de privacidad actualizada el ${a.actualizado}.`) : null);
}

// ---------------------------------------------------------------- pestaña
export async function inventarioActivos({ ir, preset } = {}) {
  const root = h('div');
  root.append(h('div', { class: 'card' }, spinner('Cargando el inventario de activos…')));
  let activos;
  try {
    const r = await fetch('/api/g2/inventario');
    const d = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(d.error || d.detail || `HTTP ${r.status}`);
    activos = d.activos || [];
  } catch (e) {
    root.replaceChildren(alertBox('bad', `El inventario de activos no está disponible: ${e.message}`));
    return root;
  }
  if (!activos.length) {
    root.replaceChildren(h('div', { class: 'card g2-vacio' }, h('p', {}, 'Aún no hay activos registrados. El inventario se llena cuando G6 carga sus activos y G2 su ficha de privacidad.')));
    return root;
  }
  const f = { area: '', tipo: '', titular: '', base: '', q: preset?.q || '' };
  const abiertos = new Set();
  const tablaBox = h('div');
  const cuerpo = h('div');

  const opciones = (clave, valores, etiqueta = (v) => v) => {
    const vals = [...new Set(filtrar(activos, f, { sin: clave }).flatMap(valores).filter((v) => v != null && v !== ''))];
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
    location.href = `/api/g2/inventario/exportar/${fmt}?${p}`;
  };

  function pintarTabla() {
    const orden = { C: 0, H: 1, M: 2, L: 3 };
    const lista = filtrar(activos, f).sort((a, b) => (orden[a.severidad_max] ?? 4) - (orden[b.severidad_max] ?? 4)
      || (b.nivel_max || 0) - (a.nivel_max || 0) || a.codigo.localeCompare(b.codigo));
    if (!lista.length) { tablaBox.replaceChildren(h('div', { class: 'card g2-vacio' }, h('p', {}, 'Ningún activo coincide con la búsqueda o los filtros.'))); return; }
    const corto = (t, n = 80) => (t && t.length > n ? t.slice(0, n) + '…' : t || '—');
    const filas = lista.flatMap((a) => {
      const ver = abiertos.has(a.codigo);
      return [h('tr', {},
        h('td', { class: 'g2-nowrap' }, h('b', {}, a.codigo)),
        h('td', {}, a.nombre, a.origen === 'G2' ? h('div', { class: 'small mute' }, 'Propuesto por G2') : null),
        h('td', {}, a.area, a.sede ? h('div', { class: 'small mute' }, a.sede) : null),
        h('td', {}, a.owner || h('span', { class: 'g2-sin-dueno' }, 'Sin responsable')),
        h('td', {}, a.datos.length ? corto(a.datos.join(', ')) : h('span', { class: 'mute' }, 'Sin ficha')),
        h('td', {}, tipoPill(a.tipo_dato)),
        h('td', {}, a.titulares.join(', ') || '—'),
        h('td', {}, corto(a.finalidad, 50)),
        h('td', {}, a.base_legal || '—'),
        h('td', {}, corto(a.plazo_conservacion, 50)),
        h('td', {}, a.terceros.length ? corto(a.terceros.join(', '), 60) : h('span', { class: 'mute' }, 'Ninguno')),
        h('td', {}, si(a.transferencia_internacional), a.pais_destino ? h('div', { class: 'small mute' }, a.pais_destino.replace(/ \(.*\)$/, '')) : null),
        h('td', {}, a.riesgos.length ? h('span', { title: a.riesgos.map((x) => x.codigo).join(', ') }, `${a.riesgos.length} riesgo(s)`,
          h('div', { class: 'small' }, ...enlaces(ir, 'panel', a.riesgos.filter((x) => x.vigente).map((x) => x.codigo), 'Ver el riesgo en el Registro'))) : h('span', { class: 'mute' }, '—')),
        h('td', {}, nivelPill(a)),
        h('td', {}, h('button', { class: 'ghost', 'aria-expanded': String(ver), onclick: () => { ver ? abiertos.delete(a.codigo) : abiertos.add(a.codigo); pintarTabla(); } }, ver ? 'Ocultar' : 'Ver detalle'))),
      ver ? h('tr', { class: 'g2-fila-detalle' }, h('td', { colspan: 15 }, detalle(a, ir))) : null].filter(Boolean);
    });
    tablaBox.replaceChildren(h('p', { class: 'small mute' }, `${lista.length} activo(s). Primero los de mayor nivel de riesgo. Los riesgos listados son los vigentes; el detalle muestra todo el historial.`),
      h('div', { class: 'g2-table g2-matriz' }, h('table', {},
        h('thead', {}, h('tr', {}, ...['ID', 'Activo / sistema', 'Área responsable', 'Risk Owner', 'Datos personales tratados', 'Tipo de dato', 'Titulares',
          'Finalidad', 'Base legal', 'Plazo de conservación', 'Terceros con acceso', 'Transferencia fuera del país', 'Riesgos asociados', 'Nivel de riesgo máximo', '']
          .map((t) => h('th', {}, t)))),
        h('tbody', {}, ...filas))));
  }

  // La búsqueda filtra también indicadores y gráficos; el campo se crea una sola vez para no perder el foco al repintar.
  let espera;
  const buscar = h('input', { type: 'search', value: f.q, placeholder: 'ID, sistema, dato, tercero, riesgo…', oninput: (e) => {
    f.q = e.target.value; clearTimeout(espera);
    espera = setTimeout(() => { const pos = buscar.selectionStart; pintar(); buscar.focus(); buscar.setSelectionRange(pos, pos); }, 250);
  } });
  function pintar() {
    const filtros = h('div', { class: 'row g2-filtros' },
      sel('area', 'Área', opciones('area', (a) => [a.area])),
      sel('tipo', 'Tipo de dato', opciones('tipo', (a) => [a.tipo_dato], (v) => TIPO[v])),
      sel('titular', 'Tipo de titular', opciones('titular', (a) => a.titulares)),
      sel('base', 'Base legal', opciones('base', (a) => [a.base_legal]), 'Todas'),
      h('label', { class: 'g2-filtro', style: 'flex:1;min-width:200px' }, h('span', { class: 'small mute' }, 'Buscar'), buscar));
    const lista = filtrar(activos, f);
    if (!lista.length) { cuerpo.replaceChildren(filtros, h('div', { class: 'card g2-vacio' }, h('p', {}, 'Ningún activo coincide con los filtros seleccionados.'))); return; }
    const sens = lista.filter((a) => a.tipo_dato === 'sensible').length;
    const terc = lista.filter((a) => a.terceros.length || a.transferencia_internacional).length;
    const intl = lista.filter((a) => a.transferencia_internacional).length;
    const sinDueno = lista.filter((a) => !a.owner).length;
    const sinFicha = lista.filter((a) => !a.ficha).length;
    const kpi = (label, valor, extra, cls = '') => h('div', { class: `card g2-kpi ${cls}` }, h('span', { class: 'small mute' }, label), h('strong', {}, valor), extra ? h('span', { class: 'small mute' }, extra) : null);
    cuerpo.replaceChildren(filtros,
      h('div', { class: 'g2-kpis' },
        kpi('Activos inventariados', String(lista.length), sinFicha ? `${sinFicha} sin ficha de privacidad` : 'todos con ficha de privacidad'),
        kpi('Con datos sensibles', String(sens), `${pct(sens, lista.length)} % · Ley 29733, art. 2`),
        kpi('Con terceros o transferencia fuera del país', String(terc), `${intl} con transferencia internacional`),
        kpi('Sin responsable asignado', String(sinDueno), sinDueno ? 'requieren un Risk Owner' : 'todos tienen Risk Owner', sinDueno ? 'g2-kpi-alerta' : '')),
      h('div', { class: 'grid g2', style: 'margin-top:14px;align-items:start' },
        h('div', { class: 'card' }, h('h2', {}, 'Activos por área'), porArea(lista)),
        h('div', { class: 'card' }, h('h2', {}, 'Datos comunes vs. sensibles'), h('p', { class: 'small mute' }, 'Sensible: el activo trata al menos un dato sensible.'), porTipo(lista)),
        h('div', { class: 'card' }, h('h2', {}, 'Activos por nivel de riesgo'), h('p', { class: 'small mute' }, 'Nivel máximo entre los riesgos vigentes de cada activo (no cuentan los reemplazados ni los ya tratados).'), porNivel(lista))),
      h('div', { class: 'row', style: 'justify-content:space-between;margin-top:14px' }, h('h2', { style: 'margin:0' }, 'Activos'),
        h('div', { class: 'row' }, h('button', { type: 'button', onclick: () => exportar('pdf') }, 'Exportar a PDF'),
          h('button', { type: 'button', class: 'ghost', onclick: () => exportar('xlsx') }, 'Exportar a Excel'))),
      tablaBox);
    pintarTabla();
  }

  root.replaceChildren(
    h('p', { class: 'small mute' }, 'Qué datos personales trata cada activo, de quién, para qué y con qué base legal, y qué riesgos del registro 2024-2026 lo afectan. '
      + 'Los activos vienen del inventario de G6 (mismos códigos); la ficha de privacidad la mantiene G2. ' + ESCALA_TXT + '.'),
    preset?.q ? h('p', { class: 'g2-preset small' }, `Mostrando lo relacionado con ${preset.q}.`,
      h('button', { type: 'button', class: 'g2-link', onclick: (e) => { f.q = ''; buscar.value = ''; e.target.parentElement.remove(); pintar(); } }, 'Ver todo el inventario')) : null,
    cuerpo, h('p', { class: 'small mute', style: 'margin-top:14px' }, NOTA));
  pintar();
  return root;
}
