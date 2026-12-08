# D1 · Metodología de evaluación y tratamiento de riesgos de privacidad (ejemplar lleno)

| Control del documento (ISO/IEC 27701:2025, 7.5.2) | |
|---|---|
| Código | UNSA-PIMS-G2-D1 |
| Versión / fecha | 1.0 · 2026-12-08 |
| Elaborado por | Grupo 2 · Agente de Evaluación de Riesgos (borrador con IA) |
| Revisado y aprobado por | Oficial de Seguridad de la Información (CISO) y DPO · UNSA |
| Cláusulas que soporta | 6.1.2 y 6.1.3 (planificación) · 8.2 y 8.3 (operación) |
| Clasificación | Uso interno · datos sintéticos |

> Adaptación de la plantilla «Metodología de evaluación y tratamiento de riesgos» del curso a la gestión de riesgos de **privacidad** (ISO/IEC 27701:2025) y a la escala que usa Gestitel. La plantilla original suma consecuencia y probabilidad en escala 0-2; aquí se usa la **matriz activa 4x4** de Gestitel para que el documento y el sistema midan igual.

## 1. Objetivo, alcance y usuarios

Definir cómo la UNSA identifica, evalúa, trata y da seguimiento a los riesgos para la información y para los titulares de datos personales, y qué nivel de riesgo acepta.

- **Alcance:** los 8 procesos del inventario (Admisión, Matrícula, Notas, PayUNSA, Planillas CAS, Planillas Docentes, Bienestar y Centro Médico) en las 4 sedes (Central, Camaná, Mollendo y El Pedregal). Los activos son los publicados por el Agente de Inventario (G6) con código `G6-A-<proceso>-<sede>`.
- **Usuarios:** CISO, DPO, Risk Owners (jefaturas de área por sede) y el Agente de Evaluación de Riesgos (G2), que prepara borradores y cálculos y nunca decide.

## 2. Documentos de referencia

ISO/IEC 27701:2025 · Ley N.º 29733 y su Reglamento · Política de privacidad de la UNSA · Inventario de activos y ROPA (G6) · Declaración de aplicabilidad (G7).

## 3. Evaluación de riesgos

### 3.1 Proceso
1. Por cada activo del inventario, el Risk Owner identifica **amenazas** y **vulnerabilidades** con los catálogos del «Cuadro de evaluación de riesgos» (códigos `AM-xx` y `VU-xx`). Para privacidad se añaden, por ejemplo, las vulnerabilidades VU-31 (conservación más allá del plazo), VU-33 (datos de salud por canales sin cifrar) y VU-34 (consentimiento sin registro).
2. Se registran los **controles existentes** del activo (preventivo, detectivo o correctivo).
3. Se estima la **probabilidad** (1-4) y el **impacto** (1-4) con esos controles. El impacto considera tanto a la UNSA como al **titular** (discriminación, fraude, daño reputacional).
4. **Nivel = probabilidad × impacto** y severidad según la matriz:

| Nivel | Severidad | Código Gestitel |
|---|---|---|
| 1-3 | Bajo | L |
| 4-7 | Medio | M |
| 8-11 | Alto | H |
| 12-16 | Crítico | C |

### 3.2 Propietario del riesgo
Cada riesgo tiene un **Risk Owner**: la jefatura del área responsable del proceso en esa sede. Responde por el plan de tratamiento y por la evidencia.

### 3.3 Criterio de aceptación
- **L:** se acepta y se registra (estrategia A).
- **M:** se trata, salvo aceptación justificada y firmada por el Risk Owner y el CISO (ver D6).
- **H y C:** tratamiento obligatorio. Un riesgo C con datos sensibles exige además una evaluación de impacto en la privacidad (EIPD, control A.1.2.6, ver D4).

## 4. Tratamiento de riesgos

1. Se elige la **estrategia**: M mitigar, T transferir (proveedor con contrato de encargo, A.1.2.7), E evitar o A aceptar.
2. Se elige el **control del Anexo A** registrado en Gestitel (p. ej., A.8.12 Prevención de fuga de datos, A.5.18 Derechos de acceso, A.8.24 Uso de criptografía).
3. Se define el **plan** (`G2-PT<año>-<nnn>`) con actividades, responsable, fechas, si requiere inversión y su **costo estimado en soles**.
4. Al cerrar las actividades se re-evalúa el **riesgo residual**, se verifica la **eficacia** (S sí, P parcial, N no) y se registra la fecha, quién verificó y la evidencia.

## 5. Seguimiento y riesgos recurrentes

- Estado de cada actividad, calculado cada día: **completada**, **atrasado** (pasó su fecha de fin), **a medias** (en plazo con avance parcial), **al día** (en plazo, sin avance aún) o **reprogramada** (el riesgo pasó al periodo siguiente con un plan nuevo).
- La evaluación se repite **cada año** (periodo `G2 · Periodo <año>`). Un riesgo no cerrado se **arrastra** al periodo siguiente (`carried_from`) y cuenta como **recurrente**. Una cadena que no baja su residual en dos periodos se escala al CISO.
- El agente prepara **avisos a los Risk Owners** según su situación (D5). El DPO los aprueba o rechaza; el agente no envía correos.

## 6. Informes

Al cierre de cada periodo se emite el «Informe sobre evaluación y tratamiento» (D3) con los cuadros R1 y R2 como apéndices.

## 7. Validez y gestión

El propietario de este documento es el CISO. Se revisa una vez al año o cuando cambien la matriz de Gestitel, el inventario o la norma.
