// Mapa normativo de ISO/IEC 27701:2025 por tema (solo números de apartado y una línea de qué aporta, sin reproducir
// el texto de la norma). Cotejado con la norma: cuando una pregunta trata un tema, se añade a la consulta del agente
// para que la respuesta cubra TODAS las cláusulas y anexos relacionados, no solo los que el RAG recupera primero.
const canon = (s) => String(s ?? '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();

export const TEMAS = Object.freeze({
  riesgos: {
    nombre: 'gestión de riesgos de privacidad',
    patron: /riesg|risk owner|apetito|criterios? de aceptacion|aceptacion del riesgo|declaracion de aplicabilidad|\bsoa\b|plan de tratamiento/,
    nucleo: [
      ['6.1.1', 'Generalidades: riesgos y oportunidades a partir de las cuestiones de 4.1 y los requisitos de 4.2'],
      ['6.1.2', 'Evaluación de riesgos de privacidad: criterios (incluida la aceptación), identificación, análisis, valoración y risk owners'],
      ['6.1.3', 'Tratamiento de riesgos de privacidad: opciones, controles, comparación con el Anexo A, declaración de aplicabilidad, plan de tratamiento y aceptación del riesgo residual por los risk owners'],
      ['8.2', 'Ejecución de evaluaciones de riesgos a intervalos planificados o ante cambios significativos'],
      ['8.3', 'Implementación del plan de tratamiento de riesgos'],
    ],
    relacionadas: [
      ['3.7', 'Definición de riesgo (efecto de la incertidumbre)'],
      ['4.1', 'Cuestiones internas y externas y rol de responsable o encargado del tratamiento: entrada de 6.1.1'],
      ['4.2', 'Necesidades y expectativas de las partes interesadas: entrada de 6.1.1'],
      ['4.3', 'Alcance del PIMS: los riesgos se identifican dentro de ese alcance'],
      ['5.3', 'Roles, responsabilidades y autoridades (asignación de responsables)'],
      ['7.5', 'Información documentada: 6.1.2, 6.1.3, 8.2 y 8.3 exigen conservarla'],
      ['8.1', 'Planificación y control operacional de las acciones definidas en la cláusula 6'],
      ['9.1 y 9.3', 'Seguimiento, medición y revisión por la dirección del desempeño del PIMS'],
      ['10.1 y 10.2', 'Mejora continua y acciones correctivas'],
    ],
    anexos: [
      ['Anexo A', 'Controles de referencia (A.1 responsables, A.2 encargados, A.3 seguridad); 6.1.3 obliga a compararlos y justificar exclusiones en la declaración de aplicabilidad. Control directamente ligado: A.1.2.6 Evaluación de impacto en la privacidad'],
      ['Anexo B', 'Guía de implementación de los controles (6.1.3 h); B.1.2.6 orienta la evaluación de impacto'],
    ],
    otras: 'Una NOTA informativa de 6.1.2 (no un requisito) sugiere ISO/IEC 27557 para más información; ISO 31000 figura en la bibliografía.',
  },
  impacto: {
    nombre: 'evaluación de impacto en la privacidad (EIPD/PIA)',
    patron: /evaluacion de impacto|\beipd\b|\bpia\b|\bdpia\b|impacto en la privacidad|impacto relativo a la proteccion/,
    nucleo: [
      ['A.1.2.6', 'Control del Anexo A: evaluación de impacto en la privacidad'],
      ['B.1.2.6', 'Guía de implementación del control (remite a ISO/IEC 29134)'],
    ],
    relacionadas: [
      ['6.1.2', 'Evaluación de riesgos de privacidad (la evaluación de impacto la complementa)'],
      ['6.1.3', 'Tratamiento de los riesgos y declaración de aplicabilidad'],
      ['8.2', 'Evaluaciones a intervalos planificados o ante cambios significativos'],
      ['4.1', 'Rol de responsable o encargado del tratamiento'],
    ],
    anexos: [['Anexo D', 'Correspondencia con el RGPD (informativo)']],
    otras: 'En Perú, contrastar con la Ley 29733 y su reglamento.',
  },
});

export function temasDe(message) {
  const s = canon(message);
  return Object.entries(TEMAS).filter(([, t]) => t.patron.test(s)).map(([k]) => k);
}

// Bloque para la consulta del agente. Compacto: el guard de n8n rechaza entradas de 8000 caracteres o más.
export function mapaNormativo(message) {
  const temas = temasDe(message);
  if (!temas.length) return '';
  const lineas = ['MAPA NORMATIVO DE ISO/IEC 27701:2025 (índice de apartados cotejado con la norma; verifica en el RAG cada requisito antes de citarlo y no reproduzcas el texto literal):'];
  for (const k of temas) {
    const t = TEMAS[k];
    lineas.push(`Tema: ${t.nombre}.`,
      `Núcleo (${t.nucleo.length} apartados): ` + t.nucleo.map(([c, d]) => `${c} (${d})`).join('; ') + '.',
      `Relacionadas (${t.relacionadas.length} entradas): ` + t.relacionadas.map(([c, d]) => `${c} (${d})`).join('; ') + '.',
      'Anexos: ' + t.anexos.map(([c, d]) => `${c}: ${d}`).join('; ') + '.', t.otras);
  }
  lineas.push('Al responder: respeta EXACTAMENTE esta clasificación (no muevas apartados entre núcleo y relacionadas ni añadas otros al núcleo); '
    + 'cubre el núcleo, las relacionadas y los anexos; si preguntan cuántas, empieza con el número de cada grupo y explica el criterio; '
    + 'no te limites a la cláusula 6.');
  return lineas.join('\n');
}
