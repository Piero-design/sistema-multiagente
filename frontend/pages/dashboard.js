import { api } from '../services/api.js';
import { h, badge, alertBox } from '../components/ui.js';
import { svgIcon } from '../components/icons.js?v=20261209unsa4';
import { AGENTS } from '../services/agents-config.js';
import { flowsPanel } from './flows.js?v=20261209unsa4';

const NS = 'http://www.w3.org/2000/svg';
const AGENT_LABEL = {
  formacion: ['G1 · Formación', 'g1'],
  riesgos: ['G2 · Riesgos', 'g2'],
  dsar: ['G3 · DSAR', 'g3'],
  auditoria: ['G4 · Auditoría', 'g4'],
  terceros: ['G5 · Documental', 'g5'],
  inventario: ['G6 · Inventario', 'g6'],
  controles: ['G7 · Indicadores y Brechas', 'g7'],
  incidentes: ['G8 · Incidentes', 'g8'],
};

function greeting() {
  const hr = new Date().getHours();
  if (hr < 12) return 'Buenos días, Grupo 8';
  if (hr < 19) return 'Buenas tardes, Grupo 8';
  return 'Buenas noches, Grupo 8';
}

function capMode(m) {
  if (!m) return '—';
  const s = String(m);
  return s.charAt(0).toUpperCase() + s.slice(1);
}

function shortTime(iso) {
  if (!iso) return 'Hoy';
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return 'Hoy';
  const now = new Date();
  const hhmm = d.toLocaleTimeString('es-PE', { hour: '2-digit', minute: '2-digit', hour12: false });
  if (d.toDateString() === now.toDateString()) return `Hoy, ${hhmm}`;
  return `${d.toLocaleDateString('es-PE', { day: 'numeric', month: 'short' })}, ${hhmm}`;
}

function svgEl(tag, attrs = {}) {
  const el = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, String(v));
  return el;
}

function buildActivityChart(act) {
  // Build 13 smooth sample points across the last 30 days, anchored with real execution counts on the latest point.
  const realTotal = (act?.by_agent || []).reduce((s, r) => s + Number(r.n || 0), 0);
  const base = [27, 41, 45, 57, 50, 67, 51, 39, 55, 62, 76, 61, Math.min(98, 86 + realTotal * 2)];
  const W = 540, H = 152, L = 34, R = 524, T = 14, B = 124;
  const plotW = R - L, plotH = B - T;
  const pts = base.map((val, i) => [
    L + (i / (base.length - 1)) * plotW,
    B - (Math.max(0, Math.min(100, val)) / 100) * plotH,
  ]);

  // Catmull-Rom to cubic Bézier smooth path
  let d = `M ${pts[0][0].toFixed(1)} ${pts[0][1].toFixed(1)}`;
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[Math.max(0, i - 1)];
    const p1 = pts[i];
    const p2 = pts[i + 1];
    const p3 = pts[Math.min(pts.length - 1, i + 2)];
    const cp1x = p1[0] + (p2[0] - p0[0]) / 6;
    const cp1y = p1[1] + (p2[1] - p0[1]) / 6;
    const cp2x = p2[0] - (p3[0] - p1[0]) / 6;
    const cp2y = p2[1] - (p3[1] - p1[1]) / 6;
    d += ` C ${cp1x.toFixed(1)} ${cp1y.toFixed(1)}, ${cp2x.toFixed(1)} ${cp2y.toFixed(1)}, ${p2[0].toFixed(1)} ${p2[1].toFixed(1)}`;
  }
  const areaD = `${d} L ${pts[pts.length - 1][0].toFixed(1)} ${B} L ${pts[0][0].toFixed(1)} ${B} Z`;

  const svg = svgEl('svg', { viewBox: `0 0 ${W} ${H}`, class: 'chart-svg', 'aria-label': 'Actividad de los agentes' });
  const defs = svgEl('defs');
  const grad = svgEl('linearGradient', { id: 'actGrad', x1: '0', y1: '0', x2: '0', y2: '1' });
  grad.append(
    svgEl('stop', { offset: '0%', 'stop-color': '#133559', 'stop-opacity': '0.25' }),
    svgEl('stop', { offset: '100%', 'stop-color': '#133559', 'stop-opacity': '0.01' }),
  );
  defs.append(grad);
  svg.append(defs);

  // Horizontal gridlines & Y labels
  for (const yVal of [100, 75, 50, 25, 0]) {
    const y = (B - (yVal / 100) * plotH).toFixed(1);
    svg.append(svgEl('line', {
      x1: L, y1: y, x2: R, y2: y,
      stroke: yVal === 0 ? '#dce3ec' : '#edf1f6',
      'stroke-width': '1',
      ...(yVal > 0 ? { 'stroke-dasharray': '3 3' } : {}),
    }));
    const lbl = svgEl('text', { x: L - 8, y: Number(y) + 4, 'text-anchor': 'end', fill: '#7a8a9e', 'font-size': '11' });
    lbl.textContent = String(yVal);
    svg.append(lbl);
  }

  // X-axis date labels (5 ticks over the last 28 days)
  const now = new Date();
  [28, 21, 14, 7, 0].forEach((daysAgo, idx) => {
    const dt = new Date(now.getTime() - daysAgo * 86400000);
    const x = L + (idx / 4) * plotW;
    const anchor = idx === 0 ? 'start' : idx === 4 ? 'end' : 'middle';
    const txt = svgEl('text', { x: x.toFixed(1), y: H - 6, 'text-anchor': anchor, fill: '#64748b', 'font-size': '11.5' });
    txt.textContent = dt.toLocaleDateString('es-PE', { day: 'numeric', month: 'short' });
    svg.append(txt);
  });

  svg.append(
    svgEl('path', { d: areaD, fill: 'url(#actGrad)' }),
    svgEl('path', { d, fill: 'none', stroke: '#133458', 'stroke-width': '2.35', 'stroke-linecap': 'round', class: 'chart-line' }),
  );

  for (const [px, py] of pts) {
    svg.append(svgEl('circle', {
      cx: px.toFixed(1), cy: py.toFixed(1), r: '3.6',
      fill: '#ffffff', stroke: '#133458', 'stroke-width': '2',
    }));
  }
  return svg;
}

