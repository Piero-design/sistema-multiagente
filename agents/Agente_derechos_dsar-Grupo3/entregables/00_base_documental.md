# Base documental del Agente 3 · Derechos ARCO-P (DSAR) + Consentimientos

Grupo 3 · PIMS multiagente UNSA. Datos sintéticos y anonimizados; en PostgreSQL hay 190 solicitudes, 120 consentimientos
y su historial (2024-2026, sede central y filiales Camaná, Mollendo y El Pedregal). Aquí solo va **1 ejemplar lleno por
tipo de documento** y **registros con cabecera y 3 filas**.

## Documentos que usa el agente

| Código | Tipo de documento | Dirección | Origen en la BD | Ejemplar |
|---|---|---|---|---|
| D1 | Solicitud de ejercicio de derechos ARCO-P | Entrada | `core_arcorequest` | [D1](documentos/D1_solicitud_derechos_arcop.md) |
| D2 | Carta de respuesta al titular | Salida | `core_arcorequest.response_*` | [D2](documentos/D2_respuesta_al_titular.md) |
| D3 | Constancia de consentimiento | Entrada | `core_consent` | [D3](documentos/D3_constancia_consentimiento.md) |
| D4 | Formato de revocación de consentimiento | Entrada | `core_consent`, `core_consenthistory` | [D4](documentos/D4_formato_revocacion_consentimiento.md) |
| D5 | Aviso de privacidad | Referencia | `core_consent.privacy_notice_version` | [D5](documentos/D5_aviso_de_privacidad.md) |
| D6 | Recordatorio de plazo al responsable | Salida (acción operativa) | lectura de `core_arcorequest` | [D6](documentos/D6_recordatorio_de_plazo_al_responsable.md) |
| D7 | Procedimiento de atención de derechos ARCO-P | Referencia | política interna del agente | [D7](documentos/D7_procedimiento_atencion_arcop.md) |

## Registros (cabecera + 3 filas)

| Registro | Contenido | Tabla de origen | Archivo |
|---|---|---|---|
| Registro de solicitudes ARCO-P | Caso, derecho, canal, sede, responsable, plazo, respuesta | `core_arcorequest` | [CSV](registros/registro_solicitudes_arcop.csv) |
| Registro de consentimientos | Finalidad, base legal, medio, vigencia, estado | `core_consent` | [CSV](registros/registro_consentimientos.csv) |
| Historial de consentimientos | Cambios de estado con fecha, actor y motivo | `core_consenthistory` | [CSV](registros/historial_consentimientos.csv) |
| Registro de recordatorios a responsables | Borradores por situación y su estado de aprobación | SQLite del agente (`reminders`) | [CSV](registros/registro_recordatorios.csv) |

## Relación con los demás agentes

- G6 (procesos y activos): el agente le entrega `confirmar_cobertura` al cerrar un caso; los tratamientos de las solicitudes deben coincidir con los procesos que registre G6.
- G5 (terceros) y G4 (auditorías): reciben los handoffs que ya generaba el agente.
- G7 (indicadores): lee `core_arcorequest` para su evidencia.

## Cómo se reproducen los datos

`python bd/generar_datos_g3.py` genera el SQL y `docker compose run --rm db-init` lo carga (idempotente).
Las filas de los registros salen de la propia base con consultas de lectura.
