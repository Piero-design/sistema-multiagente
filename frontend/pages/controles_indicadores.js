// G7 · Indicadores del PIMS, brecha normativa y alertas a responsables (avance 3, issue #14).
// Se dibuja dentro de /agentes/controles con los estilos de la plataforma (tema claro y oscuro).
// Datos: /api/g7/indicadores/* (backend/api/controles_ui.py) -> agente G7 -> PostgreSQL compartido (solo lectura).
// Gráficos en SVG sin dependencias externas.

const API = '/api/g7/indicadores';
const SVG_NS = 'http://www.w3.org/2000/svg';
const SERIES = ['var(--g7-s1)', 'var(--g7-s2)', 'var(--g7-s3)', 'var(--g7-s4)'];
const ESTADO = {
  verde: { color: 'var(--g7-good)', icono: '✓', texto: 'En meta' },
  ambar: { color: 'var(--g7-warn)', icono: '!', texto: 'En alerta' },
  rojo: { color: 'var(--g7-bad)', icono: '✕', texto: 'Bajo umbral' },
  sin_meta: { color: 'var(--off)', icono: '–', texto: 'Sin meta' },
  sin_dato: { color: 'var(--off)', icono: '?', texto: 'Sin dato' },
};
const ESTADO_ALERTA = {
  sin_avance: { titulo: 'Sin avance: citación', color: 'var(--g7-bad)', icono: '✕' },
  a_medias: { titulo: 'A medias: recordatorio', color: 'var(--g7-warn)', icono: '!' },
  al_dia: { titulo: 'Al día: reconocimiento', color: 'var(--g7-good)', icono: '✓' },
};
const MESES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic'];
const PREGUNTAS = [
  ['Evolución del cumplimiento', '¿Cómo evolucionó el cumplimiento global del PIMS entre 2024 y 2026?'],
  ['Sedes y filiales', '¿Qué sede está más rezagada y cuál mejoró más desde 2024?'],
  ['Cláusula más débil', '¿Qué cláusula de la norma tiene la mayor brecha?'],
  ['KPIs en rojo', '¿Qué KPIs están en rojo en el último cierre?'],
  ['Responsables atrasados', '¿Quiénes tienen brechas vencidas y cuántas sin avance?'],
  ['Capacitación', '¿Cómo evolucionó la capacitación del personal desde 2024?'],
];

const esc = (t) => String(t ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

function fmt(valor, unidad) {
  if (valor === null || valor === undefined) return 'sin dato';
  if (unidad === '%') return `${Number(valor).toFixed(1)} %`;
  if (unidad === 'nivel') return Number(valor).toFixed(2);
  return Number.isInteger(Number(valor)) ? `${valor} ${unidad}` : `${Number(valor).toFixed(1)} ${unidad}`;
}
const mesCorto = (iso) => { const [a, m] = String(iso).split('-'); return `${MESES[Number(m) - 1]} ${a.slice(2)}`; };

async function api(ruta, opciones) {
  const r = await fetch(`${API}${ruta}`, opciones);
  if (!r.ok) throw new Error(`HTTP ${r.status}`);
  return r.json();
}
const post = (ruta, cuerpo) => api(ruta, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(cuerpo) });

function svgEl(tag, attrs, padre) {
  const n = document.createElementNS(SVG_NS, tag);
  Object.entries(attrs || {}).forEach(([k, v]) => n.setAttribute(k, v));
  if (padre) padre.appendChild(n);
  return n;
}

function textoFuente(fuente) {
  if (!fuente) return '';
  const valores = Object.entries(fuente).filter(([k]) => k !== 'error').map(([, v]) => v);
  return valores.length && valores.every((v) => v === 'postgres')
    ? 'Fuente: <strong>PostgreSQL compartido</strong> (esquema demo, rol de solo lectura)'
    : `Fuente: <strong>respaldo local</strong> (${esc([...new Set(valores)].join(', '))})`;
}

