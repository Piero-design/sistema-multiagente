// G5 · Terceros y DPA (Agente 7). Page of its own: it brings back the functions of the agent's original page
// (audit with a file, organization context, expedientes with download, profile, renewals, chat) through the
// platform API. Human decisions (DPO/Legal approval, profile validation) stay in «Revisión humana».
import { api, authed, session } from '../services/api.js';
import { h, badge, fmtTime, alertBox, spinner } from '../components/ui.js';
import { AGENTS } from '../services/agents-config.js';
import { table } from './dashboard.js';
import {
  COL, TONO, BANDA_COL, SERIE, bandaDe, panel, grid, kpis, navSecciones, vacio, dona, barras, apiladas, columnas,
  lineas, avanceMeta, pildoraPuntaje, etiqueta, tablaInteractiva, ESTILO_UI,
} from './terceros_ui.js';

const KEY = 'terceros';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
// Same persisted execution as api.run, polled faster at first: reads answer in ~0.2 s, audits take minutes.
const run = async (action, input, onTick) => {
  const { execution_id } = await api.execute(KEY, action, input);
  let e;
  for (let i = 0; ; i++) {
    e = await api.execution(execution_id);
    onTick?.(e);
    if (e.status === 'succeeded' || e.status === 'failed') break;
    await sleep(i < 10 ? 400 : 2500);
  }
  if (e.status === 'failed') throw new Error(e.error || 'falló');
  return { out: (e.result || {}).output, e };
};

// ---- downloads (generated in the browser from the agent's own expediente) ----
function download(name, text, type) {
  const url = URL.createObjectURL(new Blob([text], { type }));
  const a = h('a', { href: url, download: name });
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 2000);
}
const dlJSON = (name, obj) => download(name, JSON.stringify(obj, null, 2), 'application/json');
const dlMD = (name, md) => download(name, md || '', 'text/markdown;charset=utf-8');
const csvCell = (v) => `"${String(v ?? '').replace(/"/g, '""')}"`;
function dlCSV(name, rows, cols) {
  const lines = [cols.map(([, t]) => csvCell(t)).join(',')].concat(rows.map((r) => cols.map(([k]) => csvCell(r[k])).join(',')));
  download(name, '﻿' + lines.join('\r\n'), 'text/csv;charset=utf-8');
}
// ---- deletion: a human decision (signed-in DPO, from «Revisión humana»); the backend records who deleted what ----
async function eliminar(tipo, id, onDone, nombre) {
  const que = tipo === 'expediente' ? `el expediente ${id} (informe, JSON, copia del contrato y su chat)`
    : tipo === 'documento' ? `el documento «${nombre}» de «${id}» (el perfil ya generado no cambia hasta que lo vuelvas a generar)`
    : `el perfil de «${id}» (los documentos y la configuración se conservan)`;
  if (!session.token) { alert('Para eliminar, inicia sesión como DPO en «Revisión humana» y vuelve a esta página.'); return; }
  if (!confirm(`¿Eliminar ${que}?

Se borran los archivos del agente y no se puede deshacer. Descárgalo antes si lo necesitas.`)) return;
  try { const r = await authed('/api/human/terceros/eliminar', nombre ? { tipo, id, nombre } : { tipo, id }); alert(`Eliminado: ${(r.eliminados || []).length} archivo(s).`); onDone?.(); }
  catch (err) { alert(`No se pudo eliminar: ${err.message}`); }
}
const deleteButton = (tipo, id, onDone, label = 'Eliminar', nombre) =>
  h('button', { class: 'ghost', style: 'color:var(--bad)', title: 'Requiere sesión de DPO', onclick: () => eliminar(tipo, id, onDone, nombre) }, label);

const downloadButtons = (id, det) => h('span', { class: 'row' },
  h('button', { class: 'ghost', onclick: () => dlMD(`${id}.md`, det.informe) }, 'Descargar informe (.md)'),
  h('button', { class: 'ghost', onclick: () => dlJSON(`${id}.json`, det.resultado) }, 'Descargar expediente (.json)'));

const readFile = (file) => new Promise((ok, ko) => {
  const r = new FileReader();
  r.onload = () => ok(String(r.result).split(',')[1] || '');
  r.onerror = () => ko(r.error);
  r.readAsDataURL(file);
});

// Minimal Markdown → DOM for the agent's reports (headings, tables, lists, quotes, bold, italics, code, inline HTML
// such as the radar <svg> stays as text). Built with text nodes only: nothing from the report is parsed as HTML.
function inline(text) {
  const out = []; const re = /(\*\*[^*]+\*\*|`[^`]+`|\*[^*\s][^*]*\*)/g; let last = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(text.slice(last, m.index));
    const t = m[0];
    out.push(t.startsWith('**') ? h('strong', {}, t.slice(2, -2)) : t.startsWith('`') ? h('code', {}, t.slice(1, -1)) : h('em', {}, t.slice(1, -1)));
    last = m.index + t.length;
  }
  if (last < text.length) out.push(text.slice(last));
  return out;
}
function markdown(md) {
  const box = h('div', { class: 'mdr' }); const lines = String(md || '').replace(/\r/g, '').split('\n');
  for (let i = 0; i < lines.length;) {
    const l = lines[i];
    if (/^\s*<svg[\s>]/i.test(l)) {
      const svg = []; while (i < lines.length) { svg.push(lines[i]); if (/<\/svg>/i.test(lines[i++])) break; }
      box.append(svgImagen(svg.join('\n'), 'Radar de cumplimiento por sección del Anexo A'));
      continue;
    }
    if (/^\s*\|.*\|\s*$/.test(l)) {
      const rows = []; while (i < lines.length && /^\s*\|.*\|\s*$/.test(lines[i])) rows.push(lines[i++]);
      const cells = (r) => r.trim().replace(/^\||\|$/g, '').split('|').map((c) => c.trim());
      const body = rows.filter((r) => !/^\s*\|[\s:|-]+\|\s*$/.test(r));
      box.append(h('table', {}, h('thead', {}, h('tr', {}, cells(body[0]).map((c) => h('th', {}, inline(c))))),
        h('tbody', {}, body.slice(1).map((r) => h('tr', {}, cells(r).map((c) => h('td', {}, inline(c))))))));
      continue;
    }
    const hd = l.match(/^(#{1,4})\s+(.*)/);
    if (hd) box.append(h(`h${Math.min(hd[1].length + 1, 5)}`, {}, inline(hd[2])));
    else if (/^\s*[-*]\s+/.test(l)) {
      const ul = h('ul'); while (i < lines.length && /^\s*[-*]\s+/.test(lines[i])) ul.append(h('li', {}, inline(lines[i++].replace(/^\s*[-*]\s+/, ''))));
      box.append(ul); continue;
    } else if (/^\s*\d+\.\s+/.test(l)) {
      const ol = h('ol'); while (i < lines.length && /^\s*\d+\.\s+/.test(lines[i])) ol.append(h('li', {}, inline(lines[i++].replace(/^\s*\d+\.\s+/, ''))));
      box.append(ol); continue;
    } else if (/^>\s?/.test(l)) box.append(h('blockquote', {}, inline(l.replace(/^>\s?/, ''))));
    else if (/^\s*```/.test(l)) {
      const code = []; i++; while (i < lines.length && !/^\s*```/.test(lines[i])) code.push(lines[i++]);
      box.append(h('pre', {}, code.join('\n')));
    } else if (/^\s*---+\s*$/.test(l)) box.append(h('hr'));
    else if (l.trim()) box.append(h('p', {}, inline(l)));
    i++;
  }
  return box;
}

const card = (...k) => h('div', { class: 'card', style: 'margin-top:14px' }, ...k);
const field = (label, el) => h('div', {}, h('label', {}, label), el);
const busy = (box, t) => box.replaceChildren(card(spinner(t)));
const fail = (box, err) => box.replaceChildren(alertBox('bad', String(err.message || err)));

// ---- expediente view (summary + report + downloads) ----
// ---- traffic light of the 26 controls, as in the agent's original page (web/index.html) ----
const SEM = {
  'Cumple': { c: 'cumple', col: '#2e9d62' }, 'Parcial': { c: 'parcial', col: '#d49a1f' }, 'No cumple': { c: 'nocumple', col: '#d0453a' },
  'Sin evidencia': { c: 'sinevidencia', col: '#8a94a6' }, 'No aplica': { c: 'noaplica', col: '#8a94a6' },
};
const SECCION_DE = {
  'Condiciones de recolección y tratamiento': 'A.2.2', 'Obligaciones con los titulares': 'A.2.3',
  'Privacidad desde el diseño y por defecto': 'A.2.4', 'Compartición, transferencia y comunicación': 'A.2.5',
  'Consideraciones de seguridad': 'A.3',
};
const estadoBadge = (e) => h('span', { class: `sem-badge ${(SEM[e] || {}).c || ''}` }, e || '—');
const bandaColor = (b) => (/alto/i.test(b || '') ? SEM['No cumple'].col : /medio/i.test(b || '') ? SEM.Parcial.col : SEM.Cumple.col);

// An SVG (the agent's radar) shown as an image: drawn by the browser, never executed.
const svgImagen = (svg, alt) => h('img', { class: 'radar-img', alt, src: 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg) });

function huella(r) {
  const s = r.resumen || {};
  return h('div', {},
    h('div', { class: 'huella' }, (r.controles || []).map((c) => h('div', {
      class: `casilla ${(SEM[c.estado] || {}).c || ''}${c.ambito === 'Propio Agente 7' ? ' propio' : ''}`,
      title: `${c.control} · ${c.titulo || ''}\n${c.estado} · severidad ${c.severidad || '—'}\n${c.observacion || ''}`,
    }, String(c.control || '').replace(/^A\./, '')))),
    h('div', { class: 'leyenda' },
      h('span', {}, h('i', { style: `background:${SEM.Cumple.col}` }), `Cumple ${s.cumple ?? 0}`),
      h('span', {}, h('i', { style: `background:${SEM.Parcial.col}` }), `Parcial ${s.parcial ?? 0}`),
      h('span', {}, h('i', { style: `background:${SEM['No cumple'].col}` }), `No cumple ${s.no_cumple ?? 0}`),
      h('span', {}, h('i', { style: 'border:1.5px dashed #8a94a6' }), `Sin evidencia ${s.sin_evidencia ?? 0}`),
      h('span', {}, h('i', { style: 'background:#8a94a6;opacity:.45' }), `No aplica ${s.no_aplica ?? 0}`),
      h('span', {}, '● ámbito propio del Agente 7')));
}

/* Radar of the base score per Annex A section. Same drawing as radarSVG in the agent (n8n/lib/prompts.js and
   web/index.html); only the colors change so it reads on the light and dark themes of the platform. */
function radarSVG(porDimension, controles) {
  const ejes = Object.entries(porDimension || {}); const n = ejes.length;
  if (n < 3) return '';
  const col = { tinta: '#8f99ab', suave: '#8f99ab', red: '#8f99ab55', area: '#6c8cff', ref: '#2e9d62' };
  const W = 560, H = 400, cx = W / 2, cy = 205, R = 120;
  const ang = (i) => (-90 + (360 / n) * i) * Math.PI / 180;
  const pt = (i, v) => [cx + R * (v / 100) * Math.cos(ang(i)), cy + R * (v / 100) * Math.sin(ang(i))];
  const f = (x) => x.toFixed(1);
  const anillo = (v) => ejes.map((_, i) => pt(i, v).map(f).join(',')).join(' ');
  const escX = (t) => String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  const partir = (t, max) => { const ls = []; let a = ''; for (const w of t.split(' ')) { if (a && (a + ' ' + w).length > max) { ls.push(a); a = w; } else a = a ? a + ' ' + w : w; } if (a) ls.push(a); return ls; };
  const nCtl = (k) => { const sec = SECCION_DE[k]; return sec && Array.isArray(controles) ? controles.filter((c) => String(c.control).startsWith(sec + '.') && c.estado !== 'No aplica').length : null; };
  const o = [`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" font-family="system-ui,-apple-system,Segoe UI,sans-serif">`];
  for (const v of [20, 40, 60, 100]) o.push(`<polygon points="${anillo(v)}" fill="none" stroke="${col.red}" stroke-width="1"/>`);
  o.push(`<polygon points="${anillo(80)}" fill="none" stroke="${col.ref}" stroke-width="1.5" stroke-dasharray="5 4"/>`);
  ejes.forEach((_, i) => { const [x, y] = pt(i, 100); o.push(`<line x1="${cx}" y1="${cy}" x2="${f(x)}" y2="${f(y)}" stroke="${col.red}" stroke-width="1"/>`); });
  for (const v of [20, 40, 60, 80, 100]) o.push(`<text x="${cx + 4}" y="${f(cy - R * v / 100 - 2)}" font-size="9" fill="${v === 80 ? col.ref : col.suave}">${v}</text>`);
  o.push(`<polygon points="${ejes.map(([, v], i) => pt(i, v ?? 0).map(f).join(',')).join(' ')}" fill="${col.area}" fill-opacity="0.22" stroke="${col.area}" stroke-width="2" stroke-linejoin="round"/>`);
  ejes.forEach(([, v], i) => { const [x, y] = pt(i, v ?? 0); o.push(`<circle cx="${f(x)}" cy="${f(y)}" r="3.5" fill="${v === null ? '#fff' : col.area}" stroke="${col.area}" stroke-width="1.5"/>`); });
  ejes.forEach(([k, v], i) => {
    const a = ang(i), c = Math.cos(a), sn = Math.sin(a), x = cx + (R + 18) * c, y = cy + (R + 18) * sn;
    const anc = Math.abs(c) < 0.2 ? 'middle' : c > 0 ? 'start' : 'end', nc = nCtl(k);
    const ls = [`${SECCION_DE[k] ? SECCION_DE[k] + ' · ' : ''}${v === null ? '—' : v}${nc === null ? '' : ` (${nc} ctrl.)`}`, ...partir(k, 24)];
    const y0 = sn < -0.5 ? y - ls.length * 13 + 9 : sn > 0.5 ? y + 9 : y - (ls.length * 13) / 2 + 9;
    o.push(`<text x="${f(x)}" y="${f(y0)}" font-size="11" fill="${col.tinta}" text-anchor="${anc}">${ls.map((l, j) => `<tspan x="${f(x)}" dy="${j ? 13 : 0}"${j ? '' : ' font-weight="700"'}>${escX(l)}</tspan>`).join('')}</text>`);
  });
  o.push(`<text x="12" y="${H - 10}" font-size="10" fill="${col.suave}">Puntaje base por sección, 0-100, sin penalización por alertas. Línea discontinua: 80 (riesgo bajo).</text></svg>`);
  return o.join('');
}

