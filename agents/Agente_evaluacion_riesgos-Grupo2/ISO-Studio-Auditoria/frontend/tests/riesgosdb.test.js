import test from 'node:test';
import assert from 'node:assert/strict';
import {createRiesgosDb, redactarAviso, intencionDatos, contextoDatos} from '../server/lib/riesgosdb.js';

const owner = {
  owner: 'Óscar Llerena Bustamante', correo: 'oscar.llerena@example.invalid', sede: 'Mollendo', situacion: 'atrasado',
  atrasadas: 1, a_medias: 1, al_dia: 0, max_dias_atraso: 40,
  actividades: [
    {riesgo: 'G2-R2026-004', actividad: 'Activar 2FA', fin: '2026-10-29', avance: 20, estado: 'atrasado', dias_atraso: 40},
    {riesgo: 'G2-R2026-010', actividad: 'Capacitación Ley 29733', fin: '2027-01-15', avance: 50, estado: 'a_medias', dias_atraso: 0},
  ],
};

function fakeDb({owners = [owner], pendientes = []} = {}) {
  const log = [];
  const query = async (text, params = []) => {
    log.push({text, params});
    if (/FROM riesgos_g2\.v_actividades WHERE estado NOT IN/.test(text)) return {rows: owners};
    if (/SELECT id FROM riesgos_g2\.avisos WHERE sha256/.test(text)) return {rows: pendientes.includes(params[0]) ? [{id: '7'}] : []};
    if (/INSERT INTO riesgos_g2\.avisos/.test(text)) return {rows: [{id: String(100 + log.length), creado: new Date()}]};
    if (/UPDATE riesgos_g2\.avisos/.test(text)) return {rows: params[0] === 1 ? [{id: '1', estado: params[1], decidido_por: params[2], decidido_en: new Date()}] : []};
    return {rows: []};
  };
  return {db: createRiesgosDb({query}), log};
}

test('sin función de consulta el módulo queda desactivado', () => {
  assert.equal(createRiesgosDb({}), null);
});

test('el aviso por atraso pide acción, lista actividades y no contiene datos fuera del registro', () => {
  const {asunto, cuerpo} = redactarAviso(owner);
  assert.match(asunto, /vencidas \(1\)/);
  assert.match(cuerpo, /^Estimado\(a\) Óscar:/);
  assert.match(cuerpo, /G2-R2026-004 · Activar 2FA — avance 20%, venció el 2026-10-29 \(40 días de atraso\)/);
  assert.match(cuerpo, /G2-R2026-010 .* vence el 2027-01-15/);
  assert.match(cuerpo, /5 días hábiles/);
});

test('cada situación produce un texto distinto', () => {
  const textos = ['atrasado', 'a_medias', 'al_dia'].map(situacion => redactarAviso({...owner, situacion}).asunto);
  assert.equal(new Set(textos).size, 3);
});

test('preparar crea borradores, nunca envía y no duplica un borrador pendiente idéntico', async () => {
  const {db, log} = fakeDb();
  const r = await db.prepararAvisos();
  assert.equal(r.creados.length, 1);
  assert.equal(r.enviados, 0);
  const insert = log.find(l => /INSERT INTO riesgos_g2\.avisos/.test(l.text));
  assert.equal(insert.params[2], 'oscar.llerena@example.invalid');
  assert.equal(insert.params[3], 'atrasado');
  const sha = insert.params[7];
  const again = await fakeDb({pendientes: [sha]}).db.prepararAvisos();
  assert.equal(again.creados.length, 0);
  assert.equal(again.omitidos[0].id, 7);
});

test('preparar respeta el filtro de situaciones y rechaza valores inválidos', async () => {
  const {db} = fakeDb();
  assert.equal((await db.prepararAvisos({situaciones: ['al_dia']})).creados.length, 0);
  await assert.rejects(db.prepararAvisos({situaciones: ['enviar_todo']}), /situación válida/);
});

test('decidir exige decisión válida y responsable, y solo actúa sobre pendientes', async () => {
  const {db} = fakeDb();
  await assert.rejects(db.decidirAviso(1, {decision: 'enviado', por: 'dpo'}), /decisión/);
  await assert.rejects(db.decidirAviso(1, {decision: 'aprobado'}), /quién decide/);
  await assert.rejects(db.decidirAviso(-3, {decision: 'aprobado', por: 'dpo'}), /inválido/);
  const ok = await db.decidirAviso(1, {decision: 'aprobado', por: 'dpo'});
  assert.equal(ok.estado, 'aprobado');
  assert.equal(ok.enviado, false);
  assert.equal(await db.decidirAviso(2, {decision: 'rechazado', por: 'dpo'}), null);
});

test('las consultas usan parámetros, no concatenan valores del usuario', async () => {
  const {db, log} = fakeDb();
  await db.costos(2025);
  assert.ok(log.every(l => !/2025/.test(l.text)));
  assert.ok(log.some(l => l.params[0] === 2025));
});

