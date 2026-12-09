import {test} from 'node:test';
import assert from 'node:assert/strict';
import {temasDe, mapaNormativo, TEMAS} from '../server/lib/mapa27701.js';
import {CLAUSULAS, CONTROLES} from '../server/lib/catalogo27701.js';

test('una pregunta de gestión de riesgos recibe el núcleo, las relacionadas y los anexos', () => {
  const m = mapaNormativo('¿Cuántas cláusulas corresponden a Gestión de Riesgos?');
  for (const c of ['6.1.1', '6.1.2', '6.1.3', '8.2', '8.3', '3.7', '4.1', '4.2', '9.1', '10.2', 'Anexo A', 'Anexo B', 'A.1.2.6']) assert.match(m, new RegExp(c.replace(/\./g, '\\.')));
  assert.match(m, /no te limites a la cláusula 6/);
  assert.ok(m.length < 2600);
});

test('temas: evaluación de impacto y preguntas sin tema', () => {
  assert.deepEqual(temasDe('¿Cuándo hacer una EIPD?'), ['impacto']);
  assert.deepEqual(temasDe('¿Qué controles aplican al riesgo y a la evaluación de impacto?'), ['riesgos', 'impacto']);
  assert.equal(mapaNormativo('¿Qué es el consentimiento?'), '');
});

test('todas las cláusulas y controles del mapa existen en el catálogo de la norma', () => {
  for (const t of Object.values(TEMAS)) for (const [c] of [...t.nucleo, ...t.relacionadas]) {
    for (const x of c.split(' y ')) {
      if (/^[AB]\./.test(x)) assert.ok(CONTROLES[x.replace(/^B/, 'A')], x);
      else if (x !== '3.7') assert.ok(CLAUSULAS.includes(x), x);
    }
  }
});