function desglose(r) {
  const p = r.puntaje_proveedor || {}, dims = Object.entries(p.por_dimension || {});
  if (!dims.length) return null;
  return h('div', { class: 'desglose' },
    h('div', { class: 'dims' }, dims.map(([k, v]) => h('div', { class: 'dim' },
      h('span', {}, SECCION_DE[k] ? h('strong', {}, SECCION_DE[k] + ' ') : null, k),
      h('div', { class: 'barra' }, h('span', { style: `width:${v ?? 0}%;background:${v === null ? '#8a94a6' : v >= 80 ? SEM.Cumple.col : v >= 50 ? SEM.Parcial.col : SEM['No cumple'].col}` })),
      h('span', { class: 'num' }, v ?? '—'))),
      h('p', { class: 'small mute' }, 'Puntaje base por sección del Anexo A de ISO/IEC 27701:2025, sin la penalización por alertas.')),
    svgImagen(radarSVG(p.por_dimension, r.controles), 'Radar de cumplimiento por sección del Anexo A'));
}

// ---- chat about an expediente or an organization (pims/chat): same component in the expediente and in «Chat» ----
function chatBox({ ambito, id, organizacion, nombre }) {
  const log = h('div', { class: 'chat-log' });
  const q = h('textarea', { placeholder: ambito === 'expediente'
    ? `Pregunta sobre ${nombre || 'este expediente'}: p. ej. ¿qué cláusulas habría que pedirle para subir el puntaje?`
    : `Pregunta sobre ${nombre || 'la organización'}: p. ej. ¿qué terceros sin DPA tratan datos sensibles?`, style: 'min-height:80px' });
  const vacio = () => h('p', { class: 'mute small' }, 'Todavía no hay preguntas. El chat solo consulta: no modifica el expediente, el puntaje ni el perfil.');
  const burbuja = (m) => h('div', { class: `chat-msg ${m.rol === 'usuario' ? 'yo' : 'ia'}` },
    h('div', { class: 'small mute' }, `${m.rol === 'usuario' ? `Pregunta${m.usuario ? ' · ' + m.usuario : ''}` : 'Respuesta'} · ${fmtTime(m.fecha)}${m.modelo ? ' · ' + m.modelo : ''}`),
    m.rol === 'usuario' ? h('div', {}, m.texto) : markdown(m.texto));
  async function cargar() {
    try {
      const { out: c } = await run('conversacion', { ambito, id });
      const ms = c.mensajes || [];
      log.replaceChildren(...(ms.length ? ms.map(burbuja) : [vacio()]));
      log.scrollTop = log.scrollHeight;
    } catch (err) { fail(log, err); }
  }
  const send = h('button', { onclick: async () => {
    const pregunta = q.value.trim();
    if (!pregunta) return;
    send.disabled = true;
    if (log.querySelector('p.mute')) log.replaceChildren();
    log.append(burbuja({ rol: 'usuario', texto: pregunta, fecha: new Date().toISOString() }));
    const wait = h('div', { class: 'chat-msg ia' }, spinner('El modelo está respondiendo…'));
    log.append(wait); log.scrollTop = log.scrollHeight;
    try {
      const { out: st } = await run('chat', { ambito, id, organizacion, pregunta, usuario: 'plataforma' });
      if (st.estado !== 'terminado') throw new Error(st.mensaje || 'sin respuesta');
      q.value = ''; await cargar();
    } catch (err) { wait.replaceChildren(alertBox('bad', err.message)); }
    send.disabled = false;
  } }, 'Preguntar');
  q.addEventListener('keydown', (ev) => { if (ev.key === 'Enter' && (ev.ctrlKey || ev.metaKey)) send.click(); });
  cargar();
  return h('div', {}, log, q, h('div', { class: 'row', style: 'margin-top:10px' }, send, h('span', { class: 'small mute' }, 'Ctrl+Enter para enviar')));
}

function expedienteView(det, onDeleted) {
  const r = det.resultado || {}, reg = r._registro || {}, p = r.puntaje_proveedor || {}, c = reg.contexto || {};
  const res = r.resumen || {};
  const fuente = { perfil: 'perfil de la organización', bd: 'base de datos del PIMS', ambos: 'perfil + base de datos' }[c.fuente] || 'perfil de la organización';
  return h('div', {},
    h('div', { class: 'row', style: 'justify-content:space-between' },
      h('h2', {}, `${(r.tercero || {}).nombre || reg.id_registro} · ${reg.id_registro || ''}`),
      h('span', { class: 'row' }, downloadButtons(reg.id_registro || 'expediente', det),
        reg.id_registro ? deleteButton('expediente', reg.id_registro, onDeleted) : null)),
    h('div', { class: 'kpis', style: 'margin:10px 0' },
      h('div', { class: 'card' }, h('div', { class: 'small mute' }, 'Puntaje'), h('div', { class: 'kpi', style: `color:${bandaColor(p.banda)}` }, p.valor ?? '—', h('span', { style: 'font-size:14px;font-weight:500' }, '/100')),
        h('div', { class: 'small' }, `${p.banda || ''}${p.base !== undefined ? ` · base ${p.base} − ${p.penalizacion}` : ''}`)),
      h('div', { class: 'card' }, h('div', { class: 'small mute' }, 'Dictamen'), h('div', { style: 'font-weight:700' }, r.dictamen || '—')),
      h('div', { class: 'card' }, h('div', { class: 'small mute' }, 'Aprobación'), h('div', { style: 'font-weight:700' }, (r.aprobacion || {}).estado || '—')),
      h('div', { class: 'card' }, h('div', { class: 'small mute' }, 'Controles'),
        h('div', { class: 'small' }, `${res.cumple ?? 0} cumple · ${res.parcial ?? 0} parcial · ${res.no_cumple ?? 0} no cumple · ${res.sin_evidencia ?? 0} sin evidencia`))),
    h('p', { class: 'small mute' }, `Modelo ${reg.modelo || '—'} · correcciones del JSON: ${reg.reintentos ?? 0} · contexto: ${fuente}` +
      (c.bd ? ` (esquema ${c.bd.esquema}, ${Object.values(c.bd.filas || {}).reduce((a, b) => a + b, 0)} filas)` : '')),
    c.aviso ? alertBox('warn', c.aviso) : null,
    h('h3', { style: 'margin:14px 0 8px;font-size:15px' }, 'Huella del contrato'), huella(r), desglose(r),
    pestanasExpediente(det));
}

// Inner tabs of an expediente, as in the agent's original page: Informe · Alertas · Historial · Preguntar · Matriz · JSON.
function pestanasExpediente(det) {
  const r = det.resultado || {}, reg = r._registro || {}, alertas = r.alertas || [];
  const hist = (r.aprobacion || {}).historial || [];
  const org = (r.organizacion || {}).id || reg.organizacion || '';
  let chat = null;                                   // built once: keeps the conversation while switching tabs
  const P = [
    ['informe', 'Informe', () => (det.informe ? markdown(det.informe) : h('p', { class: 'mute' }, '(sin informe)'))],
    ['alertas', `Alertas (${alertas.length})`, () => (alertas.length ? h('div', {}, alertas.map((a) => h('div', { class: `alerta-g5 ${a.prioridad === 'Alta' ? 'alta' : 'media'}` },
      h('strong', {}, `${a.prioridad} · ${a.tipo}`), ` — ${a.descripcion}`,
      a.controles_relacionados ? h('span', { class: 'small mute' }, ` (${a.controles_relacionados.join(', ')})`) : null)))
      : h('p', { class: 'mute' }, 'Sin alertas.'))],
    ['historial', `Historial (${hist.length})`, () => (hist.length ? table(['Fecha', 'Quién', 'Decisión', 'Comentario'], hist.map((x) => [
      fmtTime(x.fecha), h('span', {}, x.cargo || x.rol || '', h('div', { class: 'small mute' }, x.usuario || '')),
      h('span', {}, x.decision === 'aprobar' ? 'Aprobó' : 'Rechazó', h('div', { class: 'small mute' }, `${x.estado_anterior || ''} → ${x.estado_nuevo || ''}`)),
      x.comentario || '—']))
      : h('p', { class: 'mute' }, 'Nadie ha decidido todavía. El primer paso es del DPO (en «Revisión humana»).'))],
    ['preguntar', 'Preguntar', () => (chat ||= chatBox({ ambito: 'expediente', id: reg.id_registro, organizacion: org, nombre: (r.tercero || {}).nombre }))],
    ['matriz', `Matriz (${(r.controles || []).length})`, () => table(['Control', 'Estado', 'Severidad', 'Evidencia / observación'], (r.controles || []).map((x) => [
      h('span', {}, h('strong', {}, x.control), h('br'), h('span', { class: 'small mute' }, x.titulo || '')), estadoBadge(x.estado), x.severidad || '',
      h('span', { class: 'small' }, String(x.evidencia || '').slice(0, 220), x.observacion ? h('div', { class: 'mute' }, x.observacion) : null)]))],
    ['json', 'Registro JSON', () => h('pre', {}, JSON.stringify(r, null, 2))],
  ];
  let actual = 'informe';
  const barra = h('div', { class: 'tabs exp-tabs' }), cuerpo = h('div', { class: 'exp-cuerpo' });
  const dibujar = () => {
    barra.replaceChildren(...P.map(([k, t]) => h('button', { class: k === actual ? 'on' : '', 'data-p': k, onclick: () => { actual = k; dibujar(); } }, t)));
    cuerpo.replaceChildren(P.find(([k]) => k === actual)[2]());
  };
  dibujar();
  return h('div', { style: 'margin-top:16px' }, barra, cuerpo);
}

// ---------------------------------------------------------------- tabs
async function tabAuditar(box, orgs) {
  const f = h('form', {},
    field('Organización', h('select', { name: 'organizacion' }, orgs.map((o) => h('option', { value: o.id, selected: o.id === 'unsa' }, `${o.nombre} (${o.id})`)))),
    field('Proveedor (opcional)', h('input', { name: 'proveedor', placeholder: 'Nombre del tercero' })),
    field('Contexto de la organización', h('select', { name: 'contexto' },
      h('option', { value: 'perfil' }, 'Perfil de la organización (como el agente original)'),
      h('option', { value: 'bd' }, 'Base de datos del PIMS (Gestitel, solo lectura)'),
      h('option', { value: 'ambos' }, 'Perfil + base de datos'))),
    field('Fecha de referencia (opcional)', h('input', { name: 'fecha_ref', type: 'date' })),
    field('Contrato: archivo .pdf, .md o .txt (opcional)', h('input', { name: 'archivo', type: 'file', accept: '.pdf,.md,.txt' })),
    field('…o pega el texto del contrato', h('textarea', { name: 'contrato_texto', style: 'min-height:200px' },
      AGENTS.terceros.actions[0].fields.find((x) => x.name === 'contrato_texto').demo)),
    h('button', { type: 'submit', style: 'margin-top:14px' }, 'Auditar contrato'));
  const out = h('div');
  f.addEventListener('submit', async (ev) => {
    ev.preventDefault();
    const btn = f.querySelector('button'); btn.disabled = true;
    const v = Object.fromEntries(['organizacion', 'proveedor', 'contexto', 'fecha_ref', 'contrato_texto'].map((k) => [k, f.elements[k].value]));
    const input = { organizacion: v.organizacion, contexto: v.contexto };
    if (v.proveedor.trim()) input.proveedor = v.proveedor.trim();
    if (v.fecha_ref) input.fecha_ref = v.fecha_ref;
    const t0 = Date.now();
    try {
      const file = f.elements.archivo.files[0];
      if (file) input.archivo = { nombre: file.name, base64: await readFile(file) };
      else input.contrato_texto = v.contrato_texto;
      busy(out, 'Auditando…');
      const { out: st, e } = await run('auditar', input, (s) => busy(out, `Estado: ${s.status} · ${Math.round((Date.now() - t0) / 1000)} s (con un modelo real, entre 30 s y unos minutos)`));
      if (st.estado !== 'terminado') {
        out.replaceChildren(alertBox('bad', `La auditoría terminó con error: ${st.mensaje}`),
          st.nota_plataforma ? alertBox('sim', st.nota_plataforma) : null,
          (st.errores || []).length ? card(h('h2', {}, 'Errores'), h('pre', {}, st.errores.join('\n'))) : null);
      } else {
        out.replaceChildren(e.simulated ? alertBox('sim', 'Modo simulado (LLM_MODE=mock)') : null,
          (st.advertencias || []).map((a) => alertBox('warn', a)), card(expedienteView(st.expediente || {}, () => out.replaceChildren(alertBox('info', 'Expediente eliminado.')))));
      }
    } catch (err) { fail(out, err); }
    btn.disabled = false;
  });
  box.replaceChildren(h('div', { class: 'g5-form2' },
    card(h('h2', {}, 'Auditar contrato de encargo (DPA)'),
      h('p', { class: 'small mute' }, 'El modelo califica cada control; el puntaje y el dictamen los calcula el código. El expediente queda «Pendiente DPO»: la aprobación es humana (Revisión humana). Los archivos .docx: guárdalos como PDF o pega su texto.'), f),
    panel('Cómo funciona', null, null, h('ol', { class: 'g5-pasos' },
      h('li', {}, 'Se seudonimizan los datos personales del contrato antes de enviarlo al modelo.'),
      h('li', {}, 'El modelo califica los 26 controles (Cumple, Parcial, No cumple, Sin evidencia, No aplica) con la cita del contrato.'),
      h('li', {}, 'El código calcula el puntaje (0–100), la banda de riesgo y el dictamen; no los decide el modelo.'),
      h('li', {}, 'Se genera el expediente con las enmiendas exigidas y su plazo según la prioridad.'),
      h('li', {}, 'El DPO y luego Legal lo aprueban o rechazan en «Revisión humana».')),
      h('p', { class: 'small mute', style: 'margin:8px 0 0' }, 'Bandas: 80–100 riesgo bajo · 50–79 medio · menos de 50 alto. Con un modelo real tarda entre 30 s y unos minutos.'))), out);
}

