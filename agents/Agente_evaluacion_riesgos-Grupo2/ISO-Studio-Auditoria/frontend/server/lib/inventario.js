// Inventario de activos y datos personales: activos del inventario de G6 (demo.core_asset, solo lectura) con la ficha de
// privacidad que mantiene G2 (riesgos_g2.activo_privacidad) y los riesgos del registro 2024-2026 asociados a cada activo.
// Mismos códigos de activo y de riesgo que el Registro, el Plan de tratamiento y los Avisos. Solo lectura.
import ExcelJS from 'exceljs';
import {createPdf} from './exporters.js';
import {NOTA} from './plan.js';
import {nivelDe, SEVERIDAD, ESCALA_TEXTO} from './escala.js';
import {situacionSql} from './registro.js';

export {NOTA, SEVERIDAD};
export const TIPO_DATO = Object.freeze({comun: 'Común', sensible: 'Sensible'});
// Situación de cada riesgo asociado al activo.
export const ESTADO_RIESGO = Object.freeze({vigente: 'Vigente', reemplazado: 'Reemplazado por el riesgo del año siguiente',
  tratado: 'Tratado (acciones cerradas)'});
const COLOR = {C: 'FFF4C7C3', H: 'FFFCE1C2', M: 'FFFFF2C2', L: 'FFD9EAD3'};
const nivel = nivelDe;
const canon = (s) => String(s ?? '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
const lista = (x) => (Array.isArray(x) ? x.filter(Boolean) : []);

export function normalizarActivo(r) {
  const riesgos = lista(r.riesgos).map((x) => {
    const estado = ESTADO_RIESGO[x.estado] ? x.estado : 'vigente';
    return {codigo: x.codigo, anio: Number(x.anio), nivel: Number(x.nivel), severidad: x.severidad || nivel(Number(x.nivel)), estado, vigente: estado === 'vigente',
      estrategia: x.estrategia || null, planes: lista(x.planes)};
  });
  // Nivel máximo entre los riesgos vigentes: no cuentan los que pasaron al periodo siguiente (los reemplaza el nuevo)
  // ni los de años anteriores con todas sus acciones cerradas (tratados).
  const max = riesgos.filter((x) => x.vigente).reduce((m, x) => Math.max(m, x.nivel), 0);
  const datos = lista(r.datos), sensibles = lista(r.datos_sensibles);
  const ficha = r.base_legal != null;
  return {
    codigo: r.codigo, origen: r.origen || 'G6', nombre: r.nombre, area: r.area || 'Sin área', sede: r.sede || null,
    owner: r.owner || null, cargo: r.cargo || null, correo: r.correo || null,
    finalidad: r.finalidad || null, categorias: lista(r.categorias),
    ficha, datos, datos_sensibles: sensibles, tipo_dato: !ficha ? null : sensibles.length ? 'sensible' : 'comun',
    titulares: lista(r.titulares), base_legal: r.base_legal || null, base_legal_detalle: r.base_legal_detalle || null,
    plazo_conservacion: r.plazo_conservacion || null, terceros: lista(r.terceros),
    transferencia_internacional: Boolean(r.transferencia_internacional), pais_destino: r.pais_destino || null,
    actualizado: r.actualizado || null,
    riesgos, nivel_max: max || null, severidad_max: max ? nivel(max) : null,
    // Tratamientos del activo (Plan de tratamiento): planes de sus riesgos, y los riesgos aceptados.
    planes: [...new Set(riesgos.flatMap((x) => x.planes))].sort(),
    aceptados: riesgos.filter((x) => x.estrategia === 'A').map((x) => x.codigo),
  };
}

export function filtrarInventario(activos, {area, tipo, titular, base, q} = {}) {
  const t = canon(q).trim();
  return activos.filter((a) => (!area || a.area === area) && (!tipo || a.tipo_dato === tipo)
    && (!titular || a.titulares.includes(titular)) && (!base || a.base_legal === base)
    && (!t || canon([a.codigo, a.nombre, a.area, a.sede, a.owner, a.finalidad, ...a.datos, ...a.titulares, ...a.terceros,
      ...a.riesgos.map((x) => x.codigo)].join(' ')).includes(t)));
}

export function resumenInventario(activos) {
  const por = (f) => {
    const m = new Map();
    for (const a of activos) { const k = f(a); if (k) m.set(k, (m.get(k) || 0) + 1); }
    return [...m].map(([clave, n]) => ({clave, n})).sort((x, y) => y.n - x.n || String(x.clave).localeCompare(String(y.clave), 'es'));
  };
  return {
    total: activos.length,
    sensibles: activos.filter((a) => a.tipo_dato === 'sensible').length,
    terceros_o_transferencia: activos.filter((a) => a.terceros.length || a.transferencia_internacional).length,
    transferencia_internacional: activos.filter((a) => a.transferencia_internacional).length,
    sin_responsable: activos.filter((a) => !a.owner).length,
    sin_ficha: activos.filter((a) => !a.ficha).length,
    por_area: por((a) => a.area),
    por_tipo: Object.keys(TIPO_DATO).map((k) => ({clave: k, n: activos.filter((a) => a.tipo_dato === k).length})),
    por_nivel: ['C', 'H', 'M', 'L', null].map((k) => ({clave: k, n: activos.filter((a) => a.severidad_max === k).length})),
  };
}

const si = (b) => (b ? 'Sí' : 'No');
const riesgosTexto = (a) => a.riesgos.map((x) => `${x.codigo}${x.vigente ? '' : ` (${x.estado})`}`).join(', ') || 'Sin riesgos asociados';
const tratamientosTexto = (a) => [...a.planes, ...a.aceptados.map((c) => `${c} aceptado`)].join(', ') || 'Sin tratamientos';
const nivelTexto = (a) => (a.nivel_max ? `${SEVERIDAD[a.severidad_max]} (${a.nivel_max})` : a.riesgos.length ? 'Sin riesgos vigentes' : 'Sin riesgos');
const ownerTexto = (a) => a.owner || 'Sin responsable asignado';
const nombreTexto = (a) => `${a.nombre}${a.origen === 'G2' ? ' (propuesto por G2, pendiente en el inventario de G6)' : ''}`;

export const COLUMNAS = [
  ['ID', (a) => a.codigo, 15], ['Activo / sistema', nombreTexto, 30], ['Área responsable', (a) => `${a.area}${a.sede ? ` · ${a.sede}` : ''}`, 22],
  ['Risk Owner', ownerTexto, 24], ['Datos personales tratados', (a) => a.datos.join(', ') || 'Sin ficha de privacidad', 40],
  ['Tipo de dato', (a) => (a.tipo_dato ? TIPO_DATO[a.tipo_dato] : '—'), 10], ['Titulares', (a) => a.titulares.join(', '), 22],
  ['Finalidad', (a) => a.finalidad || '—', 28], ['Base legal', (a) => a.base_legal_detalle || a.base_legal || '—', 40],
  ['Plazo de conservación', (a) => a.plazo_conservacion || '—', 24], ['Terceros con acceso', (a) => a.terceros.join(', ') || 'Ninguno', 28],
  ['Transferencia fuera del país', (a) => `${si(a.transferencia_internacional)}${a.pais_destino ? ` (${a.pais_destino})` : ''}`, 18],
  ['Riesgos asociados', riesgosTexto, 30], ['Nivel de riesgo máximo', nivelTexto, 14],
  ['Tratamientos (Plan)', tratamientosTexto, 30],
];

export async function inventarioXlsx(activos, {titulo = 'Inventario de activos y datos personales', filtros = ''} = {}) {
  const wb = new ExcelJS.Workbook();
  wb.creator = 'ISO Studio · Grupo 2'; wb.created = new Date();
  const ws = wb.addWorksheet('Inventario', {views: [{state: 'frozen', ySplit: 3}]});
  ws.mergeCells(1, 1, 1, COLUMNAS.length);
  ws.getCell(1, 1).value = titulo;
  ws.getCell(1, 1).font = {bold: true, size: 14};
  ws.mergeCells(2, 1, 2, COLUMNAS.length);
  ws.getCell(2, 1).value = `${activos.length} activo(s)${filtros ? ` · filtros: ${filtros}` : ''}. Nivel de riesgo: ${ESCALA_TEXTO}; `
    + `máximo entre los riesgos vigentes del activo. ${NOTA}`;
  ws.getCell(2, 1).font = {italic: true, size: 9};
  const head = ws.getRow(3);
  COLUMNAS.forEach(([n, , w], i) => { head.getCell(i + 1).value = n; ws.getColumn(i + 1).width = w; });
  head.font = {bold: true, color: {argb: 'FFFFFFFF'}};
  head.eachCell((c) => { c.fill = {type: 'pattern', pattern: 'solid', fgColor: {argb: 'FF3F3D7A'}}; c.alignment = {wrapText: true, vertical: 'middle'}; });
  for (const a of activos) {
    const row = ws.addRow(COLUMNAS.map(([, f]) => f(a)));
    row.alignment = {wrapText: true, vertical: 'top'};
    if (a.severidad_max) row.getCell(COLUMNAS.findIndex(([n]) => n === 'Nivel de riesgo máximo') + 1).fill = {type: 'pattern', pattern: 'solid', fgColor: {argb: COLOR[a.severidad_max]}};
  }
  ws.autoFilter = {from: {row: 3, column: 1}, to: {row: 3 + activos.length, column: COLUMNAS.length}};
  ws.pageSetup = {orientation: 'landscape', fitToPage: true, fitToWidth: 1, fitToHeight: 0};
  return Buffer.from(await wb.xlsx.writeBuffer());
}

export function inventarioMarkdown(activos, {filtros = ''} = {}) {
  const r = resumenInventario(activos);
  const md = [
    `${r.total} activo(s)${filtros ? ` · filtros: ${filtros}` : ''}. Con datos sensibles: ${r.sensibles}. Con terceros o transferencia `
      + `fuera del país: ${r.terceros_o_transferencia}. Sin responsable asignado: ${r.sin_responsable}.`,
    `Nivel de riesgo: ${ESCALA_TEXTO}; máximo entre los riesgos vigentes del activo.`, '',
    '| ID | Activo | Área | Tipo de dato | Transferencia | Nivel máximo |', '|---|---|---|---|---|---|',
    ...activos.map((a) => `| ${a.codigo} | ${a.nombre} | ${a.area}${a.sede ? ` · ${a.sede}` : ''} | ${a.tipo_dato ? TIPO_DATO[a.tipo_dato] : '—'} `
      + `| ${si(a.transferencia_internacional)} | ${nivelTexto(a)} |`), '',
  ];
  for (const a of activos) {
    md.push(`## ${a.codigo} · ${nombreTexto(a)}`, '',
      `- Área responsable: ${a.area}${a.sede ? ` · sede ${a.sede}` : ''} · Risk Owner: ${ownerTexto(a)}`,
      `- Finalidad: ${a.finalidad || '—'}`,
      `- Datos personales: ${a.datos.join(', ') || 'Sin ficha de privacidad registrada'}`,
      `- Datos sensibles: ${a.datos_sensibles.join(', ') || 'Ninguno'} · Titulares: ${a.titulares.join(', ') || '—'}`,
      `- Base legal: ${a.base_legal_detalle || '—'}`, `- Plazo de conservación: ${a.plazo_conservacion || '—'}`,
      `- Terceros con acceso: ${a.terceros.join(', ') || 'Ninguno'} · Transferencia fuera del país: ${si(a.transferencia_internacional)}${a.pais_destino ? ` (${a.pais_destino})` : ''}`,
      `- Riesgos asociados: ${riesgosTexto(a)} · Nivel máximo: ${nivelTexto(a)}`, `- Tratamientos: ${tratamientosTexto(a)}`, '');
  }
  md.push(NOTA);
  return md.join('\n');
}

export const inventarioPdf = (activos, {titulo = 'Inventario de activos y datos personales', filtros = ''} = {}) =>
  createPdf({title: titulo, markdown: inventarioMarkdown(activos, {filtros})});

export function createInventario({query} = {}) {
  if (typeof query !== 'function') return null;
  async function listar() {
    // Activos de G6 vigentes más los complementarios de G2. Área = unidad del dueño en G6 («Salud · Central» -> «Salud»).
    const {rows} = await query(`
      WITH k AS (
        SELECT a.code AS codigo, 'G6' AS origen, a.name AS nombre, split_part(a.owner, ' · ', 1) AS area, a.location AS sede,
               a.purpose AS finalidad_g6, a.data_categories AS categorias
        FROM demo.core_asset a WHERE NOT a.is_deleted AND a.code LIKE 'G6-A-%'
        UNION ALL
        SELECT p.activo_codigo, 'G2', p.nombre, p.area, p.sede, NULL, '[]'::jsonb
        FROM riesgos_g2.activo_privacidad p WHERE p.origen = 'G2'
      )
      SELECT k.codigo, k.origen, k.nombre, k.area, k.sede, COALESCE(p.finalidad, k.finalidad_g6) AS finalidad, k.categorias,
             o.nombre AS owner, o.cargo, o.correo,
             p.datos, p.datos_sensibles, p.titulares, p.base_legal, p.base_legal_detalle, p.plazo_conservacion, p.terceros,
             p.transferencia_internacional, p.pais_destino, p.actualizado::text AS actualizado, r.riesgos
      FROM k
      LEFT JOIN riesgos_g2.activo_privacidad p ON p.activo_codigo = k.codigo
      LEFT JOIN riesgos_g2.owners o ON o.area = k.area AND o.sede = k.sede
      LEFT JOIN LATERAL (
        SELECT jsonb_agg(jsonb_build_object('codigo', e.risk_code, 'anio', c.anio, 'nivel', e.controlled_score,
                 'severidad', e.controlled_severity,
                 'estado', ${situacionSql()}, 'estrategia', e.response_strategy,
                 'planes', (SELECT jsonb_agg(t.plan_code ORDER BY t.plan_code) FROM demo.core_risktreatment t WHERE t.evaluation_id = e.id))
                 ORDER BY c.anio, e.risk_code) AS riesgos
        FROM riesgos_g2.contexto c JOIN demo.core_riskevaluation e ON e.id = c.evaluation_id AND NOT e.is_deleted
        WHERE c.activo_codigo = k.codigo) r ON true
      ORDER BY k.origen DESC, k.codigo`);
    return rows.map(normalizarActivo);
  }
  return {listar};
}
