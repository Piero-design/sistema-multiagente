// Envío de avisos por correo (SMTP). Solo se usa cuando el DPO pulsa «Enviar» en la plataforma: el agente nunca envía
// por su cuenta. Credenciales y destinatarios de demostración vienen del entorno (.env, que no se sube al repositorio).
//   SMTP_HOST, SMTP_PORT (465 = TLS directo), SMTP_USER, SMTP_PASSWORD (contraseña de aplicación), SMTP_FROM
//   SMTP_REPLY_TO: dirección a la que llegan las respuestas (p. ej. el correo institucional si se envía desde otra cuenta)
//   AVISOS_DOMINIOS: dominios a los que se permite enviar (por defecto unsa.edu.pe)
//   AVISOS_CORREOS_DEMO: correos sugeridos para los primeros avisos pendientes (editables antes de enviar)
import nodemailer from 'nodemailer';

const EMAIL = /^[^\s@<>()",;:]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$/;
export const lista = (v) => String(v || '').split(/[,;\s]+/).map((x) => x.trim().toLowerCase()).filter(Boolean);

export function validarDestino(para, dominios) {
  const x = String(para || '').trim().toLowerCase();
  if (!EMAIL.test(x) || x.length > 254) return {ok: false, error: 'El correo del destinatario no es válido.'};
  const dom = x.split('@')[1];
  if (dom.endsWith('.invalid') || dom.endsWith('.example') || dom === 'example.com')
    return {ok: false, error: 'Es un correo ficticio: escribe el correo real del destinatario antes de enviar.'};
  if (dominios.length && !dominios.some((d) => dom === d || dom.endsWith(`.${d}`)))
    return {ok: false, error: `Solo se permite enviar a: ${dominios.join(', ')}.`};
  return {ok: true, para: x};
}

export function createCorreo(env = process.env, {transporte} = {}) {
  const dominios = lista(env.AVISOS_DOMINIOS ?? 'unsa.edu.pe');
  const demo = lista(env.AVISOS_CORREOS_DEMO);
  const remitente = env.SMTP_FROM || env.SMTP_USER || '';
  const responderA = env.SMTP_REPLY_TO || '';
  const configurado = Boolean(transporte || (env.SMTP_HOST && env.SMTP_USER && env.SMTP_PASSWORD));
  let t = transporte || null;
  const tx = () => (t ||= nodemailer.createTransport({
    host: env.SMTP_HOST, port: Number(env.SMTP_PORT || 465), secure: Number(env.SMTP_PORT || 465) === 465,
    auth: {user: env.SMTP_USER, pass: env.SMTP_PASSWORD}, connectionTimeout: 15000, greetingTimeout: 15000, socketTimeout: 30000,
  }));
  async function enviar({para, asunto, texto}) {
    if (!configurado) throw new Error('El envío de correo no está configurado (faltan SMTP_HOST, SMTP_USER o SMTP_PASSWORD en .env).');
    const v = validarDestino(para, dominios);
    if (!v.ok) throw new Error(v.error);
    const info = await tx().sendMail({from: remitente, to: v.para, subject: asunto, text: texto, ...(responderA ? {replyTo: responderA} : {})});
    return {id: info.messageId || null, aceptados: info.accepted || []};
  }
  return {configurado, remitente, responderA, dominios, demo, enviar, validar: (p) => validarDestino(p, dominios)};
}