async function tabExpedientes(box, orgs) {
  const sel = h('select', {}, h('option', { value: '' }, 'Todas las organizaciones'), orgs.map((o) => h('option', { value: o.id }, o.nombre)));
  const list = h('div'), view = h('div');
  const cols = [['id_registro', 'Expediente'], ['organizacion', 'Organización'], ['proveedor', 'Proveedor'], ['fecha', 'Fecha'], ['puntaje', 'Puntaje'],
    ['banda', 'Banda'], ['dictamen', 'Dictamen'], ['estado', 'Estado'], ['riesgo_pii', 'Riesgo PII'], ['modelo', 'Modelo']];
  async function load() {
    busy(list, 'Cargando expedientes…');
    try {
      const { out } = await run('registro', sel.value ? { organizacion: sel.value } : {});
      const regs = out.registros || [];
      const detalle = async (id) => (await run('detalle', { id })).out;
      const ver = async (r) => { busy(view, 'Abriendo…'); try { view.replaceChildren(card(expedienteView(await detalle(r.id_registro), () => { view.replaceChildren(); load(); }))); view.scrollIntoView({ behavior: 'smooth' }); } catch (err) { fail(view, err); } };
      const todosBtn = h('button', { class: 'ghost', onclick: async (ev) => {
        ev.target.disabled = true; ev.target.textContent = 'Reuniendo…';
        try {
          const todos = [];
          for (const r of regs) todos.push(await detalle(r.id_registro));
          dlJSON(`expedientes_${sel.value || 'todas'}.json`, todos.map((d) => ({ expediente: d.resultado, informe_markdown: d.informe })));
        } catch (err) { list.prepend(alertBox('bad', err.message)); }
        ev.target.disabled = false; ev.target.textContent = 'Descargar todos (.json)';
      } }, 'Descargar todos (.json)');
      if (!regs.length) { list.replaceChildren(panel('Expedientes', null, null, vacio('Sin expedientes.'))); return; }
      const cuenta = (k) => regs.reduce((a, r) => ({ ...a, [r[k] || '—']: (a[r[k] || '—'] || 0) + 1 }), {});
      const bandas = cuenta('banda'), estados = cuenta('estado');
      const pts = regs.map((r) => r.puntaje).filter((p) => p != null);
      const prom = pts.length ? Math.round(pts.reduce((a, b) => a + b, 0) / pts.length) : null;
      const pend = regs.filter((r) => String(r.estado || '').startsWith('Pendiente')).length;
      const rangos = [[0, 49, COL.bad], [50, 59, COL.warn], [60, 69, COL.warn], [70, 79, COL.warn], [80, 89, COL.ok], [90, 100, COL.ok]];
      const tabla = tablaInteractiva({
        filas: regs.map((r) => ({ ...r, _nc: r.resumen?.no_cumple ?? null, _pend: String(r.estado || '').startsWith('Pendiente') ? 'si' : 'no' })),
        buscar: ['id_registro', 'proveedor', 'organizacion', 'dictamen'], placeholder: 'Buscar expediente o proveedor…',
        filtros: [{ clave: 'banda', titulo: 'Banda' }, { clave: 'estado', titulo: 'Estado' }, { clave: '_pend', titulo: 'Aprobación', opciones: [['si', 'Pendientes (DPO o Legal)'], ['no', 'Resueltos']] }, { clave: 'riesgo_pii', titulo: 'Riesgo PII' }, { clave: 'organizacion', titulo: 'Organización' }],
        orden: { clave: 'fecha', dir: 'desc' },
        filaClase: (r) => (r.banda === 'Riesgo alto' ? 'fila-bad' : ''),
        columnas: [
          { clave: 'id_registro', titulo: 'Expediente', render: (r) => h('span', {}, h('strong', { class: 'g5-nw' }, r.id_registro), h('span', { class: 'sub' }, `${r.organizacion} · ${r.fecha || ''}`)) },
          { clave: 'proveedor', titulo: 'Proveedor', render: (r) => h('span', {}, r.proveedor || '—', r.rol ? h('span', { class: 'sub' }, `${r.rol} · PII ${r.riesgo_pii || '—'}`) : null) },
          { clave: 'puntaje', titulo: 'Puntaje', orden: 'num', render: (r) => pildoraPuntaje(r.puntaje, r.banda) },
          { clave: '_nc', titulo: 'No cumple', orden: 'num', num: true, render: (r) => r._nc ?? '—' },
          { clave: 'dictamen', titulo: 'Dictamen', render: (r) => h('span', { class: 'small' }, r.dictamen || '—') },
          { clave: 'estado', titulo: 'Estado', render: (r) => etiqueta(r.estado || '—', ({ Aprobado: COL.ok, Rechazado: COL.bad })[r.estado] || (String(r.estado).startsWith('Pendiente') ? COL.warn : COL.mute)) },
          { clave: '_acc', titulo: '', orden: false, render: (r) => h('span', { class: 'row', style: 'gap:6px;flex-wrap:nowrap' },
            h('button', { class: 'ghost', onclick: () => ver(r) }, 'Ver'),
            h('button', { class: 'ghost', title: 'Informe en Markdown', onclick: async () => { try { const d = await detalle(r.id_registro); dlMD(`${r.id_registro}.md`, d.informe); } catch (err) { fail(view, err); } } }, '.md'),
            h('button', { class: 'ghost', title: 'Expediente en JSON', onclick: async () => { try { const d = await detalle(r.id_registro); dlJSON(`${r.id_registro}.json`, d.resultado); } catch (err) { fail(view, err); } } }, '.json'),
            deleteButton('expediente', r.id_registro, () => { view.replaceChildren(); load(); })) },
        ],
        extra: [h('button', { class: 'ghost', onclick: () => dlCSV(`expedientes_${sel.value || 'todas'}.csv`, regs, cols) }, 'Listado (.csv)'), todosBtn],
      });
      list.replaceChildren(
        h('div', { style: 'margin-top:14px' }, kpis([
          { label: 'Expedientes', value: regs.length, tone: 'brand', sub: sel.value ? 'de la organización' : 'todas las organizaciones', onClick: () => { tabla.filtrar('banda', ''); tabla.filtrar('estado', ''); tabla.filtrar('_pend', ''); } },
          { label: 'Puntaje promedio', value: prom, unit: '/100', tone: prom >= 80 ? 'ok' : prom >= 50 ? 'warn' : 'bad', bar: prom },
          { label: 'Pendientes de aprobación', value: pend, tone: 'warn', sub: 'DPO → Legal', onClick: () => { tabla.filtrar('estado', ''); tabla.filtrar('_pend', 'si'); } },
          { label: 'En riesgo alto', value: bandas['Riesgo alto'] || 0, tone: 'bad', onClick: () => tabla.filtrar('banda', 'Riesgo alto') },
        ])),
        grid(380,
          panel('Distribución de puntajes', 'Bajo 50 = riesgo alto · 50–79 medio · 80+ bajo. Clic en una barra para filtrar por banda', null,
            columnas(rangos.map(([a, b, c]) => ({ label: `${a}–${b}`, value: pts.filter((p) => p >= a && p <= b).length, color: c, title: `Puntaje ${a}–${b}`, banda: bandaDe(a) })),
              { alto: 130, onSelect: (c) => tabla.filtrar('banda', c.banda) })),
          panel('Estado de aprobación', 'Clic para filtrar', null,
            dona(Object.entries(estados).map(([k, v], i) => ({ label: k, value: v, color: ({ Aprobado: COL.ok, Rechazado: COL.bad, 'Pendiente DPO': COL.warn, 'Pendiente Legal': COL.gold })[k] || SERIE[i % SERIE.length], clave: k })),
              { centro: { value: regs.length, label: 'expedientes' }, onSelect: (d) => tabla.filtrar('estado', d.clave) }))),
        panel('Expedientes', 'Los expedientes se guardan como archivos del agente (datos/registro/*.json y *.md); la descarga es una copia exacta.', null, tabla));
    } catch (err) { fail(list, err); }
  }
  sel.addEventListener('change', load);
  box.replaceChildren(card(h('div', { class: 'row' }, h('strong', {}, 'Organización'), h('span', { style: 'min-width:280px' }, sel))), list, view);
  load();
}

async function tabOrganizacion(box, orgs, reload) {
  const sel = h('select', {}, orgs.map((o) => h('option', { value: o.id, selected: o.id === 'unsa' }, `${o.nombre} (${o.id})`)));
  const det = h('div');
  async function load() {
    const id = sel.value, o = orgs.find((x) => x.id === id) || {};
    busy(det, 'Cargando…');
    try {
      const [{ out: perfil }, { out: docs }] = await Promise.all([run('perfil', { organizacion: id }).catch(() => ({ out: {} })), run('documentos', { organizacion: id })]);
      const val = perfil.validacion || {};
      const sinDpa = o.terceros_sin_dpa_evaluado || [];
      const up = h('input', { type: 'file', accept: '.pdf,.md,.txt' }), upOut = h('span', { class: 'small' });
      det.replaceChildren(
        card(h('h2', {}, 'Perfil de la organización'),
          perfil.texto ? h('div', {},
            h('p', { class: 'small' }, `Estado: `, h('strong', {}, val.estado || '—'), ` · formato ${val.valido ? 'válido' : 'con errores'} · ${val.documentos ?? '?'} documento(s) de base`),
            !String(val.estado || '').startsWith('Validado') ? alertBox('warn', 'El perfil está en borrador: lo valida el DPO en «Revisión humana».') : null,
            h('span', { class: 'row' }, h('button', { class: 'ghost', onclick: () => dlMD(`perfil_${id}.md`, perfil.texto) }, 'Descargar perfil (.md)'),
              deleteButton('perfil', id, load, 'Eliminar perfil')),
            h('details', {}, h('summary', {}, 'Ver perfil'), markdown(perfil.texto)))
            : h('p', { class: 'mute' }, 'Esta organización todavía no tiene perfil.'),
          h('div', { class: 'row', style: 'margin-top:10px' },
            h('button', { onclick: async (ev) => {
              ev.target.disabled = true; const t0 = Date.now();
              const msg = h('span', { class: 'small' }); ev.target.after(msg);
              try {
                const { out: st } = await run('perfilar', { organizacion: id }, (s) => { msg.textContent = ` ${s.status} · ${Math.round((Date.now() - t0) / 1000)} s`; });
                msg.textContent = st.estado === 'terminado' ? ' ✔ Perfil generado (Borrador)' : ` ✖ ${st.mensaje}`;
                if (st.estado === 'terminado') load();
              } catch (err) { msg.textContent = ' ✖ ' + err.message; }
              ev.target.disabled = false;
            } }, 'Generar perfil desde los documentos')),
          h('p', { class: 'small mute' }, 'El perfilador (Agente 1 en el código del grupo) resume los documentos institucionales. Puede tardar varios minutos.')),
        card(h('h2', {}, `Documentos institucionales (${(docs.documentos || []).length})`),
          (docs.documentos || []).length ? table(['Documento', 'Tamaño', ''], docs.documentos.map((d) => [d.nombre, d.tam, deleteButton('documento', id, load, 'Eliminar', d.nombre)])) : h('p', { class: 'mute' }, 'Sin documentos.'),
          h('div', { class: 'row', style: 'margin-top:10px' }, h('span', { style: 'max-width:340px' }, up),
            h('button', { class: 'ghost', onclick: async () => {
              const file = up.files[0]; if (!file) return;
              upOut.textContent = 'Subiendo…';
              try {
                const input = { organizacion: id, nombre: file.name };
                if (/\.pdf$/i.test(file.name)) input.base64 = await readFile(file); else input.texto = await file.text();
                await run('subir_documento', input); upOut.textContent = '✔ Guardado'; load();
              } catch (err) { upOut.textContent = '✖ ' + err.message; }
            } }, 'Subir documento'), upOut)),
        card(h('h2', {}, `Terceros sin DPA evaluado (${sinDpa.length})`),
          sinDpa.length ? table(['Tercero / servicio', 'Tipo', 'Proceso', 'Datos'], sinDpa.map((t) => {
            // the agent lists names; the profile has the detail of each third party
            const n = typeof t === 'string' ? t : (t['tercero / servicio'] || t.nombre || '');
            const d = (perfil.terceros || []).find((x) => x['tercero / servicio'] === n) || (typeof t === 'object' ? t : {});
            return [n, d.tipo || '', d.proceso || '', d['datos que trataría'] || ''];
          }))
            : h('p', { class: 'mute' }, 'Ninguno (o la organización no tiene perfil).')));
    } catch (err) { fail(det, err); }
  }
  sel.addEventListener('change', load);
  // new organization
  const nf = h('form', {}, h('div', { class: 'grid g2' },
    field('Id (minúsculas, números y _)', h('input', { name: 'id', placeholder: 'mi_organizacion' })),
    field('Nombre', h('input', { name: 'nombre' })),
    field('Jurisdicción', h('input', { name: 'jurisdiccion', value: 'peru' })),
    field('Cargo del DPO', h('input', { name: 'cargo_dpo', value: 'Oficial de Datos Personales' })),
    field('Cargo de Legal', h('input', { name: 'cargo_legal', value: 'Asesoría Legal' }))),
  h('button', { type: 'submit', style: 'margin-top:12px' }, 'Crear organización'));
  const nOut = h('div');
  nf.addEventListener('submit', async (ev) => {
    ev.preventDefault();
    const v = Object.fromEntries(['id', 'nombre', 'jurisdiccion', 'cargo_dpo', 'cargo_legal'].map((k) => [k, nf.elements[k].value.trim()]));
    try { await run('crear_organizacion', v); nOut.replaceChildren(alertBox('info', `Organización «${v.id}» creada.`)); reload(); } catch (err) { fail(nOut, err); }
  });
  box.replaceChildren(card(h('div', { class: 'row' }, h('strong', {}, 'Organización'), h('span', { style: 'min-width:280px' }, sel))), det,
    card(h('details', {}, h('summary', {}, 'Nueva organización'), nf, nOut)));
  load();
}

