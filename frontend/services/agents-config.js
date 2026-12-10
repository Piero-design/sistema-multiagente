// Real capabilities per agent (mirrors the adapters). `demo` values are labeled as demonstration data in the UI.
// Human decisions (G3 verify/decide, G5 DPO/Legal approval, G8 action approval) are intentionally NOT offered here.
const list = (t) => String(t || '').split(',').map((x) => x.trim()).filter(Boolean);
const ORG = { name: 'organizacion', label: 'Organización (datos de demostración)', type: 'text', demo: 'UNSA-DEMO' };
const ROPA = [ORG,
  {name:'desde', label:'Año inicial',type:'text',demo:'2024'},
  {name:'hasta', label:'Año final',type:'text',demo:'2026'},
  {name:'sede', label:'Sede (vacío incluye las cuatro)',type:'select',options:['','Central','Camaná','Mollendo','El Pedregal']},
  {name:'corte',label:'Fecha de corte',type:'date',demo:'2026-12-06'},
  {name:'estado',label:'Estado de revisión',type:'select',options:['todos','atrasado','a_medias','al_dia','en_plazo'],demo:'todos'}];
const ropaInput = v => ({...v,desde:Number(v.desde),hasta:Number(v.hasta)});
const SRC = [ORG,
  { name: 'sistema', label: 'Sistema', type: 'text', demo: 'Matrícula' },
  { name: 'contenido', label: 'Esquema de la fuente (CSV con cabecera; use datos ficticios)', type: 'textarea', demo: 'nombre_completo,dni,correo_institucional,fecha_nacimiento\nPersona de prueba,00000000,ejemplo@example.invalid,2000-01-01' },
  { name: 'finalidad', label: 'Finalidad declarada', type: 'text', demo: 'Gestionar la matrícula (declaración ficticia)' },
  { name: 'titulares', label: 'Categorías de titulares (coma)', type: 'text', demo: 'Estudiantes' },
  { name: 'responsable', label: 'Responsable', type: 'text', demo: 'Secretaría académica (ficticia)' }];
const slug = (t) => String(t).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const srcReq = (v) => ({ organizacion: v.organizacion, fuentes: [{ id: slug(v.sistema) + '-fuente-1', nombre: 'Fuente de ' + v.sistema, sistema: v.sistema, formato: 'csv', contenido: v.contenido,
  contexto: { finalidad: v.finalidad, titulares: list(v.titulares), responsable: v.responsable } }] });
const sid = () => 'plataforma-' + Math.random().toString(16).slice(2, 12);

