import { AUDIT_CASES } from '../services/audit-cases.js';
import { api } from '../services/api.js';
import { h, badge, fmtTime, alertBox, spinner } from '../components/ui.js';
import { AGENTS } from '../services/agents-config.js';
import { table } from './dashboard.js';

function field(f) {
  let input;
  if (f.type === 'textarea') input = h('textarea', { name: f.name }, f.demo ?? '');
  else if (f.type === 'select') input = h('select', { name: f.name }, f.options.map((o) => h('option', { value: o, selected: o === f.demo }, o)));
  else if (f.type === 'multi') input = h('select', { name: f.name, multiple: true, size: f.options.length },
    f.options.map((o) => h('option', { value: o, selected: (f.demo || []).includes(o) }, o)));
  else input = h('input', { name: f.name, type: f.type === 'date' ? 'date' : 'text', value: f.demo ?? '' });
  return h('div', {}, h('label', {}, f.label), input);
}
const values = (form, fields) => Object.fromEntries(fields.map((f) => {
  const el = form.elements[f.name];
  return [f.name, f.type === 'multi' ? [...el.selectedOptions].map((o) => o.value) : el.value];
}));

// Show the readable part of a result when the agent provides one; always keep the raw JSON available.
function pickText(o) {
  if (!o || typeof o !== 'object') return null;
  for (const k of ['informe_markdown', 'dictamen_markdown', 'text', 'resultado', 'respuesta', 'output']) {
    if (typeof o[k] === 'string') return o[k];
    if (o[k] && typeof o[k] === 'object') { const r = pickText(o[k]); if (r) return r; }
  }
  return null;
}