async function tabRenovaciones(box) {
  busy(box, 'Calculando alertas…');
  try {
    const { out } = await run('renovaciones', {});
    const regs = out.registros_con_alertas || [];
    const rows = regs.flatMap((r) => (r.alertas || []).map((a) => ({ ...a, id_registro: r.id_registro, proveedor: r.proveedor, organizacion: r.organizacion, fin_vigencia: r.fin_vigencia })));
    const csv = rows.length ? h('button', { class: 'ghost', onclick: () => dlCSV(`renovaciones_${out.fecha_referencia}.csv`, rows,
      [['id_registro', 'Expediente'], ['organizacion', 'Organización'], ['proveedor', 'Proveedor'], ['fin_vigencia', 'Fin de vigencia'], ['prioridad', 'Prioridad'], ['tipo', 'Tipo'], ['descripcion', 'Descripción']]) }, 'Descargar (.csv)') : null;
    if (!rows.length) { box.replaceChildren(panel(`Renovaciones y vencimientos al ${out.fecha_referencia}`, null, null, vacio('No hay contratos por vencer ni renovar.'))); return; }
    const PRI = { Alta: COL.bad, Media: COL.warn, Baja: COL.ok };
    const porPri = rows.reduce((a, r) => ({ ...a, [r.prioridad || '—']: (a[r.prioridad || '—'] || 0) + 1 }), {});
    const porTipo = rows.reduce((a, r) => ({ ...a, [r.tipo || '—']: (a[r.tipo || '—'] || 0) + 1 }), {});
    const tabla = tablaInteractiva({
      filas: rows, buscar: ['proveedor', 'id_registro', 'descripcion'], placeholder: 'Buscar proveedor o alerta…',
      filtros: [{ clave: 'prioridad', titulo: 'Prioridad' }, { clave: 'tipo', titulo: 'Tipo' }],
      orden: { clave: 'fin_vigencia', dir: 'asc' },
      filaClase: (a) => (a.prioridad === 'Alta' ? 'fila-bad' : a.prioridad === 'Media' ? 'fila-warn' : ''),
      columnas: [
        { clave: 'proveedor', titulo: 'Proveedor', render: (a) => h('span', {}, a.proveedor, h('span', { class: 'sub' }, a.id_registro)) },
        { clave: 'fin_vigencia', titulo: 'Fin de vigencia', render: (a) => h('span', { class: 'g5-nw' }, a.fin_vigencia || '—') },
        { clave: 'prioridad', titulo: 'Prioridad', render: (a) => etiqueta(a.prioridad, PRI[a.prioridad]) },
        { clave: 'descripcion', titulo: 'Alerta', render: (a) => h('span', { class: 'small' }, a.descripcion, a.tipo ? h('span', { class: 'sub' }, a.tipo) : null) },
      ],
      extra: csv,
    });
    box.replaceChildren(
      h('div', { style: 'margin-top:14px' }, kpis([
        { label: 'Contratos con alertas', value: regs.length, tone: 'brand', onClick: () => tabla.filtrar('prioridad', '') },
        ...['Alta', 'Media', 'Baja'].filter((p) => porPri[p]).map((p) => ({ label: `Prioridad ${p.toLowerCase()}`, value: porPri[p], tone: p === 'Alta' ? 'bad' : p === 'Media' ? 'warn' : 'ok', onClick: () => tabla.filtrar('prioridad', p) })),
      ])),
      Object.keys(porTipo).length > 1 ? panel('Tipo de alerta', 'Clic para filtrar', null,
        barras(Object.entries(porTipo).sort((a, b) => b[1] - a[1]).map(([k, v], i) => ({ label: k, value: v, color: SERIE[i % SERIE.length] })), { fmt: String, onSelect: (f) => tabla.filtrar('tipo', f.label) })) : null,
      panel(`Renovaciones y vencimientos al ${out.fecha_referencia}`, null, null, tabla));
  } catch (err) { fail(box, err); }
}

// ---- Cartera de proveedores: panorama de todos los terceros, desde las vistas de Gestitel (solo lectura) ----
const BANDA = { 'Riesgo bajo': 'ok', 'Riesgo medio': 'warn', 'Riesgo alto': 'bad' };
const APROB = { Aprobado: 'ok', Rechazado: 'bad', 'Pendiente DPO': 'warn', 'Pendiente Legal': 'warn' };
const APROB_COL = { Aprobado: COL.ok, Rechazado: COL.bad, 'Pendiente DPO': COL.warn, 'Pendiente Legal': COL.gold };
const DICT_COL = { Recomendable: COL.ok, 'Recomendable con condiciones': COL.warn, 'No recomendable sin enmiendas': COL.bad, 'No recomendable': COL.bad };
const tag = (mapa, txt) => h('span', { class: `tag-${mapa[txt] || 'mute'}` }, txt || '—');
const aSerie = (obj, colores) => Object.entries(obj || {}).filter(([, v]) => v).map(([k, v], i) => ({ label: k, value: v, color: colores[k] || SERIE[i % SERIE.length], clave: k }));
const irA = (id) => document.getElementById(id)?.scrollIntoView({ behavior: 'smooth', block: 'start' });

async function tabCartera(box) {
  busy(box, 'Leyendo la cartera desde Gestitel…');
  try {
    const { out } = await run('cartera', {});
    const r = out.resumen || {}, prov = out.proveedores || [];
    const er = (out.enmiendas || {}).resumen || {};
    const sinAud = out.terceros_sin_auditoria || [];
    const tablaProv = prov.length ? tablaInteractiva({
      filas: prov, buscar: ['tercero', 'contrato', 'id_registro', 'titulo'], placeholder: 'Buscar tercero, contrato o expediente…',
      filtros: [{ clave: 'banda', titulo: 'Banda' }, { clave: 'dictamen', titulo: 'Dictamen' }, { clave: 'aprobacion', titulo: 'Aprobación' }],
      orden: { clave: 'puntaje', dir: 'asc' }, porPagina: 10,
      filaClase: (p) => (p.banda === 'Riesgo alto' ? 'fila-bad' : ''),
      columnas: [
        { clave: 'tercero', titulo: 'Tercero / contrato', render: (p) => h('span', {}, h('strong', {}, p.tercero), h('span', { class: 'sub' }, `${p.contrato} · ${p.id_registro}`)) },
        { clave: 'puntaje', titulo: 'Puntaje', orden: 'num', render: (p) => pildoraPuntaje(p.puntaje, p.banda) },
        { clave: 'dictamen', titulo: 'Dictamen', render: (p) => h('span', { class: 'small' }, p.dictamen || '—') },
        { clave: 'aprobacion', titulo: 'Aprobación', render: (p) => etiqueta(p.aprobacion, APROB_COL[p.aprobacion]) },
        { clave: 'incumplimientos', titulo: 'No cumple', orden: 'num', num: true },
        { clave: 'criticos_sin_cumplir', titulo: 'Críticos', orden: 'num', num: true, render: (p) => h('span', { style: p.criticos_sin_cumplir ? `color:${COL.bad};font-weight:700` : '' }, String(p.criticos_sin_cumplir ?? '—')) },
        { clave: 'enmiendas_abiertas', titulo: 'Enmiendas', orden: 'num', num: true },
        { clave: 'fin_vigencia', titulo: 'Fin de vigencia', render: (p) => h('span', { class: 'g5-nw' }, p.fin_vigencia || '—') },
      ],
      extra: h('button', { class: 'ghost', onclick: () => dlCSV(`cartera_proveedores_${out.fecha}.csv`, prov,
        [['tercero', 'Tercero'], ['contrato', 'Contrato'], ['id_registro', 'Expediente'], ['puntaje', 'Puntaje'], ['banda', 'Banda'], ['dictamen', 'Dictamen'],
          ['aprobacion', 'Aprobación'], ['incumplimientos', 'Controles no cumplidos'], ['criticos_sin_cumplir', 'Críticos sin cumplir'], ['fin_vigencia', 'Fin de vigencia'], ['evaluado', 'Evaluado']]) }, 'Descargar (.csv)'),
    }) : null;
    const irProv = (clave, valor) => { if (!tablaProv) return; tablaProv.filtrar(clave, valor); irA('g5-c-prov'); };
    const cmi = out.controles_mas_incumplidos || [];
    const venc = out.vencimientos || [];
    const conId = (id, el) => { el.id = id; el.style.scrollMarginTop = '64px'; return el; };
    box.replaceChildren(
      navSecciones([['g5-c-resumen', 'Resumen'], ['g5-c-prov', 'Proveedores'], ['g5-c-ind', 'Indicadores'], ['g5-c-riesgos', 'Riesgos propuestos'], ['g5-c-enm', 'Enmiendas'],
        ['g5-c-reev', 'Reevaluaciones'], ['g5-c-sub', 'Subencargados'], ['g5-c-ctrl', 'Controles'], ['g5-c-venc', 'Vencimientos']]),
      conId('g5-c-resumen', h('div', { style: 'margin-top:14px' },
        kpis([
          { label: 'Terceros activos', value: r.terceros_activos, tone: 'brand' },
          { label: 'Contratos evaluados', value: r.contratos_evaluados, tone: 'gold', onClick: () => irProv('banda', '') },
          { label: 'Puntaje promedio', value: r.puntaje_promedio, unit: '/100', tone: r.puntaje_promedio >= 80 ? 'ok' : r.puntaje_promedio >= 50 ? 'warn' : 'bad', bar: r.puntaje_promedio },
          { label: 'Enmiendas vencidas', value: er.vencidas ?? 0, tone: 'bad', sub: `${er.en_curso ?? 0} en curso · ${er.cumplidas ?? 0} cumplidas`, onClick: () => irA('g5-c-enm') },
          { label: 'Terceros sin auditar', value: sinAud.length, tone: sinAud.length ? 'warn' : 'ok', onClick: () => irA('g5-c-venc') },
        ]),
        grid(300,
          panel('Banda de riesgo', 'Clic para ver esos proveedores', null, dona(aSerie(r.por_banda, BANDA_COL), { centro: { value: r.contratos_evaluados, label: 'contratos' }, onSelect: (d) => irProv('banda', d.clave) })),
          panel('Dictamen', 'Lo calcula el código a partir de los 26 controles', null, dona(aSerie(r.por_dictamen, DICT_COL), { centro: { value: r.contratos_evaluados, label: 'contratos' }, onSelect: (d) => irProv('dictamen', d.clave) })),
          panel('Aprobación humana', 'DPO → Legal', null, dona(aSerie(r.por_aprobacion, APROB_COL), { centro: { value: r.contratos_evaluados, label: 'contratos' }, onSelect: (d) => irProv('aprobacion', d.clave) }))))),
      conId('g5-c-prov', panel(`Proveedores (${prov.length})`, `Última evaluación de cada contrato DPA al ${out.fecha} (vistas v_dpa_* de Gestitel). El puntaje y el dictamen los calcula el código; la aprobación es la decisión humana DPO → Legal.`, null,
        tablaProv || vacio('Aún no hay contratos evaluados.'))),
      ...cicloDeVida(out, box, conId),
      conId('g5-c-ctrl', panel('Controles más incumplidos en la cartera', 'Cuántos contratos cumplen, cumplen a medias o no cumplen cada control', null,
        cmi.length ? apiladas(cmi.map((c) => ({ label: c.control_code, sub: c.pct_cumplimiento != null ? `${c.pct_cumplimiento} % cumple` : null, partes: c })),
          [['no_cumple', 'No cumple', COL.bad], ['parcial_o_sin_evidencia', 'Parcial o sin evidencia', COL.warn], ['cumple', 'Cumple', COL.ok]], { porcentaje: true })
          : vacio('Ningún control incumplido.'))),
      conId('g5-c-venc', grid(420,
        panel('Contratos vencidos, por vencer o sin fecha de fin', null, null,
          venc.length ? tablaInteractiva({ filas: venc, porPagina: 8, buscar: ['third_party', 'contract_code'], placeholder: 'Buscar…', orden: { clave: 'dias_para_vencer', dir: 'asc' },
            filtros: [{ clave: 'situacion', titulo: 'Situación' }],
            filaClase: (v) => (v.situacion === 'Vencido' ? 'fila-bad' : 'fila-warn'),
            columnas: [
              { clave: 'contract_code', titulo: 'Contrato', render: (v) => h('span', {}, h('strong', {}, v.contract_code), h('span', { class: 'sub' }, v.third_party)) },
              { clave: 'end_date', titulo: 'Fin', render: (v) => h('span', { class: 'g5-nw' }, v.end_date || '—') },
              { clave: 'dias_para_vencer', titulo: 'Días', orden: 'num', num: true, render: (v) => v.dias_para_vencer ?? '—' },
              { clave: 'situacion', titulo: 'Situación', render: (v) => etiqueta(v.situacion, v.situacion === 'Vencido' ? COL.bad : COL.warn) },
            ] }) : vacio('Todos los contratos están vigentes.')),
        panel('Terceros activos sin contrato auditado', null, null,
          sinAud.length ? tablaInteractiva({ filas: sinAud, porPagina: 8, buscar: ['tercero', 'codigo'], orden: { clave: 'codigo', dir: 'asc' }, filtros: [{ clave: 'riesgo_pii', titulo: 'Riesgo PII' }],
            columnas: [{ clave: 'codigo', titulo: 'Código' }, { clave: 'tercero', titulo: 'Tercero' }, { clave: 'rol', titulo: 'Rol' },
              { clave: 'riesgo_pii', titulo: 'Riesgo PII', render: (t) => etiqueta(t.riesgo_pii, ({ Alto: COL.bad, Medio: COL.warn, Bajo: COL.ok })[t.riesgo_pii]) }] })
            : vacio('Todos los terceros activos tienen al menos una auditoría.')))));
  } catch (err) { fail(box, err); }
}

// ---- Ciclo de vida del proveedor (extensión §10 de la base del G5): lo que pasa DESPUÉS de auditar el contrato ----
const NIV = { B: ['ok', 'Bajo'], M: ['warn', 'Medio'], A: ['bad', 'Alto'], C: ['bad', 'Crítico'] };
const niv = (x) => h('span', { class: `tag-${(NIV[x] || ['mute'])[0]}` }, (NIV[x] || [x, x || '—'])[1]);
const SITE = { vencido: ['bad', 'Vencida'], por_vencer: ['warn', 'Por vencer'], al_dia: ['ok', 'Al día'], cumplida: ['ok', 'Cumplida'] };
const sitE = (s) => h('span', { class: `tag-${(SITE[s] || ['mute'])[0]}` }, (SITE[s] || [s, s])[1]);
const fmtVal = (i) => i.valor == null ? '—' : `${i.valor}${i.unidad === '%' ? ' %' : i.unidad === 'días' ? ' días' : ''}`;
const enDias = (d) => (d == null ? null : h('span', { class: 'sub' }, d < 0 ? `hace ${-d} días` : `en ${d} días`));

