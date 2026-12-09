import {test} from 'node:test';
import assert from 'node:assert/strict';
import ExcelJS from 'exceljs';
import {normalizarActivo, filtrarInventario, resumenInventario, inventarioMarkdown, inventarioXlsx, COLUMNAS, NOTA, createInventario} from '../server/lib/inventario.js';

const fila = (o = {}) => ({codigo: 'G6-A-MED-CEN', origen: 'G6', nombre: 'Centro Médico · Central', area: 'Salud', sede: 'Central',
  finalidad: 'Atender consultas de salud', categorias: ['Identificación', 'Salud'], owner: 'Daniela Cuadros Vera', cargo: 'Jefe(a) de Salud',
  correo: 'salud@example.invalid', datos: ['DNI', 'Historia clínica'], datos_sensibles: ['Historia clínica'], titulares: ['Estudiantes', 'Docentes'],
  base_legal: 'Atención de salud', base_legal_detalle: 'Atención médica (Ley 29733, art. 14).', plazo_conservacion: '15 años',
  terceros: ['Laboratorio clínico externo'], transferencia_internacional: false, pais_destino: null, actualizado: '2026-05-08',
  riesgos: [{codigo: 'G2-R2024-003', anio: 2024, nivel: '16.00', severidad: 'C', estado: 'reemplazado'},
    {codigo: 'G2-R2024-007', anio: 2024, nivel: '12.00', severidad: 'C', estado: 'tratado'},
    {codigo: 'G2-R2025-010', anio: 2025, nivel: '9.00', severidad: 'H', estado: 'vigente'}], ...o});

test('nivel máximo solo entre riesgos vigentes; tipo de dato según datos sensibles', () => {
  const a = normalizarActivo(fila());
  assert.equal(a.tipo_dato, 'sensible');
  assert.equal(a.nivel_max, 9);
  assert.equal(a.severidad_max, 'H');
  assert.deepEqual(a.riesgos.map((x) => x.vigente), [false, false, true]);
  const t = normalizarActivo(fila({riesgos: [{codigo: 'G2-R2024-007', anio: 2024, nivel: 12, estado: 'tratado'}]}));
  assert.equal(t.nivel_max, null);
  assert.match(inventarioMarkdown([t]), /Sin riesgos vigentes/);
  const b = normalizarActivo(fila({datos_sensibles: [], riesgos: null}));
  assert.equal(b.tipo_dato, 'comun');
  assert.equal(b.nivel_max, null);
  assert.equal(b.severidad_max, null);
});

test('activo sin ficha de privacidad ni responsable', () => {
  const a = normalizarActivo(fila({base_legal: null, datos: null, datos_sensibles: null, titulares: null, terceros: null, owner: null}));
  assert.equal(a.ficha, false);
  assert.equal(a.tipo_dato, null);
  assert.deepEqual(a.datos, []);
  assert.equal(a.owner, null);
});

const activos = [
  normalizarActivo(fila()),
  normalizarActivo(fila({codigo: 'G6-A-MAT-CEN', nombre: 'Matrícula · Central', area: 'Registro académico', datos_sensibles: [],
    base_legal: 'Funciones de entidad pública', titulares: ['Estudiantes'], terceros: [], riesgos: []})),
  normalizarActivo(fila({codigo: 'G2-A-COR', origen: 'G2', nombre: 'Correo institucional', area: 'Tecnologías de la información', owner: null,
    datos_sensibles: [], base_legal: 'Funciones de entidad pública', titulares: ['Estudiantes', 'Personal administrativo'], terceros: ['Proveedor de correo'],
    transferencia_internacional: true, pais_destino: 'Estados Unidos', riesgos: []})),
];

test('filtros por área, tipo de dato, titular, base legal y texto', () => {
  assert.equal(filtrarInventario(activos, {area: 'Salud'}).length, 1);
  assert.equal(filtrarInventario(activos, {tipo: 'comun'}).length, 2);
  assert.equal(filtrarInventario(activos, {titular: 'Personal administrativo'})[0].codigo, 'G2-A-COR');
  assert.equal(filtrarInventario(activos, {base: 'Funciones de entidad pública'}).length, 2);
  assert.equal(filtrarInventario(activos, {q: 'g2-r2025-010'})[0].codigo, 'G6-A-MED-CEN');
  assert.equal(filtrarInventario(activos, {q: 'medico'}).length, 1);
});

test('indicadores del inventario', () => {
  const r = resumenInventario(activos);
  assert.equal(r.total, 3);
  assert.equal(r.sensibles, 1);
  assert.equal(r.terceros_o_transferencia, 2);
  assert.equal(r.transferencia_internacional, 1);
  assert.equal(r.sin_responsable, 1);
  assert.deepEqual(r.por_nivel.find((x) => x.clave === null), {clave: null, n: 2});
});

test('exportación: markdown sin flechas y Excel con las 14 columnas pedidas más los tratamientos', async () => {
  const md = inventarioMarkdown(activos, {filtros: 'Salud'});
  assert.match(md, /G6-A-MED-CEN/);
  assert.match(md, /propuesto por G2/);
  assert.ok(md.trim().endsWith(NOTA));
  assert.doesNotMatch(md, /→/);
  assert.equal(COLUMNAS.length, 15);
  assert.equal(COLUMNAS.at(-1)[0], 'Tratamientos (Plan)');
  const wb = new ExcelJS.Workbook();
  await wb.xlsx.load(await inventarioXlsx(activos));
  const ws = wb.getWorksheet('Inventario');
  assert.equal(ws.getRow(3).getCell(1).value, 'ID');
  assert.equal(ws.getRow(4).getCell(1).value, 'G6-A-MED-CEN');
  assert.equal(ws.rowCount, 6);
});

test('createInventario lee la base y normaliza; sin conexión devuelve null', async () => {
  assert.equal(createInventario({}), null);
  let sql = '';
  const inv = createInventario({query: async (q) => { sql = q; return {rows: [fila()]}; }});
  const [a] = await inv.listar();
  assert.equal(a.codigo, 'G6-A-MED-CEN');
  assert.match(sql, /riesgos_g2\.activo_privacidad/);
  assert.match(sql, /carried_from_id/);
  assert.match(sql, /'tratado'/);
});
