import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createCorreo, validarDestino} from '../server/lib/correo.js';
import {createRiesgosDb} from '../server/lib/riesgosdb.js';

test('destinatario: dominio permitido, sin correos ficticios ni formatos inválidos', () => {
  assert.equal(validarDestino('RiskOwner.Uno@UNSA.edu.pe ', ['unsa.edu.pe']).para, 'riskowner.uno@unsa.edu.pe');
  assert.match(validarDestino('rosa.quispe@example.invalid', ['unsa.edu.pe']).error, /ficticio/);
  assert.match(validarDestino('alguien@gmail.com', ['unsa.edu.pe']).error, /Solo se permite/);
  assert.match(validarDestino('no-es-correo', ['unsa.edu.pe']).error, /no es válido/);
  assert.equal(validarDestino('a@b.unsa.edu.pe', ['unsa.edu.pe']).ok, true);
});

test('sin SMTP configurado no se envía nada; los correos de demostración vienen del entorno', async () => {
  const c = createCorreo({AVISOS_CORREOS_DEMO: 'a@unsa.edu.pe, b@unsa.edu.pe'});
  assert.equal(c.configurado, false);
  assert.deepEqual(c.demo, ['a@unsa.edu.pe', 'b@unsa.edu.pe']);
  await assert.rejects(c.enviar({para: 'a@unsa.edu.pe', asunto: 'x', texto: 'y'}), /no está configurado/);
});

function fakeDb() {
  const aviso = {id: 7, estado: 'pendiente', envio_error: null, asunto: '[Riesgos] Prueba', cuerpo: 'Texto'};
  const query = async (sql, p) => {
    if (/SET envio_error = '__enviando__'/.test(sql)) {
      if (aviso.estado !== 'pendiente' || aviso.envio_error === '__enviando__') return {rows: []};
      aviso.envio_error = '__enviando__'; return {rows: [aviso]};
    }
    if (/SET estado = 'enviado'/.test(sql)) { Object.assign(aviso, {estado: 'enviado', para: p[1], envio_id: p[2], decidido_por: p[3], envio_error: null}); return {rows: [{...aviso}]}; }
    if (/SET envio_error = \$2/.test(sql)) { aviso.envio_error = p[1]; return {rows: []}; }
    return {rows: []};
  };
  return {aviso, db: createRiesgosDb({query})};
}

test('el DPO envía: se manda una sola vez y queda registrado quién y a quién', async () => {
  const enviados = [];
  const correo = createCorreo({SMTP_FROM: 'Bryan <dpo.g2@unsa.edu.pe>', SMTP_REPLY_TO: 'dpo.g2@unsa.edu.pe'}, {transporte: {sendMail: async (m) => { enviados.push(m); return {messageId: '<1@x>', accepted: [m.to]}; }}});
  const {aviso, db} = fakeDb();
  const r = await db.enviarAviso(7, {para: 'riskowner.uno@unsa.edu.pe', por: 'dpo'}, correo);
  assert.equal(r.estado, 'enviado');
  assert.equal(enviados.length, 1);
  assert.equal(enviados[0].from, 'Bryan <dpo.g2@unsa.edu.pe>');
  assert.equal(enviados[0].to, 'riskowner.uno@unsa.edu.pe');
  assert.equal(enviados[0].replyTo, 'dpo.g2@unsa.edu.pe');
  assert.equal(aviso.decidido_por, 'dpo');
  assert.equal(await db.enviarAviso(7, {para: 'riskowner.uno@unsa.edu.pe', por: 'dpo'}, correo), null);   // no hay doble envío
  assert.equal(enviados.length, 1);
});

test('si el servidor de correo falla, el aviso sigue pendiente con el error', async () => {
  const correo = createCorreo({}, {transporte: {sendMail: async () => { throw new Error('Invalid login'); }}});
  const {aviso, db} = fakeDb();
  await assert.rejects(db.enviarAviso(7, {para: 'riskowner.tres@unsa.edu.pe', por: 'dpo'}, correo), /No se pudo enviar: Invalid login/);
  assert.equal(aviso.estado, 'pendiente');
  assert.equal(aviso.envio_error, 'Invalid login');
  await assert.rejects(db.enviarAviso(7, {para: 'x@example.invalid', por: 'dpo'}, correo), /ficticio/);
});

test('el DPO puede editar asunto y mensaje: se envía lo editado y no se aceptan textos vacíos', async () => {
  const enviados = [];
  const correo = createCorreo({}, {transporte: {sendMail: async (m) => { enviados.push(m); return {messageId: '<2@x>'}; }}});
  const {db} = fakeDb();
  await assert.rejects(db.enviarAviso(7, {para: 'riskowner.tres@unsa.edu.pe', por: 'dpo', asunto: '   '}, correo), /asunto no puede quedar vacío/);
  assert.equal(enviados.length, 0);
  await db.enviarAviso(7, {para: 'riskowner.tres@unsa.edu.pe', por: 'dpo', asunto: 'Asunto corregido', cuerpo: 'Mensaje corregido'}, correo);
  assert.equal(enviados[0].subject, 'Asunto corregido');
  assert.equal(enviados[0].text, 'Mensaje corregido');
});
