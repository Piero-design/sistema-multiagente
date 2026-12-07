// G1 · Formación y concientización. Two clearly separated views:
//  1. "Panel G1": the group's own Vue 3 app, compiled under /g1-app/ and talking to the agent only through /api/g1/*
//     (isolated proxy: it never creates orchestrator executions). Own login (5 RBAC roles), chat + HITL, gap matrix
//     2024–2026 by campus, heat map, coverage radar, nominal evaluations, calendar, exports and PIMS integration.
//     Shown edge to edge (full width, viewport height) with focus mode, full screen and new-tab actions.
//  2. "Asistente vía orquestador (MVP)": the generic agent page, unchanged (chat action + its execution history).
import { h, badge } from '../components/ui.js';
import { AGENTS } from '../services/agents-config.js';
import { agentPage } from './agent.js';

const G1_APP = '/g1-app/';
const VIEWS = [
  ['panel', 'Panel G1', 'Aplicación completa del grupo: tableros, evaluaciones, calendario, exportables'],
  ['mvp', 'Asistente vía orquestador', 'Acción «chat» del MVP con su historial de ejecuciones'],
];
const store = {
  get: (k, d) => { try { return localStorage.getItem(k) ?? d; } catch { return d; } },
  set: (k, v) => { try { localStorage.setItem(k, v); } catch { /* private mode */ } },
};

const icon = (d) => {
  const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  s.setAttribute('viewBox', '0 0 24 24'); s.setAttribute('aria-hidden', 'true');
  const p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
  p.setAttribute('d', d); s.append(p);
  return s;
};
const I = {
  focus: 'M4 5h16v14H4zM9 5v14M6.5 10l-1 2 1 2',
  unfocus: 'M4 5h16v14H4zM9 5v14M5.5 10l1 2-1 2',
  full: 'M8 3H3v5M16 3h5v5M8 21H3v-5M16 21h5v-5',
  ext: 'M14 4h6v6M20 4l-9 9M18 14v6H4V6h6',
  reload: 'M20 12a8 8 0 1 1-2.3-5.6M20 4v5h-5',
  info: 'M12 8h.01M11 12h1v5h1M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18',
};
const tool = (ic, label, onclick, extra = {}) =>
  h('button', { class: 'g1-tool', type: 'button', title: label, 'aria-label': label, onclick, ...extra }, icon(ic), h('span', {}, label));

function chips(health) {
  if (!health) return [h('span', { class: 'g1-chip bad' }, 'Agente G1 sin respuesta')];
  const rag = health.rag || {};
  const out = [
    h('span', { class: 'g1-chip' }, health.db_engine === 'postgres' ? 'PostgreSQL · formacion_g1' : `Base: ${health.db_engine}`),
  ];
  if (rag.motor) out.push(h('span', { class: 'g1-chip' }, `RAG ${rag.motor} · ${(rag.normas_iso ?? 0) + (rag.politicas_negocio ?? 0)} fragmentos`));
  return out;
}

function panelView(box, ctx) {
  const loader = h('div', { class: 'g1-loader' }, h('span', { class: 'spin' }), ' Cargando panel del Grupo 1…');
  const frame = h('iframe', { src: G1_APP, title: 'Panel completo del Agente G1', class: 'g1-frame', allow: 'fullscreen; clipboard-write' });
  frame.addEventListener('load', () => loader.remove());
  ctx.frame = frame;
  box.replaceChildren(h('div', { class: 'g1-stage' }, loader, frame));
}

export async function formacionPage(root) {
  const cfg = AGENTS.formacion;
  const shell = root.closest('.shell');
  // Status and chips load in the background: the page (and the panel) render at once. The single-agent endpoint
  // answers in ms, unlike /api/agents, which probes all eight agents.
  const status = h('span', { class: 'g1-status' });
  fetch('/api/agents/formacion').then((r) => (r.ok ? r.json() : null)).catch(() => null)
    .then((d) => { if (d?.status) status.replaceChildren(badge(d.status)); });
  fetch('/api/g1/health').then((r) => (r.ok ? r.json() : null)).catch(() => null)
    .then((hl) => status.after(...chips(hl)));
  const ctx = { frame: null };
  let view = location.hash === '#mvp' ? 'mvp' : location.hash === '#panel' ? 'panel' : store.get('g1.view', 'panel');
  let focus = store.get('g1.focus', '0') === '1';

  const box = h('div', { class: 'g1-body' });
  const tabs = h('div', { class: 'g1-seg', role: 'tablist' });
  const actions = h('div', { class: 'g1-actions' });
  const about = h('div', { class: 'g1-about', hidden: true },
    h('p', {}, 'Asistente de formación ISO/IEC 27701 (A.3.17, A.3.11, cláusulas 7.2–7.4) y Ley 29733: capacitaciones, ',
      'evaluaciones nominales e indicadores de concientización.'),
    h('p', {}, h('b', {}, 'Panel G1: '), 'interfaz propia del grupo con su inicio de sesión (admin/admin; docente juan.perez/juan123; ',
      'administrativo carlos.ruiz/carlos123; auditor elena.vargas/elena123). Usa /api/g1/* y no genera ejecuciones del ',
      'orquestador. Los correos se registran con su SHA-256 sin salir de la plataforma.'),
    h('p', {}, h('b', {}, 'Asistente vía orquestador: '), 'la acción «chat» del MVP; queda en el historial y en Actividad.'));

  const applyLayout = () => {
    const wide = view === 'panel';
    root.classList.toggle('g1-wide', wide);
    shell?.classList.toggle('g1-focus', wide && focus);
  };

  const drawActions = () => {
    const list = [tool(I.info, 'Acerca de', () => { about.hidden = !about.hidden; })];
    if (view === 'panel') {
      list.unshift(
        tool(focus ? I.unfocus : I.focus, focus ? 'Mostrar menú' : 'Modo enfoque', () => {
          focus = !focus; store.set('g1.focus', focus ? '1' : '0'); applyLayout(); drawActions();
        }),
        tool(I.full, 'Pantalla completa', () => ctx.frame?.requestFullscreen?.()),
        tool(I.reload, 'Recargar', () => { if (ctx.frame) ctx.frame.src = ctx.frame.src; }),
        h('a', { class: 'g1-tool', href: G1_APP, target: '_blank', rel: 'noopener', title: 'Abrir en pestaña nueva' },
          icon(I.ext), h('span', {}, 'Pestaña nueva')));
    }
    actions.replaceChildren(...list);
  };

  const draw = async () => {
    tabs.replaceChildren(...VIEWS.map(([id, label, hint]) => h('button', {
      type: 'button', role: 'tab', title: hint, 'aria-selected': String(id === view), class: id === view ? 'on' : '',
      onclick: () => {
        if (id === view) return;
        view = id; store.set('g1.view', id);
        history.replaceState({}, '', `${location.pathname}#${id}`);
        draw();
      },
    }, label)));
    applyLayout();
    drawActions();
    box.replaceChildren();
    if (view === 'panel') panelView(box, ctx);
    else {
      ctx.frame = null;
      box.append(h('p', { class: 'mute' }, h('span', { class: 'spin' }), ' Cargando asistente…'));
      const inner = h('div');
      await agentPage(inner, 'formacion', { header: false });
      if (view === 'mvp') box.replaceChildren(inner);
    }
  };

  root.append(
    h('header', { class: 'g1-bar' },
      h('div', { class: 'g1-title' },
        h('h1', {}, `G${cfg.group} · ${cfg.title}`),
        status),
      tabs, actions),
    about, box);
  await draw();
}
