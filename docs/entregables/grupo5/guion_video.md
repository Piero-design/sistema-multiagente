# Guion del video — Grupo 5 (≈ 3 min por integrante; diapositivas solo visuales)

> Regla del docente: **quien lee, desaprueba su parte**. Esto es una guía de qué mostrar, no un texto para leer.
> Diagrama de arquitectura: el **uniforme** del Grupo B (Orquestador · Gateway LLM · MCP · RAG · Skills · PostgreSQL en el VPS).

| # | Integrante | Tiempo | En pantalla | Idea que debe quedar |
|---|---|---|---|---|
| 1 | — | 0:00–3:00 | Diagrama uniforme resaltando G5: n8n (16 flujos) → `documental.py` / auditor DPA → PostgreSQL (rol `agente7`: lee todo, escribe solo sus tablas) | Un agente, dos responsabilidades: **información documentada** (§7.5, con Alcance §4.3) y **terceros con DPA** (A.1.2.7). El modelo elige herramientas; los números los calcula el código o SQL |
| 2 | — | 3:00–6:00 | Esquema de datos: `core_document` + `g5_document_control` (1:1) + vistas de vigencia; infografía de la regla 24 / 12 meses y ventana de 60 días | Por qué tablas `g5_` (no tocamos las comunes), Directiva 008-2026 para códigos y revisión, situación calculada con `current_date` |
| 3 | — | 6:00–9:00 | **Demo 1** en `/agentes/terceros` → Gestión documental → Comparar `LIN.PS4-001` 2.00 → 3.10 (tachado / agregado) y Vigencias por sede (Camaná) | Una consulta que un LLM genérico no puede responder: depende de las versiones y fechas de nuestra BD 2024–2026 |
| 4 | — | 9:00–12:00 | **Demo 2**: «Preguntar» → *¿A quién hay que citar mañana?* → tabla por estado y horarios; «Generar oficios»; abrir un oficio | Tool calling: el agente filtra responsables (no hizo nada / a medias / por vencer / cumplió) y redacta citaciones diferenciadas, **sin enviar** (decide el DPO) |
| 5 | — | 12:00–15:00 | Terceros: auditoría de un contrato DPA (puntaje por código), doble puerta DPO → Legal, evolución del puntaje 2024 → 2026 (67 → 76 → 85); entregables (plantillas, 3 documentos, 5 registros) | Cierre: trazabilidad documento ↔ requisito ISO (`cobertura`) y lecciones aprendidas |

Gráficos sugeridos (de la BD): barras por sede vencido / por vencer / al día · línea del puntaje DPA por año · embudo de
citaciones por estado.
