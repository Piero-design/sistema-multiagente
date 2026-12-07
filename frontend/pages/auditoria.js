import { h, alertBox, spinner } from "../components/ui.js";
import { api, authed, whoami, login } from "../services/api.js";
import { agentPage } from "./agent.js";
import { table } from "./dashboard.js";

// Uses existing M1/M2/M3 and adds shared PostgreSQL Audits + Actions, without changing other groups.
const horaLima = new Intl.DateTimeFormat("es-PE", {
  timeZone: "America/Lima", dateStyle: "short", timeStyle: "short",
});

export async function auditoriaPage(root) {
  root.append(
    h("h1", {}, "G4 · Auditorías y acciones correctivas"),
    h(
      "p",
      { class: "sub" },
      "Histórico UNSA 2024–2026 · PostgreSQL compartido · seguimiento con evidencia · citaciones en borrador",
    ),
  );
  const box = h("section", { class: "card audit-page" });
  const result = h("section", {
    class: "card audit-page",
    style: "margin-top:16px",
  });
  const today = new Intl.DateTimeFormat("en-CA", {
    timeZone: "America/Lima",
  }).format(new Date());
  const next = new Date();
  next.setDate(next.getDate() + 1);
  const nextDate = new Intl.DateTimeFormat("en-CA", {
    timeZone: "America/Lima",
  }).format(next);
  const field = (name, label, value, type = "text") =>
    h("label", {}, label, h("input", { name, value, type, required: true }));
  const form = h(
    "form",
    { class: "grid g2" },
    field("desde", "Año inicial", 2024, "number"),
    field("hasta", "Año final", 2026, "number"),
    h(
      "label",
      {},
      "Sede",
      h(
        "select",
        { name: "sede", "aria-label": "Sede" },
        ...["", "Central", "Camaná", "Mollendo", "El Pedregal"].map((x) =>
          h("option", { value: x }, x || "Todas"),
        ),
      ),
    ),
    h(
      "label",
      {},
      "Avance registrado",
      h(
        "select",
        { name: "estado", "aria-label": "Avance registrado" },
        ...[
          ["todos", "Todos"],
          ["no_hizo_nada", "No hizo nada (0 %)"],
          ["a_medias", "A medias (1–99 %)"],
          ["cumplio", "Cumplió (100 % declarado)"],
        ].map(([v, t]) => h("option", { value: v }, t)),
      ),
    ),
    field("corte", "Fecha de corte", today, "date"),
    h("button", { type: "submit" }, "Consultar histórico PostgreSQL"),
  );
  const filters = () => ({
    desde: Number(form.elements.desde.value),
    hasta: Number(form.elements.hasta.value),
    sede: form.elements.sede.value,
    estado: form.elements.estado.value,
    corte: form.elements.corte.value,
  });
  const scroll = (t) => h("div", { class: "audit-table-scroll" }, t);
  async function run(action, input) {
    result.replaceChildren(spinner("Ejecutando consulta registrada…"));
    try {
      const e = await api.run("auditoria", action, input);
      if (e.status === "failed") throw Error(e.error);
      const o = e.result.output;
      result.replaceChildren();
      result.append(
        h(
          "h2",
          {},
          action === "historico"
            ? "Histórico de auditorías y acciones"
            : "Respuesta del asistente",
        ),
        ...(e.simulated ? [alertBox("warn", "Gateway en modo simulado.")] : []),
        ...(o.respuesta ? [h("div", { class: "md" }, o.respuesta)] : []),
      );
      const data = o.fuentes || o;
      if (data.resumen) {
        const s = data.resumen;
        result.append(
          h(
            "p",
            {},
            `${s.auditorias} auditorías · ${s.hallazgos} hallazgos únicos · ${s.acciones} acciones`,
          ),
          alertBox("info", data.nota),
          scroll(
            table(
              ["Año", "Auditorías", "Hallazgos", "Acciones", "Atrasadas"],
              Object.entries(s.por_anio).map(([y, x]) => [
                y,
                x.auditorias,
                x.hallazgos,
                x.acciones,
                x.atrasadas,
              ]),
            ),
          ),
          scroll(
            table(
              [
                "Auditoría / sede",
                "Hallazgo / referencia",
                "Acción / responsable",
                "Avance",
                "Vence",
                "Atrasada",
              ],
              data.filas.map((x) => [
                `${x.audit_code} · ${x.sede}${x.sintetico ? " · sintético" : ""}`,
                `#${x.finding_id} · ${x.norma} ${x.requisito}`,
                `#${x.action_id} · ${x.responsible}`,
                x.progress == null
                  ? "Sin dato"
                  : `${x.progress}% · ${x.estado_avance}`,
                x.due_date || "Sin fecha",
                x.atrasada ? "Sí" : "No",
              ]),
            ),
          ),
        );
      }
      result.append(
        h(
          "details",
          {},
          h("summary", {}, "Fuente completa y trazabilidad"),
          h("pre", {}, JSON.stringify({ execution_id: e.id, ...o }, null, 2)),
        ),
      );
    } catch (err) {
      result.replaceChildren(alertBox("bad", err.message));
    }
  }
  form.addEventListener("submit", (e) => {
    e.preventDefault();
    run("historico", filters());
  });
  const question = h(
    "textarea",
    {
      placeholder:
        "Compara 2024–2026: ¿qué hallazgos se repiten y qué responsables no avanzaron?",
    },
    "Compara los hallazgos recurrentes de 2024 a 2026 por sede e identifica acciones atrasadas con avance cero. Cita sus identificadores.",
  );
  box.append(
    h("h2", {}, "Histórico y consultas con herramientas"),
    alertBox(
      "info",
      "Solo datos registrados en PostgreSQL. Los ejemplos UNSA son sintéticos. Cumplió indica avance declarado, no eficacia verificada.",
    ),
    form,
    h(
      "label",
      {},
      "Pregunta al agente (utiliza los filtros anteriores)",
      question,
    ),
    h(
      "button",
      {
        type: "button",
        onclick: () =>
          run("asistente_auditorias", {
            pregunta: question.value,
            filtros: filters(),
          }),
      },
      "Consultar al agente · tool calling",
    ),
  );
  root.append(box, result);
  const human = h("section", { class: "card", style: "margin-top:16px" });
  const messages = h("div");
  const user = h("input", {
    placeholder: "Usuario auditor / DPO",
    autocomplete: "username",
  });
  const password = h("input", {
    type: "password",
    placeholder: "Contraseña",
    autocomplete: "current-password",
  });
  const loginForm = h(
    "form",
    { class: "row" },
    user,
    password,
    h("button", { type: "submit" }, "Iniciar sesión de auditor"),
  );
  const sessionInfo = h("p");
  async function sessionState() {
    const u = await whoami();
    sessionInfo.textContent = u
      ? `Sesión: ${u.user} · ${u.role}`
      : "Las escrituras requieren sesión con rol Auditor o DPO.";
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
  const appointment = h("input", { type: "date", value: nextDate });
  const newKey = () =>
    Array.from(crypto.getRandomValues(new Uint32Array(4))).join("-");
  const key = h("input", {
    value: newKey(),
    "aria-label": "Clave única de operación",
  });
  const drafts = h("div");
  const builder = h(
    "select",
    { "aria-label": "Generación de borradores" },
    h("option", { value: "asistente" }, "Agente con herramienta"),
    h("option", { value: "directo" }, "Generación directa"),
  );
  const prepare = h(
    "button",
    {
      type: "button",
      onclick: async () => {
        prepare.disabled = true;
        try {
          const o = await authed(
            "/api/human/auditoria/citaciones" +
              (builder.value === "asistente" ? "/asistente" : ""),
            {
              ...filters(),
              fecha_citacion: appointment.value,
              request_key: key.value,
            },
          );
          drafts.replaceChildren(
            alertBox(
              "info",
              `${o.total} borradores guardados. Enviados: ${o.enviados}. ${o.nota}`,
            ),
            ...o.borradores.map((x) =>
              h(
                "details",
                {},
                h(
                  "summary",
                  {},
                  `${x.recipient} · ${horaLima.format(new Date(x.scheduled_at))} (Lima) · ${x.status}`,
                ),
                h("pre", {}, x.body),
              ),
            ),
          );
        } catch (err) {
          drafts.replaceChildren(alertBox("bad", err.message));
        } finally {
          prepare.disabled = false;
        }
      },
    },
    "Preparar citaciones diferenciadas",
  );
  const id = h("input", {
    type: "number",
    min: 1,
    placeholder: "ID de acción",
    required: true,
  });
  const avance = h("input", {
    type: "number",
    min: 0,
    max: 100,
    value: 50,
    required: true,
  });
  const evidence = h("textarea", {
    minlength: 10,
    required: true,
    placeholder:
      "Describe la evidencia que sustenta el avance (mínimo 10 caracteres)",
  });
  const update = h(
    "form",
    {},
    h("h3", {}, "Registrar avance de una acción"),
    h("label", {}, "ID de acción", id),
    h("label", {}, "Avance (%)", avance),
    h("label", {}, "Evidencia", evidence),
    h("button", { type: "submit" }, "Guardar avance con trazabilidad"),
  );
  update.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const o = await authed(
        `/api/human/auditoria/acciones/${id.value}/avance`,
        { avance: Number(avance.value), evidencia: evidence.value },
      );
      messages.replaceChildren(alertBox("info", o.nota));
    } catch (err) {
      messages.replaceChildren(alertBox("bad", err.message));
    }
  });
  human.append(
    h("h2", {}, "Seguimiento y acciones operativas"),
    sessionInfo,
    loginForm,
    messages,
    h("h3", {}, "Borradores de citaciones según avance"),
    h(
      "p",
      {},
      "Usa los filtros de la consulta. Horarios propuestos en Lima: 09:00 sin avance, 11:00 avance parcial, 15:00 avance completo. No hay envío ni programador de correos.",
    ),
    h("label", {}, "Generación de borradores", builder),
    h("label", {}, "Fecha de citación", appointment),
    h("label", {}, "Clave de operación (evita duplicar al reintentar)", key),
    h(
      "button",
      {
        type: "button",
        onclick: () => {
          key.value = newKey();
        },
      },
      "Nueva operación",
    ),
    prepare,
    drafts,
    update,
  );
  root.append(human);
  await sessionState();
  const original = h(
    "details",
    { style: "margin-top:18px" },
    h("summary", {}, "Herramientas de evidencia M1 · M2 · M3"),
  );
  const originalRoot = h("div");
  original.append(originalRoot);
  root.append(original);
  await agentPage(originalRoot, "auditoria", { header: false });
}
