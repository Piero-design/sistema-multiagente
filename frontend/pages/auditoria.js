import { h, alertBox, spinner } from "../components/ui.js";
import { api, authed, whoami, login } from "../services/api.js";
import { agentPage } from "./agent.js";
import { table } from "./dashboard.js";

// G4 · Audits + Actions over the shared PostgreSQL (Group B). Reads go Orchestrator -> MCP (agent-g4-mcp);
// writes (progress, notices, sending) need a signed-in Auditor/DPO.
const horaLima = new Intl.DateTimeFormat("es-PE", { timeZone: "America/Lima", dateStyle: "short", timeStyle: "short" });
const ESTADO = { escalado: "Escalado (08:00 + jefatura)", no_hizo_nada: "No hizo nada (09:00)", a_medias: "A medias (11:00)", cumplio: "Cumplió (15:00)" };
const isoDay = (d) => new Intl.DateTimeFormat("en-CA", { timeZone: "America/Lima" }).format(d);

export async function auditoriaPage(root) {
  root.append(
    h("h1", {}, "G4 · Auditorías y acciones correctivas"),
    h("p", { class: "sub" }, "UNSA 2024–2026 · PostgreSQL compartido del Grupo B · MCP · RAG normativo · citaciones diferenciadas"),
  );
  const box = h("section", { class: "card audit-page" });
  const result = h("section", { class: "card audit-page", style: "margin-top:16px" });
  const next = new Date();
  next.setDate(next.getDate() + 1);

  const field = (name, label, value, type = "text") => h("label", {}, label, h("input", { name, value, type }));
  const select = (name, label, opts) =>
    h("label", {}, label, h("select", { name, "aria-label": label }, ...opts.map(([v, t]) => h("option", { value: v }, t))));
  const check = (name, label) => h("label", { class: "row" }, h("input", { type: "checkbox", name }), " ", label);
  const form = h(
    "form",
    { class: "grid g2" },
    field("desde", "Año inicial", 2024, "number"),
    field("hasta", "Año final", 2026, "number"),
    select("sede", "Sede", [["", "Todas"], ["Central", "Central"], ["Camaná", "Camaná"], ["Mollendo", "Mollendo"], ["El Pedregal", "El Pedregal"]]),
    select("estado", "Estado del responsable", [["todos", "Todos"], ["no_hizo_nada", "No hizo nada (0 %)"], ["a_medias", "A medias (1–99 %)"], ["cumplio", "Cumplió (100 % declarado)"]]),
    field("responsable", "Responsable (R01… o nombre/unidad)", ""),
    field("tema", "Tema o requisito (p. ej. consentimiento, A.1.3.10)", ""),
    field("corte", "Fecha de corte", isoDay(new Date()), "date"),
    select("tipo", "Tipo de auditoría", [["todas", "Todas"], ["interna", "Interna"], ["seguimiento", "Seguimiento"]]),
    check("solo_atrasadas", "Solo acciones atrasadas"),
    check("solo_reincidentes", "Solo temas reincidentes"),
  );
  const filters = () => {
    const e = form.elements;
    return {
      desde: Number(e.desde.value), hasta: Number(e.hasta.value), sede: e.sede.value, estado: e.estado.value,
      responsable: e.responsable.value.trim(), tema: e.tema.value.trim(), corte: e.corte.value, tipo: e.tipo.value,
      solo_atrasadas: e.solo_atrasadas.checked, solo_reincidentes: e.solo_reincidentes.checked,
    };
  };
  const scroll = (t) => h("div", { class: "audit-table-scroll" }, t);

  function renderSummary(data) {
    const s = data.resumen;
    return [
      h("p", {}, `${s.auditorias} auditorías · ${s.hallazgos} no conformidades (${s.hallazgos_mayores} mayores) · ${s.acciones} acciones · ${s.acciones_atrasadas} atrasadas`),
      alertBox("info", data.nota),
      scroll(table(["Año", "Auditorías", "NC", "NC mayores", "Acciones", "Abiertas", "Atrasadas"],
        Object.entries(s.por_anio).map(([y, x]) => [y, x.auditorias, x.hallazgos, x.mayores, x.acciones, x.abiertas, x.atrasadas]))),
      scroll(table(["Sede", "NC", "Acciones abiertas", "Atrasadas"],
        Object.entries(s.por_sede).map(([k, x]) => [k, x.hallazgos, x.abiertas, x.atrasadas]))),
      ...(s.temas_recurrentes.length
        ? [h("h3", {}, "Temas que reinciden"), scroll(table(["Sede", "Tema", "Años"], s.temas_recurrentes.map((x) => [x.sede, x.tema, x.anios.join(" · ")])))]
        : []),
      h("details", {}, h("summary", {}, `Detalle (${data.filas.length} filas)`),
        scroll(table(["Auditoría / sede", "NC / requisito", "Acción / responsable", "Avance", "Vence", "Atraso"],
          data.filas.map((x) => [
            `${x.audit_code} · ${x.sede}${x.tipo === "seguimiento" ? " · seguimiento" : ""}`,
            `#${x.finding_id} · ${x.severidad} · ${x.norma} ${x.requisito} · ${x.tema}${x.reincidente ? " · reincide" : ""}`,
            x.action_id ? `#${x.action_id} · ${x.responsable_nombre || x.responsible}` : "—",
            x.progress == null ? "Sin dato" : `${x.progress} % · ${x.estado_avance}`,
            x.due_date || "—",
            x.atrasada ? `${x.dias_atraso} días` : "—",
          ])))),
    ];
  }
  const renderResponsables = (list) =>
    scroll(table(["Responsable", "Unidad", "Sin avance", "A medias", "Cumplió", "Atrasadas", "Reincide en", "Citación"],
      list.map((r) => [`${r.codigo} · ${r.nombre}`, r.unidad, r.no_hizo_nada, r.a_medias, r.cumplio, r.atrasadas, r.reincide_en.join("; ") || "—", ESTADO[r.estado_citacion]])));

  async function run(action, input, title) {
    result.replaceChildren(spinner("Ejecutando…"));
    try {
      const e = await api.run("auditoria", action, input);
      if (e.status === "failed") throw Error(e.error);
      const o = e.result.output;
      result.replaceChildren(h("h2", {}, title));
      if (e.simulated) result.append(alertBox("warn", "Gateway en modo simulado."));
      if (o.via) result.append(h("p", { class: "sub" }, `Vía: ${o.via}`));
      if (o.motor) result.append(h("p", { class: "sub" }, `Motor: ${o.motor}${o.aviso ? " · " + o.aviso : ""}`));
      if (o.herramientas_ejecutadas)
        result.append(scroll(table(["Herramienta que eligió el agente", "Argumentos"],
          o.herramientas_ejecutadas.map((t, i) => [t, JSON.stringify((o.argumentos || [])[i] || {})]))));
      if (o.respuesta) result.append(h("div", { class: "md", style: "white-space:pre-wrap" }, o.respuesta));
      const data = o.fuentes || o;
      if (data.resumen) result.append(...renderSummary(data));
      if (o.responsables) result.append(h("h3", {}, "Responsables"), renderResponsables(o.responsables));
      if (o.tabla) result.append(scroll(table(Object.keys(o.tabla[0] || {}), o.tabla.map((r) => Object.values(r)))));
      if (o.fragmentos) result.append(...o.fragmentos.map((f) => alertBox("info", `${f.fuente} · ${f.seccion}: ${f.fragmento}`)));
      if (o.programas)
        result.append(
          scroll(table(["Programa", "Año", "Versión", "Objetivo", "Criterios", "Aprobado"], o.programas.map((p) => [p.code, p.anio, p.version, p.objetivo, p.criterios, `${p.aprobado_por} · ${p.aprobado_en}`]))),
          scroll(table(["Auditoría", "Programa", "Sede", "Tipo", "Fechas", "Norma", "Criterios del plan", "NC", "Conclusión"],
            o.auditorias.map((a) => [a.audit_code, a.programa, a.sede, a.tipo, `${a.start_date} → ${a.end_date}`, a.norma_edicion, a.criterios_plan, a.hallazgos, a.conclusion]))),
          h("p", { class: "sub" }, o.referencias),
        );
      if (o.citaciones)
        result.append(scroll(table(["ID", "Destinatario", "Copia", "Estado", "Hora (Lima)", "Envío"],
          o.citaciones.map((x) => [x.id, x.recipient, x.cc || "—", ESTADO[x.estado] || x.estado || "—", horaLima.format(new Date(x.scheduled_at)), x.status]))));
      result.append(h("details", {}, h("summary", {}, "Fuente completa y trazabilidad"),
        h("pre", {}, JSON.stringify({ execution_id: e.id, ...o }, null, 2))));
    } catch (err) {
      result.replaceChildren(alertBox("bad", err.message));
    }
  }
  form.addEventListener("submit", (e) => { e.preventDefault(); run("historico", filters(), "Histórico de auditorías y acciones"); });

  const agrupar = h("select", { "aria-label": "Agrupar por" },
    ...[["anio", "Año"], ["sede", "Sede"], ["tema", "Tema"], ["norma", "Edición de la norma"], ["severidad", "Severidad"], ["responsable", "Responsable"]].map(([v, t]) => h("option", { value: v }, t)));
  const normaQ = h("input", { placeholder: "¿Qué cláusula de ISO 19011 regula el seguimiento?" });
  const question = h("textarea", {},
    "¿Cuántas no conformidades acumulamos desde 2024, cómo evolucionaron por año y sede, qué temas reinciden y qué responsables no hicieron nada? Cita IDs y cláusulas.");
  const motor = h("select", { "aria-label": "Motor" },
    h("option", { value: "llm" }, "LLM con tool calling"), h("option", { value: "determinista" }, "Motor determinista (sin LLM)"));
  const btn = (text, onclick) => h("button", { type: "button", onclick }, text);

  box.append(
    h("h2", {}, "Consultas históricas (demo 1)"),
    alertBox("info", "Datos sintéticos de la UNSA en el PostgreSQL compartido. «Cumplió» es avance declarado, no eficacia verificada."),
    form,
    h("div", { class: "row" },
      h("button", { type: "submit", onclick: (e) => { e.preventDefault(); form.requestSubmit(); } }, "Consultar histórico (MCP)"),
      btn("Responsables por estado (MCP)", () => run("responsables", filters(), "Responsables por estado")),
      h("label", {}, "Comparar por ", agrupar),
      btn("Comparar (MCP)", () => run("comparar", { ...filters(), agrupar_por: agrupar.value }, "Comparación")),
      btn("Programa y planes (ISO 19011)", () => run("programa", {}, "Programa y planes de auditoría")),
    ),
    h("div", { class: "row" }, normaQ, btn("Buscar en la norma (RAG)", () => run("norma", { consulta: normaQ.value || normaQ.placeholder }, "Base normativa"))),
    h("label", {}, "Pregunta libre al agente (el modelo elige herramientas y filtros)", question),
    h("label", {}, "Motor", motor),
    btn("Consultar al agente · tool calling", () => run("asistente_auditorias", { pregunta: question.value, filtros: filters(), motor: motor.value }, "Respuesta del agente")),
  );
  root.append(box, result);

  // ---------------------------------------------------------------- human decisions (demo 2)
  const human = h("section", { class: "card", style: "margin-top:16px" });
  const messages = h("div");
  const user = h("input", { placeholder: "Usuario auditor / DPO", autocomplete: "username" });
  const password = h("input", { type: "password", placeholder: "Contraseña", autocomplete: "current-password" });
  const loginForm = h("form", { class: "row" }, user, password, h("button", { type: "submit" }, "Iniciar sesión de auditor"));
  const sessionInfo = h("p");
  async function sessionState() {
    const u = await whoami();
    sessionInfo.textContent = u ? `Sesión: ${u.user} · ${u.role}` : "Las escrituras y envíos requieren sesión con rol Auditor o DPO.";
  }
  loginForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      await login(user.value, password.value);
      password.value = "";
      await sessionState();
      messages.replaceChildren();
    } catch (err) {
      messages.replaceChildren(alertBox("bad", err.message));
    }
  });

  const appointment = h("input", { type: "date", value: isoDay(next) });
  const newKey = () => Array.from(crypto.getRandomValues(new Uint32Array(4))).join("-");
  const key = h("input", { value: newKey(), "aria-label": "Clave única de operación" });
  const orden = h("textarea", {},
    "Revisa las no conformidades acumuladas desde 2024 y cita a todos los responsables con acciones atrasadas: escala a los reincidentes que no hicieron nada.");
  const builder = h("select", { "aria-label": "Generación" },
    h("option", { value: "asistente" }, "Agente: interpreta la orden (tool calling)"),
    h("option", { value: "directo" }, "Directo: usa los filtros de arriba"));
  const drafts = h("div");
  let batch = null;

  const send = (modo) => async () => {
    if (!batch) return;
    try {
      const o = await authed("/api/human/auditoria/citaciones/enviar", { batch_id: batch, modo });
      drafts.prepend(alertBox(o.ok === false ? "warn" : "info",
        modo === "ahora" ? `Enviados: ${o.enviados}. ${o.nota}${o.errores?.length ? " Errores: " + o.errores.length : ""}` : `Programadas: ${o.programadas}. ${o.nota}`));
    } catch (err) {
      drafts.prepend(alertBox("bad", err.message));
    }
  };
  const prepare = btn("Preparar citaciones diferenciadas", async () => {
    prepare.disabled = true;
    try {
      const o = await authed("/api/human/auditoria/citaciones" + (builder.value === "asistente" ? "/asistente" : ""),
        { ...filters(), fecha_citacion: appointment.value, request_key: key.value, orden: builder.value === "asistente" ? orden.value : "" });
      batch = o.batch_id;
      const porEstado = Object.entries(o.por_estado || {}).map(([k, v]) => `${ESTADO[k] || k}: ${v}`).join(" · ");
      drafts.replaceChildren(
        alertBox("info", `${o.total} citaciones (una por responsable) · ${porEstado}. Filtros por: ${o.origen_filtros}. ${o.nota}`),
        ...(o.argumentos_del_agente ? [h("p", { class: "sub" }, `Argumentos que eligió el agente: ${JSON.stringify(o.argumentos_del_agente)}`)] : []),
        h("div", { class: "row" }, btn("Enviar ahora (bandeja de prueba)", send("ahora")), btn("Programar envío a su hora", send("programado"))),
        ...o.borradores.map((x) =>
          h("details", {},
            h("summary", {}, `${ESTADO[x.estado] || x.estado} · ${x.recipient}${x.cc ? " · cc " + x.cc : ""} · ${horaLima.format(new Date(x.scheduled_at))} · ${x.status}`),
            h("p", {}, h("strong", {}, x.subject)),
            h("pre", {}, x.body))),
      );
    } catch (err) {
      drafts.replaceChildren(alertBox("bad", err.message));
    } finally {
      prepare.disabled = false;
    }
  });

  const id = h("input", { type: "number", min: 1, placeholder: "ID de acción", required: true });
  const avance = h("input", { type: "number", min: 0, max: 100, value: 50, required: true });
  const evidence = h("textarea", { minlength: 10, required: true, placeholder: "Evidencia que sustenta el avance (mínimo 10 caracteres)" });
  const update = h("form", {},
    h("h3", {}, "Registrar avance de una acción"),
    h("label", {}, "ID de acción", id), h("label", {}, "Avance (%)", avance), h("label", {}, "Evidencia", evidence),
    h("button", { type: "submit" }, "Guardar avance con trazabilidad"));
  update.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const o = await authed(`/api/human/auditoria/acciones/${id.value}/avance`, { avance: Number(avance.value), evidencia: evidence.value });
      messages.replaceChildren(alertBox("info", o.nota));
    } catch (err) {
      messages.replaceChildren(alertBox("bad", err.message));
    }
  });

  human.append(
    h("h2", {}, "Acción operativa: citaciones por estado (demo 2)"),
    sessionInfo, loginForm, messages,
    h("p", {}, "Una citación por responsable. Escalado (sin avance + vencida + reincidente) 08:00 con copia a la jefatura · sin avance 09:00 · a medias 11:00 · cumplió 15:00 (hora de Lima). Los correos van a la bandeja de prueba (Mailpit) y solo a dominios permitidos."),
    h("label", {}, "Orden al agente", orden),
    h("label", {}, "Generación", builder),
    h("label", {}, "Fecha de citación", appointment),
    h("label", {}, "Clave de operación (evita duplicar al reintentar)", key),
    h("div", { class: "row" }, btn("Nueva operación", () => { key.value = newKey(); batch = null; }), prepare,
      btn("Ver citaciones y envíos", () => run("citaciones", {}, "Citaciones registradas"))),
    drafts, update,
  );
  root.append(human);
  await sessionState();

  const original = h("details", { style: "margin-top:18px" }, h("summary", {}, "Herramientas de evidencia M1 · M2 · M3"));
  const originalRoot = h("div");
  original.append(originalRoot);
  root.append(original);
  await agentPage(originalRoot, "auditoria", { header: false });
}