function cicloDeVida(out, box, conId = (_, el) => el) {
  const ind = out.indicadores || [], rp = out.riesgos_propuestos || [], enm = out.enmiendas || {}, ab = enm.abiertas || [];
  const re = out.reevaluaciones || [], sub = out.subencargados || [], tr = out.transferencias || [], tend = out.tendencia || [];
  const er = enm.resumen || {};
  const avanzar = async (e, estado) => {
    const usuario = prompt(`¿Quién registra que la enmienda ${e.control} de ${e.tercero} queda «${estado.replace('_', ' ')}»?`,
      (session.user && (session.user.user || session.user.name)) || '');
    if (!usuario) return;
    try { await run('remediacion', { id: e.id, estado, usuario }); tabCartera(box); } catch (err) { alert(err.message || err); }
  };
  const PRI = { Alta: COL.bad, Media: COL.warn, Baja: COL.ok };
  const NIV_COL = { B: COL.ok, M: COL.warn, A: COL.bad, C: '#7f1d1d' };
  const enmTot = (er.vencidas || 0) + (er.por_vencer || 0) + (er.en_curso || 0) + (er.cumplidas || 0);
  const tablaEnm = ab.length ? tablaInteractiva({
    filas: ab, buscar: ['tercero', 'contrato', 'control', 'accion', 'responsable'], placeholder: 'Buscar proveedor, control o responsable…',
    filtros: [{ clave: 'situacion', titulo: 'Situación', opciones: Object.entries(SITE).map(([k, [, t]]) => [k, t]) }, { clave: 'prioridad', titulo: 'Prioridad' },
      { clave: 'estado', titulo: 'Estado', opciones: [['pendiente', 'Pendiente'], ['en_curso', 'En curso']] }],
    orden: { clave: 'dias', dir: 'asc' }, porPagina: 10,
    filaClase: (e) => (e.situacion === 'vencido' ? 'fila-bad' : e.situacion === 'por_vencer' ? 'fila-warn' : ''),
    columnas: [
      { clave: 'tercero', titulo: 'Proveedor', render: (e) => h('span', {}, e.tercero, h('span', { class: 'sub' }, e.contrato)) },
      { clave: 'control', titulo: 'Control', render: (e) => h('strong', {}, e.control) },
      { clave: 'accion', titulo: 'Enmienda', orden: false, ancho: '26%', render: (e) => h('span', { class: 'small' }, e.accion) },
      { clave: 'prioridad', titulo: 'Prioridad', render: (e) => etiqueta(e.prioridad, PRI[e.prioridad]) },
      { clave: 'dias', titulo: 'Compromiso', orden: 'num', render: (e) => h('span', { class: 'g5-nw' }, e.fecha_compromiso, enDias(e.dias)) },
      { clave: 'situacion', titulo: 'Situación', render: (e) => h('span', {}, sitE(e.situacion), e.estado === 'en_curso' ? h('span', { class: 'sub' }, 'en curso') : null) },
      { clave: 'responsable', titulo: 'Responsable', render: (e) => h('span', { class: 'small' }, e.responsable || '—') },
      { clave: '_acc', titulo: '', orden: false, render: (e) => h('span', { class: 'row', style: 'gap:6px;flex-wrap:nowrap' },
        e.estado === 'pendiente' ? h('button', { class: 'ghost', onclick: () => avanzar(e, 'en_curso') }, 'En curso') : null,
        h('button', { class: 'ghost', onclick: () => avanzar(e, 'cumplida') }, 'Cumplida')) },
    ],
  }) : null;
  return [
    conId('g5-c-ind', panel('Indicadores con meta (ISO/IEC 27701:2025 §9.1)', 'El valor lo calcula la base en cada consulta; la meta la fija el DPO (tabla g5_meta_indicador). Línea punteada verde = meta.', null,
      ind.length ? h('div', { class: 'g5-grid', style: '--g5-min:220px;margin-top:0' }, ind.map((i) => h('div', { class: 'g5-ind', title: i.referencia || '' },
        h('span', { class: 't' }, i.indicador),
        h('span', { class: 'v', style: `color:${i.cumple == null ? 'inherit' : i.cumple ? COL.ok : COL.bad}` }, fmtVal(i)),
        avanceMeta(i),
        h('span', { class: 'm' }, h('span', {}, `meta ${i.sentido} ${fmtVal({ valor: i.meta, unidad: i.unidad })}`),
          i.cumple == null ? null : etiqueta(i.cumple ? 'Cumple' : 'No cumple', i.cumple ? COL.ok : COL.bad))))) : null,
      tend.length ? h('div', { style: 'margin-top:16px' }, h('h4', { style: 'margin:0 0 6px' }, 'Tendencia por trimestre'),
        lineas(tend.map((t) => t.trimestre), [
          { nombre: 'Puntaje promedio', color: COL.navy, valores: tend.map((t) => t.puntaje_promedio), area: true },
          { nombre: '% en riesgo bajo', color: COL.gold, valores: tend.map((t) => t.pct_riesgo_bajo), unidad: ' %' },
        ], { yMax: 100, refs: [{ valor: 80, etiqueta: 'umbral riesgo bajo (80)', color: COL.ok }] }),
        h('p', { class: 'small mute', style: 'margin:4px 0 0' }, `Evaluaciones por trimestre: ${tend.map((t) => `${t.trimestre} ${t.evaluaciones}`).join(' · ')}`)) : null)),
    conId('g5-c-riesgos', panel(`Riesgos propuestos al registro de riesgos (${rp.length})`, 'Dictamen «No recomendable» o banda «Riesgo alto» → propuesta con reglas fijas (§6.1.2). La lleva a G2 el flujo «G5 → G2» de la página Flujos; la acepta o descarta una persona.', null,
      rp.length ? h('div', { class: 'g5-grid', style: '--g5-min:320px;margin-top:0' }, rp.map((x) => h('div', { class: 'g5-riesgo', style: `--c:${NIV_COL[x.nivel] || COL.mute}` },
        h('div', { class: 'row', style: 'justify-content:space-between;gap:6px' }, h('h4', {}, x.tercero), niv(x.nivel)),
        h('div', { class: 'small mute' }, `${x.contrato} · ${x.id_registro}`),
        h('p', { class: 'small', title: x.amenaza, style: 'margin:6px 0' }, x.amenaza.length > 170 ? x.amenaza.slice(0, 170) + '…' : x.amenaza),
        h('div', { class: 'row', style: 'justify-content:space-between;gap:6px' },
          h('span', { class: 'small' }, 'P × I: ', h('strong', {}, `${(NIV[x.probabilidad] || [, x.probabilidad])[1]} × ${(NIV[x.impacto] || [, x.impacto])[1]}`)),
          x.estado === 'enviado_g2' ? h('span', { class: 'tag-ok' }, 'Evaluado por G2') : h('span', { class: 'tag-warn' }, 'Sin enviar')))))
        : vacio('Ningún proveedor con dictamen desfavorable.'))),
    conId('g5-c-enm', panel('Enmiendas del plan de remediación', 'Cada enmienda exigida al proveedor tiene plazo (Alta 30, Media 60, Baja 90 días desde la evaluación). Las vencidas entran a las Citaciones de Gestión documental. Una evaluación nueva sustituye las enmiendas abiertas de la anterior.', null,
      enmTot ? apiladas([{ label: `${enmTot} enmiendas`, partes: er }], [['vencidas', 'Vencidas', COL.bad], ['por_vencer', 'Por vencer', COL.warn], ['en_curso', 'En curso', COL.blue], ['cumplidas', 'Cumplidas', COL.ok]], { porcentaje: true }) : null,
      h('div', { style: 'margin-top:12px' }, tablaEnm || vacio('No hay enmiendas abiertas.')))),
    conId('g5-c-reev', panel(`Reevaluaciones vencidas o por vencer (${re.length})`, 'La evaluación aprobada por el DPO y Legal pasa a la lista maestra (DIR.PS1-001-EV-<contrato>). Se reevalúa a los 36 meses, o a los 12 si el riesgo PII es Alto (00_definiciones.md §4).', null,
      re.length ? tablaInteractiva({ filas: re, porPagina: 8, buscar: ['tercero', 'contrato', 'documento'], orden: { clave: 'dias', dir: 'asc' },
        filtros: [{ clave: 'situacion', titulo: 'Situación', opciones: [['vencido', 'Vencido'], ['por_vencer', 'Por vencer']] }],
        filaClase: (x) => (x.situacion === 'vencido' ? 'fila-bad' : 'fila-warn'),
        columnas: [
          { clave: 'tercero', titulo: 'Proveedor', render: (x) => h('span', {}, x.tercero, h('span', { class: 'sub' }, x.documento)) },
          { clave: 'ultima_evaluacion', titulo: 'Última evaluación' },
          { clave: 'periodo_meses', titulo: 'Periodo', orden: 'num', render: (x) => `${x.periodo_meses} meses` },
          { clave: 'dias', titulo: 'Reevaluar antes de', orden: 'num', render: (x) => h('span', { class: 'g5-nw' }, x.reevaluar_antes_de, enDias(x.dias)) },
          { clave: 'situacion', titulo: 'Situación', render: (x) => sitTag(x.situacion) },
          { clave: 'en_tramite', titulo: 'En trámite', render: (x) => (x.en_tramite ? 'Sí' : 'No') },
        ] }) : vacio('Todas las reevaluaciones están al día.'))),
    conId('g5-c-sub', panel(`Subencargados (${sub.length}) y transferencias internacionales (${tr.length})`, 'A.2.5.7–A.2.5.9: un subencargado que aparece en una reevaluación es un cambio; si el contrato no garantiza el aviso previo, la alerta es Alta. A.2.5.3: países destino.', null,
      sub.length ? tablaInteractiva({ filas: sub, porPagina: 8, buscar: ['tercero', 'subencargado', 'pais', 'servicio'], orden: { clave: 'alerta', dir: 'asc' },
        filtros: [{ clave: 'alerta', titulo: 'Alerta' }, { clave: 'pais', titulo: 'País' }],
        columnas: [
          { clave: 'tercero', titulo: 'Proveedor', render: (s) => h('span', {}, s.tercero, h('span', { class: 'sub' }, s.contrato)) },
          { clave: 'subencargado', titulo: 'Subencargado' },
          { clave: 'pais', titulo: 'País', render: (s) => h('span', {}, s.pais || '—', s.extranjero ? h('span', { class: 'sub' }, 'extranjero') : null) },
          { clave: 'servicio', titulo: 'Servicio', render: (s) => h('span', { class: 'small' }, s.servicio || '—') },
          { clave: 'garantias_transferencia', titulo: 'Garantías', render: (s) => (s.garantias_transferencia == null ? '—' : s.garantias_transferencia ? 'Sí' : 'No') },
          { clave: 'alerta', titulo: 'Alerta', render: (s) => (s.alerta ? h('span', { class: s.alerta === 'Alta' ? 'tag-bad' : 'tag-warn' }, s.alerta + (s.nuevo_en_reevaluacion ? ' · nuevo' : '')) : '—') },
        ] }) : null,
      tr.length ? h('div', { style: 'margin-top:12px' }, h('h4', { style: 'margin:0 0 6px' }, 'Transferencias internacionales'),
        table(['Proveedor', 'Contrato', 'Países del contrato', 'Países de subencargados', 'A.2.5.3'],
          tr.map((t) => [t.tercero, t.contrato, (t.paises_contrato || []).join(', ') || '—', (t.paises_subencargados || []).join(', ') || '—', t.control_a253 || '—']))) : null)),
  ];
}

// ---- Gestión documental (ISO/IEC 27701:2025 §7.5): vigencias por sede, versiones, citaciones y cobertura ----
const SIT = { vencido: ['bad', 'Vencido'], por_vencer: ['warn', 'Por vencer'], al_dia: ['ok', 'Al día'], obsoleto: ['mute', 'Obsoleto'] };
const sitTag = (s) => h('span', { class: `tag-${(SIT[s] || ['mute'])[0]}` }, (SIT[s] || [s, s])[1]);
const EST = { no_hizo_nada: 'No hizo nada', a_medias: 'A medias', por_vencer: 'Por vencer', cumplio: 'Cumplió' };
const doc = (accion, entrada = {}) => run(accion, entrada).then((r) => r.out);
// "[-borrado-] {+agregado+}" -> text nodes, <del> and <ins> (no innerHTML)
const diffNodes = (t) => t.split(/(\[-.*?-\]|\{\+.*?\+\})/).filter(Boolean).map((p) =>
  p.startsWith('[-') ? h('del', { class: 'd-del' }, p.slice(2, -2)) : p.startsWith('{+') ? h('ins', { class: 'd-ins' }, p.slice(2, -2)) : p);

async function tabDocumental(box) {
  const vista = h('div');
  // Common Grupo B labels (same as G2, G4 and G6): Central | Camaná | Mollendo | El Pedregal
  const sede = h('select', {}, ...[['', 'Todas las sedes'], ['Central', 'Sede central'], ['Camaná', 'Filial Camaná'],
    ['Mollendo', 'Filial Mollendo'], ['El Pedregal', 'Filial El Pedregal']].map(([v, t]) => h('option', { value: v }, t)));
  const sub = [['Vigencias', vVigencias], ['Comparar versiones', vComparar], ['Citaciones', vCitaciones],
    ['Lista maestra', vLista], ['Cobertura ISO', vCobertura], ['Sobres del G3', vHandoffs], ['Preguntar', vPreguntar]];
  let actual = sub[0][0];
  const botones = h('div', { class: 'g5-sub', role: 'tablist' });
  const pintar = () => {
    botones.replaceChildren(...sub.map(([t]) => h('button', { class: t === actual ? 'on' : '', role: 'tab', 'aria-selected': String(t === actual), onclick: () => { actual = t; pintar(); } }, t)));
    busy(vista, 'Consultando la base documental…');
    sub.find(([t]) => t === actual)[1](vista, sede.value || null).catch((err) => fail(vista, err));
  };
  sede.addEventListener('change', pintar);
  box.replaceChildren(card(h('div', { class: 'row', style: 'justify-content:space-between;align-items:flex-end;gap:12px' },
    h('div', {}, h('h2', { style: 'margin:0' }, 'Gestión documental del PIMS'),
      h('p', { class: 'small mute', style: 'margin:4px 0 0;max-width:820px' }, 'Información documentada (ISO/IEC 27701:2025 §7.5) y contratos DPA. Revisión: máx. 24 meses (Directiva 008-2026-UM-OPPM/UNSA §7.6); Política y Alcance, 12 meses. «Por vencer» = 60 días. Datos sintéticos.')),
    h('span', { style: 'min-width:220px' }, field('Sede', sede))),
    h('div', { style: 'margin-top:12px' }, botones)), vista);
  pintar();
}

