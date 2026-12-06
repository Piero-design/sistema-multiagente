// Pruebas del conector SQL del histórico contra una base con el seed database/seeds/g8_incidentes.sql cargado.
// Se omiten solas si no hay base configurada.
//   G8_DB_HOST=localhost G8_DB_PORT=5432 G8_DB_USER=agente_g8 G8_DB_PASSWORD=... node --test pruebas/
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const os = require('os');
const path = require('path');

process.env.IB_DATA = fs.mkdtempSync(path.join(os.tmpdir(), 'g8-ib-'));
const h = require('../web/autonomia/historico');
const hay = h.configurada();
const opts = { skip: hay ? false : 'sin G8_DB_HOST / G8_DATABASE_URL' };

const porAnio = filas => Object.fromEntries(filas.map(f => [f.anio, f]));

test('rechaza métricas, sedes y fechas inválidas sin tocar la base', async () => {
  assert.match((await h.consultarHistorico({ metrica: 'drop' })).error, /desconocida/);
  if (!hay) return;
  assert.match((await h.consultarHistorico({ metrica: 'detalle', sede: 'Cusco' })).error, /Sede desconocida/);
  assert.match((await h.consultarHistorico({ metrica: 'detalle', desde: "2024-01-01'; DROP TABLE x;--" })).error, /AAAA-MM-DD/);
});

test('tendencia anual: 14, 17 y 19 casos y más brechas cada año', opts, async () => {
  const r = await h.consultarHistorico({ metrica: 'tendencia_anual' });
  const tot = {}, brechas = {};
  for (const f of r.resultado) { tot[f.anio] = (tot[f.anio] || 0) + f.total; if (f.clase === 'brecha') brechas[f.anio] = f.total; }
  assert.deepEqual(tot, { 2024: 14, 2025: 17, 2026: 19 });
  assert.ok(brechas[2024] < brechas[2025] && brechas[2025] < brechas[2026]);
});

test('plazo de 48 h: la tasa dentro de plazo mejora cada año', opts, async () => {
  const r = porAnio((await h.consultarHistorico({ metrica: 'plazo_48h' })).resultado);
  assert.equal(r[2024].fuera_48h, 2);
  assert.ok(r[2024].pct_dentro_48h < r[2025].pct_dentro_48h && r[2025].pct_dentro_48h <= r[2026].pct_dentro_48h);
});

test('los filtros combinan sede y año', opts, async () => {
  const r = await h.consultarHistorico({ metrica: 'detalle', sede: 'Filial Camaná', desde: '2025-01-01', hasta: '2025-12-31' });
  assert.ok(r.filas > 0);
  assert.ok(r.resultado.every(f => f.sede.includes('Camaná') && f.fecha.startsWith('2025')));
});

test('situación de responsables: hay sin avance, a medias y al día', opts, async () => {
  const r = await h.consultarHistorico({ metrica: 'cumplimiento_responsables' });
  const sit = new Set(r.resultado.map(f => f.situacion));
  assert.deepEqual([...sit].sort(), ['a_medias', 'al_dia', 'sin_avance']);
});

test('las alertas son borradores diferenciados y no se envía nada', opts, async () => {
  const r = await h.prepararAlertas({ dias: 7 });
  assert.equal(r.ok, true);
  assert.match(r.nota, /no se envió/);
  const situaciones = new Set(r.detalle.map(d => d.situacion));
  assert.ok(situaciones.has('sin_avance') && situaciones.has('a_medias') && situaciones.has('al_dia'));
  const urgente = r.detalle.find(d => d.situacion === 'sin_avance');
  assert.match(urgente.asunto, /URGENTE/);
  const archivo = path.join(__dirname, '..', 'salidas', 'alertas', urgente.id + '.json');
  const borrador = JSON.parse(fs.readFileSync(archivo, 'utf8'));
  assert.equal(borrador.estado, 'pendiente de aprobación');
  fs.rmSync(path.dirname(archivo), { recursive: true, force: true });
});

test.after(() => h.cerrar());
