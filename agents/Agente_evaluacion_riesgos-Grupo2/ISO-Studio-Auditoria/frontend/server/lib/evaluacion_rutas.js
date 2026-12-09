// Rutas de la evaluación documental (Dashboard y Matriz de riesgos de la plataforma).
// Iniciar o eliminar una evaluación solo lo pide la plataforma, que autentica a la persona (token puente).
import crypto from 'node:crypto';
import multer from 'multer';
import {AREAS, MAX_DOCUMENTOS} from './evaluacion.js';
import {filtrar, matrizXlsx, matrizPdf, SEVERIDAD} from './matriz_export.js';

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/;

export function montarEvaluacion(app, {evaluaciones, extractDocument, bridgeOk, maxBytes}) {
  const subir = multer({storage: multer.memoryStorage(), limits: {fileSize: maxBytes, files: MAX_DOCUMENTOS, fields: 6}}).array('documentos', MAX_DOCUMENTOS);
  const falta = res => { if (evaluaciones) return false; res.status(503).json({error: 'La evaluación documental no está configurada (PG_HOST).'}); return true; };
  const fallo = (res, e) => { console.error('[evaluacion]', e?.message || e); res.status(e?.status || 502).json({error: e?.status ? e.message : 'No se pudo completar la operación.'}); };

  app.post('/api/riesgos/evaluaciones', (req, res, next) => {
    if (falta(res)) return;
    if (!bridgeOk(req)) return res.status(403).json({error: 'Solo la plataforma puede iniciar evaluaciones.'});
    subir(req, res, err => (err ? next(err) : next()));
  }, async (req, res) => {
    const titulo = String(req.body?.titulo || '').trim().slice(0, 120);
    const fecha = String(req.body?.fecha || '');
    // Quién la ejecuta lo indica la plataforma (persona autenticada), nunca un campo del formulario.
    const por = String(req.get('x-g2-usuario') || '').trim().slice(0, 150);
    const files = req.files || [];
    if (!titulo) return res.status(400).json({error: 'Indica un título para la evaluación.'});
    if (!/^\d{4}-\d{2}-\d{2}$/.test(fecha) || Number.isNaN(Date.parse(fecha))) return res.status(400).json({error: 'Fecha de evaluación inválida.'});
    if (!por) return res.status(400).json({error: 'Falta quién ejecuta la evaluación.'});
    if (!files.length) return res.status(400).json({error: 'Adjunta al menos un documento.'});
    const documentos = [];
    for (const f of files) {
      try {
        const ext = await extractDocument(f);
        documentos.push({name: ext.name || f.originalname, sections: ext.sections, sha256: crypto.createHash('sha256').update(f.buffer).digest('hex')});
      } catch (e) {
        return res.status(422).json({error: `${f.originalname}: ${e.message}`});
      }
    }
    try { res.status(202).json(await evaluaciones.iniciar({titulo, fechaEvaluacion: fecha, creadoPor: por, documentos})); }
    catch (e) { fallo(res, e); }
  });

  app.get('/api/riesgos/evaluaciones', async (_req, res) => {
    if (falta(res)) return;
    try { res.json({evaluaciones: await evaluaciones.listar(), enCurso: evaluaciones.ocupado(), areas: AREAS}); } catch (e) { fallo(res, e); }
  });

  app.get('/api/riesgos/evaluaciones/:id', async (req, res) => {
    if (falta(res)) return;
    if (!UUID.test(req.params.id)) return res.status(404).json({error: 'Evaluación no encontrada.'});
    try { const d = await evaluaciones.detalle(req.params.id); return d ? res.json(d) : res.status(404).json({error: 'Evaluación no encontrada.'}); }
    catch (e) { fallo(res, e); }
  });

  app.delete('/api/riesgos/evaluaciones/:id', async (req, res) => {
    if (falta(res)) return;
    if (!bridgeOk(req)) return res.status(403).json({error: 'Solo la plataforma puede eliminar evaluaciones.'});
    if (!UUID.test(req.params.id)) return res.status(404).json({error: 'Evaluación no encontrada.'});
    try { return (await evaluaciones.eliminar(req.params.id)) ? res.json({eliminada: true}) : res.status(404).json({error: 'Evaluación no encontrada.'}); }
    catch (e) { fallo(res, e); }
  });

  const leerFiltros = q => ({
    evaluacion: UUID.test(String(q.evaluacion || '')) ? q.evaluacion : undefined,
    area: AREAS.includes(q.area) ? q.area : undefined,
    severidad: SEVERIDAD[q.severidad] ? q.severidad : undefined,
    q: String(q.q || '').slice(0, 120),
  });

  app.get('/api/riesgos/hallazgos', async (req, res) => {
    if (falta(res)) return;
    try { res.json({hallazgos: await evaluaciones.hallazgos(leerFiltros(req.query))}); } catch (e) { fallo(res, e); }
  });

  app.get('/api/riesgos/hallazgos/exportar/:fmt', async (req, res) => {
    if (falta(res)) return;
    const fmt = req.params.fmt;
    if (!['xlsx', 'pdf'].includes(fmt)) return res.status(404).json({error: 'Formato no disponible.'});
    try {
      const f = leerFiltros(req.query);
      const lista = filtrar(await evaluaciones.hallazgos(f), f);
      const titulo = 'Matriz de riesgos · UNSA (ISO/IEC 27701:2025)';
      const filtros = [f.area, f.severidad && SEVERIDAD[f.severidad], f.q && `«${f.q}»`].filter(Boolean).join(', ');
      const buf = fmt === 'xlsx' ? await matrizXlsx(lista, {titulo}) : await matrizPdf(lista, {titulo, filtros});
      const fecha = new Date().toISOString().slice(0, 10);
      res.setHeader('Content-Type', fmt === 'xlsx' ? 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' : 'application/pdf');
      res.setHeader('Content-Disposition', `attachment; filename="matriz_riesgos_${fecha}.${fmt}"`);
      res.send(buf);
    } catch (e) { fallo(res, e); }
  });
}
