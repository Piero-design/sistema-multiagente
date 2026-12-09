import { auditoriaPage } from './pages/auditoria.js?v=20261208g4b';
import { h } from './components/ui.js';
import { svgIcon, ROUTE_ICON } from './components/icons.js?v=20261209unsa4';
import { api } from './services/api.js';
import { ORDER } from './services/agents-config.js';
import { dashboard } from './pages/dashboard.js?v=20261209unsa4';
import { agentPage } from './pages/agent.js';
import { tercerosPage } from './pages/terceros.js';
import { actividad, configuracion } from './pages/system.js?v=20261104i';
import { revision } from './pages/revision.js';
import { dsarPage } from './pages/dsar.js';
import { controlesPage } from './pages/controles.js?v=20261104i';
import { formacionPage } from './pages/formacion.js';
import { riesgosPage } from './pages/riesgos.js';

const app = document.getElementById('app');

// Persistent shell elements so sidebar & topbar animate smoothly without re-mounting on every click
let shellEl = null;
let mainEl = null;
let crumbEl = null;
let progressEl = null;
const navLinks = new Map();   // route -> <a>
const navDots = new Map();    // route -> <span class="dot">

function ensureShell() {
  if (shellEl) return;
  const nav = h('nav', { class: 'nav' });
  ORDER.forEach(([to, label], i) => {
    if (i === 1) nav.append(h('h6', {}, 'Agentes'));
    if (to === '/revision') nav.append(h('h6', {}, 'Sistema'));
    const dot = to.startsWith('/agentes/') ? h('span', { class: 'dot' }) : null;
    const link = h('a', { href: to, 'data-link': '' },
      h('span', { class: 'nav-lbl' }, svgIcon(ROUTE_ICON[to] || 'layers', 'ico nav-ico'), h('span', {}, label)),
      dot);
    navLinks.set(to, link);
    if (dot) navDots.set(to, dot);
    nav.append(link);
  });

  const unsaHeader = h('a', { href: '/', class: 'side-unsa', 'data-link': '' },
    h('img', { src: '/assets/unsa-escudo.png', alt: 'Escudo UNSA', class: 'unsa-crest' }),
    h('div', { class: 'unsa-brand-txt' },
      h('div', { class: 'unsa-acro' }, 'UNSA'),
      h('div', { class: 'unsa-full' }, 'Universidad Nacional', h('br'), 'de San Agustín', h('br'), 'de Arequipa')));

  const subBrand = h('div', { class: 'brand' },
    svgIcon('g2', 'ico brand-ico'),
    h('div', { class: 'brand-meta' },
      h('span', {}, 'PIMS Multiagente'),
      h('small', {}, 'Sistema de Gestión de Privacidad')));

  const sideArt = h('div', { class: 'side-art', 'aria-hidden': 'true' },
    h('img', { src: '/assets/catedral-arcos.svg', alt: '' }));

  crumbEl = h('span', { class: 'topbar-crumb' }, 'Panel general');
  progressEl = h('div', { class: 'route-progress', 'aria-hidden': 'true' });

  const topbar = h('header', { class: 'topbar' },
    h('div', { class: 'topbar-left' },
      h('a', { href: '/', class: 'topbar-home', title: 'Ir al Panel general', 'data-link': '' }, svgIcon('home', 'ico')),
      h('span', { class: 'topbar-slash' }, '/'),
      crumbEl),
    h('div', { class: 'topbar-right' },
      h('a', { href: '/configuracion', class: 'topbar-icon-btn', title: 'Configuración y estado del sistema', 'data-link': '' },
        svgIcon('help', 'ico')),
      h('a', { href: '/revision', class: 'topbar-icon-btn has-dot', title: 'Revisión humana pendiente', 'data-link': '' },
        svgIcon('bell', 'ico'),
        h('span', { class: 'notif-dot' })),
      h('span', { class: 'topbar-vdiv' }),
      h('a', { href: '/revision', class: 'topbar-org', title: 'Gestión de la Privacidad · Revisión humana', 'data-link': '' },
        h('span', { class: 'org-avatar' }, 'G8'),
        h('span', { class: 'org-meta' },
          h('strong', {}, 'UNSA · Grupo B'),
          h('small', {}, 'Auditoría y Privacidad')),
        svgIcon('chevronDown', 'ico org-chev'))));

  mainEl = h('main');
  const workspace = h('div', { class: 'workspace' }, progressEl, topbar, mainEl);
  shellEl = h('div', { class: 'shell' },
    h('aside', { class: 'side' }, unsaHeader, subBrand, nav, sideArt),
    workspace);
  app.replaceChildren(shellEl);
}

