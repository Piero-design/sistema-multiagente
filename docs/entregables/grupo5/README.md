# Entregable G5 — Gestión Documental (con Alcance) y Terceros/DPA (issues #6 y #9)

| Archivo | Qué es |
|---|---|
| [`00_definiciones.md`](00_definiciones.md) | Preguntas de la demo, base documental, codificación (Directiva 008-2026) y periodos de revisión. Se escribió antes de poblar la BD |
| [`preguntas_demo.md`](preguntas_demo.md) | Preguntas de la demo con la acción, los parámetros y las cifras verificadas en la BD |
| [`base_documental.md`](base_documental.md) | Documentos y registros del agente, dónde está cada uno en PostgreSQL y su plantilla |
| `plantillas/` | Documentos **en blanco** adaptados a ISO/IEC 27701:2025 desde la plantilla del curso: Alcance del PIMS y Procedimiento de control de la información documentada |
| `documentos/` | **Un ejemplar lleno** por tipo: `LIN.PS4-001` Alcance v3.10, `DIR.PS5-002` Control de la información documentada v2.00, `DIR.PS1-001-F01` Modelo de cláusulas DPA |
| `registros/` | R-01 Lista maestra, R-02 Control de cambios, R-03 Terceros y contratos DPA, R-04 Evaluaciones y aprobaciones, R-05 Citaciones: cabecera + 3-4 filas (el volumen está en la BD) |
| `muestras/citaciones.json` | Salida real de la acción `citaciones` del agente (fuente de R-05) |
| [`guion_video.md`](guion_video.md) | Guion de la parte de G5 en el video de 15 min |
| `generar_entregables.py` | Regenera plantillas, documentos y registros desde `database/seeds/g5/datos_unsa.py` (misma fuente que los seeds) |

Regenerar:

```bash
python database/seeds/g5/generar_seeds.py                       # seeds SQL
uv run --no-project --with python-docx --with openpyxl python docs/entregables/grupo5/generar_entregables.py \
    --plantilla "<ruta>/Plantilla_en_blanco.docx"
```

Datos sintéticos: los responsables se identifican solo por su cargo; empresas privadas y números de resolución de la
UNSA posteriores a los reales son ficticios;
los 16 documentos marcados con `fuente_real` existen y sus PDFs están en la carpeta de documentos del proyecto.