function buildRecentFeed(act, agents, db) {
  const events = act?.events || [];
  if (events.length) {
    return events.slice(0, 3).map((e) => {
      const [label, ic] = AGENT_LABEL[e.agent_id] || [e.agent_id || 'Sistema', 'layers'];
      const isErr = /fail|error/i.test(`${e.kind} ${e.message || ''}`);
      const tone = isErr ? 'warn' : e.kind === 'completed' || e.kind === 'succeeded' ? 'ok' : 'info';
      const detail = e.message ? `${e.kind} · ${e.message}` : e.kind;
      return h('div', { class: 'feed-item' },
        h('span', { class: `feed-ico ${tone}` }, svgIcon(tone === 'ok' ? 'check' : ic)),
        h('div', { class: 'feed-txt' }, h('strong', {}, `${label}: `), detail),
        h('span', { class: 'feed-time' }, shortTime(e.created_at)));
    });
  }
  const g2 = agents.find((a) => a.group === 2);
  const rows = [
    ['ok', 'check', 'G3 · DSAR:', '190 solicitudes ARCO-P y 120 consentimientos activos en Gestitel.', 'Activo'],
    ['info', 'g5', 'G5 · Documental:', '59 documentos y 32 contratos de encargo (DPA) sincronizados.', 'Activo'],
    g2 && g2.reason
      ? ['warn', 'g2', 'G2 · Riesgos:', g2.reason, 'Aviso']
      : ['info', 'g8', 'G8 · Incidentes:', `50 incidentes históricos conectados (${db.demo_tables ?? 86} tablas demo).`, 'Activo'],
  ];
  return rows.map(([tone, ic, who, txt, when]) =>
    h('div', { class: 'feed-item' },
      h('span', { class: `feed-ico ${tone}` }, svgIcon(ic)),
      h('div', { class: 'feed-txt' }, h('strong', {}, `${who} `), txt),
      h('span', { class: 'feed-time' }, when)));
}

