// G3 · Gestión DSAR: the rest of the agent's own panel, for a signed-in DPO only.
// Every call goes to /api/human/dsar/gestion/* (backend → G3 bridge), or to the same identity/decision endpoints
// /revision uses; the backend sets the reviewer to the signed-in person. Nothing here runs a right.
import { api, authed, session, whoami } from '../services/api.js';
import { h, alertBox, badge, spinner, fmtTime } from '../components/ui.js';
import { AGENTS } from '../services/agents-config.js';
import { table } from './dashboard.js';
import { loginForm } from './revision.js';

const RIGHTS = ['information', 'access', 'portability', 'rectification', 'erasure', 'objection'];

async function g3(path, method = 'GET', body) {
  const r = await fetch('/api/human/dsar/gestion/' + path, {
    method, headers: { 'content-type': 'application/json', Authorization: 'Bearer ' + session.token },
    body: body === undefined ? undefined : JSON.stringify(body) });
  const text = await r.text();
  let data; try { data = JSON.parse(text); } catch { data = { detail: text }; }
  if (r.status === 401) { session.token = null; session.user = null; }
  if (!r.ok) throw new Error(typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail || data));
  return data;
}

const card = (title, ...kids) => h('div', { class: 'card', style: 'margin-top:14px' }, h('h2', {}, title), ...kids);
const json = (o, open = false) => h('details', { open }, h('summary', {}, 'Detalle (JSON)'), h('pre', {}, JSON.stringify(o, null, 2)));
const input = (name, ph, value = '') => h('input', { name, placeholder: ph, value, style: 'max-width:260px' });
const select = (name, options, multiple = false, chosen = []) => h('select', { name, multiple, size: multiple ? options.length : undefined },
  options.map((o) => h('option', { value: o, selected: chosen.includes(o) }, o)));
// A full-width field with a visible label (subject, recipient, body of a draft).
let labelSeq = 0;
const labeled = (text, el) => { el.id = el.id || `g3-in-${++labelSeq}`; el.style.maxWidth = 'none'; return h('div', {}, h('label', { for: el.id }, text), el); };
const picked = (el) => [...el.selectedOptions].map((o) => o.value);

// A button that runs an action and shows its outcome next to it.
function act(label, run, after) {
  const out = h('span', { class: 'small' });
  const btn = h('button', { class: 'ghost', type: 'button', onclick: async () => {
    btn.disabled = true; out.style.color = ''; out.replaceChildren(spinner(''));
    try { const r = await run(); out.textContent = '✔ ' + (r?.status || 'hecho'); after?.(r); }
    catch (e) { out.textContent = '✖ ' + e.message.slice(0, 220); out.style.color = 'var(--bad)'; }
    btn.disabled = false; } }, label);
  return h('span', { class: 'row' }, btn, out);
}

