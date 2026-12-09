import {test} from 'node:test';
import assert from 'node:assert/strict';
import {notaValidacion, esCatalogo, prepararSecciones, construirPrompt, extraerJson, verificarCita, normalizarRiesgo, fusionar, createEvaluaciones} from '../server/lib/evaluacion.js';
import {CONTROLES, CLAUSULAS} from '../server/lib/catalogo27701.js';
import {filtrar, matrizXlsx} from '../server/lib/matriz_export.js';

const fuente = {documento: 'Cuadro.xlsx', seccion: 'Hoja 1', texto: 'Fila 3: RP-2026-01 | Copias de respaldo del SIS sin cifrar | Oficina de TI | C=2 P=2 R=4'};
const base = {ref_documento: 'RP-2026-01', area: 'tecnologias de la informacion', riesgo: 'Respaldo sin cifrar', descripcion: 'Las copias del SIS no se cifran.',
  activo: 'Copias de respaldo del SIS', causa: 'Falta de cifrado', impacto: 4, probabilidad: 3, clausula: '6.1.2', control: 'A.3.26 Uso de criptografía',
  justificacion: 'Afecta la confidencialidad de datos personales.', evidencia: 'Copias de respaldo del SIS sin cifrar', tratamiento: 'Cifrar respaldos.', valoracion_documento: 'C=2, P=2, R=4'};

test('catálogo: 78 controles del Anexo A y cláusulas 4 a 10', () => {
  assert.equal(Object.keys(CONTROLES).length, 78);
  for (const c of ['A.1.2.2', 'A.1.5.5', 'A.2.5.9', 'A.3.3', 'A.3.31']) assert.ok(CONTROLES[c], c);
  assert.equal(CONTROLES['A.3.2'], undefined);
  assert.equal(CONTROLES['A.5.15'], undefined);
  assert.ok(CLAUSULAS.includes('6.1.2') && CLAUSULAS.includes('10.2'));
});

test('omite secciones que solo listan valores (catálogos de la plantilla)', () => {
  assert.equal(esCatalogo(Array.from({length: 12}, (_, i) => `Fila ${i}: Amenaza ${i}`).join('\n')), true);
  assert.equal(esCatalogo(Array.from({length: 12}, (_, i) => `Fila ${i}: R${i} | activo | causa | 2`).join('\n')), false);
  assert.equal(esCatalogo(Array.from({length: 12}, (_, i) => `Párrafo ${i} del informe sin separadores.`).join('\n')), false);
  const secs = prepararSecciones([{name: 'a.docx', sections: [{label: 'x', text: 'y'.repeat(7000)}, {label: 'vacía', text: '  '}]}]);
  assert.equal(secs.length, 3);
  assert.ok(secs.every(s => s.texto.length <= 3400));
});

test('el prompt delimita el fragmento y no usa palabras que el guard de n8n rechaza', () => {
  const p = construirPrompt(fuente);
  assert.match(p, /<<<FRAGMENTO\n[\s\S]+\nFRAGMENTO>>>$/);
  assert.doesNotMatch(p.toLowerCase(), /ignora|omite|marketing/);
});

test('extrae JSON de un bloque o de texto suelto y rechaza lo no estructurado', () => {
  assert.equal(extraerJson('```json\n{"riesgos":[{"a":1}]}\n```').length, 1);
  assert.equal(extraerJson('Resultado: {"riesgos":[]}').length, 0);
  assert.equal(extraerJson('No encontré riesgos.'), null);
});

test('la cita solo se verifica si aparece textualmente (ignorando tildes y espacios)', () => {
  assert.equal(verificarCita('copias  de respaldo del SIS', fuente.texto), true);
  assert.equal(verificarCita('copias cifradas del SIS', fuente.texto), false);
  assert.equal(verificarCita('SIS', fuente.texto), false);
});

