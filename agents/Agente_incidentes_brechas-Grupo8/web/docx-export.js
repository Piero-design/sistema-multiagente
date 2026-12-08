// Exporta salidas/<ID>/NN-*.md a .docx usando como base la plantilla en blanco del ingeniero
// (config/plantillas/Plantilla_en_blanco.docx). La plantilla se copia tal cual: se conservan encabezado, pie,
// estilos, numeración de títulos y carátula; solo se rellenan los campos y se sustituye el cuerpo.
// Dependencia: jszip (JavaScript puro, sin binarios nativos). Uso por línea de comandos:
//   node web/docx-export.js salidas/INC-XXXX [--fecha AAAA-MM-DD] [--out carpeta] [--md]
//   (--md deja también el .md con la estructura nueva cuando el original no la tenía)
const fs = require('fs');
const path = require('path');
const JSZip = require('jszip');

const ROOT = path.resolve(__dirname, '..');
const PLANTILLA = process.env.PLANTILLA_DOCX || path.join(ROOT, 'config', 'plantillas', 'Plantilla_en_blanco.docx');
const CODIGOS = path.join(ROOT, 'knowledge', 'codigos-documentos.md');
const ANCHO = 9072; // twips útiles de la página A4 de la plantilla (márgenes de 2,5 cm)

// ---------- utilidades ----------
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const hoy = () => { const d = new Date(), p = n => String(n).padStart(2, '0'); return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`; };
function masUnAnio(f) { const m = /^(\d{4})(-\d{2}-\d{2})$/.exec(f); return m ? (+m[1] + 1) + m[2] : f; }
const quitaNumero = t => t.replace(/^\s*(?:\d+(?:\.\d+)*\.?|[A-Z]\.)\s+/, '').trim();

// ---------- códigos (única fuente: knowledge/codigos-documentos.md) ----------
function leerCodigos() {
  const out = {};
  if (!fs.existsSync(CODIGOS)) return out;
  for (const l of fs.readFileSync(CODIGOS, 'utf8').split('\n')) {
    if (!/^\|\s*\d\d-[\w-]+\.md\s*\|/.test(l)) continue;
    const c = l.split('|').slice(1, -1).map(x => x.trim());
    out[c[0]] = { codigo: c[1], titulo: c[2], plantilla: c[3].replace(/`/g, ''), aprobador: c[4] };
  }
  return out;
}

