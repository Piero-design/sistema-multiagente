import { auditoriaPage } from './pages/auditoria.js?v=20261208g4b';
import { h } from './components/ui.js';
import { api } from './services/api.js';
import { ORDER } from './services/agents-config.js';
import { dashboard } from './pages/dashboard.js?v=20261104i';
import { agentPage } from './pages/agent.js';
import { tercerosPage } from './pages/terceros.js';
import { actividad, configuracion } from './pages/system.js?v=20261104i';
import { revision } from './pages/revision.js';
import { dsarPage } from './pages/dsar.js';
import { controlesPage } from './pages/controles.js?v=20261104i';
import { formacionPage } from './pages/formacion.js';
import { riesgosPage } from './pages/riesgos.js';

const app = document.getElementById('app');

async function shell(path) {
  let status = {};
  try { (await api.agents()).forEach((a) => { status[a.route] = a.status; }); } catch { /* sidebar still renders */ }
  const nav = h('nav', { class: 'nav' });
  ORDER.forEach(([to, label], i) => {
    if (i === 1) nav.append(h('h6', {}, 'Agentes'));
    if (to === '/revision') nav.append(h('h6', {}, 'Sistema'));
    nav.append(h('a', { href: to, class: to === path || (to !== '/' && path.startsWith(to + '/')) ? 'on' : '', 'data-link': '' }, label, status[to] ? h('span', { class: `dot ${status[to]}` }) : null));
  });
  const main = h('main');
  app.replaceChildren(h('div', { class: 'shell' }, h('aside', { class: 'side' }, h('div', { class: 'brand' }, h('i'), 'PIMS multiagente'), nav), main));
  return main;
}

async function route() {
  const path = location.pathname.replace(/\/$/, '') || '/';
  const main = await shell(path);
  try {
    // G3 has its own page (tools + DPO management); every other agent uses the generic page below.
    if (path === '/agentes/dsar' || path === '/agentes/dsar/gestion') return await dsarPage(main, route);
    const m = path.match(/^\/agentes\/(\w+)$/);
    if (path === '/') await dashboard(main);
    else if (m && m[1] === 'auditoria') await auditoriaPage(main);
    else if (m && m[1] === 'terceros') await tercerosPage(main);   // G5 has its own page (all of its functions)
    else if (m && m[1] === 'controles') await controlesPage(main);  // G7 has its own specialized page
    else if (m && m[1] === 'formacion') await formacionPage(main);  // G1: MVP tab + isolated full panel (/g1-app/)
    else if (m && m[1] === 'riesgos') await riesgosPage(main);      // G2: ISO Studio functions (chat with memory, Mermaid, PDF/Word)
    else if (m) await agentPage(main, m[1]);
    else if (path === '/revision') await revision(main, route);
    else if (path === '/actividad') await actividad(main);
    else if (path === '/configuracion') await configuracion(main);
    else main.append(h('h1', {}, 'Página no encontrada'));
  } catch (e) {
    main.append(h('div', { class: 'alert bad' }, 'Error al cargar: ' + e.message));
  }
}

document.addEventListener('click', (ev) => {
  const a = ev.target.closest('a[data-link]');
  if (a && a.origin === location.origin) { ev.preventDefault(); history.pushState({}, '', a.pathname); route(); }
});
addEventListener('popstate', route);
route();