function download(name, data) {
  const url = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' }));
  const a = h('a', { href: url, download: name });
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

// ---------------------------------------------------------------- expediente
async function expediente(box, caseId) {
  const list = await g3('casos');
  const pick = select('case', list.map((c) => c.case_id), false, [caseId]);
  const view = h('div');
  const load = async () => {
    if (!pick.value) return view.replaceChildren(h('p', { class: 'mute' }, 'Todavía no hay expedientes. Crea uno en G3 · DSAR o confirma un correo.'));
    view.replaceChildren(spinner('Cargando expediente…'));
    try { showCase(view, await g3('casos/' + pick.value), load); } catch (e) { view.replaceChildren(alertBox('bad', e.message)); }
  };
  pick.addEventListener('change', load);
  box.replaceChildren(h('div', { class: 'row' }, h('label', {}, 'Expediente'), pick), view);
  await load();
}

function showCase(view, p, reload) {
  const id = p.case_id;
  const deadlines = Object.entries(p.deadlines || {});
  const records = p.discovered_records || [];
  const dayCount = (n, type) => `${n} ${type === 'business' ? plural(n, 'día hábil', 'días hábiles') : plural(n, 'día natural', 'días naturales')}`;
  // Order follows the DPO's work: who and what, decide, deadlines, what was found and proposed, then reply.
  view.replaceChildren(
    h('div', { class: 'card', style: 'margin-top:14px' },
      h('div', { class: 'g3-casehead' }, h('h2', { style: 'margin:0' }, id), h('span', { class: `badge ${STATE_BADGE[p.status] || 'b-off'}` }, label(p.status))),
      h('p', { class: 'small mute' }, `Derechos: ${(p.request_types || []).map(label).join(', ')} · perfil ${p.policy?.policy_id} · recibido ${p.received_at} · identidad ${p.identity_verification?.status}`),
      (p.hitl?.reasons || []).length ? h('div', {}, h('strong', {}, 'Motivos de revisión humana'), h('ul', {}, p.hitl.reasons.map((r) => h('li', { class: 'small' }, r)))) : null,
      decisionBox(p, reload)),
    card('Plazos por derecho', table(['Derecho', 'Plazo', 'Vence', 'Tope legal', 'Base legal', 'Prórroga'],
      deadlines.map(([right, d]) => [label(right), dayCount(d.days, d.day_type), d.deadline_at,
        d.legal_deadline_at || '—', d.legal_basis || '', d.extension ? `+${d.extension.days} · ${d.extension.decided_by || ''}` : '—']))),
    card('Registros encontrados', records.length ? table(['Registro', 'Sistema', 'Categoría', 'Campos entregables', 'Retirados (terceros/confidenciales)', 'Restricciones'],
      records.map((r) => [r.record_id, r.source_system, r.category + (r.sensitive ? ' (sensible)' : ''), Object.keys(r.data || {}).join(', '),
        (r.redacted_fields || []).join(', ') || '—', (r.restrictions || []).join(', ') || '—']))
      : h('p', { class: 'mute' }, p.status === 'IDENTITY_PENDING' ? 'Sin registros: la identidad no está verificada (no se busca nada).' : 'Sin registros.'),
      p.coverage ? h('p', { class: 'small' }, `Sistemas esperados: ${(p.coverage.expected_systems || []).join(', ')} · faltantes: ${(p.coverage.missing_systems || []).join(', ') || 'ninguno'}`) : null),
    card('Acciones propuestas (no ejecutadas)', table(['Derecho', 'Acción', 'Ejecutada'],
      (p.proposed_actions || []).map((a) => [label(a.type), a.description, a.executed ? 'sí' : 'no']))),
    draftCard(p),
    extensionCard(id, deadlines.map(([r]) => r), reload),
    card('Controles y cláusulas ISO/IEC 27701 aplicados', table(['Control', 'Título', 'Motivo'],
      (p.controls || []).map((c) => [c.control, c.title, c.reason]))),
    card('Línea de tiempo', table(['#', 'Estado', 'Descripción'], (p.audit_trail || []).map((e) => [e.sequence, label(e.state), e.description]))),
    json(p));
}

// Status as text plus color, never color alone.
const STATE_BADGE = { APPROVED: 'b-operativo', FULFILLED: 'b-operativo', PARTIALLY_FULFILLED: 'b-operativo', CLOSED: 'b-off',
  REJECTED: 'b-caido', CANCELLED: 'b-off', IDENTITY_PENDING: 'b-degradado', ON_HOLD: 'b-degradado',
  APPROVAL_REQUIRED: 'b-degradado', REVIEW: 'b-degradado' };
const ITEM_BADGE = { nueva: 'b-degradado', leida: 'b-off', borrador: 'b-off', aprobado: 'b-operativo', enviado: 'b-operativo', descartado: 'b-off' };
const ITEM_TEXT = { nueva: 'Nueva', leida: 'Leída', borrador: 'Borrador', aprobado: 'Aprobado', enviado: 'Enviado', descartado: 'Descartado' };
const itemBadge = (s) => h('span', { class: `badge ${ITEM_BADGE[s] || 'b-off'}` }, ITEM_TEXT[s] || s);
// A card whose title row carries a status badge.
const statusCard = (title, status, ...kids) => h('div', { class: 'card', style: 'margin-top:14px' },
  h('div', { class: 'g3-casehead', style: 'margin-bottom:10px' }, h('h2', { style: 'margin:0' }, title), itemBadge(status)), ...kids);

// Same endpoints as /revision: the agent itself refuses deciding before the identity is verified.
const DECIDED = ['APPROVED', 'REJECTED', 'CANCELLED'];
function decisionBox(p, reload) {
  const id = p.case_id;
  if (DECIDED.includes(p.status)) {
    const d = p.human_decision || {};
    return h('p', { class: 'small' }, h('strong', {}, `Decisión humana: ${p.status}`), ` · ${d.reviewer || ''} · ${d.note || ''}`);
  }
  const method = input('method', 'Método (DNI presencial)');
  const ref = input('reference', 'Referencia (opcional)');
  const note = input('note', 'Justificación de la decisión');
  const decide = (decision) => () => authed('/api/human/dsar/decidir', { case_id: id, decision, note: note.value || (decision === 'APPROVED' ? 'Aprobado' : 'Rechazado') });
  return h('div', { style: 'margin-top:10px' },
    p.status === 'IDENTITY_PENDING'
      ? h('div', { class: 'row' }, method, ref, act('Verificar identidad', () => authed('/api/human/dsar/verificar',
        { case_id: id, method: method.value || 'DNI presencial', reference: ref.value }), reload))
      : h('div', { class: 'row' }, note, act('Aprobar', decide('APPROVED'), reload), act('Rechazar', decide('REJECTED'), reload)),
    h('p', { class: 'small mute' }, 'Aprobar genera los handoffs hacia otros agentes (G4 Evidencia, G5 Terceros, G6 Inventario). También puedes decidir en Revisión humana.'));
}

function extensionCard(id, rights, reload) {
  const right = select('right', rights);
  const days = input('days', 'Días (opcional)');
  const reason = input('reason', 'Motivo de la prórroga');
  const note = input('note', 'Nota al reanudar');
  const preview = h('div', { class: 'small' });
  return card('Prórroga (art. 71) y reanudación',
    h('div', { class: 'row' }, right, days,
      act('Ver opciones', async () => { const o = await g3(`casos/${id}/prorroga?derecho=${right.value}` + (days.value ? `&dias=${Number(days.value)}` : ''));
        preview.replaceChildren(json(o, true)); return { status: o.allowed ? 'permitida' : 'no permitida' }; })),
    h('div', { class: 'row' }, reason,
      act('Aplicar prórroga', () => g3(`casos/${id}/prorroga`, 'POST', { right: right.value, reason: reason.value, days: days.value ? Number(days.value) : null }), reload)),
    h('div', { class: 'row' }, note, act('Reanudar trámite suspendido', () => g3(`casos/${id}/reanudar`, 'POST', { note: note.value }), reload)),
    preview,
    h('p', { class: 'small mute' }, 'El motor calcula los límites; aplicarla es una decisión humana que queda registrada con tu usuario.'));
}

function draftCard(p) {
  const id = p.case_id;
  const mode = select('mode', ['guided', 'gateway']);
  const text = h('textarea', { rows: 14, placeholder: 'Genera el borrador o escríbelo aquí.' });
  const warn = h('div');
  const to = input('to', 'Correo del titular (si no llegó por correo)');
  const kind = select('kind', ['respuesta', 'identidad', 'subsanacion']);
  const missing = input('missing', 'Qué falta (solo subsanación)');
  return card('Borrador de respuesta y exportación',
    h('div', { class: 'row' }, h('label', {}, 'Modo'), mode,
      act('Redactar con el asistente', async () => { const d = await g3(`casos/${id}/borrador`, 'POST', { mode: mode.value, letter: true });
        text.value = d.draft; warn.replaceChildren(...(d.warnings || []).map((w) => alertBox('warn', w))); return { status: 'borrador listo' }; })),
    h('p', { class: 'small mute' }, '«guided» redacta con plantillas, sin modelo. «gateway» usa el modelo de la plataforma (puede ser la nube): solo recibe hechos minimizados.'),
    text, warn,
    h('div', { class: 'row', style: 'margin-top:10px' },
      act('Exportar expediente', async () => { const r = await g3(`casos/${id}/exportar`, 'POST', { draft: text.value });
        download(`${id}.json`, { package: r.package, draft: r.draft, files: r.files }); return { status: 'exportado' }; })),
    h('div', { class: 'row', style: 'margin-top:10px' }, kind, to, missing,
      act('Preparar correo en la bandeja de salida', () => g3('salida', 'POST', { case_id: id, kind: kind.value, to_address: to.value || null, missing: missing.value || null }))));
}

// ---------------------------------------------------------------- correos entrantes
async function correos(box) {
  const [summary, items] = await Promise.all([g3('correos/resumen'), g3('correos')]);
  const reload = () => correos(box);
  box.replaceChildren(
    card('Buzón de entrada', h('p', { class: 'small' }, Object.entries(summary).map(([k, v]) => `${k}: ${v}`).join(' · ')),
      h('div', { class: 'row' },
        act('Cargar 5 correos de demostración', () => g3('correos/demo', 'POST', { count: 5 }), reload),
        act('Revisar buzón y analizar', () => g3('correos/sincronizar', 'POST', { limit: 50 }), reload)),
      h('p', { class: 'small mute' }, 'Un correo nunca verifica la identidad. Sin un modelo local, cada correo queda en «triaje» para que una persona lo revise.')),
    card('Correos', items.length ? table(['#', 'Remitente', 'Asunto', 'Estado', 'Motivo', 'Caso'],
      items.map((m) => [m.id, m.sender, m.subject, m.status, m.reason || '', m.case_id || '—'])) : h('p', { class: 'mute' }, 'Sin correos.')),
    ...items.filter((m) => m.status === 'triaje').map((m) => triage(m, reload)));
}

function triage(m, reload) {
  const rights = select('rights', RIGHTS, true, ['access']);
  const email = input('email', 'Correo del titular', m.sender);
  const reason = input('reason', 'Motivo del descarte');
  const body = h('div');
  return card(`Triaje · correo #${m.id}: ${m.subject}`,
    h('div', { class: 'row' }, act('Ver correo', async () => { const full = await g3(`correos/${m.id}`);
      body.replaceChildren(h('pre', {}, full.body), json(full.proposal)); return { status: 'abierto' }; })), body,
    h('div', { class: 'row' }, rights, email,
      act('Confirmar y registrar caso', () => g3(`correos/${m.id}/confirmar`, 'POST', { request_types: picked(rights), subject_email: email.value }), reload)),
    h('div', { class: 'row' }, reason, act('Descartar', () => g3(`correos/${m.id}/descartar`, 'POST', { reason: reason.value }), reload)));
}

// ---------------------------------------------------------------- bandeja de salida
async function salida(box) {
  const items = await g3('salida');
  const reload = () => salida(box);
  box.replaceChildren(alertBox('info', 'El envío real está desactivado por defecto (DSAR_MAIL_SEND_ENABLED) y solo va a destinatarios de la lista blanca. Enviar es una decisión humana.'),
    ...(items.length ? items.map((o) => {
      const subject = input('subject', 'Asunto', o.subject);
      const text = h('textarea', { rows: 8 }, o.body);
      const reason = input('reason', 'Motivo del descarte');
      const open = o.status === 'borrador';
      return statusCard(`#${o.id} · ${o.case_id} · ${o.kind} → ${o.to_address}`, o.status,
        open ? h('div', {}, labeled('Asunto', subject), labeled('Mensaje', text),
          h('div', { class: 'row', style: 'margin-top:10px' },
            act('Guardar cambios', () => g3(`salida/${o.id}`, 'PUT', { subject: subject.value, body: text.value }), reload),
            act('Enviar', () => g3(`salida/${o.id}/enviar`, 'POST', {}), reload), reason,
            act('Descartar', () => g3(`salida/${o.id}/descartar`, 'POST', { reason: reason.value }), reload)))
          : h('pre', {}, o.body));
    }) : [h('p', { class: 'mute' }, 'La bandeja de salida está vacía. Prepara un correo desde un expediente.')]));
}

// ---------------------------------------------------------------- alertas automáticas de plazos al DPO
async function alertas(box) {
  const items = await g3('alertas');
  const reload = () => alertas(box);
  const nuevas = items.filter((a) => a.status === 'nueva').length;
  box.replaceChildren(
    alertBox(nuevas ? 'warn' : 'info', nuevas ? `Tienes ${nuevas} alerta(s) nueva(s) de plazos.` : 'No hay alertas nuevas. El agente revisa los plazos en PostgreSQL cada hora y avisa aquí.'),
    h('div', { class: 'row', style: 'margin-top:10px' }, act('Revisar plazos ahora', () => g3('alertas/revisar', 'POST', {}), reload)),
    ...(items.length ? items.map((a) => statusCard(`Alerta #${a.id} · ${a.day} · ${a.overdue} ${plural(a.overdue, 'atrasado', 'atrasados')} · ${a.due_soon} por vencer`, a.status,
      table(['Responsable', 'Atrasados', 'Por vencer'], Object.entries(a.detail).map(([who, g]) => [who, (g.atrasado || []).join(', ') || '—', (g.por_vencer || []).join(', ') || '—'])),
      h('p', { class: 'mute' }, `Borradores de recordatorio preparados: ${a.drafts}. Revísalos en la pestaña Recordatorios.`),
      a.status === 'nueva' ? h('div', { class: 'row' }, act('Marcar como leída', () => g3(`alertas/${a.id}/leer`, 'POST', {}), reload)) : h('p', { class: 'mute' }, `Leída por ${a.read_by}.`)))
      : [h('p', { class: 'mute' }, 'Todavía no hay alertas.')]));
}

// ---------------------------------------------------------------- recordatorios a responsables (acción operativa)
async function recordatorios(box) {
  const items = await g3('recordatorios');
  const reload = () => recordatorios(box);
  const sit = h('select', { id: 'g3-rem-sit', style: 'max-width:260px' }, ...['', 'atrasado', 'por_vencer', 'al_dia'].map((v) => h('option', { value: v }, v ? OPTION_TEXT[v] : 'Todas las situaciones')));
  const est = h('select', { id: 'g3-rem-est', style: 'max-width:260px' }, ...['', 'atrasado', 'a_medias', 'al_dia'].map((v) => h('option', { value: v }, v ? OPTION_TEXT[v] : 'Todos los responsables')));
  const ETQ = { atrasado: 'Atrasado', por_vencer: 'Por vencer', al_dia: 'Al día' };
  box.replaceChildren(
    alertBox('info', 'El agente lee PostgreSQL, da a cada responsable un estatus (atrasado, a medias, al día) y prepara un borrador distinto por situación de sus casos. Aquí una persona los revisa, aprueba y envía; el envío real está desactivado por defecto.'),
    card('Preparar recordatorios',
      h('div', { class: 'row' },
        h('div', { class: 'g3-field' }, h('label', { for: 'g3-rem-est' }, 'Estatus del responsable'), est),
        h('div', { class: 'g3-field' }, h('label', { for: 'g3-rem-sit' }, 'Situación'), sit)),
      h('div', { class: 'row' },
        act('Preparar borradores', () => g3('recordatorios/preparar', 'POST', { estatus: est.value || null, situacion: sit.value || null }), reload))),
    ...(items.length ? items.map((o) => {
      const subject = input('subject', 'Asunto', o.subject);
      const to = input('to', 'Destinatario', o.to_address);
      const text = h('textarea', { rows: 9 }, o.body);
      const reason = input('reason', 'Motivo del descarte');
      const open = o.status === 'borrador', approved = o.status === 'aprobado';
      return statusCard(`#${o.id} · ${o.responsible} · ${ETQ[o.situation] || o.situation} · ${o.cases.length} ${plural(o.cases.length, 'caso', 'casos')}`, o.status,
        open ? h('div', {}, labeled('Asunto', subject), labeled('Destinatario', to), labeled('Mensaje', text), h('div', { class: 'row', style: 'margin-top:10px' },
            act('Guardar cambios', () => g3(`recordatorios/${o.id}`, 'PUT', { subject: subject.value, body: text.value, to_address: to.value }), reload),
            act('Aprobar', () => g3(`recordatorios/${o.id}/aprobar`, 'POST', {}), reload), reason,
            act('Descartar', () => g3(`recordatorios/${o.id}/descartar`, 'POST', { reason: reason.value }), reload)))
        : approved ? h('div', {}, h('pre', {}, o.body), h('div', { class: 'row' },
            act('Enviar', () => g3(`recordatorios/${o.id}/enviar`, 'POST', {}), reload),
            act('Descartar', () => g3(`recordatorios/${o.id}/descartar`, 'POST', { reason: 'Descartado tras aprobar' }), reload)))
        : h('pre', {}, o.body));
    }) : [h('p', { class: 'mute' }, 'Todavía no hay recordatorios. Pulsa «Preparar borradores».')]));
}

// ---------------------------------------------------------------- indicadores, política y auditoría
// ---- charts: plain HTML/CSS bars (no libraries, nothing loaded from outside); colors follow the platform theme
const LABELS = {
  IDENTITY_PENDING: 'Identidad pendiente', APPROVAL_REQUIRED: 'Requiere aprobación', REVIEW: 'En revisión', ON_HOLD: 'Suspendido',
  APPROVED: 'Aprobado', REJECTED: 'Rechazado', CANCELLED: 'Cancelado', TRIAGED: 'Clasificado',
  FULFILLED: 'Atendido', PARTIALLY_FULFILLED: 'Atendido en parte', CLOSED: 'Cerrado',
  information: 'Información', access: 'Acceso', portability: 'Portabilidad', rectification: 'Rectificación', erasure: 'Supresión', objection: 'Oposición',
  API: 'Formulario / API', MCP: 'Plataforma (MCP)', EMAIL: 'Correo', correo: 'Lectura de correos', chat: 'Asistente',
  recibido: 'Recibido', en_analisis: 'En análisis', registrado: 'Registrado', triaje: 'En triaje (revisión humana)',
  descartado: 'Descartado', asociado: 'Asociado a un caso',
};
const STATE_COLOR = { APPROVED: 'var(--ok)', FULFILLED: 'var(--ok)', PARTIALLY_FULFILLED: 'var(--ok)', REJECTED: 'var(--bad)', CANCELLED: 'var(--off)',
  CLOSED: 'var(--off)', IDENTITY_PENDING: 'var(--warn)', ON_HOLD: 'var(--warn)' };
const label = (k) => LABELS[k] || k;
const pct = (v) => (v == null ? '—' : `${Math.round(v)} %`);
const num = (v, unit = '') => (v == null ? '—' : `${Math.round(v * 10) / 10}${unit}`);

function tile(title, value, note, color) {
  return h('div', { class: 'card' }, h('div', { class: 'small mute' }, title),
    h('div', { class: 'kpi', style: color ? `color:${color}` : '' }, value), note ? h('div', { class: 'small mute' }, note) : null);
}

// Horizontal bars, one row per item: label, bar proportional to the largest value, and the number.
function bars(items, colorOf = () => 'var(--brand)') {
  if (!items.length || !items.some((x) => x.count)) return h('p', { class: 'mute small' }, 'Sin datos todavía.');
  const max = Math.max(...items.map((x) => x.count));
  return h('div', { role: 'list', style: 'display:grid;gap:8px' }, items.map((x) => h('div', { role: 'listitem', style: 'display:grid;grid-template-columns:minmax(110px,38%) 1fr auto;gap:10px;align-items:center' },
    h('span', { class: 'small', style: 'overflow-wrap:anywhere' }, label(x.key)),
    h('span', { style: 'background:var(--off-bg);border-radius:6px;height:14px;overflow:hidden' },
      h('span', { style: `display:block;height:100%;width:${max ? (x.count / max) * 100 : 0}%;background:${colorOf(x.key)};border-radius:6px` })),
    h('strong', { class: 'small', style: 'min-width:2ch;text-align:right' }, x.count))));
}

// Weekly columns (the last 8 weeks the agent reports).
function columns(items) {
  if (!items.some((x) => x.count)) return h('p', { class: 'mute small' }, 'Sin casos en las últimas semanas.');
  const max = Math.max(...items.map((x) => x.count));
  return h('div', { style: 'display:flex;gap:8px;align-items:flex-end;height:170px;padding-top:6px' }, items.map((x) =>
    h('div', { title: `${x.key}: ${x.count}`, style: 'flex:1;display:flex;flex-direction:column;align-items:center;gap:4px;height:100%;justify-content:flex-end' },
      h('strong', { class: 'small' }, x.count),
      h('span', { style: `width:100%;max-width:42px;height:${(x.count / max) * 120}px;min-height:2px;background:var(--brand);border-radius:6px 6px 0 0` }),
      h('span', { class: 'small mute', style: 'font-size:11px' }, x.key.split('-')[1] || x.key))));
}

// One bar split in parts (open cases by deadline status), with a legend.
function stacked(parts) {
  const total = parts.reduce((s, p) => s + p.value, 0);
  if (!total) return h('p', { class: 'mute small' }, 'No hay expedientes abiertos.');
  return h('div', {},
    h('div', { style: 'display:flex;height:22px;border-radius:6px;overflow:hidden;background:var(--off-bg)' },
      parts.filter((p) => p.value).map((p) => h('span', { title: `${p.label}: ${p.value}`, style: `width:${(p.value / total) * 100}%;background:${p.color}` }))),
    h('div', { class: 'row small', style: 'margin-top:8px' }, parts.map((p) =>
      h('span', { class: 'row', style: 'gap:6px' }, h('i', { style: `width:10px;height:10px;border-radius:3px;background:${p.color};display:inline-block` }), `${p.label}: ${p.value}`))));
}

async function indicadores(box) {
  const i = await g3('indicadores');
  const d = i.deadlines || {}, hitl = i.hitl || {}, mail = i.mail || {}, out = i.outbox || {}, llm = i.llm || {};
  box.replaceChildren(
    h('p', { class: 'small mute' }, `Datos al ${i.as_of}. Los calcula el motor del agente (cláusula 9.1, seguimiento y medición); no hay estimaciones del modelo.`),
    h('div', { class: 'kpis' },
      tile('Expedientes', i.cases_total, `${d.open ?? 0} abiertos · ${d.decided ?? 0} decididos`),
      tile('Plazos vencidos', d.overdue ?? 0, 'expedientes abiertos', d.overdue ? 'var(--bad)' : 'var(--ok)'),
      tile('Por vencer', d.due_soon ?? 0, 'en los próximos días', d.due_soon ? 'var(--warn)' : null),
      tile('Decididos en plazo', pct(d.within_pct), `${d.decided_within ?? 0} de ${d.decided ?? 0}`),
      tile('Requieren revisión humana', pct(hitl.required_pct), `${hitl.required ?? 0} de ${hitl.verified ?? 0} con identidad verificada`),
      tile('Identidad pendiente', i.identity?.pending ?? 0, i.identity?.avg_age_days != null ? `antigüedad media ${num(i.identity.avg_age_days, ' días')}` : null)),
    card('Plazos de los expedientes abiertos', stacked([
      { label: 'A tiempo', value: d.on_time || 0, color: 'var(--ok)' },
      { label: 'Por vencer', value: d.due_soon || 0, color: 'var(--warn)' },
      { label: 'Vencidos', value: d.overdue || 0, color: 'var(--bad)' }]),
    h('p', { class: 'small mute', style: 'margin-top:10px' }, `Prórrogas aplicadas: ${d.extensions ?? 0} · suspensiones: ${d.suspensions ?? 0} · resolución media: ${d.avg_resolution_days == null ? '—' : d.avg_resolution_days < 1 ? 'menos de 1 día' : num(d.avg_resolution_days, ' días')}`)),
    h('div', { class: 'grid g2' },
      card('Casos por estado', bars(i.by_status || [], (k) => STATE_COLOR[k] || 'var(--brand)')),
      card('Casos por derecho', bars(i.by_right || [])),
      card('Casos por origen', bars(i.by_origin || [])),
      card('Casos por semana', columns(i.by_week || [])),
      card('Decisiones humanas', bars(hitl.decisions || [], (k) => STATE_COLOR[k] || 'var(--brand)')),
      card('Motivos de revisión humana más frecuentes', bars(hitl.top_reasons || [], () => 'var(--warn)')),
      card('Correos entrantes', bars(mail.by_status || []),
        h('p', { class: 'small mute', style: 'margin-top:10px' }, `Registrados en triaje por una persona: ${mail.triage_registered ?? 0} · automáticos: ${mail.auto_registered ?? 0}`)),
      card('Bandeja de salida', bars([{ key: 'Borradores', count: out.drafts || 0 }, { key: 'Enviados', count: out.sent || 0 }, { key: 'Descartados', count: out.discarded || 0 }])),
      card('Uso del modelo', h('div', { class: 'kpis' },
        tile('Llamadas', llm.calls ?? 0), tile('Con error', llm.errors ?? 0, null, llm.errors ? 'var(--bad)' : null), tile('Latencia media', num(llm.avg_latency_s, ' s'))),
      h('div', { style: 'margin-top:10px' }, bars(llm.by_task || [])))),
    json(i));
}

async function politica(box) {
  const p = await g3('politica');
  const text = h('textarea', { rows: 18 }, JSON.stringify(p.policy, null, 2));
  box.replaceChildren(card('Política de la organización', h('p', { class: 'small mute' }, `sha256 ${p.sha256 || '—'} · versiones anteriores: ${(p.history || []).length}`),
    text, h('div', { class: 'row', style: 'margin-top:10px' },
      act('Guardar política', () => { let policy; try { policy = JSON.parse(text.value); } catch { throw new Error('El JSON no es válido.'); }
        return g3('politica', 'PUT', { policy }); }, () => politica(box))),
    h('p', { class: 'small mute' }, 'El motor la valida: puede acortar plazos, nunca alargar uno legal. Se guarda en el contenedor del agente.')));
}

async function auditoria(box) {
  const a = await g3('auditoria');
  box.replaceChildren(card('Llamadas al modelo (solo metadatos, sin texto)', (a.llm || []).length ? table(['Hora', 'Caso', 'Tarea', 'Proveedor', 'Modelo', 'OK', 'Segundos'],
    a.llm.map((c) => [c.at, c.case_id || '—', c.task || '', c.provider, c.model, c.ok ? 'sí' : 'no', c.latency_s])) : h('p', { class: 'mute' }, 'Sin llamadas.')),
  card('Skill y modelos', json({ skill: a.skill, modelos: a.modelos }, true)));
}

// ---------------------------------------------------------------- herramientas del agente (vista abierta)
// The actions, their fields and their inputs come from AGENTS.dsar (ids are the MCP tool names). This module
// only orders them into groups, names them for a person and shows the results it knows as a readable view.
const TOOL_GROUPS = [
  { title: 'Consultas y plazos', hint: 'Plazos de la Ley 29733 y preguntas sobre la norma. No crean ni cambian nada.',
    tools: { dsar_calcular_plazos: 'Calcular plazos', dsar_consultar_norma: 'Consultar la norma', dsar_asistente: 'Preguntar al asistente' } },
  { title: 'Expedientes', hint: 'Crea y consulta casos. Verificar la identidad y decidir se hace en Gestión (DPO).',
    tools: { dsar_crear_caso: 'Crear caso', dsar_listar: 'Listar expedientes', dsar_estado: 'Ver estado de un caso',
      dsar_controles: 'Ver controles ISO de un caso', dsar_borrador: 'Ver borrador de respuesta', dsar_handoffs: 'Ver handoffs' } },
  { title: 'Demo 1 · Histórico 2024-2026', hint: 'Cifras agregadas leídas de PostgreSQL, sin datos de titulares.',
    tools: { dsar_hist_solicitudes: 'Solicitudes ARCO-P', dsar_hist_consentimientos: 'Consentimientos y revocaciones' } },
  { title: 'Demo 2 · Seguimiento de plazos', hint: 'Casos abiertos por responsable y borradores de recordatorio. Aprobarlos y enviarlos lo hace el DPO.',
    tools: { dsar_alertas_plazos: 'Alertas por responsable', dsar_preparar_recordatorios: 'Preparar recordatorios' } },
];
const OPTION_TEXT = { '': 'Todas', atrasado: 'Atrasado', a_medias: 'A medias', por_vencer: 'Por vencer', al_dia: 'Al día',
  guided: 'Guiado (plantillas, sin modelo)', gateway: 'Modelo de la plataforma' };
const RUN_STATE = { queued: 'En cola', running: 'En ejecución', succeeded: 'Completada', failed: 'Fallida' };

function toolGroups(actions) {
  const byId = new Map(actions.map((a) => [a.id, a]));
  const groups = TOOL_GROUPS.map((g) => ({ ...g, items: Object.entries(g.tools).filter(([id]) => byId.has(id))
    .map(([id, text]) => ({ ...byId.get(id), label: text })) }));
  const known = new Set(TOOL_GROUPS.flatMap((g) => Object.keys(g.tools)));
  const rest = actions.filter((a) => !known.has(a.id));
  if (rest.length) groups.push({ title: 'Otras herramientas', hint: '', items: rest });
  return groups.filter((g) => g.items.length);
}

let fieldSeq = 0;
function toolField(f) {
  const id = `g3-field-${++fieldSeq}`;
  const opt = (o, on) => h('option', { value: o, selected: on }, f.optionText?.[o] ?? OPTION_TEXT[o] ?? label(o));
  let el;
  if (f.type === 'textarea') el = h('textarea', { id, name: f.name, rows: 4 }, f.demo ?? '');
  else if (f.type === 'select') el = h('select', { id, name: f.name }, f.options.map((o) => opt(o, o === f.demo)));
  else if (f.type === 'multi') el = h('select', { id, name: f.name, multiple: true, size: f.options.length }, f.options.map((o) => opt(o, (f.demo || []).includes(o))));
  else el = h('input', { id, name: f.name, type: f.type === 'date' ? 'date' : 'text', value: f.demo ?? '' });
  return h('div', { class: 'g3-field' + (f.type === 'textarea' ? ' wide' : '') }, h('label', { for: id }, f.label), el);
}
const formValues = (form, fields) => Object.fromEntries(fields.map((f) => {
  const el = form.elements[f.name];
  return [f.name, f.type === 'multi' ? [...el.selectedOptions].map((o) => o.value) : el.value];
}));

function pickText(o) {
  if (!o || typeof o !== 'object') return null;
  for (const k of ['text', 'resultado', 'respuesta', 'answer', 'output']) {
    if (typeof o[k] === 'string') return o[k];
    if (o[k] && typeof o[k] === 'object') { const r = pickText(o[k]); if (r) return r; }
  }
  return null;
}

// ---- readable results (the JSON stays one click away)
const fmt1 = (v) => new Intl.NumberFormat('es-PE', { maximumFractionDigits: 1 }).format(v);
const pct1 = (v) => (v == null ? '—' : `${fmt1(v)} %`);
const plural = (n, one, other) => (new Intl.PluralRules('es').select(n) === 'one' ? one : other);
const businessDays = (n) => (n == null ? '—' : `${fmt1(n)} ${plural(n, 'día hábil', 'días hábiles')}`);
const counts = (o) => Object.entries(o || {}).map(([key, count]) => ({ key, count }));
const codes = (list) => (list || []).map((c) => c.caso).join(', ') || '—';

const RESULT_VIEWS = {
  dsar_hist_solicitudes: (o) => o?.por_sede && h('div', { class: 'g3-stack' },
    h('div', { class: 'kpis' },
      tile('Solicitudes', o.total),
      tile('Atendidas en plazo', pct1(o.cumplimiento_plazo_pct), `${o.atendidas_o_cerradas - o.fuera_de_plazo} de ${o.atendidas_o_cerradas} cerradas`),
      tile('Respondidas fuera de plazo', o.fuera_de_plazo, null, o.fuera_de_plazo ? 'var(--bad)' : null),
      tile('Abiertas y vencidas', o.abiertas_vencidas, null, o.abiertas_vencidas ? 'var(--bad)' : null),
      tile('Respuesta promedio', o.dias_habiles_promedio_respuesta == null ? '—' : fmt1(o.dias_habiles_promedio_respuesta), 'días hábiles')),
    card('Por sede', table(['Sede', 'Solicitudes', 'Fuera de plazo', 'Abiertas y vencidas'],
      Object.entries(o.por_sede).map(([s, v]) => [s, v.total, v.fuera_de_plazo, v.abiertas_vencidas]))),
    h('div', { class: 'grid g2' }, card('Por derecho', bars(counts(o.por_derecho))), card('Por estado', bars(counts(o.por_estado))),
      card('Por canal', bars(counts(o.por_canal))), card('Por año', bars(counts(o.por_anio))))),
  dsar_hist_consentimientos: (o) => o?.por_categoria && h('div', { class: 'g3-stack' },
    h('div', { class: 'kpis' },
      tile('Consentimientos', o.total),
      tile('Tasa de revocación', pct1(o.tasa_revocacion_pct)),
      tile('Revocaciones en el periodo', o.revocaciones_en_periodo?.total ?? 0),
      tile('Tiempo medio hasta revocar', o.dias_promedio_hasta_revocar == null ? '—' : fmt1(o.dias_promedio_hasta_revocar), 'días naturales')),
    card('Por categoría', table(['Categoría', 'Consentimientos', 'Revocados'],
      Object.entries(o.por_categoria).map(([c, v]) => [c, v.total, v.revocados]))),
    h('div', { class: 'grid g2' }, card('Por sede', bars(counts(o.por_sede))), card('Por estado', bars(counts(o.por_estado))),
      card('Revocaciones por año', bars(counts(o.revocaciones_por_anio))))),
  dsar_alertas_plazos: (o) => o?.por_responsable && h('div', { class: 'g3-stack' },
    h('p', { class: 'small mute', style: 'margin:0' }, `Casos abiertos al ${o.fecha}. «Por vencer» significa que vence en ${businessDays(o.dias_aviso)} o menos.`),
    h('p', { class: 'small mute', style: 'margin:0' }, 'Estatus del responsable: «Atrasado» si tiene algún caso vencido, «A medias» si tiene casos por vencer y «Al día» si todos tienen margen.'),
    h('div', { class: 'kpis' },
      tile('Abiertos', o.abiertos),
      tile('Atrasados', o.atrasados, null, o.atrasados ? 'var(--bad)' : 'var(--ok)'),
      tile('Por vencer', o.por_vencer, null, o.por_vencer ? 'var(--warn)' : null),
      tile('Al día', o.al_dia, null, 'var(--ok)')),
    card('Por responsable', table(['Responsable', 'Estatus', 'Atrasados', 'Por vencer', 'Al día'],
      Object.entries(o.por_responsable).map(([who, g]) => [who, OPTION_TEXT[o.estatus_responsable?.[who]] ?? '—',
        codes(g.atrasado), codes(g.por_vencer), codes(g.al_dia)])))),
  dsar_preparar_recordatorios: (o) => Array.isArray(o?.borradores_creados) && h('div', { class: 'g3-stack' },
    alertBox('info', o.aviso || 'Son borradores: nada se envía hasta que una persona los apruebe.'),
    o.borradores_creados.length
      ? table(['#', 'Responsable', 'Estatus', 'Situación', 'Casos'], o.borradores_creados.map((b) => [b.id, b.responsable,
          OPTION_TEXT[b.estatus] ?? '—', OPTION_TEXT[b.situacion] || b.situacion, b.casos]))
      : h('p', { class: 'mute', style: 'margin:0' }, 'No hay borradores nuevos: los que tocaban ya estaban preparados.'),
    h('p', { class: 'small mute', style: 'margin:0' }, `Omitidos por estar ya preparados: ${o.omitidos_por_duplicado ?? 0}.`),
    h('p', { style: 'margin:0' }, h('a', { href: '/agentes/dsar/gestion' }, 'Revisar los borradores en Gestión (DPO)'))),
};

function toolResult(action, e) {
  if (e.status === 'failed') return alertBox('bad', `«${action.label}» falló: ${e.error}. Revisa los datos e inténtalo de nuevo.`);
  const r = e.result || {}, o = r.output ?? r;
  const view = RESULT_VIEWS[action.id]?.(o) || null;
  const text = view ? null : pickText(o);
  return h('div', { class: 'card' },
    h('h2', {}, `Resultado · ${action.label}`),
    o?.motor_contingencia ? alertBox('warn', 'Resultado de contingencia mediante plantillas; no proviene de un modelo de IA.') : null,
    view, text ? h('div', { class: 'md' }, text) : null,
    h('p', { class: 'small mute', style: 'margin:16px 0 8px' }, `Duración ${Math.round(e.seconds || 0)} s · modo LLM: ${e.llm_mode}${e.simulated ? ' · simulado' : ''}`),
    h('details', { open: !view && !text }, h('summary', {}, 'Resultado completo (JSON)'), h('pre', {}, JSON.stringify(o, null, 2))));
}

async function toolHistory(box, agentId, names) {
  if (!agentId) return box.replaceChildren();
  try {
    const rows = await api.executions(agentId);
    box.replaceChildren(h('details', { class: 'card' }, h('summary', {}, `Historial de ejecuciones (${rows.length})`),
      rows.length ? table(['Hora', 'Herramienta', 'Estado', 'Modo', 'Error'], rows.map((r) => [fmtTime(r.created_at), names[r.action] || r.action,
        RUN_STATE[r.status] || r.status, r.llm_mode + (r.simulated ? ' (simulado)' : ''), r.error || '']))
        : h('p', { class: 'mute small' }, 'Todavía no se ha ejecutado ninguna herramienta.')));
  } catch (e) { box.replaceChildren(alertBox('warn', `No se pudo cargar el historial (${e.message}). Recarga la página para reintentarlo.`)); }
}

async function herramientas(root, detail) {
  const groups = toolGroups(AGENTS.dsar.actions);
  const names = Object.fromEntries(groups.flatMap((g) => g.items.map((a) => [a.id, a.label])));
  let group = groups[0], current = group.items[0];
  const nav = h('nav', { class: 'g3-toolnav', 'aria-label': 'Herramientas del agente' });
  const formBox = h('div', { class: 'card' });
  const out = h('div');
  const hist = h('div');

  const draw = () => {
    nav.replaceChildren(...groups.map((g, i) => h('section', { 'aria-labelledby': `g3-toolgroup-${i}` },
      h('h3', { id: `g3-toolgroup-${i}` }, g.title),
      h('ul', {}, g.items.map((a) => h('li', {}, h('button', { type: 'button', class: a === current ? 'on' : '', 'aria-current': a === current ? 'true' : null,
        onclick: () => { if (a === current) return; group = g; current = a; out.replaceChildren(); draw(); } }, a.label)))))));
    const action = current;
    const form = h('form', { class: 'g3-form' }, action.fields.map(toolField));
    const btn = h('button', { type: 'submit' }, 'Ejecutar');
    form.append(h('div', { class: 'g3-actions' }, btn,
      action.fields.length ? h('span', { class: 'small mute' }, 'Valores precargados: datos de demostración (UNSA simulada). Puedes editarlos.') : null));
    form.addEventListener('submit', async (ev) => {
      ev.preventDefault(); btn.disabled = true;
      const t0 = Date.now(), still = () => current === action;
      out.replaceChildren(h('div', { class: 'card' }, spinner(action.long ? 'En ejecución (puede tardar varios minutos)…' : 'Ejecutando…')));
      try {
        const e = await api.run('dsar', action.id, action.build(formValues(form, action.fields)), (s) => still() &&
          out.replaceChildren(h('div', { class: 'card' }, spinner(`${RUN_STATE[s.status] || s.status} · ${Math.round((Date.now() - t0) / 1000)} s`))));
        if (still()) out.replaceChildren(toolResult(action, e));
      } catch (err) { if (still()) out.replaceChildren(alertBox('bad', `No se pudo ejecutar «${action.label}»: ${err.message}`)); }
      btn.disabled = false; toolHistory(hist, detail?.id, names);
    });
    formBox.replaceChildren(...[h('p', { class: 'g3-eyebrow' }, group.title), h('h2', {}, action.label),
      group.hint ? h('p', { class: 'small mute', style: 'margin:0' }, group.hint) : null,
      action.fields.length ? null : h('p', { class: 'small mute', style: 'margin:8px 0 0' }, 'Esta herramienta no necesita datos.'), form].filter(Boolean));
  };

  if (detail?.reason) root.append(alertBox(detail.status === 'caido' ? 'bad' : 'warn', detail.reason));
  draw(); toolHistory(hist, detail?.id, names);
  root.append(h('div', { class: 'g3-tools' }, nav, h('div', { class: 'g3-main' }, formBox, out, hist)));
}

// ---------------------------------------------------------------- gestión (DPO)
// Tabs grouped by the DPO's work: attend requests, follow deadlines, then control and evidence.
const TAB_GROUPS = [
  ['Solicitudes', [['Expediente', expediente], ['Correos entrantes', correos], ['Bandeja de salida', salida]]],
  ['Seguimiento de plazos', [['Alertas', alertas], ['Recordatorios', recordatorios]]],
  ['Control y evidencia', [['Indicadores', indicadores], ['Política', politica], ['Auditoría', auditoria]]],
];

async function gestion(root, rerender) {
  const me = await whoami();
  if (!me) {
    root.append(h('p', { class: 'sub' }, 'Inicia sesión con un usuario de rol DPO para atender las solicitudes. Ninguna acción la toma un modelo.'));
    return loginForm(root, rerender);
  }
  const logout = () => { session.token = null; session.user = null; rerender(); };
  root.append(h('div', { class: 'g3-session' },
    h('p', { class: 'small mute', style: 'margin:0' }, 'Expediente, identidad y decisión, correos, plazos e indicadores. Ninguna acción la toma un modelo.'),
    h('span', { class: 'row' }, h('span', { class: 'badge b-operativo' }, `${me.user} · ${me.role}`),
      h('button', { class: 'ghost', type: 'button', onclick: logout }, 'Cerrar sesión'))));
  if (me.role !== 'DPO') return root.append(alertBox('warn', `Tu rol (${me.role}) no puede gestionar solicitudes de derechos. Cierra sesión e inicia con un usuario de rol DPO.`));

  let current = TAB_GROUPS[0][1][0], nuevas = 0;
  const nav = h('div', { class: 'g3-tabgroups' });
  const box = h('div');
  const draw = async () => {
    nuevas = await g3('alertas').then((l) => l.filter((a) => a.status === 'nueva').length).catch(() => 0);
    nav.replaceChildren(...TAB_GROUPS.map(([title, list], i) => h('div', { role: 'group', 'aria-labelledby': `g3-tabgroup-${i}` },
      h('h3', { id: `g3-tabgroup-${i}` }, title),
      h('div', { class: 'tabs' }, list.map((t) => h('button', { type: 'button', class: t === current ? 'on' : '', 'aria-pressed': String(t === current),
        onclick: () => { if (t !== current) { current = t; draw(); } } },
        t[0], t[1] === alertas && nuevas ? h('span', { class: 'g3-count' }, `${nuevas} ${plural(nuevas, 'nueva', 'nuevas')}`) : null))))));
    box.replaceChildren(spinner('Cargando…'));
    try { await current[1](box); } catch (e) { box.replaceChildren(alertBox('bad', e.message)); }
  };
  root.append(nav, box);
  await draw();
}

// ---------------------------------------------------------------- página G3 · DSAR
// «Herramientas del agente» is open, like the other agents; «Gestión (DPO)» is the agent's own panel behind a
// DPO session. Both are links (/agentes/dsar and /agentes/dsar/gestion), routed by app.js.
const VIEWS = [['/agentes/dsar', 'Herramientas del agente'], ['/agentes/dsar/gestion', 'Gestión (DPO)']];

// Styles for this page only: they live here so the shared stylesheet stays untouched. Same tokens as main.css.
const G3_CSS = `
.g3-views{display:flex;gap:24px;border-bottom:1px solid var(--line);margin:0 0 20px}
.g3-views a{padding:8px 2px;margin-bottom:-1px;border-bottom:2px solid transparent;color:var(--mute);font-weight:600}
.g3-views a[aria-current="page"]{color:var(--ink);border-bottom-color:var(--brand)}
@media (hover:hover){.g3-views a:hover{color:var(--ink)}}
.g3-tools{display:grid;grid-template-columns:minmax(200px,240px) minmax(0,1fr);gap:24px;align-items:start}
.g3-toolnav{display:grid;gap:20px;position:sticky;top:16px}
.g3-toolnav h3,.g3-tabgroups h3{margin:0 0 6px;font-size:11px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--mute)}
.g3-toolnav h3{padding:0 10px}
.g3-toolnav ul{list-style:none;margin:0;padding:0;display:grid;gap:2px}
.g3-toolnav button{width:100%;text-align:start;background:transparent;color:var(--ink);font-weight:500;padding:8px 10px;border-radius:8px}
@media (hover:hover){.g3-toolnav button:not(.on):hover{background:var(--panel)}}
.g3-toolnav button.on{background:var(--brand);color:var(--brand-ink);font-weight:600}
.g3-main{display:grid;gap:16px;min-width:0}
.g3-main>div:empty{display:none}
.g3-main .card,.g3-stack .card{margin-top:0}
.g3-eyebrow{margin:0 0 2px;font-size:12px;font-weight:600;letter-spacing:.04em;text-transform:uppercase;color:var(--mute)}
.g3-form{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,220px),1fr));column-gap:16px;margin-top:4px}
.g3-field{min-width:0}.g3-field.wide,.g3-actions{grid-column:1/-1}
.g3-actions{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin-top:16px}
.g3-stack{display:grid;gap:16px}
.g3-stack .kpis .card{padding:12px 14px}
.g3-tabgroups{display:flex;flex-wrap:wrap;gap:16px 32px;margin:0 0 20px}
.g3-tabgroups .tabs{gap:8px;margin:0}
.g3-count{margin-inline-start:8px;padding:1px 7px;border-radius:99px;font-size:12px;background:var(--warn-bg);color:var(--warn)}
.g3-session{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin:0 0 16px}
.g3-casehead{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
@media (max-width:820px){.g3-tools{grid-template-columns:1fr}.g3-toolnav{position:static}}
`;
function ensureStyle() {
  if (document.getElementById('g3-dsar-style')) return;
  document.head.append(h('style', { id: 'g3-dsar-style' }, G3_CSS));
}

export async function dsarPage(root, rerender) {
  ensureStyle();
  const cfg = AGENTS.dsar;
  const detail = await api.agents().then((l) => l.find((a) => a.group === cfg.group)).catch(() => null);
  const here = location.pathname.endsWith('/gestion') ? VIEWS[1][0] : VIEWS[0][0];
  const box = h('div');
  root.append(h('div', { class: 'row', style: 'justify-content:space-between' }, h('h1', {}, `G${cfg.group} · ${cfg.title}`), detail ? badge(detail.status) : null),
    h('p', { class: 'sub' }, cfg.about),
    h('nav', { class: 'g3-views', 'aria-label': 'Vistas del agente DSAR' },
      VIEWS.map(([href, text]) => h('a', { href, 'aria-current': href === here ? 'page' : null }, text))),
    box);
  if (here === VIEWS[1][0]) await gestion(box, rerender);
  else await herramientas(box, detail);
}