export const AGENTS = {
  formacion: {
    route: '/agentes/formacion', title: 'Formación y concientización', group: 1,
    about: 'Asistente de formación ISO/IEC 27701: capacitaciones, evaluaciones e indicadores de concientización. Usa su propia base SQLite y base de conocimiento.',
    actions: [{
      id: 'chat', label: 'Consultar al asistente', long: false,
      fields: [{ name: 'mensaje', label: 'Pregunta', type: 'textarea', demo: '¿Qué capacitaciones de protección de datos debería completar el personal administrativo?' }],
      build: (v) => ({ mensaje: v.mensaje }),
    }],
  },
  riesgos: {
    route: '/agentes/riesgos', title: 'Evaluación de riesgos', group: 2,
    about: 'Agente de riesgos de privacidad (React + Express + n8n + Qdrant). Responde con el procedimiento de evaluación y consulta la norma ISO/IEC 27701 indexada.',
    actions: [{
      id: 'chat', label: 'Consultar al agente', long: true,
      fields: [{ name: 'message', label: 'Consulta', type: 'textarea', demo: 'Evalúa los riesgos de privacidad de un sistema de matrícula en línea que almacena DNI y correos de estudiantes.' }],
      build: (v) => ({ message: v.message, sessionId: sid() }),
    }],
  },
  dsar: {
    route: '/agentes/dsar', title: 'Derechos de titulares (DSAR)', group: 3,
    about: 'Calcula plazos legales (Ley 29733), consulta la norma con citas, gestiona expedientes y muestra los controles y cláusulas ISO/IEC 27701 de cada caso. La verificación de identidad y la aprobación son decisiones humanas y no se ofrecen aquí.',
    actions: [
      { id: 'dsar_calcular_plazos', label: 'Calcular plazos', fields: [
        { name: 'request_types', label: 'Derechos solicitados', type: 'multi', options: ['information', 'access', 'portability', 'rectification', 'erasure', 'objection'], demo: ['access', 'erasure'] },
        { name: 'received_at', label: 'Fecha de recepción', type: 'date', demo: new Date().toISOString().slice(0, 10) }],
        build: (v) => ({ request_types: v.request_types, received_at: v.received_at, policy_id: 'PE-LEY29733' }) },
      { id: 'dsar_consultar_norma', label: 'Consultar la norma', fields: [
        { name: 'pregunta', label: 'Pregunta', type: 'text', demo: '¿Qué plazo hay para atender un derecho de acceso?' }],
        build: (v) => ({ pregunta: v.pregunta, top_k: 4 }) },
      { id: 'dsar_listar', label: 'Listar expedientes', fields: [], build: () => ({}) },
      { id: 'dsar_handoffs', label: 'Ver handoffs', fields: [], build: () => ({}) },
      // The identity always starts as pending: only the DPO verifies it in /revision.
      { id: 'dsar_crear_caso', label: 'Crear caso', fields: [
        { name: 'principal_id', label: 'Identificador del titular', type: 'text', demo: 'person-001' },
        { name: 'request_types', label: 'Derechos solicitados', type: 'multi', options: ['information', 'access', 'portability', 'rectification', 'erasure', 'objection'], demo: ['erasure'] },
        { name: 'received_at', label: 'Fecha de recepción', type: 'date', demo: new Date().toISOString().slice(0, 10) }],
        build: (v) => ({ principal_id: v.principal_id, request_types: v.request_types, received_at: v.received_at, policy_id: 'PE-LEY29733', identity_status: 'pending' }) },
      { id: 'dsar_estado', label: 'Ver estado de un caso', fields: [
        { name: 'case_id', label: 'Identificador del caso', type: 'text', demo: '' }],
        build: (v) => ({ case_id: v.case_id.trim() }) },
      { id: 'dsar_controles', label: 'Controles y cláusulas ISO de un caso', fields: [
        { name: 'case_id', label: 'Identificador del caso', type: 'text', demo: '' }],
        build: (v) => ({ case_id: v.case_id.trim() }) },
      { id: 'dsar_hist_solicitudes', label: 'Histórico de solicitudes ARCO-P (PostgreSQL)', fields: [
        { name: 'desde', label: 'Desde (AAAA-MM-DD, opcional)', type: 'text', demo: '2025-01-01' },
        { name: 'hasta', label: 'Hasta (opcional)', type: 'text', demo: '' },
        { name: 'sede', label: 'Sede (opcional)', type: 'text', demo: 'Camaná' }],
        build: (v) => ({ desde: v.desde.trim() || null, hasta: v.hasta.trim() || null, sede: v.sede.trim() || null }) },
      { id: 'dsar_hist_consentimientos', label: 'Histórico de consentimientos y revocaciones', fields: [
        { name: 'desde', label: 'Desde (opcional)', type: 'text', demo: '2024-01-01' },
        { name: 'sede', label: 'Sede (opcional)', type: 'text', demo: '' }],
        build: (v) => ({ desde: v.desde.trim() || null, sede: v.sede.trim() || null }) },
      { id: 'dsar_alertas_plazos', label: 'Alertas de plazos por responsable', fields: [
        { name: 'estatus', label: 'Estatus del responsable', type: 'select', options: ['', 'atrasado', 'a_medias', 'al_dia'], demo: '',
          optionText: { '': 'Todos los responsables' } }],
        build: (v) => ({ estatus: v.estatus || null }) },
      { id: 'dsar_preparar_recordatorios', label: 'Preparar recordatorios a responsables (borradores)', fields: [
        { name: 'estatus', label: 'Estatus del responsable', type: 'select', options: ['', 'atrasado', 'a_medias', 'al_dia'], demo: '',
          optionText: { '': 'Todos los responsables' } },
        { name: 'situacion', label: 'Situación', type: 'select', options: ['', 'atrasado', 'por_vencer', 'al_dia'], demo: '' }],
        build: (v) => ({ estatus: v.estatus || null, situacion: v.situacion || null }) },
      { id: 'dsar_asistente', label: 'Preguntar al asistente', long: true, fields: [
        { name: 'pregunta', label: 'Pregunta', type: 'textarea', demo: '¿Qué plazo hay para atender un derecho de supresión?' },
        { name: 'case_id', label: 'Identificador del caso (opcional)', type: 'text', demo: '' },
        { name: 'modo', label: 'Modo', type: 'select', options: ['guided', 'gateway'], demo: 'guided' }],
        build: (v) => ({ pregunta: v.pregunta, case_id: v.case_id.trim() || null, modo: v.modo }) },
      { id: 'dsar_borrador', label: 'Ver borrador (caso aprobado)', fields: [
        { name: 'case_id', label: 'Identificador del caso', type: 'text', demo: '' }],
        build: (v) => ({ case_id: v.case_id.trim() }) },
    ],
  },
  auditoria: {
    route: '/agentes/auditoria', title: 'Auditorías y acciones correctivas', group: 4,
    about: 'Evalúa una evidencia contra los controles de ISO/IEC 27701 y propone un dictamen. Es una propuesta: la valida un auditor humano.',
    actions: [
      { id: 'planificar', label: 'M1 · Planificar', fields: [
        { name: 'rol', label: 'Rol de la organización', type: 'select', options: ['responsable', 'encargado', 'ambos'], demo: 'responsable' },
        { name: 'alcance', label: 'Alcance de auditoría', type: 'textarea', demo: 'Tratamiento de datos de estudiantes: información, derechos, proveedores e incidentes.' }], build: (v) => v },
      { id: 'auditar', label: 'M2 · Evaluar evidencia', long: true, fields: [
        { name: 'nombre_archivo', label: 'Nombre de la evidencia', type: 'text', demo: 'politica_privacidad.txt' },
        { name: 'contenido', label: 'Contenido (texto)', type: 'textarea', demo: 'Política de privacidad v1.0. No define plazos de conservación ni procedimiento de notificación de brechas.' }],
        build: (v) => v },
      { id: 'consolidar', label: 'M3 · Consolidar', fields: [
        { name: 'execution_ids', label: 'Identificadores de evaluaciones M2 (separados por coma o salto de línea). Copia los ID del historial inferior.', type: 'textarea', demo: '' }],
        build: (v) => ({ execution_ids: v.execution_ids.split(/[\s,]+/).filter(Boolean) }) },

      { id: 'hash', label: 'Calcular SHA-256', fields: [{ name: 'contenido', label: 'Texto', type: 'textarea', demo: 'texto de ejemplo' }], build: (v) => v },
    ],
  },
  terceros: {
    route: '/agentes/terceros', title: 'Gestión Documental y Terceros (DPA)', group: 5,
    about: 'Audita contratos de encargo de tratamiento (DPA). El número lo calcula el código, no el modelo. Las aprobaciones DPO y Legal son humanas y se hacen en «Revisión humana». Página propia: frontend/pages/terceros.js.',
    actions: [
      { id: 'auditar', label: 'Auditar contrato', long: true, fields: [
        { name: 'organizacion', label: 'Organización', type: 'text', demo: 'unsa' },
        { name: 'contrato_texto', label: 'Texto del contrato', type: 'textarea', demo: 'CONTRATO DE ENCARGO DE TRATAMIENTO. El encargado tratará datos personales de estudiantes según instrucciones del responsable. No se define plazo de notificación de brechas ni subencargados.' }],
        build: (v) => v },
      { id: 'organizaciones', label: 'Organizaciones y terceros sin DPA', fields: [], build: () => ({}) },
      { id: 'registro', label: 'Expedientes de una organización', fields: [{ name: 'organizacion', label: 'Organización', type: 'text', demo: 'unsa' }], build: (v) => v },
    ],
  },
  inventario: {
    route: '/agentes/inventario', title: 'PII Process · Inventario y ROPA', group: 6,
    about: 'Registra activos de datos personales, clasifica campos y prepara el mapa de tratamientos. Motor de reglas locales, sin modelo: no guarda los valores de los datos, solo nombres de campos, ubicaciones y hashes. Todo queda pendiente de validación humana.',
    actions: [
      { id:'historico_ropa',label:'Histórico ROPA',fields:ROPA,build:ropaInput },
      { id:'redactar_recordatorios',label:'Redactar recordatorios',fields:ROPA,build:ropaInput },
      { id: 'analizar', label: 'Analizar sin guardar', fields: SRC, build: (v) => srcReq(v) },
      { id: 'registrar_activos', label: 'Registrar activos', fields: SRC, build: (v) => srcReq(v) },
      { id: 'consultar_inventario', label: 'Inventario guardado', fields: [ORG], build: (v) => ({ organizacion: v.organizacion }) },
      { id: 'mapear_tratamientos', label: 'Mapa de tratamientos', fields: [ORG], build: (v) => ({ organizacion: v.organizacion }) },
      { id: 'clasificar_datos', label: 'Clasificar campos', fields: [
        { name: 'organizacion', label: 'Organización', type: 'text', demo: 'UNSA-DEMO' },
        { name: 'campos', label: 'Nombres de campos (separados por coma)', type: 'text', demo: 'nombre_completo, dni, correo_institucional, fecha_nacimiento, promedio' }],
        build: (v) => ({ organizacion: v.organizacion, campos: list(v.campos) }) },
      { id: 'confirmar_cobertura', label: 'Cobertura de sistemas', fields: [
        { name: 'organizacion', label: 'Organización', type: 'text', demo: 'UNSA-DEMO' },
        { name: 'missing', label: 'Sistemas declarados por DSAR (coma)', type: 'text', demo: 'Matrícula, Biblioteca' }],
        build: (v) => ({ organizacion: v.organizacion, missing_systems: list(v.missing), found_systems: [] }) },
      { id: 'exportar_evidencia', label: 'Exportar evidencia (para G4)', fields: [ORG], build: (v) => ({ organizacion: v.organizacion }) },
    ],
  },
  controles: {
    route: '/agentes/controles', title: 'Indicadores y Brechas', group: 7,
    about: 'Mide el PIMS con 40 KPI, calcula la brecha de las cláusulas 4 a 10 y del Anexo A, prepara alertas a responsables y mantiene la Declaración de Aplicabilidad (SoA). Su chat responde con datos de PostgreSQL y la base normativa.',
    actions: [
      { id: 'catalogo', label: 'Ver catálogo de controles', fields: [], build: () => ({}) },
      { id: 'ejecutar', label: 'Generar SoA', long: true, fields: [
        { name: 'organizacion', label: 'Organización', type: 'text', demo: 'UNSA' },
        { name: 'rol', label: 'Rol en el tratamiento', type: 'select', options: ['responsable', 'encargado', 'ambos'], demo: 'responsable' }],
        build: (v) => ({ operacion: 'generar_soa', perfil: { rol: v.rol, organizacion: v.organizacion }, riesgos: [], evidencias: [] }) },
      { id: 'consultar', label: 'Chat del agente (datos + normativa)', long: true, fields: [
        { name: 'solicitud', label: 'Pregunta o consulta normativa sobre la privacidad en la UNSA', type: 'textarea', demo: '¿Cómo se tramita el ejercicio de derechos ARCO de los estudiantes en la UNSA según la normativa institucional?' }],
        build: (v) => ({ operacion: 'consultar', solicitud: v.solicitud }) },
    ],
  },
  incidentes: {
    route: '/agentes/incidentes', title: 'Incidentes y brechas', group: 8,
    about: 'Clasifica el evento, evalúa severidad (ENISA), controla el plazo de 48 h y redacta borradores. Todo sale como borrador: nada se notifica sin aprobación humana.',
    actions: [{
      id: 'analizar', label: 'Analizar reporte', long: true,
      fields: [{ name: 'reporte', label: 'Reporte del incidente', type: 'textarea', demo: 'Un funcionario envió por error una hoja de cálculo con DNI y notas de 300 estudiantes a una lista externa de correo de la universidad.' },
        { name: 'contexto', label: 'Contexto de la organización (opcional; con contexto el agente consulta los sistemas declarados, incluidos G5, G6 y G7). Ej.: demo/unsa-base, demo/unsa-notas, demo/unsa-admision, demo/unsa-ransomware. Déjalo vacío para analizar solo el texto.', type: 'text', demo: 'demo/unsa-base' }],
      build: (v) => (v.contexto && v.contexto.trim() ? { reporte: v.reporte, contexto: v.contexto.trim() } : { reporte: v.reporte }),
    },
    { id: 'expediente', label: 'Ver expediente', fields: [{ name: 'id', label: 'Código del expediente (INC-…; se muestra al terminar un análisis y en «Expedientes existentes»)', type: 'text', demo: '' }], build: (v) => ({ id: v.id.trim() }) },
    { id: 'expedientes', label: 'Expedientes existentes', fields: [], build: () => ({}) },
    { id: 'depositar_queja', label: 'Depositar queja en el buzón', fields: [
      { name: 'asunto', label: 'Asunto (datos de demostración)', type: 'text', demo: 'No puedo ver mis notas y aparece la nota de otra persona' },
      { name: 'remitente', label: 'Remitente', type: 'text', demo: 'estudiante.ficticio@example.invalid' },
      { name: 'texto', label: 'Texto de la queja', type: 'textarea', demo: 'Al entrar al sistema académico vi las notas y el DNI de otro estudiante en mi pantalla. Me parece un error grave de seguridad.' }],
      build: (v) => ({ buzon: 'quejas-web', asunto: v.asunto, remitente: v.remitente, texto: v.texto }) },
    { id: 'sondear_buzon', label: 'Leer el buzón (clasificar quejas)', fields: [], build: () => ({}) },
    { id: 'analizar_queja', label: 'Analizar queja del buzón', long: true, fields: [{ name: 'id', label: 'Identificador de la queja (Q + 12 caracteres; sale al depositarla)', type: 'text', demo: '' }], build: (v) => ({ id: v.id.trim() }) },
    { id: 'ejemplos', label: 'Reportes de ejemplo', fields: [], build: () => ({}) },
    { id: 'autonomia', label: 'Modo autónomo (estado)', fields: [], build: () => ({}) }],
  },
};

export const ORDER = [
  ['/', 'Panel general'], ['/agentes/formacion', 'G1 · Formación'], ['/agentes/riesgos', 'G2 · Riesgos'],
  ['/agentes/dsar', 'G3 · DSAR'], ['/agentes/auditoria', 'G4 · Audits + Actions'], ['/agentes/terceros', 'G5 · Documental y Terceros'],
  ['/agentes/inventario', 'G6 · Inventario'], ['/agentes/controles', 'G7 · Indicadores y Brechas'], ['/agentes/incidentes', 'G8 · Incidentes'],
  ['/revision', 'Revisión humana'], ['/actividad', 'Actividad'], ['/configuracion', 'Configuración'],
];
export const ID_BY_ROUTE = { formacion: 'formacion', riesgos: 'riesgos', dsar: 'dsar', auditoria: 'auditoria', terceros: 'terceros', inventario: 'inventario', controles: 'controles', incidentes: 'incidentes' };
