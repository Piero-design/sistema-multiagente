// Reparación de diagramas Mermaid (flowchart/graph) que el modelo escribe con errores típicos:
//   - etiquetas con paréntesis, dos puntos u otros signos sin comillas: A[a) Establecer criterios]
//   - saltos de línea escritos como \n dentro de la etiqueta
// Se aplica solo si el diagrama original no se puede dibujar. Pone cada etiqueta de nodo entre comillas dobles
// (forma admitida por Mermaid) y convierte \n en <br/>. No cambia nodos, flechas ni estilos.
const FORMAS = [['([', '])'], ['[[', ']]'], ['((', '))'], ['[(', ')]'], ['{{', '}}'], ['[', ']'], ['(', ')'], ['{', '}'], ['>', ']']];
const NO_NODOS = /^\s*(?:%%|style\b|classDef\b|class\b|linkStyle\b|click\b|subgraph\b|end\b|flowchart\b|graph\b|direction\b)/;
const FLECHA = /(\s*<?(?:-{2,}|={2,}|-\.+-)(?:>|x|o)?(?:\|[^|]*\|)?\s*|\s*&\s*)/;

const comillas = (t) => {
  const x = t.trim();
  const dentro = x.startsWith('"') && x.endsWith('"') && x.length >= 2 ? x.slice(1, -1) : x;
  return `"${dentro.replace(/\\n/g, '<br/>').replace(/"/g, '#quot;')}"`;
};

function repararNodo(seg) {
  const m = seg.match(/^(\s*)([A-Za-z0-9_][\w-]*)(\s*)([\s\S]*?)(\s*)$/);
  if (!m || !m[4]) return seg;
  const [, ini, id, esp, resto, fin] = m;
  const clase = resto.match(/(:::[\w-]+)$/);
  const cuerpo = clase ? resto.slice(0, -clase[1].length) : resto;
  for (const [a, c] of FORMAS) {
    if (cuerpo.startsWith(a) && cuerpo.endsWith(c) && cuerpo.length >= a.length + c.length) {
      const texto = cuerpo.slice(a.length, cuerpo.length - c.length);
      return `${ini}${id}${esp}${a}${comillas(texto)}${c}${clase ? clase[1] : ''}${fin}`;
    }
  }
  return seg;
}

export function repararMermaid(src) {
  const lineas = String(src || '').split('\n');
  if (!/^\s*(?:flowchart|graph)\b/m.test(lineas.find((l) => l.trim()) || '')) return src;
  const etiquetaFlecha = (f) => f.replace(/\|([^|"]*)\|/, (_, t) => (/[()[\]{}:;]/.test(t) ? `|${comillas(t)}|` : `|${t}|`));
  return lineas.map((l) => (NO_NODOS.test(l) || !l.trim() ? l : l.split(FLECHA).map((p, i) => (i % 2 ? etiquetaFlecha(p) : repararNodo(p))).join(''))).join('\n');
}