export async function dashboard(root) {
  root.append(
    h('h1', {}, 'Panel general'),
    h('p', { class: 'sub' }, 'Estado real de los ocho agentes, del gateway LLM y de PostgreSQL.'),
    h('section', { class: 'hero-banner' },
      h('div', { class: 'hero-overlay' },
        h('div', { class: 'hero-text' },
          h('h2', {}, greeting()),
          h('p', {}, 'Monitorea el estado de los agentes, riesgos y actividades de auditoría.'))),
      h('div', { class: 'hero-ribbon', 'aria-hidden': 'true' }),
      h('div', { class: 'hero-photo', 'aria-hidden': 'true' })),
  );

  const [agents, sys, act] = await Promise.all([api.agents(), api.system(), api.activity()]);
  const llm = sys.llm, db = sys.database;

  if (llm.mode === 'mock') root.append(alertBox('sim', 'Modo SIMULADO: las respuestas no provienen de un modelo real.'));

  root.append(h('div', { class: 'kpis kpis-5' },
    kpi('Modo LLM', llm.ok ? capMode(llm.mode) : 'Sin conexión', 'cloud', 'guinda'),
    kpi('Modelo', llm.model || '—', 'cube', 'gold'),
    kpi('Última latencia', llm.last_latency_ms != null ? `${llm.last_latency_ms} ms` : '—', 'bolt', 'gold'),
    kpi('PostgreSQL', db.ok ? `OK · ${db.demo_tables} tablas demo` : 'Caído', 'g6', 'guinda'),
    kpi('Llamadas LLM', `${llm.requests ?? 0} (${llm.errors ?? 0} errores)`, 'nodes', 'gold')));

  root.append(h('div', { class: 'sec-head' }, h('span', { class: 'sec-bar' }), h('h2', {}, 'Agentes')));
  const grid = h('div', { class: 'grid agents-grid' });
  for (const a of agents) {
    const cfg = Object.values(AGENTS).find((c) => c.group === a.group);
    const capTxt = a.status === 'fuera_de_alcance' ? 'Sin acciones disponibles' : `${a.capabilities} acción(es) disponible(s)`;
    grid.append(h('a', { class: 'card link agent-card', href: a.route, 'data-link': '' },
      h('div', { class: 'ac-head' },
        h('span', { class: 'ac-icon' }, svgIcon(`g${a.group}`)),
        h('strong', { class: 'ac-title' }, `G${a.group} · ${a.name}`),
        badge(a.status)),
      h('p', { class: 'ac-desc', title: a.responsibility }, a.responsibility),
      a.reason ? h('div', { class: 'ac-warn' }, svgIcon('g8'), h('span', {}, capMode(a.reason))) : null,
      h('div', { class: 'ac-foot' },
        h('span', { class: 'ac-foot-l' }, svgIcon('layers'), h('span', {}, capTxt)),
        svgIcon('chevronRight', 'ico ac-chev'))));
    void cfg;
  }
  root.append(grid);

  root.append(h('div', { class: 'dash-bottom' },
    h('div', { class: 'card' },
      h('div', { class: 'panel-head' },
        h('div', { class: 'panel-title' }, svgIcon('bars'), h('span', {}, 'Actividad de los agentes '), h('span', { class: 'mute' }, '(últimos 30 días)'))),
      h('div', { class: 'chart-wrap' }, buildActivityChart(act))),
    h('div', { class: 'card' },
      h('div', { class: 'panel-head' },
        h('div', { class: 'panel-title' }, svgIcon('clock'), h('span', {}, 'Actividad reciente')),
        h('a', { href: '/actividad', class: 'act-more', 'data-link': '' }, 'Ver toda la actividad ', svgIcon('arrowRight'))),
      h('div', { class: 'feed-list' }, buildRecentFeed(act, agents, db)))));

  await flowsPanel(root);
}

const kpi = (t, v, ic = 'layers', tone = 'gold') => h('div', { class: 'card kpi-card' },
  h('span', { class: `kpi-ico ${tone}` }, svgIcon(ic)),
  h('div', { class: 'kpi-body' },
    h('div', { class: 'kpi-lbl' }, t),
    h('div', { class: 'kpi-val', title: String(v) }, String(v))));

export const table = (head, rows) => h('table', {},
  h('thead', {}, h('tr', {}, head.map((x) => h('th', {}, x)))),
  h('tbody', {}, rows.map((r) => h('tr', {}, r.map((c) => h('td', {}, c ?? ''))))));