const card = (titulo, sub, cuerpo, extra = '') => `<section class="card g7i-card"><div class="g7i-head"><div><h2>${titulo}</h2>${sub ? `<p class="small mute">${sub}</p>` : ''}</div>${extra}</div>${cuerpo}</section>`;
const tabla = (cab, filas) => `<div class="g7i-scroll"><table class="g7i-tabla"><thead><tr>${cab.map(([t, n]) => `<th${n ? ' class="num"' : ''}>${t}</th>`).join('')}</tr></thead><tbody>${filas.join('')}</tbody></table></div>`;
const vacio = (t) => `<div class="g7i-vacio">${t}</div>`;

// ---------------------------------------------------------------- gráficos
function graficoLineas(caja, { series, refs = [], unidad = '', yMin = null, yMax = null, alto = 260 }) {
  caja.innerHTML = '';
  const ancho = 640, m = { t: 14, r: 110, b: 28, l: 44 };
  const meses = series[0].puntos.map((p) => p.x);
  const todos = series.flatMap((s) => s.puntos.map((p) => p.y)).concat(refs.map((r) => r.valor));
  let lo = yMin ?? Math.min(...todos), hi = yMax ?? Math.max(...todos);
  if (yMin === null) lo = Math.max(0, lo - (hi - lo) * 0.1);
  if (yMax === null) hi += (hi - lo) * 0.1;
  if (hi === lo) hi = lo + 1;
  const x = (i) => m.l + (i * (ancho - m.l - m.r)) / Math.max(1, meses.length - 1);
  const y = (v) => m.t + (1 - (v - lo) / (hi - lo)) * (alto - m.t - m.b);

  const svg = svgEl('svg', { viewBox: `0 0 ${ancho} ${alto}`, role: 'img' });
  const ejes = svgEl('g', { class: 'axis' }, svg);
  for (let k = 0; k <= 4; k++) {
    const v = lo + ((hi - lo) * k) / 4;
    svgEl('line', { x1: m.l, x2: ancho - m.r, y1: y(v), y2: y(v), class: 'gridline' }, ejes);
    svgEl('text', { x: m.l - 6, y: y(v) + 4, 'text-anchor': 'end' }, ejes).textContent = unidad === 'nivel' ? v.toFixed(1) : Math.round(v);
  }
  meses.forEach((mes, i) => {
    if (mes.slice(5, 7) === '01' || i === meses.length - 1) {
      svgEl('text', { x: x(i), y: alto - 8, 'text-anchor': 'middle' }, ejes).textContent = mes.slice(5, 7) === '01' ? mes.slice(0, 4) : mesCorto(mes);
    }
  });
  refs.forEach((r) => {
    svgEl('line', { x1: m.l, x2: ancho - m.r, y1: y(r.valor), y2: y(r.valor), class: 'refline', stroke: r.color }, svg);
    svgEl('text', { x: ancho - m.r + 6, y: y(r.valor) + 4, class: 'lbl' }, svg).textContent = `${r.etiqueta} ${fmt(r.valor, unidad)}`;
  });
  series.forEach((s) => {
    const d = s.puntos.map((p, i) => `${i ? 'L' : 'M'}${x(i).toFixed(1)},${y(p.y).toFixed(1)}`).join('');
    svgEl('path', { d, fill: 'none', stroke: s.color, 'stroke-width': 2, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' }, svg);
  });
  series.forEach((s) => {
    const i = s.puntos.length - 1;
    svgEl('circle', { cx: x(i), cy: y(s.puntos[i].y), r: 4, fill: s.color, class: 'ring' }, svg);
  });
  const cruz = svgEl('line', { y1: m.t, y2: alto - m.b, class: 'cross', opacity: 0 }, svg);
  const puntos = series.map((s) => svgEl('circle', { r: 4, fill: s.color, class: 'ring', opacity: 0 }, svg));
  const zona = svgEl('rect', { x: m.l, y: m.t, width: ancho - m.l - m.r, height: alto - m.t - m.b, fill: 'transparent' }, svg);
  caja.appendChild(svg);
  const tip = document.createElement('div');
  tip.className = 'g7i-tip';
  caja.appendChild(tip);

  zona.addEventListener('mousemove', (ev) => {
    const r = svg.getBoundingClientRect();
    const px = ((ev.clientX - r.left) / r.width) * ancho;
    const i = Math.max(0, Math.min(meses.length - 1, Math.round(((px - m.l) / (ancho - m.l - m.r)) * (meses.length - 1))));
    cruz.setAttribute('x1', x(i)); cruz.setAttribute('x2', x(i)); cruz.setAttribute('opacity', 1);
    series.forEach((s, k) => { puntos[k].setAttribute('cx', x(i)); puntos[k].setAttribute('cy', y(s.puntos[i].y)); puntos[k].setAttribute('opacity', 1); });
    tip.innerHTML = `<div><strong>${mesCorto(meses[i])}</strong></div>` + series
      .map((s) => `<div class="t-fila"><span class="t-key" style="background:${s.color}"></span>${esc(s.nombre)}: ${fmt(s.puntos[i].y, unidad)}</div>`).join('');
    tip.style.left = `${Math.min((x(i) / ancho) * r.width + 12, r.width - tip.offsetWidth - 4)}px`;
    tip.style.top = '8px';
    tip.style.opacity = 1;
  });
  zona.addEventListener('mouseleave', () => { tip.style.opacity = 0; cruz.setAttribute('opacity', 0); puntos.forEach((p) => p.setAttribute('opacity', 0)); });
}

function graficoBarras(caja, { filas, max, meta = null, unidad = '', etiquetaMeta = 'Meta' }) {
  caja.innerHTML = '';
  const ancho = 640, alturaFila = 30, m = { t: 8, r: 70, b: 22, l: 170 };
  const alto = m.t + m.b + filas.length * alturaFila;
  const x = (v) => m.l + (v / max) * (ancho - m.l - m.r);
  const svg = svgEl('svg', { viewBox: `0 0 ${ancho} ${alto}`, role: 'img' });
  const tip = document.createElement('div');
  tip.className = 'g7i-tip';
  if (meta !== null) {
    svgEl('line', { x1: x(meta), x2: x(meta), y1: m.t, y2: alto - m.b, class: 'refline', stroke: 'var(--g7-good)' }, svg);
    svgEl('text', { x: x(meta), y: alto - 6, 'text-anchor': 'middle', class: 'lbl' }, svg).textContent = `${etiquetaMeta} ${fmt(meta, unidad)}`;
  }
  filas.forEach((f, i) => {
    const yy = m.t + i * alturaFila;
    svgEl('text', { x: m.l - 8, y: yy + alturaFila / 2 + 4, 'text-anchor': 'end', class: 'lbl-strong' }, svg).textContent = f.etiqueta;
    const w = Math.max(2, x(f.valor) - m.l), r = Math.min(4, w / 2), y0 = yy + 6, hb = alturaFila - 12;
    const barra = svgEl('path', { d: `M${m.l},${y0} h${w - r} a${r},${r} 0 0 1 ${r},${r} v${hb - 2 * r} a${r},${r} 0 0 1 -${r},${r} h-${w - r} z`, fill: 'var(--g7-s1)' }, svg);
    svgEl('text', { x: m.l + w + 6, y: yy + alturaFila / 2 + 4, class: 'lbl halo' }, svg).textContent = fmt(f.valor, unidad);
    const zona = svgEl('rect', { x: 0, y: yy, width: ancho, height: alturaFila, fill: 'transparent' }, svg);
    zona.addEventListener('mousemove', (ev) => {
      const c = svg.getBoundingClientRect();
      tip.innerHTML = `<strong>${esc(f.etiqueta)}</strong><br>${esc(f.detalle || fmt(f.valor, unidad))}`;
      tip.style.left = `${Math.min(ev.clientX - c.left + 12, c.width - tip.offsetWidth - 4)}px`;
      tip.style.top = `${ev.clientY - c.top + 12}px`;
      tip.style.opacity = 1;
      barra.setAttribute('opacity', 0.85);
    });
    zona.addEventListener('mouseleave', () => { tip.style.opacity = 0; barra.setAttribute('opacity', 1); });
  });
  caja.append(svg, tip);
}

function sparkline(valores) {
  if (!valores || valores.length < 2) return '';
  const w = 70, hh = 20, lo = Math.min(...valores), hi = Math.max(...valores), rango = hi - lo || 1;
  const pts = valores.map((v, i) => [(i * w) / (valores.length - 1), hh - 2 - ((v - lo) / rango) * (hh - 4)]);
  const d = pts.map(([px, py], i) => `${i ? 'L' : 'M'}${px.toFixed(1)},${py.toFixed(1)}`).join('');
  const [ux, uy] = pts[pts.length - 1];
  return `<svg width="${w}" height="${hh}" viewBox="0 0 ${w} ${hh}" aria-hidden="true"><path d="${d}" fill="none" stroke="var(--mute)" stroke-width="1.5"/><circle cx="${ux}" cy="${uy}" r="2.5" fill="var(--g7-s1)"/></svg>`;
}

// ---------------------------------------------------------------- pestaña: indicadores
export async function renderIndicadores(box) {
  box.className = 'g7i';
  box.innerHTML = `
    <div class="g7i-toolbar"><div class="small mute" data-r="fuente">Cargando indicadores…</div><div class="g7i-resumen" data-r="resumen"></div></div>
    ${card('KPIs del PIMS: último cierre mensual frente a su meta',
      'Datos de demo.core_dashboardsnapshot y demo.core_dashboardtarget. Haga clic en un indicador para ver su evolución 2024-2026.',
      `<div class="g7i-filtros" data-r="filtros"></div><div class="g7i-kpis" data-r="kpis">${vacio('<span class="spin"></span> Cargando…')}</div>`,
      '<button type="button" data-r="btn-informe" title="DOC-G7-02 (cl. 9.1) generado con los datos actuales de la base, sobre la plantilla del curso">Informe de indicadores (Word)</button>')}
    <div class="g7i-grid2">
      ${card('<span data-r="serie-titulo">Evolución del indicador</span>', '<span data-r="serie-sub"></span>',
        '<div class="g7i-chart" data-r="chart-serie"></div><details open><summary class="small mute">Comparativa por año</summary><div data-r="tabla-serie"></div></details>')}
      ${card('Cumplimiento del PIMS por sede (2024-2026)', 'Central y filiales de Camaná, Mollendo y El Pedregal.',
        '<div class="g7i-leyenda" data-r="leyenda-sedes"></div><div class="g7i-chart" data-r="chart-sedes"></div><details><summary class="small mute">Ver tabla</summary><div data-r="tabla-sedes"></div></details>')}
    </div>
    ${card('Pregúntale al agente (consultas sobre el PostgreSQL del PIMS)',
      'Preguntas históricas y comparativas sobre la UNSA que un LLM genérico no puede responder sin leer la base de datos.',
      `<div class="g7i-chips"><span class="small mute">Preguntas de la demo:</span>${PREGUNTAS.map(([t, q]) => `<button type="button" class="ghost g7i-chip" data-q="${esc(q)}">${t}</button>`).join('')}</div>
       <div class="g7i-chat" data-r="chat"></div>
       <div class="row g7i-entrada"><input type="text" data-r="pregunta" placeholder="Ej. ¿Cómo evolucionó la cláusula 9 desde 2024?"><button type="button" data-r="preguntar">Preguntar</button></div>`)}`;
  const $ = (r) => box.querySelector(`[data-r="${r}"]`);
  const st = { dash: null, filtro: 'Todos', sel: 'compliance_global' };

  // DOC-G7-02: el agente arma el Word con los datos que lee en ese momento del PostgreSQL.
  $('btn-informe').addEventListener('click', async () => {
    const boton = $('btn-informe'), texto = boton.textContent;
    boton.disabled = true;
    boton.textContent = 'Generando informe…';
    try {
      const r = await fetch(`${API}/informe-docx`);
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      const url = URL.createObjectURL(await r.blob());
      const enlace = document.createElement('a');
      enlace.href = url;
      enlace.download = 'Informe_de_indicadores_del_PIMS_UNSA.docx';
      document.body.appendChild(enlace);
      enlace.click();
      enlace.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      boton.textContent = texto;
    } catch (e) {
      boton.textContent = `No se pudo generar (${e.message}); reintentar`;
    } finally {
      boton.disabled = false;
    }
  });

  async function cargarSerie(clave) {
    st.sel = clave;
    box.querySelectorAll('.g7i-kpi').forEach((t) => t.classList.toggle('sel', t.dataset.kpi === clave));
    const r = await api(`/serie/${encodeURIComponent(clave)}`);
    if (r.estado !== 'ok') return;
    const d = r.datos, k = d.kpi;
    $('serie-titulo').textContent = `${k.nombre} (2024-2026)`;
    $('serie-sub').textContent = `Responsable: ${k.responsable} · módulo ${k.modulo}`;
    const refs = [];
    if (k.meta !== null) refs.push({ valor: k.meta, etiqueta: 'Meta', color: 'var(--g7-good)' });
    if (k.alerta !== null && k.alerta !== k.meta) refs.push({ valor: k.alerta, etiqueta: 'Alerta', color: 'var(--g7-warn)' });
    graficoLineas($('chart-serie'), {
      series: [{ nombre: k.nombre, color: 'var(--g7-s1)', puntos: d.serie.map((p) => ({ x: p.mes, y: p.valor })) }],
      refs, unidad: k.unidad,
      yMin: k.unidad === '%' ? 0 : null, yMax: k.unidad === '%' ? 100 : (k.unidad === 'nivel' ? 5 : null),
    });
    $('tabla-serie').innerHTML = tabla([['Año'], ['Promedio', 1], ['Cierre', 1], ['Mín.', 1], ['Máx.', 1], ['Meses bajo umbral', 1]], d.anual.map((a) =>
      `<tr><td>${a.ano}</td><td class="num">${fmt(a.promedio, k.unidad)}</td><td class="num">${fmt(a.cierre, k.unidad)}</td><td class="num">${fmt(a.minimo, k.unidad)}</td><td class="num">${fmt(a.maximo, k.unidad)}</td><td class="num">${a.meses_en_rojo} de ${a.meses}</td></tr>`));
  }

  function pintarFiltros() {
    const modulos = ['Todos', ...new Set(st.dash.kpis.map((k) => k.modulo))];
    $('filtros').innerHTML = modulos.map((m) => `<button type="button" class="g7i-filtro${m === st.filtro ? ' on' : ''}" data-m="${esc(m)}">${esc(m)}</button>`).join('');
    $('filtros').querySelectorAll('button').forEach((b) => b.addEventListener('click', () => { st.filtro = b.dataset.m; pintarFiltros(); pintarKpis(); }));
  }

  function pintarKpis() {
    const kpis = st.dash.kpis.filter((k) => st.filtro === 'Todos' || k.modulo === st.filtro);
    $('kpis').innerHTML = kpis.map((k) => {
      const e = ESTADO[k.semaforo] || ESTADO.sin_meta;
      const delta = k.variacion_anual === null ? '' : `${k.variacion_anual > 0 ? '+' : ''}${fmt(k.variacion_anual, k.unidad)} vs. hace 1 año`;
      return `<button type="button" class="g7i-kpi${k.kpi_key === st.sel ? ' sel' : ''}" data-kpi="${esc(k.kpi_key)}" title="Ver evolución 2024-2026">
        <div class="k-label">${esc(k.nombre)}</div>
        <div class="k-valor">${fmt(k.valor, k.unidad)}</div>
        <div class="k-meta">Meta ${fmt(k.meta, k.unidad)} · alerta ${fmt(k.alerta, k.unidad)}</div>
        <div class="k-fila"><span class="k-estado"><span class="g7i-ico" style="background:${e.color}">${e.icono}</span>${e.texto}</span>${sparkline(k.tendencia)}</div>
        <div class="k-fila"><span class="k-meta">${esc(delta)}</span>${k.propio_g7 ? '<span class="k-tag">G7</span>' : ''}</div>
      </button>`;
    }).join('');
    $('kpis').querySelectorAll('.g7i-kpi').forEach((b) => b.addEventListener('click', () => cargarSerie(b.dataset.kpi)));
  }

  async function cargarSedes() {
    const r = await api('/sedes');
    const sedes = r.datos.sedes;
    const orden = ['compliance_sede_central', 'compliance_sede_camana', 'compliance_sede_mollendo', 'compliance_sede_el_pedregal'];
    const datos = (await Promise.all(sedes.map((s) => api(`/serie/${s.kpi_key}`)))).map((x) => x.datos)
      .sort((a, b) => orden.indexOf(a.kpi.kpi_key) - orden.indexOf(b.kpi.kpi_key));   // color por sede, nunca por ranking
    const nombre = (key) => sedes.find((s) => s.kpi_key === key).sede;
    $('leyenda-sedes').innerHTML = datos.map((d, i) => `<span><i style="background:${SERIES[i]}"></i>${esc(nombre(d.kpi.kpi_key))}</span>`).join('')
      + '<span><i class="dash"></i>Meta 80 %</span>';
    graficoLineas($('chart-sedes'), {
      series: datos.map((d, i) => ({ nombre: nombre(d.kpi.kpi_key), color: SERIES[i], puntos: d.serie.map((p) => ({ x: p.mes, y: p.valor })) })),
      refs: [{ valor: 80, etiqueta: 'Meta', color: 'var(--g7-good)' }], unidad: '%', yMin: 0, yMax: 100,
    });
    $('tabla-sedes').innerHTML = tabla([['Sede'], ['Ene 2024', 1], ['Cierre 2024', 1], ['Cierre 2025', 1], ['Último', 1], ['Estado']], sedes.map((s) =>
      `<tr><td>${esc(s.sede)}</td><td class="num">${fmt(s.inicio_2024, '%')}</td><td class="num">${fmt(s.cierres['2024'], '%')}</td><td class="num">${fmt(s.cierres['2025'], '%')}</td><td class="num">${fmt(s.actual, '%')}</td><td>${ESTADO[s.semaforo].texto}</td></tr>`));
  }

  function burbuja(clase, html) {
    const d = document.createElement('div');
    d.className = `g7i-burbuja ${clase}`;
    d.innerHTML = html;
    $('chat').appendChild(d);
    $('chat').scrollTop = $('chat').scrollHeight;
    return d;
  }
  async function preguntar(texto) {
    const q = (texto ?? $('pregunta').value).trim();
    if (!q) return;
    $('pregunta').value = '';
    burbuja('yo', esc(q));
    const espera = burbuja('agente', '<span class="spin"></span> Consultando el PostgreSQL del PIMS…');
    try {
      const r = await post('/preguntar', { pregunta: q });
      const t = esc(r.respuesta).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
      espera.innerHTML = `${t}<span class="g7i-sql">Intención: ${esc(r.datos.intencion)} · tablas: ${esc((r.fuentes || []).join(', '))}<br>${textoFuente(r.datos.fuente_datos)}</span>`;
      if (r.datos.intencion === 'serie' && r.datos.detalle?.kpi) cargarSerie(r.datos.detalle.kpi.kpi_key).catch(() => {});
    } catch (err) {
      espera.textContent = `No se pudo responder (${err.message}).`;
    }
  }
  $('preguntar').addEventListener('click', () => preguntar());
  $('pregunta').addEventListener('keydown', (e) => { if (e.key === 'Enter') preguntar(); });
  box.querySelectorAll('.g7i-chip').forEach((c) => c.addEventListener('click', () => preguntar(c.dataset.q)));

  try {
    const r = await api('/dashboard');
    st.dash = r.datos;
    $('fuente').innerHTML = `${textoFuente(r.datos.fuente)} · cierre ${esc(r.datos.corte || '')}`;
    const s = r.datos.resumen;
    $('resumen').innerHTML = [['verde', s.verdes], ['ambar', s.ambar], ['rojo', s.rojos]]
      .map(([k, n]) => `<span class="g7i-pill"><span class="g7i-ico" style="background:${ESTADO[k].color}">${ESTADO[k].icono}</span>${n} ${ESTADO[k].texto.toLowerCase()}</span>`).join('');
    pintarFiltros();
    pintarKpis();
    await cargarSerie(st.sel);
  } catch (err) {
    $('kpis').innerHTML = vacio(`No se pudo cargar el dashboard del agente G7 (${esc(err.message)}).`);
  }
  cargarSedes().catch(() => { $('chart-sedes').innerHTML = vacio('No se pudo cargar la comparativa por sede.'); });
}

// ---------------------------------------------------------------- pestaña: brecha y alertas
export async function renderBrechaAlertas(box) {
  box.className = 'g7i';
  box.innerHTML = `
    <div class="g7i-grid2">
      ${card('Brecha de las cláusulas 4 a 10', 'demo.core_gaprequirement: cumplimiento promedio por cláusula frente a la meta de 80 %.',
        `<div class="g7i-chart" data-r="chart-clausulas">${vacio('<span class="spin"></span> Cargando…')}</div><details><summary class="small mute">Ver tabla</summary><div data-r="tabla-clausulas"></div></details>`)}
      ${card('Madurez CMMI del Anexo A (SoA)', 'demo.core_gapannexaassessment: 142 controles, nivel promedio por grupo (0 a 5).',
        '<div class="g7i-chart" data-r="chart-anexo"></div><p class="small mute" data-r="excluidos"></p>')}
    </div>
    ${card('Acciones de brecha por responsable', 'Vencidas, sin avance, por vencer en 15 días y en plazo (requisitos y controles con brecha abierta).', '<div data-r="vencidos"></div>')}
    ${card('Acción operativa: alertas diferenciadas a responsables',
      'El agente clasifica a cada responsable (sin avance / a medias / al día) y redacta una citación, un recordatorio o un reconocimiento. No se envía ningún correo: quedan como borradores para el Oficial de Datos Personales (DPO).',
      '<p class="small" data-r="alertas-resumen">Pulse el botón para consultar el PostgreSQL y preparar los borradores.</p><div class="g7i-alertas" data-r="alertas"></div>',
      '<button type="button" data-r="btn-alertas">Preparar alertas a responsables</button>')}`;
  const $ = (r) => box.querySelector(`[data-r="${r}"]`);

  async function prepararAlertas() {
    const b = $('btn-alertas');
    b.disabled = true;
    b.textContent = 'Consultando responsables…';
    try {
      const r = await post('/alertas', { guardar: true });
      const d = r.datos;
      $('alertas-resumen').innerHTML = `${esc(r.respuesta)}<br><span class="mute">${textoFuente(d.fuente)} · fecha de referencia ${esc(d.fecha_referencia)}</span>`;
      $('alertas').innerHTML = Object.entries(ESTADO_ALERTA).map(([clave, cfg]) => {
        const lista = d.alertas.filter((a) => a.estado === clave);
        return `<div><h3 class="g7i-col"><span class="g7i-ico" style="background:${cfg.color}">${cfg.icono}</span>${cfg.titulo} (${lista.length})</h3>${lista.map((a, i) => `
          <div class="g7i-alerta">
            <div class="a-quien">${esc(a.responsable)}</div>
            <div class="small mute">${a.nombre && a.nombre !== a.responsable ? `${esc(a.nombre)} · ` : ''}Sede ${esc(a.sede)}</div>
            <div class="a-cifras">${a.resumen.vencidas_sin_avance} vencidas sin avance · ${a.resumen.vencidas_en_proceso} vencidas en proceso · ${a.resumen.por_vencer_15d} por vencer · ${a.resumen.kpis_en_rojo} KPI bajo umbral</div>
            <div class="a-cifras">Envío programado: ${esc(a.correo.envio_programado.replace('T', ' ').slice(0, 16))} (${esc(a.correo.tipo)})</div>
            <button type="button" class="ghost" data-correo="${clave}-${i}">Ver borrador</button>
            <pre class="g7i-correo" data-c="${clave}-${i}" hidden><strong>Para: ${esc(a.correo.para)}
CC: ${esc(a.correo.cc.join(', '))}
Asunto: ${esc(a.correo.asunto)}</strong>

${esc(a.correo.cuerpo)}</pre>
          </div>`).join('') || vacio('Nadie en este estado.')}</div>`;
      }).join('');
      $('alertas').querySelectorAll('[data-correo]').forEach((btn) => btn.addEventListener('click', () => {
        const c = box.querySelector(`[data-c="${btn.dataset.correo}"]`);
        c.hidden = !c.hidden;
        btn.textContent = c.hidden ? 'Ver borrador' : 'Ocultar borrador';
      }));
    } catch (err) {
      $('alertas-resumen').textContent = `No se pudieron preparar las alertas (${err.message}).`;
    } finally {
      b.disabled = false;
      b.textContent = 'Preparar alertas a responsables';
    }
  }
  $('btn-alertas').addEventListener('click', prepararAlertas);

  try {
    const r = await api('/brecha');
    const c = r.datos.clausulas, a = r.datos.anexo_a;
    graficoBarras($('chart-clausulas'), {
      filas: c.clausulas.map((f) => ({ etiqueta: `Cláusula ${f.clausula}`, valor: f.cumplimiento,
        detalle: `${fmt(f.cumplimiento, '%')} · ${f.brechas_abiertas} brechas abiertas, ${f.vencidas} vencidas, ${f.sin_avance} sin avance` })),
      max: 100, meta: 80, unidad: '%',
    });
    $('tabla-clausulas').innerHTML = tabla([['Cláusula'], ['Requisitos', 1], ['Cumplimiento', 1], ['Hace 1 año', 1], ['Abiertas', 1], ['Vencidas', 1], ['Sin avance', 1]], c.clausulas.map((f) =>
      `<tr><td>${f.clausula}</td><td class="num">${f.requisitos}</td><td class="num">${fmt(f.cumplimiento, '%')}</td><td class="num">${fmt(f.cumplimiento_hace_un_ano, '%')}</td><td class="num">${f.brechas_abiertas}</td><td class="num">${f.vencidas}</td><td class="num">${f.sin_avance}</td></tr>`));
    graficoBarras($('chart-anexo'), {
      filas: a.grupos.map((g) => ({ etiqueta: `${g.grupo} ${g.nombre.replace(/^Controles /, '').replace(/ \(A\.\d\)$/, '')}`.slice(0, 28), valor: g.madurez_promedio,
        detalle: `${g.controles} controles · ${g.implementados} implementados, ${g.en_proceso} en proceso, ${g.sin_avance} sin avance, ${g.vencidos} vencidos` })),
      max: 5, meta: 3.5, unidad: 'nivel', etiquetaMeta: 'Meta CMMI',
    });
    $('excluidos').innerHTML = a.excluidos.length
      ? `<strong>Exclusiones justificadas en la SoA:</strong> ${a.excluidos.map((e) => `${esc(e.control)} ${esc(e.nombre)}`).join('; ')}` : '';
    const v = await api('/vencidos');
    $('vencidos').innerHTML = tabla([['Responsable'], ['Vencidas', 1], ['Sin avance', 1], ['Por vencer (15 d)', 1], ['En plazo', 1], ['Máx. días de atraso', 1]], v.datos.responsables.map((f) =>
      `<tr><td>${esc(f.responsable)}</td><td class="num">${f.vencidas}</td><td class="num">${f.vencidas_sin_avance}</td><td class="num">${f.por_vencer_15d}</td><td class="num">${f.en_plazo}</td><td class="num">${f.max_dias_vencido}</td></tr>`));
  } catch (err) {
    $('chart-clausulas').innerHTML = vacio(`No se pudo cargar la brecha (${esc(err.message)}).`);
  }
}