// `header: false` lets a group page that embeds this one draw its own title (G3).
export async function agentPage(root, key, { header = true } = {}) {
  const cfg = AGENTS[key];
  if (key === 'auditoria') root.classList.add('audit-page');
  const detail = await api.agents().then((l) => l.find((a) => a.group === cfg.group));
  if (header) root.append(h('div', { class: 'row', style: 'justify-content:space-between' }, h('h1', {}, `G${cfg.group} · ${cfg.title}`), badge(detail.status)),
    h('p', { class: 'sub' }, cfg.about));
  if (detail.reason) root.append(alertBox(detail.status === 'caido' ? 'bad' : 'warn', detail.reason));
  root.append(alertBox('info', 'Los valores precargados son datos de demostración (organización simulada UNSA). Puedes editarlos.'));

  let current = cfg.actions[0];
  const tabs = h('div', { class: 'tabs' });
  const formBox = h('div', { class: 'card' });
  const out = h('div', { style: 'margin-top:14px' });

  const draw = () => {
    tabs.replaceChildren(...cfg.actions.map((a) => h('button', { class: a === current ? 'on' : '', onclick: () => { current = a; draw(); history(); } }, a.label)));
    const form = h('form', {}, current.fields.map(field));
    if (key === 'auditoria' && current.id === 'auditar') {
      const select = h('select', {}, h('option', { value: '' }, 'Selecciona un caso de demostración'),
        ...Object.entries(AUDIT_CASES).map(([id, c]) => h('option', { value: id }, c.titulo)));
      select.addEventListener('change', () => {
        const c = AUDIT_CASES[select.value];
        if (c) { form.elements.nombre_archivo.value = c.archivo; form.elements.contenido.value = c.contenido; }
      });
      const file = h('input', { type: 'file', accept: '.txt,.md,.json,.csv' });
      file.addEventListener('change', async () => {
        const f = file.files[0]; if (!f) return;
        if (f.size > 1024 * 1024) { out.replaceChildren(alertBox('warn', 'Elige un archivo de texto de hasta 1 MB.')); return; }
        form.elements.nombre_archivo.value = f.name;
        form.elements.contenido.value = await f.text();
      });
      form.prepend(h('div', {}, h('label', {}, 'Casos originales de G4 (datos ficticios)'), select,
        h('label', {}, 'O cargar texto (.txt, .md, .json o .csv; máximo 1 MB)'), file));
    }
    const btn = h('button', { type: 'submit', style: 'margin-top:14px' }, 'Ejecutar');
    form.append(btn);
    form.addEventListener('submit', async (ev) => {
      ev.preventDefault(); btn.disabled = true;
      const t0 = Date.now();
      out.replaceChildren(h('div', { class: 'card' }, spinner(current.long ? 'En ejecución (puede tardar varios minutos)…' : 'Ejecutando…')));
      try {
        const e = await api.run(key, current.id, current.build(values(form, current.fields)), (s) =>
          out.replaceChildren(h('div', { class: 'card' }, spinner(`Estado: ${s.status} · ${Math.round((Date.now() - t0) / 1000)} s`))));
        showResult(e);
        wrapAuditTables();
      } catch (err) { out.replaceChildren(alertBox('bad', String(err.message))); }
      btn.disabled = false; history();
    });
    formBox.replaceChildren(h('h2', {}, current.label), current.fields.length ? '' : h('p', { class: 'mute small' }, 'Esta acción no requiere datos.'), form);
  };

  // G8: el agente ya genera el Word de cada documento (plantilla del ingeniero); la plataforma ofrece su descarga.
  const g8Word = (o, name) => { const dx = name.replace(/\.md$/i, '.docx'); return key === 'incidentes' && o.id && (o.docx || []).includes(dx)
    ? h('a', { class: 'g2-file', href: `/api/g8/expediente/${encodeURIComponent(o.id)}/docx/${dx}`, download: dx }, 'Descargar .docx') : null; };
  const g8Zip = (o) => key === 'incidentes' && o.id && (o.docx || []).length
    ? h('p', {}, h('a', { class: 'g2-file', href: `/api/g8/expediente/${encodeURIComponent(o.id)}/docx.zip`, download: `${o.id}-docx.zip` }, 'Descargar expediente completo (.zip con los Word)')) : null;
  const docsView = (o) => h('div', {}, h('p', { class: 'small mute' }, 'Expediente ', h('code', { style: 'font-weight:700;color:var(--ink)' }, o.id), ` · ${o.files?.length || 0} documentos${o.limite ? ' · hora límite ' + o.limite : ''}`), g8Zip(o),
    ...Object.entries(o.docs || {}).map(([name, body]) => h('details', { open: /informe|ficha/i.test(name) }, h('summary', {}, name), g8Word(o, name), h('div', { class: 'md', style: 'margin:8px 0' }, body))),
    (o.acciones || []).length ? h('p', { class: 'small mute' }, `${o.acciones.length} acción(es) propuesta(s). Las decisiones se toman en «Revisión humana».`) : null);

  // G8 · «Expedientes existentes»: tabla con el código de cada expediente, buscador y acceso directo al detalle.
  const copiar = async (texto, btn) => { const t0 = btn.textContent; try { await navigator.clipboard.writeText(texto); btn.textContent = 'Copiado'; } catch { btn.textContent = 'No se pudo copiar'; } setTimeout(() => { btn.textContent = t0; }, 1500); };
  const abrirExpediente = async (id) => {
    out.replaceChildren(h('div', { class: 'card' }, spinner(`Abriendo ${id}…`)));
    try { const x = await api.run(key, 'expediente', { id }); out.replaceChildren(h('div', { class: 'card' }, docsView((x.result || {}).output || {}))); }
    catch (err) { out.replaceChildren(alertBox('bad', String(err.message))); }
  };
  const expedientesView = (lista) => {
    const q = h('input', { type: 'search', placeholder: 'Buscar por código, severidad o clasificación…', style: 'width:100%;margin:8px 0' });
    const cuerpo = h('div', {});
    const pintar = () => {
      const t = q.value.trim().toLowerCase();
      const filas = lista.filter((x) => !t || [x.id, x.sev, x.clasif].join(' ').toLowerCase().includes(t));
      cuerpo.replaceChildren(h('p', { class: 'small mute' }, `${filas.length} de ${lista.length} expedientes`),
        filas.length ? h('div', { class: 'audit-table-scroll' }, table(['Código', 'Severidad', 'Clasificación', 'Hora límite', 'Documentos', ''],
          filas.map((x) => [h('code', { style: 'font-weight:700' }, x.id), x.sev || '—', x.clasif || '—', x.limite ? x.limite.replace('T', ' ') : 'Sin plazo', String((x.files || []).length),
            h('span', { class: 'row' }, h('button', { type: 'button', onclick: () => abrirExpediente(x.id) }, 'Ver'),
              h('button', { type: 'button', onclick: (ev) => copiar(x.id, ev.target) }, 'Copiar código'))]))) : alertBox('info', 'Ningún expediente coincide con la búsqueda.'));
    };
    q.addEventListener('input', pintar); pintar();
    return h('div', {}, h('h2', {}, 'Expedientes existentes'),
      h('p', { class: 'small mute' }, 'Cada expediente se identifica por su código (INC-AAAAMMDD-…). Cópialo para buscarlo después en «Ver expediente».'), q, cuerpo);
  };

  function showResult(e) {
    if (e.status === 'failed') return out.replaceChildren(alertBox('bad', `Falló: ${e.error}`));
    const r = e.result || {}, o = r.output ?? r, text = pickText(o);
    if (key === 'inventario' && ['historico_ropa', 'redactar_recordatorios'].includes(o.accion)) {
      const data = o.data;
      const rows = data.registros || [];
      const drafts = data.borradores || [];
      const byYear = Object.entries(data.por_anio).map(([year, v]) =>
        [year, v.atrasado || 0, v.a_medias || 0, v.al_dia || 0, v.en_plazo || 0]);
      return out.replaceChildren(h('section', {class:'card'},
        h('h2', {}, data.borradores ? 'Borradores de seguimiento ROPA' : 'Revisiones de tratamientos'),
        h('p', {}, `${data.total} registros sintéticos · Corte ${data.corte} · PostgreSQL`),
        table(['Año','Atrasadas','Parciales','Al día','En plazo'], byYear),
        rows.length ? h('div',{class:'audit-table-scroll'},table(['Año','Sede','Proceso / ID','Activo / ID','ROPA','Responsable','Estado'],
          rows.map(r=>[r.anio,r.sede,`${r.proceso_codigo} / ${r.proceso_id}`,`${r.activo_codigo} / ${r.activo_id}`,r.operation_id,r.responsable,r.estado]))) : null,
        data.borradores ? h('p',{},`Correos enviados: ${data.enviados}`) : null,
        ...drafts.map(d=>h('details',{},h('summary',{},`${d.para} · ${d.asunto}`),h('p',{},d.cuerpo))),
        h('details',{},h('summary',{},'Fuente y ejecución'),h('pre',{},JSON.stringify({id:e.id,...data},null,2)))));
    }
    if (key === 'incidentes' && Array.isArray(o.expedientes)) return out.replaceChildren(h('div', { class: 'card' }, expedientesView(o.expedientes)));
    if (o && o.docs) return out.replaceChildren(h('div', { class: 'card' }, docsView(o)));
    const incId = o && typeof o.incidente === 'string' && o.incidente !== 'None' ? o.incidente : null;
    out.replaceChildren(h('div', { class: 'card' },
      key === 'auditoria' ? alertBox('info', 'Propuesta pendiente de validación humana. No constituye certificación ni aprobación registrada.') : null,
      o.motor_contingencia ? alertBox('warn', 'Resultado de contingencia mediante plantillas; no proviene de un modelo de IA.') : null,
      o.modo === 'M1' ? h('div', {}, h('h2', {}, 'Checklist inicial de evidencias'),
        h('p', {}, `${o.total} ítems · rol: ${o.rol} · alcance: ${o.alcance}`), alertBox('info', o.nota),
        table(['Referencia ISO', 'Tema', 'Requisito', 'Evidencia esperada', 'Responsable', 'Base legal del catálogo'], o.items.map(x => [x.referencia_iso || x.codigo_interno, x.tema, x.requisito, x.evidencia_esperada, x.responsable, x.base_legal]))) : null,
      o.modo === 'M3' ? h('div', {}, h('h2', {}, 'Matriz consolidada de evaluación de evidencias'),
        h('p', {}, `${o.total_evaluaciones} evaluaciones. No es la SoA de G7. Sin porcentaje de cumplimiento inferido.`),
        table(['Evidencia vinculada', 'Ejecución', 'SHA-256 del texto', 'Resultado propuesto', 'Revisión'], o.filas.map(x => [x.evidencia + (x.simulado ? ' (simulada)' : '') + (x.motor_contingencia ? ' (contingencia sin LLM)' : ''), x.ejecucion_id, x.sha256, x.severidad_propuesta, x.estado_revision])),
        h('button', { type: 'button', onclick: () => {
          const url = URL.createObjectURL(new Blob([o.informe_markdown], { type: 'text/markdown;charset=utf-8' }));
          const a = h('a', { href: url, download: 'informe-auditoria-M3.md' }); a.click(); setTimeout(() => URL.revokeObjectURL(url), 1000);
        } }, 'Descargar informe Markdown')) : null,
      h('div', { class: 'row small mute' }, `Duración ${Math.round(e.seconds || 0)} s · modo LLM: ${e.llm_mode}`, e.simulated ? h('span', { class: 'badge b-sim' }, 'simulado') : null),
      incId ? h('button', { style: 'margin:8px 0', onclick: async (ev) => { ev.target.disabled = true; try { const x = await api.run(key, 'expediente', { id: incId }); out.replaceChildren(h('div', { class: 'card' }, docsView((x.result || {}).output || {}))); } catch (err) { out.append(alertBox('bad', err.message)); } } }, `Ver el expediente completo (${incId})`) : null,
      text ? h('div', { class: 'md', style: 'margin:10px 0' }, text) : null,
      h('details', { open: !text }, h('summary', {}, 'Resultado completo (JSON)'), h('pre', {}, JSON.stringify(o, null, 2)))));
  }

  function wrapAuditTables() {
    if (key !== 'auditoria') return;
    root.querySelectorAll('table').forEach(t => {
      if (t.parentElement.classList.contains('audit-table-scroll')) return;
      const wrap = h('div', { class: 'audit-table-scroll' }); t.replaceWith(wrap); wrap.append(t);
    });
  }

  const histBox = h('div', { class: 'card', style: 'margin-top:14px' });
  async function history() {
    const rows = await api.executions(detail.id);
    if (key === 'auditoria' && current.id === 'consolidar') {
      const form = formBox.querySelector('form');
      form.querySelector('[data-m2-selection]')?.remove();
      const choices = h('div', { 'data-m2-selection': true }, h('h3', {}, 'Selecciona evaluaciones M2 del historial'));
      for (const e of rows.filter(x => x.action === 'auditar' && x.status === 'succeeded')) {
        const check = h('input', { type: 'checkbox', value: e.id, style: 'width:auto;flex-shrink:0' });
        check.addEventListener('change', () => { form.elements.execution_ids.value = [...choices.querySelectorAll('input:checked')].map(x => x.value).join('\n'); });
        choices.append(h('label', { style: 'display:flex;align-items:center;gap:8px;overflow-wrap:anywhere' }, check, ` ${fmtTime(e.created_at)} · ${e.id}${e.simulated ? ' · simulado' : ''}`));
      }
      if (!choices.querySelector('input')) choices.append(h('p', {}, 'Primero ejecuta M2. Aquí se mostrarán las evaluaciones finalizadas.'));
      form.prepend(choices);
    }
    histBox.replaceChildren(h('h2', {}, 'Historial de ejecuciones'), rows.length ? table(['Hora', 'Acción', 'Estado', 'Modo', 'Error'],
      rows.map((r) => [fmtTime(r.created_at), r.action, r.status, r.llm_mode + (r.simulated ? ' (simulado)' : ''), r.error || ''])) : h('span', { class: 'mute' }, 'Sin ejecuciones todavía.'));
    wrapAuditTables();
  }
  draw(); history();
  root.append(tabs, formBox, out, histBox);
}
