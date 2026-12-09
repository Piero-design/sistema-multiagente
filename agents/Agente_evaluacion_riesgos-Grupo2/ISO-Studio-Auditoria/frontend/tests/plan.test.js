import {test} from 'node:test';
import assert from 'node:assert/strict';
import {estadoAccion, normalizarAccion, filtrarPlan, resumenPlan, avancePorAnio, reduccionPorArea, controlTexto, planMarkdown, NOTA, createPlan} from '../server/lib/plan.js';

const HOY = '2026-12-09';
const fila = (o = {}) => ({activity_id: '1', plan_code: 'G2-PT2026-001', n_accion: '1', risk_code: 'G2-R2026-001', anio: 2026, proceso: 'Matrícula',
  sede: 'Central', owner: 'Ana Pérez', responsible_area: 'Registro académico', actividad: 'Activar 2FA', tipo: 'M',
  fecha_inicio: '2026-01-10', fecha_limite: '2026-06-30', fecha_cierre: null, avance: 0, reprogramada: false,
  inicial_impacto: 4, inicial_probabilidad: 3, inicial_score: '12.00', inicial_severidad: 'C',
  residual_impacto: 4, residual_probabilidad: 1, residual_score: '4.00', residual_severidad: 'M',
  control_codigo: 'A.8.5', control_nombre: 'Autenticación segura', control_norma: 'ISO27001_2022',
  control_equivalentes: [{code: 'A.3.23', name: 'Autenticación segura', standard: 'ISO27701_2025'}], ley_articulos: ['Art. 9'], ...o});

test('estado: cerrado, reprogramado, vencido, en curso y pendiente', () => {
  assert.equal(estadoAccion({avance: 100, fecha_cierre: '2026-05-01', fecha_limite: '2026-06-30'}, HOY), 'cerrado');
  assert.equal(estadoAccion({avance: 40, reprogramada: true, fecha_limite: '2025-06-30'}, HOY), 'reprogramado');
  assert.equal(estadoAccion({avance: 40, fecha_limite: '2026-11-30'}, HOY), 'vencido');
  assert.equal(estadoAccion({avance: 40, fecha_limite: '2027-01-30'}, HOY), 'en_curso');
  assert.equal(estadoAccion({avance: 0, fecha_limite: '2027-01-30'}, HOY), 'pendiente');
  assert.equal(estadoAccion({avance: 100, fecha_cierre: null, fecha_limite: '2026-01-30'}, HOY), 'vencido');
});

test('normaliza la fila, calcula días de atraso y la equivalencia del control con ISO/IEC 27701', () => {
  const a = normalizarAccion(fila(), HOY);
  assert.equal(a.accion, 'G2-PT2026-001-A1');
  assert.equal(a.estado, 'vencido');
  assert.equal(a.dias_atraso, 162);
  assert.equal(a.inicial.nivel, 12);
  assert.equal(a.control.iso27701.codigo, 'A.3.23');
  assert.match(controlTexto(a.control), /equivale a A\.3\.23/);
  assert.match(controlTexto(normalizarAccion(fila({control_equivalentes: []}), HOY).control), /sin equivalente directo/);
});

test('la reducción promedio cuenta cada riesgo una sola vez', () => {
  const l = [normalizarAccion(fila(), HOY), normalizarAccion(fila({activity_id: '2', n_accion: '2'}), HOY),
    normalizarAccion(fila({activity_id: '3', risk_code: 'G2-R2026-002', plan_code: 'G2-PT2026-002', inicial_score: '8', residual_score: '8',
      avance: 100, fecha_cierre: '2026-03-01'}), HOY)];
  const r = resumenPlan(l);
  assert.equal(r.acciones, 3);
  assert.equal(r.planes, 2);
  assert.equal(r.riesgos, 2);
  assert.equal(r.reduccion_promedio, 33);   // (67 % + 0 %) / 2
  assert.equal(r.por_estado.cerrado, 1);
  assert.equal(avancePorAnio(l)[0].cerradas_pct, 33);
  assert.deepEqual(reduccionPorArea(l)[0], {area: 'Registro académico', riesgos: 2, inicial: 10, residual: 6});
});

test('filtros combinados y búsqueda sin tildes', () => {
  const l = [normalizarAccion(fila(), HOY), normalizarAccion(fila({activity_id: '2', anio: 2025, responsible_area: 'Salud', tipo: 'T'}), HOY)];
  assert.equal(filtrarPlan(l, {anio: 2025}).length, 1);
  assert.equal(filtrarPlan(l, {estado: 'vencido', area: 'Salud'}).length, 1);
  assert.equal(filtrarPlan(l, {tipo: 'M', q: 'matricula'}).length, 1);
  assert.equal(filtrarPlan(l, {q: 'A.3.23'}).length, 2);
  assert.equal(filtrarPlan(l, {owner: 'Nadie'}).length, 0);
});

test('el documento exportado lleva el resumen, cada acción y la nota de datos sintéticos', () => {
  const md = planMarkdown([normalizarAccion(fila(), HOY)], {filtros: '2026'});
  assert.match(md, /1 acción\(es\) de 1 plan\(es\)/);
  assert.match(md, /## G2-PT2026-001-A1 · G2-R2026-001/);
  assert.match(md, /Ley 29733: Art\. 9/);
  assert.ok(md.trim().endsWith(NOTA));
});

test('sin función de consulta el módulo queda desactivado', () => assert.equal(createPlan({}), null));

test('riesgo aceptado: fila «Aceptado» sin acciones, fuera del avance y la reducción', () => {
  const acep = normalizarAccion(fila({activity_id: null, plan_code: null, aceptado: true, tipo: 'A', avance: 0, fecha_limite: null,
    inicial_score: '6', residual_score: '6', risk_code: 'G2-R2026-008', activo_codigo: 'G6-A-NOT-PED',
    observaciones: 'Riesgo aceptado: nivel Medio aceptado con justificación del Risk Owner.'}), HOY);
  assert.equal(acep.estado, 'aceptado');
  assert.equal(acep.accion, 'G2-R2026-008-ACEPTADO');
  assert.equal(acep.tratamiento, null);
  assert.equal(acep.activo, 'G6-A-NOT-PED');
  assert.match(acep.medida, /^Aceptación del riesgo/);
  const r = resumenPlan([normalizarAccion(fila({avance: 50}), HOY), acep]);
  assert.equal(r.acciones, 1);
  assert.equal(r.aceptados, 1);
  assert.equal(r.riesgos, 2);
  assert.equal(r.avance_promedio, 50);
  assert.equal(r.por_estado.aceptado, 1);
  assert.equal(reduccionPorArea([acep]).length, 0);
  assert.equal(filtrarPlan([acep], {q: 'G6-A-NOT-PED'}).length, 1);
  assert.match(planMarkdown([acep]), /1 riesgo\(s\) aceptado\(s\)/);
});