const TIPO_DOC = { documento: 'Documento', contrato_dpa: 'Contrato DPA', enmienda_dpa: 'Enmienda DPA', reevaluacion_dpa: 'Reevaluación' };
const SIT_TXT = { vencido: 'Vencido', por_vencer: 'Por vencer', al_dia: 'Al día', obsoleto: 'Obsoleto' };
const sitE2 = (x) => etiqueta(SIT_TXT[x] || x, TONO[x]);

async function vVigencias(box, sede) {
  const o = await doc('vigencias', { sede });
  const r = o.resumen, items = o.items || [];
  const cols = [['tipo', 'Tipo'], ['codigo', 'Código'], ['nombre', 'Nombre'], ['sede', 'Sede'], ['vence', 'Vence'], ['dias', 'Días'], ['situacion', 'Situación'], ['en_tramite', 'En trámite'], ['responsable', 'Responsable']];
  const total = (r.vencido || 0) + (r.por_vencer || 0) + (r.al_dia || 0);
  // Default view = what needs attention (same as before: not «al día»); KPIs, chart bars and legend filter the table.
  const tabla = tablaInteractiva({
    filas: items.map((x) => ({ ...x, _pend: x.situacion === 'al_dia' ? 'no' : 'si' })),
    buscar: ['codigo', 'nombre', 'responsable', 'responsable_cargo'], placeholder: 'Buscar código, nombre o responsable…',
    filtros: [
      { clave: '_pend', titulo: 'Vista', todos: 'todo', opciones: [['si', 'Vencidos y por vencer'], ['no', 'Solo al día']], inicial: 'si' },
      { clave: 'situacion', titulo: 'Situación', opciones: Object.entries(SIT_TXT).filter(([k]) => k !== 'obsoleto') },
      { clave: 'tipo', titulo: 'Tipo', opciones: Object.entries(TIPO_DOC) },
      { clave: 'sede', titulo: 'Sede' },
    ],
    orden: { clave: 'dias', dir: 'asc' },
    filaClase: (x) => (x.situacion === 'vencido' ? 'fila-bad' : x.situacion === 'por_vencer' ? 'fila-warn' : ''),
    columnas: [
      { clave: 'codigo', titulo: 'Código', render: (x) => h('span', {}, h('strong', {}, x.codigo), h('span', { class: 'sub' }, x.tipo === 'documento' ? `v${x.version}` : TIPO_DOC[x.tipo] || x.tipo)) },
      { clave: 'nombre', titulo: 'Nombre' },
      { clave: 'sede', titulo: 'Sede' },
      { clave: 'dias', titulo: 'Vence', orden: 'num', render: (x) => h('span', { class: 'g5-nw' }, x.vence, h('span', { class: 'sub' }, x.dias < 0 ? `hace ${-x.dias} días` : `en ${x.dias} días`)) },
      { clave: 'situacion', titulo: 'Situación', render: (x) => h('span', {}, sitE2(x.situacion), x.en_tramite ? h('span', { class: 'sub' }, 'revisión en trámite') : null) },
      { clave: 'responsable', titulo: 'Responsable', render: (x) => h('span', {}, x.responsable, x.responsable_cargo && x.responsable_cargo !== x.responsable ? h('span', { class: 'sub' }, x.responsable_cargo) : null) },
    ],
    extra: h('button', { class: 'ghost', onclick: () => dlCSV(`vigencias_${sede || 'todas'}.csv`, items, cols) }, 'Descargar (.csv)'),
  });
  const verSit = (sit) => { tabla.filtrar('_pend', ''); tabla.filtrar('situacion', sit); };
  const porTipo = Object.entries(o.por_tipo || {}).map(([k, v], i) => ({ label: TIPO_DOC[k] || k, value: v, color: SERIE[i], clave: k }));
  const sedes = Object.entries(o.por_sede || {});
  box.replaceChildren(
    h('div', { style: 'margin-top:14px' }, kpis([
      { label: 'Vencidos', value: r.vencido, tone: 'bad', bar: total ? (r.vencido / total) * 100 : 0, sub: 'clic para filtrar', onClick: () => verSit('vencido') },
      { label: 'Por vencer (≤ 60 días)', value: r.por_vencer, tone: 'warn', bar: total ? (r.por_vencer / total) * 100 : 0, sub: 'clic para filtrar', onClick: () => verSit('por_vencer') },
      { label: 'Al día', value: r.al_dia, tone: 'ok', bar: total ? (r.al_dia / total) * 100 : 0, sub: 'clic para filtrar', onClick: () => verSit('al_dia') },
      { label: 'Ítems controlados', value: total, tone: 'brand', sub: sede ? `sede ${sede}` : 'todas las sedes', onClick: () => { tabla.filtrar('situacion', ''); tabla.filtrar('_pend', ''); } },
    ])),
    grid(380,
      panel('Situación por sede', 'Clic en una sede para ver sus ítems', null,
        sedes.length ? apiladas(sedes.map(([sd, x]) => ({ label: sd, partes: x })),
          [['vencido', 'Vencido', COL.bad], ['por_vencer', 'Por vencer', COL.warn], ['al_dia', 'Al día', COL.ok]],
          { porcentaje: true, onSelect: (f) => { tabla.filtrar('_pend', ''); tabla.filtrar('situacion', ''); tabla.filtrar('sede', f.label); } }) : vacio('Sin datos por sede.')),
      panel('Qué se controla', 'Documentos, contratos, reevaluaciones y enmiendas', null,
        porTipo.length ? dona(porTipo, { centro: { value: total, label: 'ítems' }, onSelect: (d) => { tabla.filtrar('_pend', ''); tabla.filtrar('tipo', d.clave); } }) : vacio('Sin datos.'))),
    panel('Detalle', o.regla, null, tabla));
}

async function vComparar(box) {
  const codigo = h('input', { value: 'LIN.PS4-001' }), desde = h('input', { value: '2.00', style: 'width:90px' }), hasta = h('input', { value: '3.10', style: 'width:90px' });
  const out = h('div');
  const CAMBIO = { modificada: COL.warn, agregada: COL.ok, nueva: COL.ok, eliminada: COL.bad };
  const go = async () => {
    busy(out, 'Comparando…');
    try {
      const o = await doc('comparar', { codigo: codigo.value, desde: desde.value, hasta: hasta.value });
      const cambios = o.cambios || [];
      const tipos = cambios.reduce((a, c) => ({ ...a, [c.cambio]: (a[c.cambio] || 0) + 1 }), {});
      const sims = cambios.filter((c) => c.similitud !== undefined).map((c) => c.similitud);
      const det = cambios.map((c) => h('details', { class: 'g5-cambio', id: `g5-sec-${c.seccion}` },
        h('summary', {}, h('strong', {}, `§${c.seccion} ${c.titulo}`), etiqueta(c.cambio, CAMBIO[c.cambio]),
          c.similitud !== undefined ? h('span', { class: 'g5-sim' }, `similitud ${Math.round(c.similitud * 100)} %`,
            h('span', { class: 'g5-pp-b' }, h('i', { style: `width:${c.similitud * 100}%;background:${COL.navy}` }))) : null),
        h('div', { class: 'cuerpo' }, c.diferencias ? h('p', { class: 'mdr' }, ...diffNodes(c.diferencias)) : h('p', {}, c.despues || c.antes))));
      const abrirTodo = (v) => det.forEach((d) => { d.open = v; });
      out.replaceChildren(
        h('div', { style: 'margin-top:14px' }, kpis([
          { label: 'Secciones con cambios', value: cambios.length, tone: 'brand' },
          { label: 'Secciones sin cambio', value: o.secciones_sin_cambio, tone: 'mute' },
          ...Object.entries(tipos).map(([k, v]) => ({ label: `Secciones ${k}s`, value: v, tone: k === 'eliminada' ? 'bad' : k === 'modificada' ? 'warn' : 'ok' })),
          sims.length ? { label: 'Similitud media', value: Math.round((sims.reduce((a, b) => a + b, 0) / sims.length) * 100), unit: '%', tone: 'gold' } : null,
        ])),
        grid(380,
          panel('Control de cambios', `Versiones con texto: ${(o.versiones_con_texto || []).join(', ')}`, null,
            h('div', { class: 'g5-linea-tiempo' }, (o.control_de_cambios || []).map((v, i, a) => h('div', { class: `g5-hito${i === a.length - 1 ? ' ult' : ''}` },
              h('b', {}, `v${v.version}`), h('span', {}, v.fecha), h('span', {}, v.documento_aprobacion || 'en revisión'), h('span', { title: v.resumen }, v.resumen))))),
          panel('Cuánto cambió cada sección', 'Barra = 100 % − similitud. Clic para ir a la sección', null,
            barras(cambios.map((c) => ({ label: `§${c.seccion} ${c.titulo}`, value: c.similitud === undefined ? 100 : Math.round((1 - c.similitud) * 100), color: CAMBIO[c.cambio] || COL.navy, seccion: c.seccion })),
              { max: 100, fmt: (v) => `${v} %`, onSelect: (f) => { const d = document.getElementById(`g5-sec-${f.seccion}`); if (d) { d.open = true; d.scrollIntoView({ behavior: 'smooth', block: 'center' }); } } }))),
        panel('Diferencias palabra por palabra', h('span', {}, h('del', { class: 'd-del' }, 'texto quitado'), ' · ', h('ins', { class: 'd-ins' }, 'texto agregado')),
          [h('button', { class: 'ghost', onclick: () => abrirTodo(true) }, 'Expandir todo'), h('button', { class: 'ghost', onclick: () => abrirTodo(false) }, 'Contraer todo')], ...det));
      if (det[0]) det[0].open = true;
    } catch (err) { fail(out, err); }
  };
  box.replaceChildren(card(h('div', { class: 'row', style: 'align-items:flex-end;gap:12px;flex-wrap:wrap' }, field('Documento', codigo), field('Desde', desde), field('Hasta', hasta),
    h('button', { onclick: go }, 'Comparar')), h('p', { class: 'small mute', style: 'margin:6px 0 0' }, 'Ejemplo de la Demo 1: Alcance del PIMS LIN.PS4-001, de la versión 2.00 a la 3.10.')), out);
  go();
}

const EST_COL = { no_hizo_nada: COL.bad, a_medias: COL.warn, por_vencer: COL.gold, cumplio: COL.ok };
async function vCitaciones(box, sede) {
  const o = await doc('citaciones', { sede });
  const r = o.resumen, resp = o.responsables || [];
  const generar = h('button', { class: 'ghost', onclick: async () => {
    generar.disabled = true;
    try { const g = await doc('citaciones', { sede, generar: true }); alert(`Oficios generados (sin enviar):\n${g.archivos.join('\n')}`); }
    catch (err) { alert(err.message); } finally { generar.disabled = false; }
  } }, 'Generar oficios (.md)');
  const tabla = tablaInteractiva({
    filas: resp.map((x) => ({ ...x, _hora: x.cita?.hora, _n: (x.pendientes || []).length })),
    buscar: ['responsable', 'cargo', (x) => (x.pendientes || []).map((p) => p.codigo).join(' ')], placeholder: 'Buscar responsable, cargo o código…',
    filtros: [{ clave: 'estado', titulo: 'Estado', opciones: Object.entries(EST) }],
    orden: { clave: '_hora', dir: 'asc' },
    filaClase: (x) => (x.estado === 'no_hizo_nada' ? 'fila-bad' : x.estado === 'a_medias' ? 'fila-warn' : ''),
    columnas: [
      { clave: '_hora', titulo: 'Hora', render: (x) => h('span', {}, h('strong', {}, x.cita?.hora || '—'), h('span', { class: 'sub' }, x.cita?.modalidad || '')) },
      { clave: 'responsable', titulo: 'Responsable', render: (x) => h('span', {}, x.responsable, x.cargo && x.cargo !== x.responsable ? h('span', { class: 'sub' }, x.cargo) : null) },
      { clave: 'estado', titulo: 'Estado', render: (x) => etiqueta(EST[x.estado] || x.estado, EST_COL[x.estado]) },
      { clave: '_n', titulo: 'Pendientes', orden: 'num', render: (x) => (x.pendientes || []).length ? h('details', {}, h('summary', {}, `${x.pendientes.length} ítem(s)`),
        h('div', { class: 'small' }, x.pendientes.map((p) => `${p.codigo} (${p.situacion}${p.en_tramite ? ', en trámite' : ''})`).join(', '))) : '—' },
      { clave: 'accion', titulo: 'Acción / plazo', orden: false, render: (x) => h('span', { class: 'small' }, x.accion, x.plazo ? h('span', { class: 'sub' }, `Plazo: ${x.plazo}`) : null) },
      { clave: '_o', titulo: '', orden: false, render: (x) => h('button', { class: 'ghost', onclick: () => dlMD(`citacion_${x.correo.split('@')[0]}.md`, x.oficio) }, 'Oficio') },
    ],
  });
  const ver = (e) => tabla.filtrar('estado', e);
  box.replaceChildren(
    h('div', { style: 'margin-top:14px' }, kpis([
      { label: 'No hizo nada → presencial', value: r.no_hizo_nada, tone: 'bad', sub: 'desde las 08:00', onClick: () => ver('no_hizo_nada') },
      { label: 'A medias → recordatorio', value: r.a_medias, tone: 'warn', sub: 'revisión en trámite', onClick: () => ver('a_medias') },
      { label: 'Por vencer → aviso', value: r.por_vencer, tone: 'gold', sub: 'vence en ≤ 60 días', onClick: () => ver('por_vencer') },
      { label: 'Cumplió → reconocimiento', value: r.cumplio, tone: 'ok', sub: 'todo vigente', onClick: () => ver('cumplio') },
    ])),
    grid(380,
      panel(`Citaciones para el ${o.dia_citacion}`, `Corte: ${o.fecha_corte || '—'} · ${resp.length} responsables`, null,
        dona(Object.entries(EST).map(([k, t]) => ({ label: t, value: r[k] || 0, color: EST_COL[k], clave: k })), { centro: { value: resp.length, label: 'responsables' }, onSelect: (d) => ver(d.clave) })),
      panel('Responsables con más pendientes', 'Clic para ver su fila', null,
        barras([...resp].sort((a, b) => (b.pendientes || []).length - (a.pendientes || []).length).slice(0, 8)
          .map((x) => ({ label: x.responsable, value: (x.pendientes || []).length, color: EST_COL[x.estado], title: `${x.responsable} · ${EST[x.estado]}` })),
        { fmt: (v) => String(v), onSelect: (f) => tabla.buscar(f.label) }))),
    panel('Agenda de citaciones', `${o.regla} ${o.envio}`, generar, tabla));
}