// ---------- Markdown -> bloques ----------
function celdas(l) { return l.trim().replace(/^\|/, '').replace(/\|$/, '').split(/(?<!\\)\|/).map(c => c.trim().replace(/\\\|/g, '|')); }
function parseMd(texto) {
  const lines = texto.replace(/^﻿/, '').replace(/\r\n/g, '\n').split('\n');
  const bl = []; let i = 0;
  const esTabla = k => /^\s*\|.*\|\s*$/.test(lines[k] || '');
  while (i < lines.length) {
    const l = lines[i];
    if (!l.trim()) { i++; continue; }
    let m;
    if ((m = l.match(/^(#{1,6})\s+(.*)$/))) { bl.push({ t: 'h', n: m[1].length, text: m[2].trim() }); i++; continue; }
    if (/^\s*(-{3,}|\*{3,}|_{3,})\s*$/.test(l)) { i++; continue; }
    if (esTabla(i)) {
      const rows = [];
      while (esTabla(i)) { if (!/^\s*\|[\s:|-]+\|\s*$/.test(lines[i])) rows.push(celdas(lines[i])); i++; }
      bl.push({ t: 'table', rows }); continue;
    }
    if (/^```/.test(l)) { const c = []; i++; while (i < lines.length && !/^```/.test(lines[i])) c.push(lines[i++]); i++; bl.push({ t: 'p', text: c.join('\n') }); continue; }
    if (/^\s*>/.test(l)) { const c = []; while (i < lines.length && /^\s*>/.test(lines[i])) c.push(lines[i++].replace(/^\s*>\s?/, '')); bl.push({ t: 'quote', text: c.join('\n') }); continue; }
    if ((m = l.match(/^(\s*)([-*+]|\d+[.)])\s+(.*)$/))) {
      const items = [];
      while (i < lines.length && (m = lines[i].match(/^(\s*)([-*+]|\d+[.)])\s+(.*)$/))) {
        let tx = m[3]; const ord = /\d/.test(m[2]);
        tx = tx.replace(/^\[ \]\s*/, '☐ ').replace(/^\[[xX]\]\s*/, '☒ ');
        items.push({ lvl: Math.min(2, Math.floor(m[1].replace(/\t/g, '  ').length / 2)), ord, n: ord ? parseInt(m[2], 10) : 0, text: tx }); i++;
      }
      bl.push({ t: 'list', items }); continue;
    }
    const c = [];
    while (i < lines.length && lines[i].trim() && !/^(#{1,6}\s|\s*>|```)/.test(lines[i]) && !esTabla(i) && !/^\s*([-*+]|\d+[.)])\s+/.test(lines[i]) && !/^\s*(-{3,}|\*{3,})\s*$/.test(lines[i])) c.push(lines[i++]);
    if (!c.length) { c.push(lines[i++]); }
    bl.push({ t: 'p', text: c.join('\n') });
  }
  return bl;
}

// ---------- inline -> runs ----------
function runs(texto, base = {}) {
  texto = String(texto).replace(/<br\s*\/?>/gi, '\n').replace(/\[ \]/g, '☐').replace(/\[[xX]\]/g, '☒');
  const out = [];
  const re = /(\*\*[^*]+?\*\*|\*[^*\s][^*]*?\*|`[^`]+`|\[[^\]]+\]\([^)]*\))/g;
  let last = 0, m;
  const push = (s, o) => { if (s !== '') out.push(run(s, { ...base, ...o })); };
  while ((m = re.exec(texto))) {
    push(texto.slice(last, m.index), {});
    const t = m[0];
    if (t.startsWith('**')) push(t.slice(2, -2), { b: true });
    else if (t.startsWith('`')) push(t.slice(1, -1), {});
    else if (t.startsWith('[')) push(t.slice(1, t.indexOf(']')), {});
    else push(t.slice(1, -1), { i: true });
    last = m.index + t.length;
  }
  push(texto.slice(last), {});
  return out.join('');
}
function run(s, o = {}) {
  const pr = (o.b ? '<w:b/>' : '') + (o.i ? '<w:i/>' : '');
  const partes = String(s).split('\n').map(x => `<w:t xml:space="preserve">${esc(x)}</w:t>`).join('<w:br/>');
  return `<w:r>${pr ? `<w:rPr>${pr}</w:rPr>` : ''}${partes}</w:r>`;
}
const para = (inner, ppr = '') => `<w:p>${ppr ? `<w:pPr>${ppr}</w:pPr>` : ''}${inner}</w:p>`;

// ---------- bloques -> WordprocessingML ----------
function tablaXml(rows) {
  const n = Math.max(...rows.map(r => r.length));
  const peso = Array.from({ length: n }, (_, c) => Math.min(38, Math.max(7, ...rows.map(r => String(r[c] || '').replace(/[*`]/g, '').length))));
  const tot = peso.reduce((a, b) => a + b, 0);
  const w = peso.map(p => Math.max(700, Math.round(ANCHO * p / tot)));
  w[w.length - 1] += ANCHO - w.reduce((a, b) => a + b, 0);
  const b = ['top', 'left', 'bottom', 'right', 'insideH', 'insideV'].map(k => `<w:${k} w:val="single" w:sz="4" w:space="0" w:color="000000"/>`).join('');
  let x = `<w:tbl><w:tblPr><w:tblW w:w="${ANCHO}" w:type="dxa"/><w:tblBorders>${b}</w:tblBorders><w:tblLayout w:type="fixed"/><w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr><w:tblGrid>${w.map(v => `<w:gridCol w:w="${v}"/>`).join('')}</w:tblGrid>`;
  rows.forEach((r, ri) => {
    x += `<w:tr><w:trPr><w:cantSplit/>${ri === 0 ? '<w:tblHeader/>' : ''}</w:trPr>`;
    for (let c = 0; c < n; c++) {
      const sh = ri === 0 ? '<w:shd w:val="clear" w:color="auto" w:fill="D9D9D9"/>' : '';
      x += `<w:tc><w:tcPr><w:tcW w:w="${w[c]}" w:type="dxa"/>${sh}</w:tcPr>${para(runs(r[c] || '', ri === 0 ? { b: true } : {}), '<w:spacing w:before="40" w:after="40" w:line="240" w:lineRule="auto"/>')}</w:tc>`;
    }
    x += '</w:tr>';
  });
  return x + '</w:tbl>' + para('', '<w:spacing w:after="120"/>');
}

function cuerpoXml(blocks) {
  let x = '', primerH1 = true;
  for (const b of blocks) {
    if (b.t === 'h') {
      const tx = quitaNumero(b.text);
      if (b.n <= 4) {
        const st = ['Ttulo1', 'Ttulo2', 'Ttulo3'][Math.max(0, b.n - 2)];
        const br = st === 'Ttulo1' && primerH1 ? '<w:r><w:br w:type="page"/></w:r>' : '';
        if (st === 'Ttulo1') primerH1 = false;
        x += para(br + run(tx), `<w:pStyle w:val="${st}"/>`);
      } else x += para(runs(tx, { b: true }), '<w:keepNext/>');
    } else if (b.t === 'p') x += para(runs(b.text));
    else if (b.t === 'quote') x += para(runs(b.text, { i: true }), '<w:ind w:left="360"/>');
    else if (b.t === 'table') x += tablaXml(b.rows);
    else if (b.t === 'list') {
      for (const it of b.items) {
        const marca = /^[☐☒]/.test(it.text) ? '' : it.ord ? `${it.n}.` : '•';
        const ind = 720 + 360 * it.lvl;
        x += para((marca ? run(marca) + '<w:r><w:tab/></w:r>' : '') + runs(it.text), `<w:pStyle w:val="Prrafodelista"/><w:ind w:left="${ind}" w:hanging="360"/>`);
      }
    }
  }
  return x;
}

function tocXml(heads) {
  const c = [0, 0, 0]; let x = '', primero = true;
  const tabs = '<w:tabs><w:tab w:val="left" w:pos="660"/><w:tab w:val="right" w:leader="dot" w:pos="9062"/></w:tabs>';
  const fld = t => `<w:r><w:fldChar w:fldCharType="${t}"/></w:r>`;
  heads.forEach(h => {
    const l = h.nivel; c[l]++; for (let k = l + 1; k < 3; k++) c[k] = 0;
    const num = c.slice(0, l + 1).join('.') + (l === 0 ? '.' : '');
    const ini = primero ? fld('begin') + '<w:r><w:instrText xml:space="preserve"> TOC \\o "1-3" \\h \\z \\u </w:instrText></w:r>' + fld('separate') : '';
    primero = false;
    x += para(ini + run(num) + '<w:r><w:tab/></w:r>' + run(h.texto), `<w:pStyle w:val="TDC${l + 1}"/>${tabs}`);
  });
  return x + para(fld('end'));
}

// ---------- estructura ----------
function esEstructurado(blocks) {
  const t = blocks.find(b => b.t === 'table');
  return !!t && /^campo$/i.test(t.rows[0][0]) && t.rows.some(r => /^c[oó]digo$/i.test(r[0])) &&
    blocks.some(b => b.t === 'h' && /^historial de modificaciones/i.test(b.text));
}

function adivinaOrganizacion(textos) {
  const pats = [/\|\s*Organizaci[oó]n\s*\|\s*([^|\n]+?)\s*\|/i, /\*\*Organizaci[oó]n[^:*\n]*:\*\*\s*([^\n|]+)/i, /\|\s*Entidad\s*\|\s*([^|\n]+?)\s*\|/i];
  for (const p of pats) for (const t of textos) { const m = p.exec(t); if (m && !/\{\{|NO INDICADO/i.test(m[1]) && m[1].trim()) return m[1].trim().replace(/\*+/g, ''); }
  return 'NO INDICADO';
}
function adivinaOdp(textos) {
  for (const t of textos) { const m = /((?:Dra?\.|Mg\.|Ing\.|Lic\.|Abog\.)\s+[^—|,\n]+?)\s+—\s+\S*odp/i.exec(t); if (m) return m[1].trim(); }
  return 'NO INDICADO';
}

function sustituir(texto, ctx) {
  return texto
    .replace(/\{\{AAAA-MM-DD \+ 1 año\}\}/g, masUnAnio(ctx.fecha))
    .replace(/\{\{AAAA-MM-DD\}\}/g, ctx.fecha)
    .replace(/\{\{ID\}\}/g, ctx.id)
    .replace(/\{\{organizacion\}\}/g, ctx.organizacion)
    .replace(/\{\{nombre y apellido[^}]*\}\}|\{\{nombre según[^}]*\}\}/g, ctx.odp)
    .replace(/\{\{[^}]*NO INDICADO[^}]*\}\}/g, 'NO INDICADO');
}

// Documento sin la estructura del ingeniero (expedientes anteriores): se toma la plantilla del skill como
// marco (secciones 1, 2, 4 y 5, carátula e historial) y el contenido original pasa íntegro a la sección 3.
function envolver(md, info, ctx) {
  const pl = path.join(ROOT, info.plantilla);
  if (!fs.existsSync(pl)) throw new Error('No existe la plantilla ' + info.plantilla);
  const marco = parseMd(sustituir(fs.readFileSync(pl, 'utf8'), ctx));
  const i3 = marco.findIndex(b => b.t === 'h' && b.n === 2 && /^3\./.test(b.text));
  const i4 = marco.findIndex(b => b.t === 'h' && b.n === 2 && /^4\./.test(b.text));
  if (i3 < 0 || i4 < 0) throw new Error('La plantilla ' + info.plantilla + ' no tiene las secciones 3 y 4');
  let viejo = parseMd(md), t1 = false;
  viejo = viejo.filter(b => { if (b.t === 'h' && b.n === 1 && !t1) { t1 = true; return false; } return true; })
    .map(b => (b.t === 'h' ? { ...b, n: Math.min(6, b.n + 1) } : b));
  return [...marco.slice(0, i3 + 1), ...viejo, ...marco.slice(i4)];
}

// Misma idea que envolver(), pero devuelve Markdown (para dejar el .md de un expediente anterior con la estructura nueva).
function envolverMd(md, info, ctx) {
  const pl = path.join(ROOT, info.plantilla);
  const marco = sustituir(fs.readFileSync(pl, 'utf8'), ctx).replace(/^﻿/, '').split('\n');
  const i3 = marco.findIndex(l => /^## 3\./.test(l)), i4 = marco.findIndex(l => /^## 4\./.test(l));
  if (i3 < 0 || i4 < 0) throw new Error('La plantilla ' + info.plantilla + ' no tiene las secciones 3 y 4');
  let titulo = false, fence = false;
  const viejo = md.replace(/^﻿/, '').replace(/\r\n/g, '\n').split('\n').filter(l => {
    if (/^```/.test(l)) fence = !fence;
    if (!fence && !titulo && /^# /.test(l)) { titulo = true; return false; }
    return true;
  }).map(l => (/^#{1,5} /.test(l) ? '#' + l : l));
  return [...marco.slice(0, i3 + 1), ...viejo, '', ...marco.slice(i4)].join('\n');
}

function ctxDe({ archivo, id, organizacion, fecha, odp }, textos) {
  return { id, fecha, organizacion: organizacion || adivinaOrganizacion(textos), odp: odp || adivinaOdp(textos), archivo };
}

// ---------- plantilla ----------
const cache = {};
async function cargaPlantilla(p = PLANTILLA) {
  if (!cache[p]) cache[p] = fs.readFileSync(p);
  return JSZip.loadAsync(cache[p]);
}
const ELEM = /<w:tbl[ >][\s\S]*?<\/w:tbl>|<w:p[ >][\s\S]*?<\/w:p>|<w:sectPr[\s\S]*?<\/w:sectPr>/g;
const textoDe = x => (x.match(/<w:t[ >][^<]*<\/w:t>|<w:t>[^<]*<\/w:t>/g) || []).map(t => t.replace(/<[^>]+>/g, '')).join('');
const reemplazaTexto = (xml, de, a) => xml.split(de).join(esc(a));

function rellenaCeldas(trXml, valores, desde = 0) {
  let i = 0;
  return trXml.replace(/<\/w:p>/g, m => { const k = i++ - desde; return k >= 0 && valores[k] != null ? run(valores[k]) + m : m; });
}

async function mdADocx(md, opts) {
  const { archivo = '' } = opts;
  const codigos = leerCodigos();
  const info = codigos[archivo];
  const id = opts.id || 'SIN-ID';
  const fecha = opts.fecha || hoy();
  let blocks = parseMd(md);
  const textos = [md, ...(opts.textosContexto || [])];
  const ctx = ctxDe({ archivo, id, organizacion: opts.organizacion, fecha, odp: opts.odp }, textos);
  if (esEstructurado(blocks)) blocks = parseMd(sustituir(md, ctx));
  else {
    if (!info) throw new Error(`«${archivo}» no figura en knowledge/codigos-documentos.md`);
    blocks = envolver(md, info, ctx);
  }

  // metadatos, historial y cuerpo
  const h1 = blocks.find(b => b.t === 'h' && b.n === 1);
  const metaT = blocks.find(b => b.t === 'table');
  const meta = Object.fromEntries(metaT.rows.slice(1).map(r => [r[0].toLowerCase().replace(/[:]/g, '').trim(), r[1] || '']));
  const iHist = blocks.findIndex(b => b.t === 'h' && /^historial de modificaciones/i.test(b.text));
  const histT = blocks.slice(iHist + 1).find(b => b.t === 'table');
  const hist = histT ? histT.rows.slice(1).filter(r => r.some(c => c)) : [];
  const iCuerpo = blocks.findIndex((b, k) => k > iHist && b.t === 'h' && b.n === 2 && !/^historial/i.test(b.text));
  const cuerpo = blocks.slice(iCuerpo);
  const titulo = h1 ? h1.text : (info ? info.titulo + ' — ' + id : id);
  const org = meta['organización'] || meta['organizacion'] || ctx.organizacion;
  const conf = meta['nivel de confidencialidad'] || 'Confidencial [VERIFICAR]';
  const version = meta['versión'] || meta['version'] || '0.1 (borrador)';
  const fechaV = meta['fecha de la versión'] || fecha;
  const [tTit, ...tRes] = titulo.split(' — ');
  const tituloCaratula = [tTit.toUpperCase(), ...tRes].join(' — ');

  const zip = await cargaPlantilla();
  let doc = await zip.file('word/document.xml').async('string');
  doc = doc.replace(/<w:commentRangeStart[^>]*\/>|<w:commentRangeEnd[^>]*\/>/g, '')
    .replace(/<w:r>\s*<w:rPr>\s*<w:rStyle w:val="Refdecomentario"\s*\/>\s*<\/w:rPr>\s*<w:commentReference[^>]*\/>\s*<\/w:r>/g, '');
  const ini = doc.indexOf('<w:body>') + 8;
  const fin = doc.indexOf('</w:body>');
  const items = doc.slice(ini, fin).match(ELEM) || [];
  const idx = f => items.findIndex(f);
  const iObj = idx(x => /Ttulo1/.test(x) && /Objetivo, alcance/.test(textoDe(x)));
  const iTocT = idx(x => textoDe(x).trim() === 'Tabla de contenido');
  const tablas = items.map((x, k) => (x.startsWith('<w:tbl') ? k : -1)).filter(k => k >= 0);
  if (iObj < 0 || iTocT < 0 || tablas.length < 2) throw new Error('La plantilla del ingeniero no tiene la estructura esperada');
  const sect = items[items.length - 1];

  const covers = { 'logo de la organización': '[VERIFICAR] logo de la organización' };
  const nuevos = items.slice(0, iObj).map((x, k) => {
    const t = textoDe(x);
    if (k === tablas[0]) {
      const rows = x.match(/<w:tr[ >][\s\S]*?<\/w:tr>/g);
      const vals = [meta['código'] || meta['codigo'] || '', version, fechaV, meta['creado por'] || 'Agente de incidentes (borrador)', meta['aprobado por'] || 'Pendiente', conf];
      let r = 0; return x.replace(/<w:tr[ >][\s\S]*?<\/w:tr>/g, tr => rellenaCeldas(tr, [null, vals[r++]]));
    }
    if (k === tablas[1]) {
      const rows = x.match(/<w:tr[ >][\s\S]*?<\/w:tr>/g);
      const filas = (hist.length ? hist : [[fechaV, version, 'Agente de incidentes (borrador)', 'Creación del borrador']]).map(r => rellenaCeldas(rows[1], r));
      return x.replace(/<w:tr[ >][\s\S]*<\/w:tr>/, rows[0] + filas.join(''));
    }
    if (t === '[logo de la organización]') return reemplazaTexto(x, '[logo de la organización]', covers['logo de la organización']);
    if (t === '[nombre de la organización]') return reemplazaTexto(x, '[nombre de la organización]', org);
    if (t === '[TÍTULO DE SU DOCUMENTO]') return reemplazaTexto(x, '[TÍTULO DE SU DOCUMENTO]', tituloCaratula);
    if (/^\s*$/.test(t) && /commentReference/.test(x)) return '';
    return x;
  });
  // tabla de contenido: sustituye lo que hay entre «Tabla de contenido» y el primer título
  const heads = cuerpo.filter(b => b.t === 'h' && b.n >= 2 && b.n <= 4).map(b => ({ nivel: b.n - 2, texto: quitaNumero(b.text) }));
  const antesToc = nuevos.slice(0, iTocT + 1);
  doc = doc.slice(0, ini) + antesToc.join('') + tocXml(heads) + cuerpoXml(cuerpo) + sect + doc.slice(fin);
  zip.file('word/document.xml', doc);

  // encabezado y pie
  let hdr = await zip.file('word/header1.xml').async('string');
  hdr = reemplazaTexto(reemplazaTexto(hdr, '[nombre de la organización]', org), '[nivel de confidencialidad]', conf.replace(/\s*\[VERIFICAR[^\]]*\]/, ''));
  zip.file('word/header1.xml', hdr);
  let ftr = await zip.file('word/footer1.xml').async('string');
  ftr = reemplazaTexto(ftr, '[título de su documento] ', titulo + ' ');
  ftr = reemplazaTexto(ftr, 'ver. [versión] del [fecha]', `ver. ${version.split(' ')[0]} del ${fechaV}`);
  ftr = ftr.replace(/(<w:instrText[^>]*> PAGE <\/w:instrText>[\s\S]*?<w:t>)\d+(<\/w:t>)/, '$11$2').replace(/(<w:instrText[^>]*> NUMPAGES\s*<\/w:instrText>[\s\S]*?<w:t>)\d+(<\/w:t>)/, '$11$2');
  zip.file('word/footer1.xml', ftr);

  // comentarios de instrucción de la plantilla: se vacían (ya no tienen a qué referirse)
  const com = zip.file('word/comments.xml');
  if (com) zip.file('word/comments.xml', (await com.async('string')).replace(/(<w:comments[^>]*>)[\s\S]*(<\/w:comments>)/, '$1$2'));
  const core = zip.file('docProps/core.xml');
  if (core) {
    let c = await core.async('string');
    c = c.replace(/<dc:title>[^<]*<\/dc:title>/, `<dc:title>${esc(titulo)}</dc:title>`).replace(/<dc:creator>[^<]*<\/dc:creator>/, '<dc:creator>Agente de incidentes (borrador)</dc:creator>')
      .replace(/<cp:lastModifiedBy>[^<]*<\/cp:lastModifiedBy>/, '<cp:lastModifiedBy>Agente de incidentes (borrador)</cp:lastModifiedBy>')
      .replace(/(<dcterms:(?:created|modified)[^>]*>)[^<]*/g, `$1${new Date().toISOString().replace(/\.\d+Z$/, 'Z')}`);
    zip.file('docProps/core.xml', c);
  }
  return zip.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' });
}

// ---------- expedientes ----------
const mdsDe = dir => fs.readdirSync(dir).filter(f => /^\d\d-[\w-]+\.md$/.test(f)).sort();

// Genera (o actualiza si el .md es más nuevo) los .docx de un expediente. Devuelve la lista de archivos.
async function exportarExpediente(dir, { force = false, fecha, outDir, escribirMd = false } = {}) {
  const id = path.basename(dir);
  const codigos = leerCodigos();
  const archivos = mdsDe(dir);
  const textos = archivos.map(f => fs.readFileSync(path.join(dir, f), 'utf8'));
  const res = [];
  for (const f of archivos) {
    if (!codigos[f]) continue;
    const src = path.join(dir, f);
    const dst = path.join(outDir || dir, f.replace(/\.md$/, '.docx'));
    const st = fs.statSync(src);
    if (!force && fs.existsSync(dst) && fs.statSync(dst).mtimeMs >= st.mtimeMs) { res.push({ md: f, docx: path.basename(dst), generado: false }); continue; }
    const buf = await mdADocx(fs.readFileSync(src, 'utf8'), { archivo: f, id, fecha: fecha || localFecha(st.mtime), textosContexto: textos });
    fs.mkdirSync(path.dirname(dst), { recursive: true });
    if (escribirMd) {
      const crudo = fs.readFileSync(src, 'utf8');
      if (!esEstructurado(parseMd(crudo))) {
        const ctx = ctxDe({ archivo: f, id, fecha: fecha || localFecha(st.mtime) }, textos);
        fs.writeFileSync(path.join(outDir || dir, f), envolverMd(crudo, codigos[f], ctx));
      } else if (outDir) fs.copyFileSync(src, path.join(outDir, f));
    }
    fs.writeFileSync(dst, buf);
    res.push({ md: f, docx: path.basename(dst), generado: true });
  }
  return res;
}
function localFecha(d) { const p = n => String(n).padStart(2, '0'); return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`; }

async function zipExpediente(dir) {
  await exportarExpediente(dir);
  const z = new JSZip(), id = path.basename(dir);
  for (const f of fs.readdirSync(dir).filter(f => /^\d\d-[\w-]+\.docx$/.test(f)).sort()) z.file(`${id}/${f}`, fs.readFileSync(path.join(dir, f)));
  return z.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' });
}

module.exports = { mdADocx, exportarExpediente, zipExpediente, parseMd, leerCodigos };

if (require.main === module) {
  const a = process.argv.slice(2);
  const val = k => { const i = a.indexOf(k); return i >= 0 ? a[i + 1] : undefined; };
  const dir = a.find(x => !x.startsWith('--') && x !== val('--fecha') && x !== val('--out'));
  if (!dir) { console.error('Uso: node web/docx-export.js <salidas/INC-...> [--fecha AAAA-MM-DD] [--out carpeta] [--md]'); process.exit(1); }
  exportarExpediente(path.resolve(dir), { force: true, fecha: val('--fecha'), outDir: val('--out') && path.resolve(val('--out')), escribirMd: a.includes('--md') })
    .then(r => r.forEach(x => console.log('→', x.docx))).catch(e => { console.error(e.message); process.exit(1); });
}
