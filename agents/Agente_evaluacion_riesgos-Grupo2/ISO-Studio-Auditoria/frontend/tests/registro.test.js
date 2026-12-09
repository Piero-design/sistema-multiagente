import {test} from 'node:test';
import assert from 'node:assert/strict';
import {normalizarRiesgo, filtrarRegistro, visionGeneral, situacionSql, createRegistro} from '../server/lib/registro.js';
import {ESCALA, nivelDe, ESCALA_TEXTO, SEVERIDAD} from '../server/lib/escala.js';
import {normalizarAccion} from '../server/lib/plan.js';
import {normalizarActivo} from '../server/lib/inventario.js';

test('escala única: rangos contiguos de 1 a 16 y nivel por puntaje', () => {
  const n = ESCALA.niveles;
  assert.equal(n[0].min, 1);
  assert.equal(n.at(-1).max, 16);
  for (let i = 1; i < n.length; i++) assert.equal(n[i].min, n[i - 1].max + 1);
  assert.deepEqual([1, 3, 4, 7, 8, 11, 12, 16].map(nivelDe), ['L', 'L', 'M', 'M', 'H', 'H', 'C', 'C']);
  assert.match(ESCALA_TEXTO, /Bajo 1-3, Medio 4-7, Alto 8-11, Crítico 12-16/);
  assert.equal(SEVERIDAD.C, 'Crítico');
});

const fila = (o = {}) => ({codigo: 'G2-R2026-010', anio: 2026, proceso: 'Centro Médico', sede: 'Central', activo_codigo: 'G6-A-MED-CEN',
  activo_nombre: 'Centro Médico · Central', owner: 'Daniela Cuadros Vera', area: 'Salud', amenaza: 'Fuga de información', estrategia: 'M',
  previo: 'G2-R2025-004', inicial_score: '12.00', inicial_severidad: 'C', residual_score: '4.00', residual_severidad: 'M',
  situacion: 'vigente', planes: ['G2-PT2026-010'], ...o});

test('riesgo normalizado con su activo y sus planes; filtros por nivel, situación y texto', () => {
  const l = [normalizarRiesgo(fila()), normalizarRiesgo(fila({codigo: 'G2-R2024-002', anio: 2024, inicial_score: '6', inicial_severidad: 'M',
    situacion: 'tratado', planes: ['G2-PT2024-002'], activo_codigo: 'G6-A-PAY-CAM', activo_nombre: 'PayUNSA · Camaná', proceso: 'PayUNSA', sede: 'Camaná'}))];
  assert.equal(l[0].activo, 'G6-A-MED-CEN');
  assert.deepEqual(l[0].planes, ['G2-PT2026-010']);
  assert.equal(filtrarRegistro(l, {nivel: 'CH'}).length, 1);
  assert.equal(filtrarRegistro(l, {situacion: 'tratado'})[0].codigo, 'G2-R2024-002');
  assert.equal(filtrarRegistro(l, {q: 'g2-pt2024-002'}).length, 1);
  assert.equal(filtrarRegistro(l, {q: 'medico'}).length, 1);
  assert.equal(normalizarRiesgo(fila({situacion: 'otra', planes: null})).situacion, 'vigente');
});

test('visión general: registro por año y nivel, tratamientos e inventario desde las mismas listas', () => {
  const riesgos = [normalizarRiesgo(fila()), normalizarRiesgo(fila({codigo: 'G2-R2026-011', inicial_score: '9', inicial_severidad: 'H', planes: []})),
    normalizarRiesgo(fila({codigo: 'G2-R2025-004', anio: 2025, situacion: 'reemplazado'}))];
  const base = {activity_id: '1', plan_code: 'G2-PT2026-010', n_accion: 1, risk_code: 'G2-R2026-010', anio: 2026, avance: 100, fecha_cierre: '2026-05-01',
    fecha_limite: '2026-06-30', inicial_score: 12, residual_score: 4};
  const acciones = [normalizarAccion(base, '2026-12-09'), normalizarAccion({...base, activity_id: '2', avance: 0, fecha_cierre: null}, '2026-12-09')];
  const activos = [normalizarActivo({codigo: 'G6-A-MED-CEN', nombre: 'x', area: 'Salud', owner: 'Daniela', datos: ['Historia clínica'], datos_sensibles: ['Historia clínica'],
    base_legal: 'Atención de salud', riesgos: [{codigo: 'G2-R2026-010', anio: 2026, nivel: 12, estado: 'vigente', planes: ['G2-PT2026-010']}]})];
  const v = visionGeneral({riesgos, acciones, activos});
  assert.equal(v.riesgos.total, 3);
  assert.equal(v.riesgos.vigentes, 2);
  assert.equal(v.riesgos.vigentes_por_nivel.C, 1);
  assert.equal(v.riesgos.sin_tratamiento, 1);          // G2-R2026-011: alto, vigente, sin plan
  assert.deepEqual(v.riesgos.por_anio.map((a) => a.anio), [2025, 2026]);
  assert.equal(v.riesgos.por_anio[1].por_nivel.H, 1);
  assert.equal(v.tratamientos.por_estado.cerrado, 1);
  assert.equal(v.tratamientos.por_estado.vencido, 1);
  assert.equal(v.inventario.sensibles, 1);
  assert.equal(v.inventario.con_riesgo_alto, 1);
  assert.deepEqual(activos[0].planes, ['G2-PT2026-010']);
});

test('situación del riesgo en SQL: reemplazado, tratado o vigente; sin consulta el módulo queda desactivado', async () => {
  const sql = situacionSql();
  assert.match(sql, /carried_from_id/);
  assert.match(sql, /'tratado'/);
  assert.equal(createRegistro({}), null);
  const reg = createRegistro({query: async () => ({rows: [fila()]})});
  assert.equal((await reg.listar())[0].codigo, 'G2-R2026-010');
});
