# Caso de estudio 1: ¿Cómo navega un bike-share su éxito repentino? (Cyclistic)

Análisis de comportamiento de usuarios para Cyclistic (caso ficticio del Google Data Analytics Certificate), usando los datos públicos reales de **Divvy**, el sistema de bike-share de Chicago. El objetivo: entender cómo difiere el uso entre miembros anuales y ciclistas casuales, para apoyar una campaña de marketing de conversión casual → miembro.

**Reporte completo:**
- [`caso_de_estudio.md`](caso_de_estudio.md) — reporte en Markdown con las 6 entregas del roadmap Ask → Prepare → Process → Analyze → Share → Act.
- [`latex/caso_de_estudio.pdf`](latex/caso_de_estudio.pdf) — mismo reporte en PDF (código fuente en [`latex/caso_de_estudio.tex`](latex/caso_de_estudio.tex)).

## Hallazgo principal

Los **miembros anuales** usan Cyclistic como transporte utilitario: viajes cortos (12 min promedio), patrón bimodal de hora de traslado (7–9 a.m. / 4–6 p.m.) y volumen estable durante todo el año.

Los **ciclistas casuales** lo usan de forma recreativa/turística: viajes ~56% más largos (18.9 min promedio), concentrados en fin de semana, con una caída de ~93% en invierno frente a ~75% en miembros, y originados sobre todo en estaciones junto al lago (Navy Pier, Millennium Park, Shedd Aquarium).

## Datos

- Fuente: [Divvy trip data](https://divvy-tripdata.s3.amazonaws.com/index.html) (Motivate International Inc.), bajo su licencia de datos abiertos.
- Periodo: 12 meses, junio 2025 – mayo 2026 (~5.8M viajes brutos, 99.9% retenido tras limpieza).
- Los CSV crudos **no se incluyen en este repositorio** (~1 GB) para mantenerlo ligero. Para reproducir el análisis desde cero, descarga los 12 archivos mensuales correspondientes desde el enlace de arriba y colócalos en `data/raw/extracted/` (misma estructura que esperan los scripts).

## Estructura del repositorio

```
.
├── caso_de_estudio.md          # reporte completo (Markdown)
├── latex/
│   ├── caso_de_estudio.tex     # reporte completo (LaTeX)
│   └── caso_de_estudio.pdf     # reporte completo (PDF)
├── scripts/
│   ├── 01_clean_and_process.py     # limpieza y transformacion -> dataset parquet
│   └── 02_analyze_and_visualize.py # agregaciones + graficas
├── output/
│   ├── summary/                 # tablas de resultados (CSV)
│   └── figures/                 # graficas usadas en el reporte (PNG)
└── requirements.txt
```

## Reproducir el análisis

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scripts/01_clean_and_process.py      # genera output/summary/trips_clean.parquet
python scripts/02_analyze_and_visualize.py  # genera tablas + graficas
```

## Herramientas

Python (pandas, matplotlib, numpy, pyarrow) para limpieza, agregación y visualización; LaTeX para el reporte final en PDF.