async function vLista(box) {
  const o = await doc('lista_maestra');
  const docs = o.documentos || [];
  const cols = [['tipo', 'Tipo'], ['codigo', 'Código'], ['version', 'Versión'], ['unidad_organizacion', 'Unidad de organización'], ['documento_aprobacion', 'Documento de aprobación'],
    ['fecha_aprobacion', 'Fecha de aprobación'], ['documento_modificacion', 'Documento de modificación'], ['fecha_modificacion', 'Fecha de modificación'], ['documento_baja', 'Documento de baja'],
    ['nombre', 'Nombre'], ['proceso_codigo', 'Proceso'], ['sede', 'Sede'], ['clasificacion', 'Clasificación'], ['fecha_proxima_revision', 'Próxima revisión'], ['responsable', 'Responsable']];
  const cuenta = (k) => docs.reduce((a, d) => ({ ...a, [d[k] || '—']: (a[d[k] || '—'] || 0) + 1 }), {});
  const sit = cuenta('situacion'), tipos = cuenta('tipo');
  const tabla = tablaInteractiva({
    filas: docs, buscar: ['codigo', 'nombre', 'responsable', 'documento_aprobacion', 'unidad_organizacion'], placeholder: 'Buscar código, nombre, resolución…',
    filtros: [{ clave: 'situacion', titulo: 'Situación', opciones: Object.entries(SIT_TXT) }, { clave: 'tipo', titulo: 'Tipo' }, { clave: 'sede', titulo: 'Sede' },
      { clave: 'proceso_codigo', titulo: 'Proceso' }, { clave: 'clasificacion', titulo: 'Clasificación' }],
    orden: { clave: 'codigo', dir: 'asc' },
    columnas: [
      { clave: 'codigo', titulo: 'Código', render: (d) => h('span', {}, h('strong', {}, d.codigo), h('span', { class: 'sub' }, `${d.tipo || ''} · ${d.proceso_codigo || ''}`)) },
      { clave: 'nombre', titulo: 'Nombre', render: (d) => h('span', {}, d.nombre, h('span', { class: 'sub' }, d.unidad_organizacion || '')) },
      { clave: 'version', titulo: 'Versión', orden: 'num' },
      { clave: 'fecha_aprobacion', titulo: 'Aprobación', render: (d) => h('span', {}, d.documento_aprobacion || '—', h('span', { class: 'sub' }, d.fecha_aprobacion || '')) },
      { clave: 'fecha_modificacion', titulo: 'Modificación', render: (d) => d.documento_modificacion ? h('span', {}, d.documento_modificacion, h('span', { class: 'sub' }, d.fecha_modificacion || '')) : '—' },
      { clave: 'fecha_proxima_revision', titulo: 'Próxima revisión', render: (d) => h('span', {}, d.fecha_proxima_revision || '—', h('div', {}, sitE2(d.situacion))) },
    ],
    extra: h('button', { class: 'ghost', onclick: () => dlCSV('lista_maestra_pims.csv', docs, cols) }, 'Descargar (.csv)'),
  });
  box.replaceChildren(
    h('div', { style: 'margin-top:14px' }, kpis([
      { label: 'Documentos en la lista maestra', value: o.total ?? docs.length, tone: 'brand', onClick: () => tabla.filtrar('situacion', '') },
      { label: 'Revisión al día', value: sit.al_dia || 0, tone: 'ok', onClick: () => tabla.filtrar('situacion', 'al_dia') },
      { label: 'Por vencer', value: sit.por_vencer || 0, tone: 'warn', onClick: () => tabla.filtrar('situacion', 'por_vencer') },
      { label: 'Revisión vencida', value: sit.vencido || 0, tone: 'bad', onClick: () => tabla.filtrar('situacion', 'vencido') },
    ])),
    grid(380,
      panel('Por tipo de documento', 'Clic para filtrar', null,
        barras(Object.entries(tipos).sort((a, b) => b[1] - a[1]).map(([k, v], i) => ({ label: k, value: v, color: SERIE[i % SERIE.length] })), { fmt: (v) => String(v), onSelect: (f) => tabla.filtrar('tipo', f.label) })),
      panel('Situación de la revisión', null, null,
        dona(Object.entries(SIT_TXT).filter(([k]) => sit[k]).map(([k, t]) => ({ label: t, value: sit[k], color: TONO[k], clave: k })), { centro: { value: docs.length, label: 'documentos' }, onSelect: (d) => tabla.filtrar('situacion', d.clave) }))),
    panel('Lista maestra', 'Columnas del Anexo II de la DIR.PE2-001 (el .csv las trae todas)', null, tabla));
}

const COB = { cubierto: ['Cubierto', COL.ok], evidencia_vencida: ['Evidencia vencida', COL.warn], sin_evidencia: ['Sin evidencia', COL.bad] };
async function vCobertura(box) {
  const o = await doc('cobertura');
  const r = o.resumen || {}, req = o.requisitos || [], tot = req.length || 1;
  const tabla = tablaInteractiva({
    filas: req, buscar: ['requisito', 'nombre', (x) => (x.documentos || []).map((d) => d.codigo).join(' ')], placeholder: 'Buscar requisito o documento…',
    filtros: [{ clave: 'estado', titulo: 'Estado', opciones: Object.entries(COB).map(([k, [t]]) => [k, t]) }],
    orden: { clave: 'requisito', dir: 'asc' },
    filaClase: (x) => (x.estado === 'sin_evidencia' ? 'fila-bad' : x.estado === 'evidencia_vencida' ? 'fila-warn' : ''),
    columnas: [
      { clave: 'requisito', titulo: 'Cláusula', render: (x) => h('strong', {}, x.requisito) },
      { clave: 'nombre', titulo: 'Requisito' },
      { clave: 'estado', titulo: 'Estado', render: (x) => etiqueta((COB[x.estado] || [x.estado])[0], (COB[x.estado] || [])[1]) },
      { clave: '_d', titulo: 'Documentos que lo evidencian', orden: false, render: (x) => (x.documentos || []).length
        ? h('span', { class: 'row', style: 'gap:4px;flex-wrap:wrap' }, x.documentos.map((d) => etiqueta(d.codigo, TONO[d.situacion]))) : '—' },
    ],
  });
  box.replaceChildren(
    h('div', { style: 'margin-top:14px' }, kpis(Object.entries(COB).map(([k, [t]]) => ({
      label: t, value: r[k] ?? 0, tone: k === 'cubierto' ? 'ok' : k === 'sin_evidencia' ? 'bad' : 'warn', bar: ((r[k] || 0) / tot) * 100,
      sub: `${Math.round(((r[k] || 0) / tot) * 100)} % de ${req.length} requisitos`, onClick: () => tabla.filtrar('estado', k) })))),
    panel('Cobertura de ISO/IEC 27701:2025 con documentos vigentes', 'Cada requisito necesita al menos un documento vigente como evidencia', null,
      apiladas([{ label: 'Requisitos', partes: Object.fromEntries(Object.keys(COB).map((k) => [k, r[k] || 0])) }], Object.entries(COB).map(([k, [t, c]]) => [k, t, c]), { porcentaje: true }),
      h('div', { style: 'margin-top:12px' }, tabla)));
}

async function vPreguntar(box) {
  const q = h('input', { placeholder: '¿Qué documentos de la filial Camaná están vencidos?', style: 'flex:1' });
  const out = h('div');
  const go = async () => {
    if (!q.value.trim()) return;
    busy(out, 'El agente está consultando…');
    try {
      const o = await doc('asistente', { pregunta: q.value });
      out.replaceChildren(h('div', { class: 'chat-msg ia' }, h('p', {}, o.respuesta),
        h('p', { class: 'small mute' }, `Herramienta: ${o.herramienta} ${JSON.stringify(o.argumentos)} · motor: ${o.motor}${o.nota ? ' · ' + o.nota : ''}`)));
    } catch (err) { fail(out, err); }
  };
  q.addEventListener('keydown', (ev) => { if (ev.key === 'Enter') go(); });
  const EJ = ['¿A quién hay que citar mañana?', '¿Qué cambió en el alcance entre la versión 2.00 y la 3.10?', '¿Qué documentos de la filial Camaná están vencidos?', '¿Qué requisitos de la ISO no tienen evidencia vigente?'];
  box.replaceChildren(panel('Preguntar a la base documental', 'El modelo elige la herramienta (tool calling); los datos los calcula la base. Cada pregunta usa el modelo.', null,
    h('div', { class: 'row', style: 'flex-wrap:nowrap;gap:8px' }, q, h('button', { onclick: go }, 'Preguntar')),
    h('div', { class: 'g5-ejemplos' }, h('span', { class: 'small mute', style: 'align-self:center' }, 'Ejemplos:'),
      EJ.map((t) => h('button', { type: 'button', class: 'g5-chip', title: 'Copiar al cuadro de pregunta', onclick: () => { q.value = t; q.focus(); } }, t))),
    out));
}

// G3 -> G5 receiver (notificar_destinatarios, A.1.3.8): received envelopes and, while the orchestrator does not forward
// them yet, a manual load of the original JSON. The agent verifies the SHA-256 and never sends anything.
async function vHandoffs(box) {
  const o = await doc('handoffs');
  const txt = h('textarea', { rows: 6, style: 'width:100%; font-family:monospace', placeholder: '{"from_agent": "dsar", "to_agent": "terceros", "action": "notificar_destinatarios", ..., "sha256": "..."}' });
  const out = h('div');
  const recibir = async () => {
    busy(out, 'Verificando el hash y cruzando con los contratos…');
    try {
      const r = await doc('recibir_handoff', { sobre: JSON.parse(txt.value) });
      out.replaceChildren(alertBox('info', `Sobre ${r.duplicado ? 'ya registrado' : 'registrado'} (#${r.registro_id}, ${r.estado}); hash verificado. Encargados afectados: ${r.terceros_afectados.length}${r.sistemas_sin_tercero.length ? ` · sistemas sin encargado conocido: ${r.sistemas_sin_tercero.join(', ')}` : ''}.`),
        table(['Sistema', 'Encargado', 'Contrato DPA', 'Sede', 'Situación'], r.terceros_afectados.map((a) => [a.source_system, a.tercero || a.tercero_codigo, a.contrato || 'sin contrato vigente', a.sede || '—', a.situacion ? sitTag(a.situacion) : '—'])),
        h('button', { class: 'ghost', onclick: () => dlMD(`comunicacion_${r.caso}.md`, r.borrador) }, 'Borrador de comunicación (.md)'));
    } catch (err) { fail(out, err); }
  };
  box.replaceChildren(card(h('h3', {}, `Sobres recibidos del G3 (${o.total})`),
    o.total ? table(['#', 'Caso', 'Control', 'Estado', 'Encargados', 'Recibido'], o.handoffs.map((x) => [x.id, x.case_ref, x.control_ref || '—', x.estado, x.terceros, String(x.recibido_at).slice(0, 16).replace('T', ' ')]))
      : h('p', { class: 'mute' }, 'Aún no llegó ningún sobre.'),
    h('details', {}, h('summary', {}, 'Cargar un sobre a mano (JSON original del G3)'), txt, h('button', { onclick: recibir }, 'Verificar y registrar'), out),
    h('p', { class: 'small mute' }, 'El sobre del G3 no trae datos personales: derechos, sistemas, campos y hashes. El G5 verifica el SHA-256, lo deja pendiente de revisión humana y propone la comunicación a los encargados; no envía nada.')));
}

async function tabChat(box, orgs) {
  const { out } = await run('registro', {}).catch(() => ({ out: { registros: [] } }));
  const regs = out.registros || [];
  const ambito = h('select', {}, h('option', { value: 'organizacion' }, 'Una organización'), h('option', { value: 'expediente' }, 'Un expediente'));
  const objetivo = h('select');
  const zona = h('div');
  const fill = () => objetivo.replaceChildren(...(ambito.value === 'expediente'
    ? regs.map((r) => h('option', { value: r.id_registro, 'data-org': r.organizacion, 'data-nombre': r.proveedor || r.id_registro }, `${r.proveedor || r.id_registro} · ${r.id_registro}`))
    : orgs.map((o) => h('option', { value: o.id, 'data-org': o.id, 'data-nombre': o.nombre }, o.nombre))));
  const montar = () => {
    const o = objetivo.selectedOptions[0];
    zona.replaceChildren(o ? chatBox({ ambito: ambito.value, id: o.value, organizacion: o.dataset.org, nombre: o.dataset.nombre })
      : h('p', { class: 'mute' }, 'No hay nada que elegir todavía.'));
  };
  ambito.addEventListener('change', () => { fill(); montar(); });
  objetivo.addEventListener('change', montar);
  fill();
  box.replaceChildren(card(h('h2', {}, 'Chat sobre una organización o un expediente'),
    h('p', { class: 'small mute' }, 'Para un expediente también puedes abrirlo en «Expedientes» y usar su pestaña «Preguntar».'),
    h('div', { class: 'grid g2' }, field('Ámbito', ambito), field('Organización o expediente', objetivo)),
    h('div', { style: 'margin-top:12px' }, zona)));
  montar();
}

