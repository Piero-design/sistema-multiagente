// Indicadores del PIMS + Brecha normativa y alertas (Grupo 7, Continua 3).
// Consume /api/indicadores/* del propio agente. Gráficos en SVG sin dependencias externas.
// Usa API_BASE y activarPestana definidos en app.js.

(function () {
  "use strict";

  const SVG_NS = "http://www.w3.org/2000/svg";
  const SERIES = ["var(--series-1)", "var(--series-2)", "var(--series-3)", "var(--series-4)"];
  const ESTADO = {
    verde: { color: "var(--status-good)", icono: "✓", texto: "En meta" },
    ambar: { color: "var(--status-warning)", icono: "!", texto: "En alerta" },
    rojo: { color: "var(--status-critical)", icono: "✕", texto: "Bajo umbral" },
    sin_meta: { color: "var(--deemph)", icono: "–", texto: "Sin meta" },
    sin_dato: { color: "var(--deemph)", icono: "?", texto: "Sin dato" },
  };
  const ESTADO_ALERTA = {
    sin_avance: { titulo: "Sin avance: citación", color: "var(--status-critical)", icono: "✕" },
    a_medias: { titulo: "A medias: recordatorio", color: "var(--status-warning)", icono: "!" },
    al_dia: { titulo: "Al día: reconocimiento", color: "var(--status-good)", icono: "✓" },
  };
  const MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"];

  const estado = { dashboard: null, filtro: "Todos", seleccionado: "compliance_global" };

  // -------------------------------------------------------------------
  // Utilidades
  // -------------------------------------------------------------------
  const $ = (id) => document.getElementById(id);
  const esc = (t) => String(t ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  function fmt(valor, unidad) {
    if (valor === null || valor === undefined) return "sin dato";
    if (unidad === "%") return `${Number(valor).toFixed(1)} %`;
    if (unidad === "nivel") return Number(valor).toFixed(2);
    return Number.isInteger(Number(valor)) ? `${valor} ${unidad}` : `${Number(valor).toFixed(1)} ${unidad}`;
  }

  function mesCorto(iso) {
    const [a, m] = String(iso).split("-");
    return `${MESES[Number(m) - 1]} ${a.slice(2)}`;
  }

  async function api(ruta, opciones) {
    const base = typeof API_BASE === "string" ? API_BASE : "";
    const resp = await fetch(`${base}${ruta}`, opciones);
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    return resp.json();
  }

  function el(tag, attrs, padre) {
    const nodo = document.createElementNS(SVG_NS, tag);
    Object.entries(attrs || {}).forEach(([k, v]) => nodo.setAttribute(k, v));
    if (padre) padre.appendChild(nodo);
    return nodo;
  }

  function textoFuente(fuente) {
    if (!fuente) return "";
    const valores = Object.entries(fuente).filter(([k]) => k !== "error").map(([, v]) => v);
    const pg = valores.every((v) => v === "postgres");
    return pg
      ? "Fuente: <strong>PostgreSQL compartido</strong> (esquema demo, rol de solo lectura)"
      : `Fuente: <strong>respaldo local</strong> (${esc([...new Set(valores)].join(", "))})`;
  }

  // -------------------------------------------------------------------
  // Gráfico de líneas con crosshair y tooltip
  // -------------------------------------------------------------------
  function graficoLineas(contenedor, { series, refs = [], unidad = "", yMin = null, yMax = null, alto = 260 }) {
    contenedor.innerHTML = "";
    const ancho = 640, m = { t: 14, r: 110, b: 28, l: 44 };
    const meses = series[0].puntos.map((p) => p.x);
    const todos = series.flatMap((s) => s.puntos.map((p) => p.y)).concat(refs.map((r) => r.valor));
    let lo = yMin ?? Math.min(...todos), hi = yMax ?? Math.max(...todos);
    if (yMin === null) lo = Math.max(0, lo - (hi - lo) * 0.1);
    if (yMax === null) hi = hi + (hi - lo) * 0.1;
    if (hi === lo) hi = lo + 1;
    const x = (i) => m.l + (i * (ancho - m.l - m.r)) / Math.max(1, meses.length - 1);
    const y = (v) => m.t + (1 - (v - lo) / (hi - lo)) * (alto - m.t - m.b);

    const svg = el("svg", { viewBox: `0 0 ${ancho} ${alto}`, role: "img" });
    const ejes = el("g", { class: "axis" }, svg);
    for (let k = 0; k <= 4; k++) {
      const v = lo + ((hi - lo) * k) / 4;
      el("line", { x1: m.l, x2: ancho - m.r, y1: y(v), y2: y(v), class: "gridline" }, ejes);
      const t = el("text", { x: m.l - 6, y: y(v) + 4, "text-anchor": "end" }, ejes);
      t.textContent = unidad === "nivel" ? v.toFixed(1) : Math.round(v);
    }
    meses.forEach((mes, i) => {
      if (mes.slice(5, 7) === "01" || i === meses.length - 1) {
        const t = el("text", { x: x(i), y: alto - 8, "text-anchor": "middle" }, ejes);
        t.textContent = mes.slice(5, 7) === "01" ? mes.slice(0, 4) : mesCorto(mes);
      }
    });
    refs.forEach((r) => {
      el("line", { x1: m.l, x2: ancho - m.r, y1: y(r.valor), y2: y(r.valor), class: "refline", stroke: r.color }, svg);
      const t = el("text", { x: ancho - m.r + 6, y: y(r.valor) + 4, class: "lbl" }, svg);
      t.textContent = `${r.etiqueta} ${fmt(r.valor, unidad)}`;
    });
    series.forEach((s) => {
      const d = s.puntos.map((p, i) => `${i ? "L" : "M"}${x(i).toFixed(1)},${y(p.y).toFixed(1)}`).join("");
      el("path", { d, fill: "none", stroke: s.color, "stroke-width": 2, "stroke-linejoin": "round", "stroke-linecap": "round" }, svg);
    });
    // Etiquetas directas al final solo si no chocan (si chocan, quedan la leyenda y el tooltip).
    if (series.length > 1 && series.length <= 4) {
      const finales = series.map((s) => ({ s, yy: y(s.puntos[s.puntos.length - 1].y) })).sort((a, b) => a.yy - b.yy);
      const separadas = finales.every((f, i) => i === 0 || f.yy - finales[i - 1].yy >= 13);
      if (separadas && refs.length === 0) {
        finales.forEach((f) => {
          const t = el("text", { x: ancho - m.r + 8, y: f.yy + 4, class: "lbl-strong" }, svg);
          t.textContent = f.s.nombre;
        });
      }
    }
    // Marcadores del último punto (anillo de superficie).
    series.forEach((s) => {
      const i = s.puntos.length - 1;
      el("circle", { cx: x(i), cy: y(s.puntos[i].y), r: 4, fill: s.color, stroke: "#fff", "stroke-width": 2 }, svg);
    });

    const cruz = el("line", { y1: m.t, y2: alto - m.b, stroke: "var(--ink-light)", "stroke-width": 1, opacity: 0 }, svg);
    const puntos = series.map((s) => el("circle", { r: 4, fill: s.color, stroke: "#fff", "stroke-width": 2, opacity: 0 }, svg));
    const zona = el("rect", { x: m.l, y: m.t, width: ancho - m.l - m.r, height: alto - m.t - m.b, fill: "transparent" }, svg);
    contenedor.appendChild(svg);
    const tip = document.createElement("div");
    tip.className = "chart-tooltip";
    contenedor.appendChild(tip);

    function mover(ev) {
      const caja = svg.getBoundingClientRect();
      const px = ((ev.clientX - caja.left) / caja.width) * ancho;
      const i = Math.max(0, Math.min(meses.length - 1, Math.round(((px - m.l) / (ancho - m.l - m.r)) * (meses.length - 1))));
      cruz.setAttribute("x1", x(i)); cruz.setAttribute("x2", x(i)); cruz.setAttribute("opacity", 1);
      series.forEach((s, k) => {
        puntos[k].setAttribute("cx", x(i)); puntos[k].setAttribute("cy", y(s.puntos[i].y)); puntos[k].setAttribute("opacity", 1);
      });
      tip.innerHTML = `<div><strong>${mesCorto(meses[i])}</strong></div>` + series
        .map((s) => `<div class="t-fila"><span class="t-key" style="background:${s.color}"></span>${esc(s.nombre)}: ${fmt(s.puntos[i].y, unidad)}</div>`)
        .join("");
      const izq = (x(i) / ancho) * caja.width;
      tip.style.left = `${Math.min(izq + 12, caja.width - tip.offsetWidth - 4)}px`;
      tip.style.top = "8px";
      tip.style.opacity = 1;
    }
    zona.addEventListener("mousemove", mover);
    zona.addEventListener("mouseleave", () => {
      tip.style.opacity = 0; cruz.setAttribute("opacity", 0); puntos.forEach((p) => p.setAttribute("opacity", 0));
    });
  }

  // -------------------------------------------------------------------
  // Barras horizontales (una serie) con marcador de meta
  // -------------------------------------------------------------------
  function graficoBarras(contenedor, { filas, max, meta = null, unidad = "", etiquetaMeta = "Meta" }) {
    contenedor.innerHTML = "";
    const ancho = 640, alturaFila = 30, m = { t: 8, r: 70, b: 22, l: 150 };
    const alto = m.t + m.b + filas.length * alturaFila;
    const x = (v) => m.l + (v / max) * (ancho - m.l - m.r);
    const svg = el("svg", { viewBox: `0 0 ${ancho} ${alto}`, role: "img" });
    const tip = document.createElement("div");
    tip.className = "chart-tooltip";
    // La línea de meta va primero: los valores se dibujan encima, con halo de superficie.
    if (meta !== null) {
      el("line", { x1: x(meta), x2: x(meta), y1: m.t, y2: alto - m.b, class: "refline", stroke: "var(--status-good)" }, svg);
      const t = el("text", { x: x(meta), y: alto - 6, "text-anchor": "middle", class: "lbl" }, svg);
      t.textContent = `${etiquetaMeta} ${fmt(meta, unidad)}`;
    }
    filas.forEach((f, i) => {
      const yy = m.t + i * alturaFila;
      const lbl = el("text", { x: m.l - 8, y: yy + alturaFila / 2 + 4, "text-anchor": "end", class: "lbl-strong" }, svg);
      lbl.textContent = f.etiqueta;
      const w = Math.max(2, x(f.valor) - m.l);
      // Extremo de datos redondeado (4px) anclado a la línea base.
      const r = Math.min(4, w / 2);
      const y0 = yy + 6, h = alturaFila - 12;
      const d = `M${m.l},${y0} h${w - r} a${r},${r} 0 0 1 ${r},${r} v${h - 2 * r} a${r},${r} 0 0 1 -${r},${r} h-${w - r} z`;
      const barra = el("path", { d, fill: "var(--series-1)" }, svg);
      const val = el("text", { x: m.l + w + 6, y: yy + alturaFila / 2 + 4, class: "lbl halo" }, svg);
      val.textContent = fmt(f.valor, unidad);
      const zona = el("rect", { x: 0, y: yy, width: ancho, height: alturaFila, fill: "transparent" }, svg);
      zona.addEventListener("mousemove", (ev) => {
        const caja = svg.getBoundingClientRect();
        tip.innerHTML = `<strong>${esc(f.etiqueta)}</strong><br>${esc(f.detalle || fmt(f.valor, unidad))}`;
        tip.style.left = `${Math.min(ev.clientX - caja.left + 12, caja.width - tip.offsetWidth - 4)}px`;
        tip.style.top = `${ev.clientY - caja.top + 12}px`;
        tip.style.opacity = 1;
        barra.setAttribute("opacity", 0.85);
      });
      zona.addEventListener("mouseleave", () => { tip.style.opacity = 0; barra.setAttribute("opacity", 1); });
    });
    contenedor.appendChild(svg);
    contenedor.appendChild(tip);
  }

  // -------------------------------------------------------------------
  // Dashboard
  // -------------------------------------------------------------------
  async function cargarDashboard() {
    try {
      const r = await api("/api/indicadores/dashboard");
      estado.dashboard = r.datos;
      $("ind-fuente").innerHTML = textoFuente(r.datos.fuente) + ` · cierre ${esc(r.datos.corte || "")}`;
      const s = r.datos.resumen;
      $("ind-resumen").innerHTML = [["verde", s.verdes], ["ambar", s.ambar], ["rojo", s.rojos]]
        .map(([k, n]) => `<span class="ind-pill"><span class="dot" style="background:${ESTADO[k].color}"></span>${n} ${ESTADO[k].texto.toLowerCase()}</span>`)
        .join("");
      pintarFiltros();
      pintarTarjetas();
      await cargarSerie(estado.seleccionado);
    } catch (err) {
      $("kpi-grid").innerHTML = `<div class="ind-vacio">No se pudo cargar el dashboard (${esc(err.message)}). Inicie el agente con <code>python app.py</code>.</div>`;
    }
  }

  function pintarFiltros() {
    const modulos = ["Todos", ...new Set(estado.dashboard.kpis.map((k) => k.modulo))];
    $("ind-filtros").innerHTML = modulos
      .map((m) => `<button class="ind-filtro ${m === estado.filtro ? "activo" : ""}" data-modulo="${esc(m)}">${esc(m)}</button>`)
      .join("");
    $("ind-filtros").querySelectorAll(".ind-filtro").forEach((b) => b.addEventListener("click", () => {
      estado.filtro = b.dataset.modulo;
      pintarFiltros();
      pintarTarjetas();
    }));
  }

  function sparkline(valores, colorUltimo) {
    if (!valores || valores.length < 2) return "";
    const w = 70, h = 20, lo = Math.min(...valores), hi = Math.max(...valores), rango = hi - lo || 1;
    const pts = valores.map((v, i) => [(i * w) / (valores.length - 1), h - 2 - ((v - lo) / rango) * (h - 4)]);
    const d = pts.map(([px, py], i) => `${i ? "L" : "M"}${px.toFixed(1)},${py.toFixed(1)}`).join("");
    const [ux, uy] = pts[pts.length - 1];
    return `<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" aria-hidden="true"><path d="${d}" fill="none" stroke="var(--deemph)" stroke-width="1.5"/><circle cx="${ux}" cy="${uy}" r="2.5" fill="${colorUltimo}"/></svg>`;
  }

  function pintarTarjetas() {
    const kpis = estado.dashboard.kpis.filter((k) => estado.filtro === "Todos" || k.modulo === estado.filtro);
    $("kpi-grid").innerHTML = kpis.map((k) => {
      const e = ESTADO[k.semaforo] || ESTADO.sin_meta;
      const delta = k.variacion_anual === null ? "" : `${k.variacion_anual > 0 ? "+" : ""}${fmt(k.variacion_anual, k.unidad)} vs. hace 1 año`;
      return `<button class="kpi-tile ${k.kpi_key === estado.seleccionado ? "seleccionado" : ""}" data-kpi="${esc(k.kpi_key)}" title="Ver evolución 2024-2026">
        <div class="kpi-label">${esc(k.nombre)}</div>
        <div class="kpi-valor">${fmt(k.valor, k.unidad)}</div>
        <div class="kpi-meta">Meta ${fmt(k.meta, k.unidad)} · alerta ${fmt(k.alerta, k.unidad)}</div>
        <div class="kpi-fila">
          <span class="kpi-estado"><span class="icono" style="background:${e.color}">${e.icono}</span>${e.texto}</span>
          ${sparkline(k.tendencia, "var(--series-1)")}
        </div>
        <div class="kpi-fila"><span class="kpi-delta">${esc(delta)}</span>${k.propio_g7 ? '<span class="kpi-tag">G7</span>' : ""}</div>
      </button>`;
    }).join("");
    $("kpi-grid").querySelectorAll(".kpi-tile").forEach((b) => b.addEventListener("click", () => cargarSerie(b.dataset.kpi)));
  }

  async function cargarSerie(clave) {
    estado.seleccionado = clave;
    document.querySelectorAll(".kpi-tile").forEach((t) => t.classList.toggle("seleccionado", t.dataset.kpi === clave));
    const r = await api(`/api/indicadores/serie/${encodeURIComponent(clave)}`);
    if (r.estado !== "ok") return;
    const d = r.datos, k = d.kpi;
    $("serie-titulo").textContent = `${k.nombre} (2024-2026)`;
    $("serie-sub").textContent = `Responsable: ${k.responsable} · módulo ${k.modulo}`;
    const refs = [];
    if (k.meta !== null) refs.push({ valor: k.meta, etiqueta: "Meta", color: "var(--status-good)" });
    if (k.alerta !== null && k.alerta !== k.meta) refs.push({ valor: k.alerta, etiqueta: "Alerta", color: "var(--status-warning)" });
    graficoLineas($("chart-serie"), {
      series: [{ nombre: k.nombre, color: "var(--series-1)", puntos: d.serie.map((p) => ({ x: p.mes, y: p.valor })) }],
      refs, unidad: k.unidad,
      yMin: k.unidad === "%" ? 0 : null, yMax: k.unidad === "%" ? 100 : (k.unidad === "nivel" ? 5 : null),
    });
    $("tabla-serie").innerHTML = `<table class="tabla-mini"><thead><tr><th>Año</th><th class="num">Promedio</th><th class="num">Cierre</th><th class="num">Mín.</th><th class="num">Máx.</th><th class="num">Meses bajo umbral</th></tr></thead><tbody>${d.anual
      .map((a) => `<tr><td>${a.ano}</td><td class="num">${fmt(a.promedio, k.unidad)}</td><td class="num">${fmt(a.cierre, k.unidad)}</td><td class="num">${fmt(a.minimo, k.unidad)}</td><td class="num">${fmt(a.maximo, k.unidad)}</td><td class="num">${a.meses_en_rojo} de ${a.meses}</td></tr>`)
      .join("")}</tbody></table>`;
  }

  async function cargarSedes() {
    const r = await api("/api/indicadores/sedes");
    const sedes = r.datos.sedes;
    const series = await Promise.all(sedes.map((s) => api(`/api/indicadores/serie/${s.kpi_key}`)));
    // Color por entidad (orden fijo de sedes), nunca por ranking.
    const orden = ["compliance_sede_central", "compliance_sede_camana", "compliance_sede_mollendo", "compliance_sede_el_pedregal"];
    const datos = series.map((sr) => sr.datos).sort((a, b) => orden.indexOf(a.kpi.kpi_key) - orden.indexOf(b.kpi.kpi_key));
    const nombre = (key) => sedes.find((s) => s.kpi_key === key).sede;
    $("leyenda-sedes").innerHTML = datos.map((d, i) => `<span><i style="background:${SERIES[i]}"></i>${esc(nombre(d.kpi.kpi_key))}</span>`).join("")
      + `<span><i class="dash" style="border-color:var(--status-good)"></i>Meta 80 %</span>`;
    graficoLineas($("chart-sedes"), {
      series: datos.map((d, i) => ({ nombre: nombre(d.kpi.kpi_key), color: SERIES[i], puntos: d.serie.map((p) => ({ x: p.mes, y: p.valor })) })),
      refs: [{ valor: 80, etiqueta: "Meta", color: "var(--status-good)" }], unidad: "%", yMin: 0, yMax: 100,
    });
    $("tabla-sedes").innerHTML = `<table class="tabla-mini"><thead><tr><th>Sede</th><th class="num">Ene 2024</th><th class="num">Cierre 2024</th><th class="num">Cierre 2025</th><th class="num">Último</th><th>Estado</th></tr></thead><tbody>${sedes
      .map((s) => `<tr><td>${esc(s.sede)}</td><td class="num">${fmt(s.inicio_2024, "%")}</td><td class="num">${fmt(s.cierres["2024"], "%")}</td><td class="num">${fmt(s.cierres["2025"], "%")}</td><td class="num">${fmt(s.actual, "%")}</td><td>${ESTADO[s.semaforo].texto}</td></tr>`)
      .join("")}</tbody></table>`;
  }

  // -------------------------------------------------------------------
  // Brecha
  // -------------------------------------------------------------------
  async function cargarBrecha() {
    try {
      const r = await api("/api/indicadores/brecha");
      const c = r.datos.clausulas, a = r.datos.anexo_a;
      graficoBarras($("chart-clausulas"), {
        filas: c.clausulas.map((f) => ({
          etiqueta: `Cláusula ${f.clausula}`, valor: f.cumplimiento,
          detalle: `${fmt(f.cumplimiento, "%")} · ${f.brechas_abiertas} brechas abiertas, ${f.vencidas} vencidas, ${f.sin_avance} sin avance`,
        })),
        max: 100, meta: 80, unidad: "%",
      });
      $("tabla-clausulas").innerHTML = `<table class="tabla-mini"><thead><tr><th>Cláusula</th><th class="num">Requisitos</th><th class="num">Cumplimiento</th><th class="num">Hace 1 año</th><th class="num">Abiertas</th><th class="num">Vencidas</th><th class="num">Sin avance</th></tr></thead><tbody>${c.clausulas
        .map((f) => `<tr><td>${f.clausula}</td><td class="num">${f.requisitos}</td><td class="num">${fmt(f.cumplimiento, "%")}</td><td class="num">${fmt(f.cumplimiento_hace_un_ano, "%")}</td><td class="num">${f.brechas_abiertas}</td><td class="num">${f.vencidas}</td><td class="num">${f.sin_avance}</td></tr>`)
        .join("")}</tbody></table>`;
      graficoBarras($("chart-anexo"), {
        filas: a.grupos.map((g) => ({
          etiqueta: `${g.grupo} ${g.nombre.replace(/^Controles /, "").replace(/ \(A\.\d\)$/, "")}`.slice(0, 26), valor: g.madurez_promedio,
          detalle: `${g.controles} controles · ${g.implementados} implementados, ${g.en_proceso} en proceso, ${g.sin_avance} sin avance, ${g.vencidos} vencidos`,
        })),
        max: 5, meta: 3.5, unidad: "nivel", etiquetaMeta: "Meta CMMI",
      });
      $("anexo-excluidos").innerHTML = a.excluidos.length
        ? `<strong>Exclusiones justificadas en la SoA:</strong> ${a.excluidos.map((e) => `${esc(e.control)} ${esc(e.nombre)}`).join("; ")}`
        : "";
      const v = await api("/api/indicadores/vencidos");
      $("tabla-vencidos").innerHTML = `<table class="tabla-mini"><thead><tr><th>Responsable</th><th class="num">Vencidas</th><th class="num">Sin avance</th><th class="num">Por vencer (15 d)</th><th class="num">En plazo</th><th class="num">Máx. días de atraso</th></tr></thead><tbody>${v.datos.responsables
        .map((f) => `<tr><td>${esc(f.responsable)}</td><td class="num">${f.vencidas}</td><td class="num">${f.vencidas_sin_avance}</td><td class="num">${f.por_vencer_15d}</td><td class="num">${f.en_plazo}</td><td class="num">${f.max_dias_vencido}</td></tr>`)
        .join("")}</tbody></table>`;
    } catch (err) {
      $("chart-clausulas").innerHTML = `<div class="ind-vacio">No se pudo cargar la brecha (${esc(err.message)}).</div>`;
    }
  }

  // -------------------------------------------------------------------
  // Demo 2: alertas
  // -------------------------------------------------------------------
  async function prepararAlertas() {
    const boton = $("btn-preparar-alertas");
    boton.disabled = true;
    boton.textContent = "Consultando responsables...";
    try {
      const r = await api("/api/indicadores/alertas", {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ guardar: true }),
      });
      const d = r.datos;
      $("alertas-resumen").innerHTML = `${esc(r.respuesta)}<br><span class="ind-fuente">${textoFuente(d.fuente)} · fecha de referencia ${esc(d.fecha_referencia)}${d.archivos && d.archivos.length ? ` · ${d.archivos.length} archivos .eml en runtime/alertas/` : ""}</span>`;
      $("alertas-cols").innerHTML = Object.entries(ESTADO_ALERTA).map(([clave, cfg]) => {
        const lista = d.alertas.filter((a) => a.estado === clave);
        return `<div class="alertas-col"><h4><span class="icono" style="background:${cfg.color}">${cfg.icono}</span>${cfg.titulo} (${lista.length})</h4>${lista
          .map((a, i) => `<div class="alerta-card">
              <div class="quien">${esc(a.responsable)}</div>
              <div class="cargo">${a.nombre && a.nombre !== a.responsable ? esc(a.nombre) + " · " : ""}Sede ${esc(a.sede)}</div>
              <div class="cifras">${a.resumen.vencidas_sin_avance} vencidas sin avance · ${a.resumen.vencidas_en_proceso} vencidas en proceso · ${a.resumen.por_vencer_15d} por vencer · ${a.resumen.kpis_en_rojo} KPI bajo umbral</div>
              <div class="cifras">Envío programado: ${esc(a.correo.envio_programado.replace("T", " ").slice(0, 16))} (${esc(a.correo.tipo)})</div>
              <button class="btn-secondary-clean" data-correo="${clave}-${i}">Ver borrador</button>
              <div class="correo-preview" id="correo-${clave}-${i}" style="display:none"><span class="cab">Para: ${esc(a.correo.para)}\nCC: ${esc(a.correo.cc.join(", "))}\nAsunto: ${esc(a.correo.asunto)}</span>\n\n${esc(a.correo.cuerpo)}</div>
            </div>`)
          .join("") || '<div class="ind-vacio">Nadie en este estado.</div>'}</div>`;
      }).join("");
      $("alertas-cols").querySelectorAll("[data-correo]").forEach((b) => b.addEventListener("click", () => {
        const caja = $(`correo-${b.dataset.correo}`);
        const abierto = caja.style.display !== "none";
        caja.style.display = abierto ? "none" : "block";
        b.textContent = abierto ? "Ver borrador" : "Ocultar borrador";
      }));
    } catch (err) {
      $("alertas-resumen").textContent = `No se pudieron preparar las alertas (${err.message}).`;
    } finally {
      boton.disabled = false;
      boton.textContent = "Preparar alertas a responsables";
    }
  }

  // -------------------------------------------------------------------
  // Demo 1: preguntas al agente
  // -------------------------------------------------------------------
  function burbuja(clase, html) {
    const div = document.createElement("div");
    div.className = `burbuja ${clase}`;
    div.innerHTML = html;
    $("chat-ind-log").appendChild(div);
    $("chat-ind-log").scrollTop = $("chat-ind-log").scrollHeight;
    return div;
  }

  async function preguntar(texto) {
    const pregunta = (texto ?? $("txt-pregunta-ind").value).trim();
    if (!pregunta) return;
    $("txt-pregunta-ind").value = "";
    burbuja("usuario", esc(pregunta));
    const espera = burbuja("agente", "Consultando el PostgreSQL del PIMS...");
    try {
      const r = await api("/api/indicadores/preguntar", {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ pregunta }),
      });
      const texto = esc(r.respuesta).replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
      espera.innerHTML = `${texto}<span class="fuente-sql">Intención: ${esc(r.datos.intencion)} · tablas: ${esc((r.fuentes || []).join(", "))}<br>${textoFuente(r.datos.fuente_datos)}</span>`;
      if (r.datos.intencion === "serie" && r.datos.detalle && r.datos.detalle.kpi) {
        cargarSerie(r.datos.detalle.kpi.kpi_key).catch(() => {});
      }
    } catch (err) {
      espera.textContent = `No se pudo responder (${err.message}).`;
    }
  }

  // -------------------------------------------------------------------
  // Arranque
  // -------------------------------------------------------------------
  document.addEventListener("DOMContentLoaded", () => {
    if (!$("tab-indicadores")) return;
    cargarDashboard();
    cargarSedes().catch(() => {});
    let brechaCargada = false;
    document.querySelectorAll('.tab-trigger[data-tab="tab-brecha-alertas"]').forEach((b) => b.addEventListener("click", () => {
      if (!brechaCargada) { brechaCargada = true; cargarBrecha(); }
    }));
    $("btn-preparar-alertas").addEventListener("click", prepararAlertas);
    $("btn-preguntar-ind").addEventListener("click", () => preguntar());
    $("txt-pregunta-ind").addEventListener("keydown", (e) => { if (e.key === "Enter") preguntar(); });
    document.querySelectorAll(".chip-ind").forEach((c) => c.addEventListener("click", () => preguntar(c.dataset.q)));

    // Enlaces directos para la demo y las capturas:
    //   ?tab=tab-brecha-alertas   abre una pestaña
    //   ?pregunta=...             hace una o varias preguntas al cargar (se puede repetir)
    //   ?alertas=1&abrir=a_medias prepara las alertas y abre el primer borrador de ese estado
    const params = new URLSearchParams(location.search);
    setTimeout(async () => {
      const tab = params.get("tab");
      const boton = tab && [...document.querySelectorAll(".tab-trigger")].find((b) => b.dataset.tab === tab);
      if (boton) boton.click();
      const preguntas = params.getAll("pregunta");
      for (const q of preguntas) await preguntar(q);
      if (params.get("alertas") === "1") {
        await prepararAlertas();
        const abrir = params.get("abrir");
        const ver = abrir && document.querySelector(`[data-correo="${abrir}-0"]`);
        if (ver) ver.click();
      }
      // ?solo=chat | alertas: modo captura, deja visible solo la cabecera y ese bloque.
      const solo = { chat: "chat-ind-log", alertas: "alertas-cols" }[params.get("solo")];
      if (solo) {
        let nodo = $(solo).closest(".card-clean") || $(solo).parentElement;
        while (nodo && nodo !== document.body) {
          for (const hermano of nodo.parentElement.children) {
            if (hermano !== nodo && !hermano.matches("header, script, style, link")) hermano.style.display = "none";
          }
          nodo = nodo.parentElement;
        }
        $("chat-ind-log").style.maxHeight = "none";
      }
    }, 0);
  });
})();
