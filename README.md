# Plataforma PIMS multiagente

Ocho agentes independientes (ISO/IEC 27701 / Ley 29733) integrados detrás de un orquestador, un gateway LLM compartido, PostgreSQL (Gestitel) y una web unificada. Siete están integrados; el Grupo 6 queda fuera de alcance en esta ronda.

```
navegador → frontend (nginx :8080) → backend (API + orquestador) → adaptadores → agentes G1..G8
                                         │                                     │
                                         ├─ PostgreSQL (Gestitel + orchestrator)
                                         └─ llm-gateway  ← todos los agentes (cloud | ollama | mock)
```

- Instalación: `docs/installation/INSTALACION.md` · Ollama en otra PC: `docs/installation/OLLAMA_OTRA_PC.md`
- Cambios a los agentes: `docs/integration/MODIFICACIONES_A_AGENTES.md` · Pruebas: `docs/integration/RESULTADOS_PRUEBAS.md`
- Arranque: `docker compose up --build -d` y abrir <http://localhost:8080>
- Revisión humana (aprobar/decidir, con login): `/revision` · Flujos entre agentes: Panel general · Casos de prueba: `docs/integration/CASOS_DE_PRUEBA.md`

## Equipo y mi parte

Proyecto de equipo del TIF de la UNSA (Ley 29733 / ISO/IEC 27701). Cada grupo aportó su agente; la integración la hicieron varias personas. Contribuyentes en el historial: Ryan Valdivia, David Alfredo Huamani Ollachica, Fernando Garambel, Eduardo, Piero-design y Bryan Larico.

**Mi parte (Ryan Valdivia)**, según el historial de commits:

- Integración de la plataforma: gateway LLM compartido, orquestador, adaptadores, PostgreSQL (Gestitel) y composición con Docker/Traefik.
- Web unificada, panel de flujos entre agentes con línea de tiempo en vivo y revisión humana con login.
- Pruebas de integración y documentación (guías por grupo, matriz de trazabilidad equipo-norma, casos de prueba).
- Agente de Incidentes y Brechas (Grupo 8): lo agregué con sus skills, web y guía, y después le sumé paridad con la app original y conectores de solo lectura hacia G5, G6 y G7.