async function refreshDots() {
  try {
    const list = await api.agents();
    for (const a of list) {
      const dot = navDots.get(a.route);
      if (dot) dot.className = `dot ${a.status || ''}`;
    }
  } catch { /* sidebar stays interactive */ }
}

function updateActiveNav(path) {
  let labelFound = 'Panel general';
  ORDER.forEach(([to, label]) => {
    const link = navLinks.get(to);
    if (!link) return;
    const active = to === path || (to !== '/' && path.startsWith(to + '/'));
    link.classList.toggle('on', active);
    if (active) labelFound = label;
  });
  if (crumbEl) {
    crumbEl.classList.remove('crumb-pop');
    void crumbEl.offsetWidth;
    crumbEl.textContent = labelFound;
    crumbEl.classList.add('crumb-pop');
  }
}

let navSeq = 0;

async function route() {
  const seq = ++navSeq;
  const path = location.pathname.replace(/\/$/, '') || '/';
  ensureShell();
  updateActiveNav(path);
  refreshDots(); // non-blocking background refresh

  // Reset layout modifiers from specialized pages (e.g. G1 focus mode) and mount a fresh <main>
  // inside the persistent shell so rapid button clicks never overlap async page renders.
  shellEl.classList.remove('g1-focus');
  const pageMain = h('main', { class: 'page-enter' });
  mainEl.replaceWith(pageMain);
  mainEl = pageMain;
  window.scrollTo({ top: 0, behavior: 'instant' });
  progressEl.classList.remove('done');
  progressEl.classList.add('loading');

  try {
    // G3 has its own page (tools + DPO management); every other agent uses the generic page below.
    if (path === '/agentes/dsar' || path === '/agentes/dsar/gestion') await dsarPage(pageMain, route);
    else {
      const m = path.match(/^\/agentes\/(\w+)$/);
      if (path === '/') await dashboard(pageMain);
      else if (m && m[1] === 'auditoria') await auditoriaPage(pageMain);
      else if (m && m[1] === 'terceros') await tercerosPage(pageMain);   // G5 has its own page (all of its functions)
      else if (m && m[1] === 'controles') await controlesPage(pageMain);  // G7 has its own specialized page
      else if (m && m[1] === 'formacion') await formacionPage(pageMain);  // G1: MVP tab + isolated full panel (/g1-app/)
      else if (m && m[1] === 'riesgos') await riesgosPage(pageMain);      // G2: ISO Studio functions (chat with memory, Mermaid, PDF/Word)
      else if (m) await agentPage(pageMain, m[1]);
      else if (path === '/revision') await revision(pageMain, route);
      else if (path === '/actividad') await actividad(pageMain);
      else if (path === '/configuracion') await configuracion(pageMain);
      else pageMain.append(h('h1', {}, 'Página no encontrada'));
    }
  } catch (e) {
    pageMain.append(h('div', { class: 'alert bad' }, 'Error al cargar: ' + e.message));
  } finally {
    if (seq === navSeq) {
      progressEl.classList.remove('loading');
      progressEl.classList.add('done');
    }
  }
}

// Tactile pointer coordinate tracking for subtle button/tab/nav radial sheen (purely visual, passive)
document.addEventListener('pointerdown', (ev) => {
  const el = ev.target.closest('button, .nav a, .card.link, .topbar-icon-btn');
  if (!el) return;
  const r = el.getBoundingClientRect();
  el.style.setProperty('--rx', `${ev.clientX - r.left}px`);
  el.style.setProperty('--ry', `${ev.clientY - r.top}px`);
}, { passive: true });

document.addEventListener('click', (ev) => {
  const a = ev.target.closest('a[data-link]');
  if (a && a.origin === location.origin) {
    ev.preventDefault();
    if (a.pathname !== location.pathname) history.pushState({}, '', a.pathname);
    route();
  }
});
addEventListener('popstate', route);
route();
