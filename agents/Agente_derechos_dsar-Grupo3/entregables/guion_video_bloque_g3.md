# Guion de mi bloque del video (≈ 3 min) · Agente 3, DSAR + Consentimientos

Reglas del docente: enfoque técnico (no legal), diapositivas solo con esquemas y gráficos, **no leer**.
Las frases son para decirlas con tus palabras; la columna visual es lo que se ve en pantalla.

| Tiempo | Qué se ve (diapositiva o pantalla) | Qué dices (idea, no texto) |
|---|---|---|
| 0:00-0:20 | **Esquema 1.** El agente 3 como una caja dentro del diagrama común: orquestador → MCP → agente 3 → PostgreSQL compartido. Resaltada en un color | Presentas el agente: atiende solicitudes de derechos y consentimientos, y ahora trabaja sobre la base de la UNSA, no sobre datos de juguete |
| 0:20-0:50 | **Esquema 2.** Tres cajitas en PostgreSQL (`core_arcorequest`, `core_consent`, `core_consenthistory`) con una flecha de **solo lectura** hacia el agente. Debajo, un cilindro aparte «`dsar_g3`» con flecha de lectura y escritura | Dos conexiones con dos roles: una solo lectura sobre las tablas del PIMS, y otra con escritura solo en su esquema propio. Menciona que los datos son sintéticos, 190 solicitudes y 120 consentimientos de 2024 a 2026, en 4 sedes |
| 0:50-1:30 | **Demo 1 en pantalla.** La acción «Histórico de solicitudes» devolviendo cifras. Luego, **gráfico de barras** con las solicitudes fuera de plazo por sede (Arequipa 8, Mollendo 8, Camaná 8, El Pedregal 4) | La pregunta, por ejemplo «¿cómo cumple cada sede los plazos?». Un asistente genérico no puede responderla: el agente lee la base y calcula plazos en días hábiles. Resultado: 84,3 % en plazo. Y solo devuelve agregados, nunca datos de titulares |
| 1:30-2:30 | **Esquema 3, flujo de 4 pasos con iconos:** worker revisa cada hora → alerta al DPO → borradores distintos por situación (rojo / amarillo / verde) → **persona aprueba y envía**. Después, pantalla de la pestaña Recordatorios | Es el *tool calling*: el agente filtra a los responsables en atrasados, por vencer y al día, y redacta un correo distinto a cada uno. Enfatiza el candado: el agente prepara, una persona aprueba, y el envío está apagado por defecto |
| 2:30-2:50 | **Esquema 4.** Una flecha del agente 3 al agente 6 con un sobre «handoff + hash» | Cuando se cierra un caso, entrega un sobre firmado con hash al agente de inventario; verifican la integridad. Una frase, sin entrar en detalle |
| 2:50-3:00 | Vuelve el esquema 1 con las flechas resaltadas | Cierre: lee la base real, actúa con tool calling, nunca decide sin una persona |

## Antes de grabar

- Revisa las cifras del día: los casos abiertos y las alertas cambian con la fecha. Las de plazos 2024-2026 no cambian.
- Descarta los borradores viejos de la pestaña Recordatorios y pulsa «Preparar borradores» para que la demo se vea limpia.
- Ten abierta la página `/agentes/dsar` y Gestión DPO ya con sesión iniciada.
- Ensaya con cronómetro: 3 minutos son pocos. Si te pasas, recorta el handoff.

## Si te preguntan

- **¿Por qué dos roles?** Mínimo privilegio: el que lee el PIMS no puede escribir en él.
- **¿Qué hace el modelo de lenguaje?** Nada decide. Estados, plazos y alertas los calcula código determinista.
- **¿Se envía algún correo solo?** No: sin aprobación de una persona y sin el envío activado, no sale nada.