test('detecta cuándo el chat necesita datos del registro', () => {
  assert.equal(intencionDatos('¿Qué es la tolerancia al riesgo?'), null);
  assert.deepEqual(intencionDatos('¿Qué riesgos son recurrentes en 2024-2026?'), {recurrentes: true, costos: false, owners: false, resumen: true});
  assert.equal(intencionDatos('Costos de mitigación por proceso').costos, true);
  assert.equal(intencionDatos('¿Qué Risk Owners están atrasados?').owners, true);
  assert.equal(intencionDatos('Resumen del registro de riesgos 2026').resumen, true);
});

test('el contexto de datos se marca como sintético y no como texto ISO', async () => {
  const db = {
    resumen: async () => [{anio: 2026, riesgos: 34, recurrentes: 17, abiertos: 1, en_tratamiento: 24, cerrados: 9, residual: {L: 1}, costos: {estimado: 1000, real: 500}}],
    owners: async () => [{...owner}],
  };
  const ctx = await contextoDatos(db, {owners: true, resumen: true});
  assert.match(ctx, /SINTÉTICOS/);
  assert.match(ctx, /no como texto ISO/);
  assert.match(ctx, /Óscar Llerena Bustamante \(Mollendo\): atrasado/);
  assert.equal(await contextoDatos(null, {owners: true}), '');
});

test('el contexto respeta el presupuesto aunque haya muchas filas', async () => {
  const muchos = Array.from({length: 200}, (_, i) => ({...owner, owner: `Owner ficticio ${i}`}));
  const rec = Array.from({length: 200}, (_, i) => ({codigos: [`G2-R2024-${i}`, `G2-R2025-${i}`], proceso: 'Notas', sede: 'Central', amenaza: 'Error de usuario',
    vulnerabilidad: 'Inadecuado nivel de conocimiento', residual: ['H', 'M'], estado_actual: 'T', owner: 'Rosa Quispe Mamani'}));
  const db = {
    resumen: async () => [{anio: 2026, riesgos: 34, recurrentes: 17, abiertos: 1, en_tratamiento: 24, cerrados: 9, residual: {C: 1, H: 4, M: 23, L: 6}, costos: {estimado: 1000, real: 500}}],
    owners: async () => muchos, recurrentes: async () => rec,
  };
  const ctx = await contextoDatos(db, {owners: true, recurrentes: true, resumen: true}, 4500);
  assert.ok(ctx.length <= 4600, `largo ${ctx.length}`);
  assert.match(ctx, /más en el panel/);
  assert.equal(await contextoDatos(db, {owners: true}, 500), '');
});

test('una pregunta sobre la norma no arrastra cifras del registro', () => {
  assert.equal(intencionDatos('¿Cuántas cláusulas corresponden a Gestión de Riesgos?'), null);
  assert.equal(intencionDatos('¿Qué cláusula de la norma trata a los responsables del riesgo?'), null);
  assert.equal(intencionDatos('¿Cuántos riesgos críticos hay?').resumen, true);
  assert.equal(intencionDatos('¿Cuántos riesgos tiene el registro según la norma ISO?').resumen, true);
});

test('intencionDatos detecta sede y año para listar riesgos concretos', () => {
  assert.deepEqual(intencionDatos('¿Qué riesgos hubo en la UNSA sede Camaná en el año 2025?').filtro, {anio: 2025, sede: 'Camaná'});
  assert.deepEqual(intencionDatos('¿Cuál fue el riesgo más alto de la sede El Pedregal?').filtro, {anio: null, sede: 'El Pedregal'});
  assert.deepEqual(intencionDatos('¿Cuáles fueron los riesgos críticos en 2026?').filtro, {anio: 2026, sede: null});
  assert.equal(intencionDatos('Resumen del registro de riesgos 2026').filtro, undefined);           // sin petición de detalle
  assert.equal(intencionDatos('¿Qué riesgos son recurrentes en 2024-2026?').filtro, undefined);     // rango de años, no uno
});

test('contextoDatos lista los riesgos filtrados antes del resumen', async () => {
  const db = {
    resumen: async () => [{anio: 2025, riesgos: 35, recurrentes: 20, abiertos: 0, en_tratamiento: 17, cerrados: 18, residual: {C: 1, H: 4, M: 21, L: 9}}],
    riesgosDe: async (f) => { assert.deepEqual(f, {anio: 2025, sede: 'Camaná'}); return [
      {codigo: 'G2-R25-07', anio: 2025, sede: 'Camaná', proceso: 'Matrícula', amenaza: 'Acceso no autorizado', vulnerabilidad: 'Contraseñas débiles',
        inicial: {severidad: 'H', nivel: 9}, residual: {severidad: 'M', nivel: 6}, owner: 'Ana Ruiz', planes: ['G2-PT25-07']}]; },
  };
  const ctx = await contextoDatos(db, {resumen: true, filtro: {anio: 2025, sede: 'Camaná'}});
  assert.match(ctx, /Riesgos de sede Camaná, año 2025: 1/);
  assert.match(ctx, /G2-R25-07 \| Matrícula \| Acceso no autorizado \(Contraseñas débiles\) \| H 9→M 6 \| Ana Ruiz \| G2-PT25-07/);
  assert.ok(ctx.indexOf('Riesgos de sede') < ctx.indexOf('Resumen por año'));
});
