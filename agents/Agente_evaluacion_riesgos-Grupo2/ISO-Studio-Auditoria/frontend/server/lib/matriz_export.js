// Exportación de la Matriz de riesgos (resultados de la evaluación documental) a Excel y PDF.
// Usa los mismos datos y filtros que la pestaña de la plataforma: una sola fuente.
import ExcelJS from 'exceljs';
import {createPdf} from './exporters.js';

export const SEVERIDAD = {C: 'Crítico', H: 'Alto', M: 'Medio', L: 'Bajo'};
const COLOR = {C: 'FFF4C7C3', H: 'FFFCE1C2', M: 'FFFFF2C2', L: 'FFD9EAD3'};
const canon = s => String(s ?? '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();

export function filtrar(hallazgos, {area, severidad, q} = {}) {
  const t = canon(q).trim();
  return hallazgos.filter(h => (!area || h.area === area) && (!severidad || h.severidad === severidad)
    && (!t || canon([h.codigo, h.area, h.riesgo, h.descripcion, h.activo, h.causa, h.clausula, h.control_codigo, h.tratamiento].join(' ')).includes(t)));
}

const evidencia = h => (h.evidencias || []).map(e => `«${e.cita}» (${e.documento}, ${e.seccion}${e.verificada ? '' : '; cita no verificada'})`).join('\n') || 'Sin evidencia citada';
const control = h => (h.control_codigo ? `${h.control_codigo} ${h.control_nombre || ''}`.trim() : 'Sin control respaldado');

export const COLUMNAS = [
  ['ID', h => h.codigo, 14], ['Área', h => h.area, 18], ['Riesgo identificado', h => h.riesgo, 30],
  ['Activo de información', h => h.activo, 26], ['Causa', h => h.causa, 30], ['Impacto (1-4)', h => h.impacto, 9],
  ['Probabilidad (1-4)', h => h.probabilidad, 11], ['Nivel (I×P)', h => h.nivel, 9], ['Severidad', h => SEVERIDAD[h.severidad], 10],
  ['Cláusula ISO/IEC 27701:2025', h => h.clausula, 14], ['Control aplicable', h => control(h), 26],
  ['Evidencia documental', h => evidencia(h), 46], ['Tratamiento recomendado', h => h.tratamiento, 40],
  ['Descripción', h => h.descripcion, 40], ['Justificación ISO/IEC 27701', h => h.justificacion, 46],
  ['Valoración del documento', h => h.valoracion_documento || '', 16], ['Evaluación', h => `${h.evaluacion} (${h.fecha_evaluacion})`, 22],
];

export async function matrizXlsx(hallazgos, {titulo = 'Matriz de riesgos'} = {}) {
  const wb = new ExcelJS.Workbook();
  wb.creator = 'ISO Studio · Grupo 2'; wb.created = new Date();
  const ws = wb.addWorksheet('Matriz de riesgos', {views: [{state: 'frozen', ySplit: 3}]});
  ws.mergeCells(1, 1, 1, COLUMNAS.length);
  ws.getCell(1, 1).value = titulo;
  ws.getCell(1, 1).font = {bold: true, size: 14};
  ws.mergeCells(2, 1, 2, COLUMNAS.length);
  ws.getCell(2, 1).value = 'Resultados del Agente de Evaluación de Riesgos (análisis documental). Escala de la matriz 4x4 de Gestitel: '
    + 'nivel = impacto × probabilidad; Bajo 1-3, Medio 4-7, Alto 8-11, Crítico 12-16. Revisar antes de usar como evidencia.';
  ws.getCell(2, 1).font = {italic: true, size: 9};
  const head = ws.getRow(3);
  COLUMNAS.forEach(([n, , w], i) => { head.getCell(i + 1).value = n; ws.getColumn(i + 1).width = w; });
  head.font = {bold: true, color: {argb: 'FFFFFFFF'}};
  head.eachCell(c => { c.fill = {type: 'pattern', pattern: 'solid', fgColor: {argb: 'FF3F3D7A'}}; c.alignment = {wrapText: true, vertical: 'middle'}; });
  for (const h of hallazgos) {
    const row = ws.addRow(COLUMNAS.map(([, f]) => f(h)));
    row.alignment = {wrapText: true, vertical: 'top'};
    row.getCell(9).fill = {type: 'pattern', pattern: 'solid', fgColor: {argb: COLOR[h.severidad]}};
  }
  ws.autoFilter = {from: {row: 3, column: 1}, to: {row: 3 + hallazgos.length, column: COLUMNAS.length}};
  ws.pageSetup = {orientation: 'landscape', fitToPage: true, fitToWidth: 1, fitToHeight: 0};
  return Buffer.from(await wb.xlsx.writeBuffer());
}

export function matrizPdf(hallazgos, {titulo = 'Matriz de riesgos', filtros = {}} = {}) {
  const md = [
    `Resultados del Agente de Evaluación de Riesgos (análisis documental). ${hallazgos.length} riesgo(s)${filtros ? ` · filtros: ${filtros}` : ''}. `
      + 'Escala 4x4 de Gestitel: nivel = impacto × probabilidad (Bajo 1-3, Medio 4-7, Alto 8-11, Crítico 12-16).',
    '',
  ];
  for (const h of hallazgos) {
    md.push(`## ${h.codigo} · ${h.riesgo}`, '',
      `- Nivel: ${SEVERIDAD[h.severidad]} (${h.nivel} = impacto ${h.impacto} × probabilidad ${h.probabilidad})${h.valoracion_documento ? `; valoración del documento: ${h.valoracion_documento}` : ''}`,
      `- Área: ${h.area}`, `- Activo de información: ${h.activo}`, `- Causa: ${h.causa}`,
      `- Cláusula ISO/IEC 27701:2025: ${h.clausula}`, `- Control aplicable: ${control(h)}`,
      `- Tratamiento recomendado: ${h.tratamiento}`, `- Evaluación: ${h.evaluacion} (${h.fecha_evaluacion})`, '',
      `Descripción: ${h.descripcion}`, '', `Justificación: ${h.justificacion}`, '',
      `Evidencia: ${evidencia(h).replace(/\n/g, ' · ')}`, '');
  }
  return createPdf({title: titulo, markdown: md.join('\n')});
}