async function tabHistorial(box, agentId) {
  const rows = await api.executions(agentId);
  if (!rows.length) { box.replaceChildren(panel('Historial de ejecuciones', null, null, vacio('Sin ejecuciones todavía.'))); return; }
  const EST_EJ = { succeeded: COL.ok, failed: COL.bad, running: COL.blue, queued: COL.mute, waiting_human: COL.warn };
  const porAccion = rows.reduce((a, r) => ({ ...a, [r.action]: (a[r.action] || 0) + 1 }), {});
  const fallidas = rows.filter((r) => r.status === 'failed').length;
  const tabla = tablaInteractiva({
    filas: rows.map((r) => ({ ...r, _modo: r.llm_mode + (r.simulated ? ' (simulado)' : '') })), buscar: ['action', 'status', 'error'], placeholder: 'Buscar acción o error…',
    filtros: [{ clave: 'action', titulo: 'Acción' }, { clave: 'status', titulo: 'Estado' }, { clave: '_modo', titulo: 'Modo' }],
    orden: { clave: 'created_at', dir: 'desc' }, porPagina: 15,
    filaClase: (r) => (r.status === 'failed' ? 'fila-bad' : ''),
    columnas: [
      { clave: 'created_at', titulo: 'Hora', render: (r) => h('span', { class: 'g5-nw' }, fmtTime(r.created_at)) },
      { clave: 'action', titulo: 'Acción', render: (r) => h('strong', {}, r.action) },
      { clave: 'status', titulo: 'Estado', render: (r) => etiqueta(r.status, EST_EJ[r.status]) },
      { clave: '_modo', titulo: 'Modo' },
      { clave: 'error', titulo: 'Error', render: (r) => h('span', { class: 'small' }, r.error || '') },
    ],
  });
  box.replaceChildren(
    h('div', { style: 'margin-top:14px' }, kpis([
      { label: 'Ejecuciones', value: rows.length, tone: 'brand', onClick: () => tabla.filtrar('status', '') },
      { label: 'Correctas', value: rows.filter((r) => r.status === 'succeeded').length, tone: 'ok', onClick: () => tabla.filtrar('status', 'succeeded') },
      { label: 'Fallidas', value: fallidas, tone: fallidas ? 'bad' : 'mute', onClick: () => tabla.filtrar('status', 'failed') },
    ])),
    panel('Acciones más usadas', 'Clic para filtrar', null,
      barras(Object.entries(porAccion).sort((a, b) => b[1] - a[1]).slice(0, 10).map(([k, v]) => ({ label: k, value: v, color: COL.navy })), { fmt: String, onSelect: (f) => tabla.filtrar('action', f.label) })),
    panel('Historial de ejecuciones', null, null, tabla));
}


// ---------------------------------------------------------------- page
const ESTILO = `.mdr{margin:8px 0;line-height:1.55}.mdr h2,.mdr h3{font-size:16px;margin:18px 0 6px}.mdr h4,.mdr h5{font-size:14px;margin:14px 0 4px}
.mdr p{margin:6px 0}.mdr ul,.mdr ol{margin:6px 0 6px 20px;padding:0}.mdr table{margin:8px 0;font-size:13px}
.mdr blockquote{margin:8px 0;padding:6px 12px;border-left:3px solid var(--brand);color:var(--mute)}.mdr code{font:12px ui-monospace,Consolas,monospace}
.huella{display:grid;grid-template-columns:repeat(auto-fill,minmax(62px,1fr));gap:3px}
.casilla{border-radius:4px;padding:6px 4px 5px;font:12px ui-monospace,Consolas,monospace;text-align:center;color:#fff;border:2px solid transparent;position:relative;cursor:default}
.casilla.cumple{background:#2e9d62}.casilla.parcial{background:#d49a1f}.casilla.nocumple{background:#d0453a}
.casilla.sinevidencia{background:transparent;color:var(--mute);border:2px dashed #8a94a6}.casilla.noaplica{background:#8a94a640;color:var(--mute)}
.casilla.propio::after{content:"";position:absolute;top:3px;right:3px;width:5px;height:5px;border-radius:50%;background:currentColor;opacity:.85}
.leyenda{display:flex;flex-wrap:wrap;gap:16px;font-size:13px;color:var(--mute);margin:8px 0 4px}
.leyenda i{display:inline-block;width:11px;height:11px;border-radius:2px;vertical-align:-1px;margin-right:5px}
.desglose{display:grid;grid-template-columns:minmax(0,420px) minmax(0,1fr);gap:18px;align-items:center;margin:14px 0}
.dims{display:grid;gap:8px;align-content:start}.dim{display:grid;grid-template-columns:1fr 120px 44px;gap:10px;align-items:center;font-size:13px}
.barra{height:8px;background:#8a94a633;border-radius:4px;overflow:hidden}.barra span{display:block;height:100%}.num{text-align:right;font-variant-numeric:tabular-nums}
.radar-img{display:block;width:100%;max-width:560px;height:auto;margin:6px auto}
.mdr .radar-img{background:#fff;border-radius:8px;padding:8px}
.sem-badge{display:inline-block;padding:1px 8px;border-radius:99px;font-size:12px;font-weight:700;white-space:nowrap;color:#fff}
.sem-badge.cumple{background:#2e9d62}.sem-badge.parcial{background:#d49a1f}.sem-badge.nocumple{background:#d0453a}
.sem-badge.sinevidencia{background:transparent;color:var(--mute);border:1.5px dashed #8a94a6}.sem-badge.noaplica{background:#8a94a640;color:var(--mute)}
.alerta-g5{padding:8px 12px;border-radius:8px;margin:6px 0;font-size:14px;border-left:4px solid}
.alerta-g5.alta{background:var(--bad-bg);border-color:#d0453a}.alerta-g5.media{background:var(--warn-bg);border-color:#d49a1f}
.exp-tabs{margin:6px 0 10px;border-bottom:1px solid var(--line);padding-bottom:8px}.exp-tabs button{padding:6px 12px;font-size:14px}
.chat-log{max-height:460px;overflow:auto;margin-bottom:10px;display:grid;gap:8px}
.chat-msg{padding:8px 12px;border-radius:10px;border:1px solid var(--line)}.chat-msg.yo{background:var(--bg);margin-left:15%}
.chat-msg.ia{border-left:3px solid var(--brand);margin-right:5%}.chat-msg .mdr{margin:4px 0}
.d-del{color:var(--bad);text-decoration:line-through}.d-ins{color:var(--ok);text-decoration:none;font-weight:600}
.tag-bad,.tag-warn,.tag-ok,.tag-mute{display:inline-block;padding:1px 8px;border-radius:9px;font-size:12px;border:1px solid}
.tag-bad{color:var(--bad)}.tag-warn{color:#b26b00}.tag-ok{color:var(--ok)}.tag-mute{color:#888}
@media (max-width:900px){.desglose{grid-template-columns:1fr}}
.g5-cabecera{display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap;margin-bottom:6px}.g5-cab-txt{flex:1 1 520px;min-width:0}.g5-cab-txt h1{margin:0}
.g5-cab-txt .sub{margin:6px 0 0;max-width:860px}.g5-principios{display:flex;gap:8px;flex-wrap:wrap}
.g5-principios span{font-size:12px;color:var(--mute);background:var(--panel);border:1px solid var(--line);border-radius:99px;padding:4px 11px}.g5-principios b{color:var(--brand)}
.g5-tabs{display:flex;flex-wrap:wrap;gap:6px 18px;align-items:flex-end}.g5-tabgrupo{display:flex;flex-direction:column;gap:4px}
.g5-tabgrupo-l{font-size:10.5px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--mute);padding-left:2px}.g5-tabgrupo-b{display:flex;flex-wrap:wrap;gap:6px}
.g5-sub{display:flex;gap:4px;flex-wrap:wrap;padding:4px;background:var(--bg);border:1px solid var(--line);border-radius:12px;width:fit-content;max-width:100%}
.g5-sub button{font:inherit;font-size:13.5px;padding:6px 13px;border-radius:9px;border:0;background:transparent;color:var(--ink);cursor:pointer}
.g5-sub button:hover:not(:disabled){background:var(--panel);color:var(--ink);box-shadow:none;transform:none}
.g5-sub button.on,.g5-sub button.on:hover:not(:disabled){background:var(--panel);color:var(--brand);font-weight:650;box-shadow:var(--sh)}
.g5-ejemplos{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0}
.g5-cambio{border:1px solid var(--line);border-radius:10px;margin-top:8px;background:var(--panel)}.g5-cambio summary{display:flex;gap:10px;align-items:center;padding:10px 12px;cursor:pointer;list-style:none}
.g5-cambio summary::-webkit-details-marker{display:none}.g5-cambio summary::before{content:"▸";color:var(--mute);transition:transform .15s}.g5-cambio[open] summary::before{transform:rotate(90deg)}
.g5-cambio .cuerpo{padding:0 14px 12px 32px}.g5-sim{margin-left:auto;display:flex;align-items:center;gap:8px;font-size:12px;color:var(--mute)}.g5-sim .g5-pp-b{width:90px;flex:none}
.g5-linea-tiempo{display:flex;gap:0;overflow-x:auto;padding:6px 2px 2px}.g5-hito{flex:1 0 170px;position:relative;padding:18px 12px 0 0}
.g5-hito::before{content:"";position:absolute;top:6px;left:0;right:0;height:2px;background:var(--line)}.g5-hito::after{content:"";position:absolute;top:1px;left:0;width:12px;height:12px;border-radius:50%;background:var(--gold);border:2px solid var(--panel);box-shadow:0 0 0 1px var(--gold)}
.g5-hito.ult::after{background:var(--brand);box-shadow:0 0 0 1px var(--brand)}.g5-hito b{display:block;font-size:14px}.g5-hito span{display:block;font-size:12px;color:var(--mute)}
.g5-form2{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(260px,1fr);gap:16px;align-items:start}.g5-form2 .g5-campos{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px 14px}
.g5-pasos{margin:0;padding-left:18px;font-size:13.5px;line-height:1.6}.g5-pasos li{margin:4px 0}
.g5-riesgo{border:1px solid var(--line);border-left:4px solid var(--c);border-radius:10px;padding:10px 12px;background:var(--panel)}
.g5-riesgo h4{margin:0 0 4px;font-size:14px}.g5-ind{display:flex;flex-direction:column;gap:6px;border:1px solid var(--line);border-radius:10px;padding:11px 12px;background:var(--panel)}
.g5-ind .t{font-size:12.5px;color:var(--mute);min-height:32px}.g5-ind .v{font-size:21px;font-weight:750}.g5-ind .m{font-size:11.5px;color:var(--mute);display:flex;justify-content:space-between;gap:6px}
@media (max-width:980px){.g5-form2{grid-template-columns:1fr}}`;

export async function tercerosPage(root) {
  if (!document.getElementById('estilo-g5')) document.head.append(h('style', { id: 'estilo-g5' }, ESTILO + ESTILO_UI));
  const cfg = AGENTS.terceros;
  const detail = await api.agents().then((l) => l.find((a) => a.group === cfg.group));
  root.append(h('div', { class: 'g5-cabecera' },
    h('div', { class: 'g5-cab-txt' },
      h('div', { class: 'row', style: 'gap:10px;align-items:center' }, h('h1', {}, `G${cfg.group} · ${cfg.title}`), badge(detail.status)),
      h('p', { class: 'sub' }, 'Controla la información documentada del PIMS (versiones, vigencias por sede y citaciones a responsables) y audita los contratos de encargo de tratamiento (DPA) contra ISO/IEC 27701:2025 y la Ley 29733.')),
    h('div', { class: 'g5-principios' },
      h('span', {}, h('b', {}, '26'), ' controles por contrato'),
      h('span', {}, h('b', {}, 'Código'), ' calcula puntaje y dictamen'),
      h('span', {}, h('b', {}, 'DPO → Legal'), ' aprueban en «Revisión humana»'))));
  if (detail.reason) root.append(alertBox(detail.status === 'caido' ? 'bad' : 'warn', detail.reason));

  // The tabs show at once; the organizations load in the background (the tabs that need them wait for them).
  let orgs = [];
  const loadOrgs = async () => { try { orgs = (await run('organizaciones', {})).out.organizaciones || []; } catch { orgs = [{ id: 'unsa', nombre: 'UNSA' }]; } };
  let orgsP = loadOrgs();
  const conOrgs = (fn) => async (b) => { busy(b, 'Cargando organizaciones…'); await orgsP; return fn(b); };

  const TABS = [['Gestión documental', (b) => tabDocumental(b)], ['Auditar', conOrgs((b) => tabAuditar(b, orgs))], ['Expedientes', conOrgs((b) => tabExpedientes(b, orgs))],
    ['Organización y perfil', conOrgs((b) => tabOrganizacion(b, orgs, async () => { orgsP = loadOrgs(); await orgsP; }))],
    ['Cartera de proveedores', (b) => tabCartera(b)], ['Renovaciones', (b) => tabRenovaciones(b)], ['Chat', conOrgs((b) => tabChat(b, orgs))], ['Historial', (b) => tabHistorial(b, detail.id)]];
  const pedida = new URLSearchParams(location.search).get('tab');          // e.g. /agentes/terceros?tab=Expedientes
  let current = (TABS.find(([t]) => t === pedida) || TABS[0])[0];
  // Tabs grouped by module (same names and order as before, so ?tab=<name> keeps working).
  const GRUPOS = [['Documental', ['Gestión documental']], ['Terceros y DPA', ['Auditar', 'Expedientes', 'Cartera de proveedores', 'Renovaciones', 'Organización y perfil', 'Chat']], ['Sistema', ['Historial']]];
  const tabs = h('div', { class: 'tabs g5-tabs' }), box = h('div', { class: 'g5-cuerpo' });
  const draw = () => {
    tabs.replaceChildren(...GRUPOS.map(([g, ts]) => h('div', { class: 'g5-tabgrupo' }, h('span', { class: 'g5-tabgrupo-l' }, g),
      h('div', { class: 'g5-tabgrupo-b' }, ts.map((t) => h('button', { class: t === current ? 'on' : '', 'aria-current': t === current ? 'page' : null,
        onclick: () => { current = t; draw(); } }, t))))));
    TABS.find(([t]) => t === current)[1](box).catch((err) => fail(box, err));
  };
  root.append(tabs, box,
    h('p', { class: 'small mute', style: 'margin-top:18px' }, 'La interfaz original del grupo sigue disponible en esta máquina con «docker compose --profile standalone up -d standalone-g5»: http://localhost:5678/webhook/pims/app'));
  draw();
}