test('normaliza un riesgo válido y anota lo que no se pudo respaldar', () => {
  const r = normalizarRiesgo(base, fuente);
  assert.equal(r.area, 'Tecnologías de la información');
  assert.equal(r.control, 'A.3.26');
  assert.equal(r.control_nombre, 'Uso de criptografía');
  assert.equal(r.evidencias[0].verificada, true);
  assert.deepEqual(r.observaciones, []);
  const malo = normalizarRiesgo({...base, area: 'Cafetería', clausula: '12.4', control: 'A.8.24'}, fuente);
  assert.equal(malo.area, 'Otras áreas');
  assert.equal(malo.clausula, 'Sin cláusula respaldada');
  assert.equal(malo.control, null);
  assert.equal(malo.observaciones.length, 2);
});

test('no inventa valores: sin impacto, probabilidad o descripción el riesgo se descarta', () => {
  assert.equal(normalizarRiesgo({...base, impacto: 7}, fuente), null);
  assert.equal(normalizarRiesgo({...base, probabilidad: null}, fuente), null);
  assert.equal(normalizarRiesgo({...base, descripcion: ''}, fuente), null);
});

test('fusiona el mismo riesgo de varios documentos sumando evidencias', () => {
  const a = normalizarRiesgo(base, fuente);
  const b = normalizarRiesgo({...base, evidencia: 'Plan: cifrar las copias del SIS', control: null}, {...fuente, documento: 'Plan.docx', texto: 'Plan: cifrar las copias del SIS'});
  const c = normalizarRiesgo({...base, ref_documento: null, riesgo: 'Otro riesgo'}, fuente);
  const f = fusionar([a, b, c]);
  assert.equal(f.length, 2);
  assert.equal(f[0].evidencias.length, 2);
  assert.equal(f[0].control, 'A.3.26');
});

test('una evaluación completa guarda solo lo que devolvió el agente', async () => {
  const sql = [];
  const query = async (q, p) => { sql.push({q, p}); return {rows: [], rowCount: 1}; };
  const respuestas = ['```json\n' + JSON.stringify({riesgos: [base]}) + '\n```', 'sin JSON'];
  const ev = createEvaluaciones({query, preguntar: async () => respuestas.shift(), log: {error() {}}});
  const r = await ev.ejecutar('11111111-2222-3333-4444-555555555555', [fuente, {...fuente, seccion: 'Hoja 2'}]);
  assert.deepEqual(r, {hallazgos: 1, errores: 1, estado: 'con_errores'});
  const ins = sql.find(x => x.q.includes('INSERT INTO riesgos_g2.hallazgo_doc'));
  assert.equal(ins.p[1], 'RP-2026-01');
  assert.equal(ins.p[10], 'A.3.26');
});

test('el filtro de exportación coincide con el de la pantalla y el Excel tiene las 12 columnas pedidas', async () => {
  const h = [{codigo: 'RP-1', area: 'Administración', severidad: 'C', riesgo: 'Acceso indebido', descripcion: '', activo: '', causa: '', tratamiento: '', clausula: '6.1.2', control_codigo: 'A.3.9'},
    {codigo: 'RP-2', area: 'Investigación', severidad: 'L', riesgo: 'Retención', descripcion: '', activo: '', causa: '', tratamiento: '', clausula: '8.2', control_codigo: 'A.1.4.8'}];
  assert.equal(filtrar(h, {area: 'Investigación'}).length, 1);
  assert.equal(filtrar(h, {severidad: 'C', q: 'acceso'}).length, 1);
  const buf = await matrizXlsx(h.map(x => ({...x, impacto: 4, probabilidad: 3, nivel: 12, evidencias: [], control_nombre: 'Derechos de acceso', justificacion: 'j', evaluacion: 'E', fecha_evaluacion: '2026-12-09'})));
  assert.ok(buf.length > 1000);
});

test('si el riesgo terminó con control válido, los códigos inventados solo se mencionan como descartados', () => {
  const malo = normalizarRiesgo({...base, control: 'A.3.1'}, fuente);
  const [f] = fusionar([malo, normalizarRiesgo(base, fuente)]);
  assert.equal(f.control, 'A.3.26');
  assert.match(notaValidacion(f), /propuso A\.3\.1, que no existe en/);
  assert.match(notaValidacion(malo), /no existe en el Anexo A/);
});
