# Caso de estudio 1: ¿Cómo navega un bike-share su éxito repentino? (Cyclistic)

**Rol:** Analista de datos junior, equipo de marketing analytics de Cyclistic
**Pregunta asignada por Lily Moreno (directora de marketing):** ¿Cómo usan los miembros anuales y los ciclistas casuales las bicicletas de Cyclistic de forma diferente?

> Nota de transparencia: Cyclistic es una empresa ficticia usada en el Google Data Analytics Certificate. Para este caso se utilizaron los datos públicos reales de **Divvy** (el sistema de bike-share de Chicago operado por Motivate International Inc., bajo [esta licencia](https://divvybikes.com/data-license-agreement)), tal como indica el propio enunciado del caso.

---

## 1. Ask — Declaración del problema de negocio

Cyclistic tiene dos tipos de clientes: **miembros anuales** (más rentables, según finanzas) y **ciclistas casuales** (pases de un solo viaje o de día). Moreno cree que el crecimiento futuro depende de convertir más ciclistas casuales en miembros anuales, en lugar de atraer clientes completamente nuevos, porque los casuales ya conocen y usan el servicio.

**Tarea de negocio:** identificar patrones de uso que distingan a los miembros anuales de los ciclistas casuales, para que el equipo de marketing pueda diseñar una campaña de conversión casual → miembro, respaldada por datos.

**Stakeholders clave:** Lily Moreno (directora de marketing), el equipo ejecutivo de Cyclistic (aprueba la propuesta final) y el equipo de marketing analytics (mis pares).

**Cómo guían las preguntas la decisión:** el hallazgo de *cuándo, cuánto tiempo y desde dónde* monta cada segmento determina *qué mensaje, en qué canal y en qué momento* debería lanzar marketing para convertir casuales en miembros — esa es la conexión entre el análisis y la decisión de negocio.

---

## 2. Prepare — Fuentes de datos

| Atributo | Detalle |
|---|---|
| Fuente | [Divvy trip data](https://divvy-tripdata.s3.amazonaws.com/index.html), publicada mensualmente por Motivate International Inc. |
| Periodo usado | **12 meses**, junio 2025 – mayo 2026 (los 12 meses más recientes disponibles al momento del análisis) |
| Archivos | 12 CSV mensuales (`202506` a `202605`), ~225 MB comprimidos / ~1.07 GB descomprimidos |
| Filas brutas | 5,848,703 viajes |
| Estructura | 13 columnas: `ride_id`, `rideable_type`, `started_at`, `ended_at`, estación y coordenadas de origen/destino, `member_casual` |
| Licencia | Datos abiertos bajo licencia de Divvy; uso autorizado para análisis no comercial/educativo |

**Evaluación ROCCC:**
- **Reliable (confiable):** sí, es la fuente operativa oficial del sistema (no una muestra ni encuesta).
- **Original:** sí, datos de primera mano generados por el sistema de geolocalización de las bicicletas.
- **Comprehensive (completo):** sí para las variables de uso (tiempo, estación, tipo de bici, tipo de usuario), pero **no incluye** precio pagado, ingresos ni identificador de cliente — por diseño, para proteger privacidad.
- **Current (actual):** sí, son los 12 meses más recientes publicados.
- **Cited:** sí, fuente y licencia documentadas arriba.

**Privacidad:** los datos no contienen información personal identificable; no es posible vincular pases individuales a una misma persona ni inferir si un casual vive dentro del área de servicio. Esto limita el análisis a patrones de comportamiento agregados, no a perfiles individuales.

**Problema de datos detectado durante la descarga:** el archivo `202601-divvy-tripdata.zip` (que por nombre de archivo corresponde a enero 2026) contiene internamente un CSV mal nombrado como `202501-divvy-tripdata.csv`. Se verificó el contenido real por fecha (`started_at`) confirmando que efectivamente corresponde a enero 2026 (con algunos viajes de fin de diciembre 2025); el archivo fue renombrado para mantener consistencia, pero se documenta como un error de nomenclatura del publicador, no de los datos en sí.

---

## 3. Process — Limpieza y transformación

**Herramienta elegida:** Python (pandas + matplotlib), por la capacidad de manejar ~5.8M filas de forma reproducible y documentada en script versionable (alternativa más escalable que hojas de cálculo para este volumen).

**Pasos de limpieza** (script: [`scripts/01_clean_and_process.py`](scripts/01_clean_and_process.py)):

1. Carga de los 12 CSV con tipos de dato explícitos (categorías para `rideable_type`/`member_casual`, fechas parseadas).
2. Creación de `ride_length_min` = `ended_at` − `started_at` (en minutos) y `day_of_week` (1=domingo … 7=sábado, igual convención que `WEEKDAY(fecha,1)` en hojas de cálculo), además de `month` y `hour` para el análisis de estacionalidad y franja horaria.
3. Eliminación de duplicados por `ride_id`.
4. Eliminación de filas con nulos en campos núcleo (`started_at`, `ended_at`, `member_casual`, `rideable_type`).
5. Eliminación de viajes con duración ≤ 0 minutos (error de reloj/estación) o > 24 horas (bicicleta no devuelta / error de sistema, fuera del uso normal de bike-share).

**Resultado de la limpieza:**

| Métrica | Valor |
|---|---|
| Filas originales | 5,848,703 |
| Duplicados por `ride_id` | 35 |
| Nulos en campos núcleo | 0 |
| Duración ≤ 0 min | 29 |
| Duración > 24 h | 5,836 |
| **Filas limpias finales** | **5,842,803** (99.9% retenido) |

**Limitación documentada:** ~21–22% de los viajes no tienen `start_station_name`/`end_station_name` (típico en bicicletas eléctricas sin anclaje fijo), de forma similar entre miembros y casuales (21% vs 22%), por lo que no introduce sesgo relevante en las comparaciones por tipo de usuario, pero sí reduce la base disponible para el ranking de estaciones más populares.

El dataset limpio se guardó en formato Parquet (`output/summary/trips_clean.parquet`) para su reutilización en el paso de análisis.

---

## 4. Analyze — Resumen del análisis

Script: [`scripts/02_analyze_and_visualize.py`](scripts/02_analyze_and_visualize.py). Tablas de soporte en `output/summary/*.csv`.

### 4.1 Volumen y duración general

| Tipo de usuario | % de viajes | Duración promedio | Duración mediana |
|---|---|---|---|
| Miembro anual | 64.1% (3,747,364 viajes) | 12.06 min | 8.59 min |
| Casual | 35.9% (2,095,439 viajes) | 18.87 min | 11.24 min |

Los ciclistas casuales hacen **menos viajes en total, pero cada viaje dura en promedio ~56% más tiempo** que el de un miembro anual.

### 4.2 Patrón semanal

- Los **miembros** concentran su volumen en días entre semana, con picos en martes/miércoles (≈592–594 mil viajes) y duración promedio estable todo la semana (11.6–13.2 min) — coherente con un uso utilitario/de traslado.
- Los **casuales** concentran su volumen en fin de semana (sábado: 431,737 viajes; domingo: 359,373) y su duración promedio también sube los fines de semana (21.2–21.9 min) frente a entre semana (15.7–16.5 min) — coherente con uso recreativo.

### 4.3 Estacionalidad

El uso casual es mucho más sensible a la temporada que el de miembros: de agosto (pico, 337,246 viajes) a enero (valle, 24,656 viajes) los viajes casuales caen **~93%**, mientras que los de miembros caen solo **~75%** en el mismo periodo (452,355 → 112,933). Esto confirma que el segmento casual es predominantemente recreativo/turístico y muy estacional, mientras que el de miembros mantiene una base de uso constante (commuting) incluso en invierno.

### 4.4 Franja horaria

Los miembros muestran un **patrón bimodal claro de hora pico** (7–9 a.m. y 4–6 p.m., típico de traslado al trabajo): a las 8 a.m. hay 3.7 viajes de miembro por cada viaje casual, frente a una proporción general de 1.8 a 1 en todo el dataset. Los casuales, en cambio, distribuyen su volumen de forma más pareja durante el mediodía y la tarde.

### 4.5 Tipo de bicicleta

Ambos segmentos usan mayoritariamente bicicleta eléctrica (casual 68.6%, miembro 65.8%) sobre la clásica; la diferencia entre segmentos es pequeña y no parece un eje de segmentación relevante para esta campaña.

### 4.6 Estaciones más usadas por casuales

Las 10 estaciones de origen más usadas por ciclistas casuales son, en su mayoría, puntos turísticos/de ocio junto al lago: **Navy Pier, DuSable Lake Shore Dr & Monroe St, Michigan Ave & Oak St, Millennium Park, Shedd Aquarium, Theater on the Lake**, entre otras — reforzando el perfil de uso recreativo/turístico de este segmento.

---

## 5. Share — Visualizaciones y hallazgos clave

| Figura | Hallazgo |
|---|---|
| ![Duración promedio por tipo de usuario](output/figures/fig1_avg_duration_by_user_type.png) | Los casuales viajan en promedio ~7 minutos más por viaje que los miembros. |
| ![Viajes por día de la semana](output/figures/fig2_rides_by_day_of_week.png) | Miembros: volumen estable entre semana. Casuales: pico marcado en fin de semana. |
| ![Duración promedio por día de la semana](output/figures/fig3_avg_duration_by_day_of_week.png) | La duración de viaje casual sube los fines de semana; la de miembro se mantiene casi plana toda la semana. |
| ![Estacionalidad mensual](output/figures/fig4_seasonality_by_month.png) | El volumen casual colapsa en invierno mucho más que el de miembros — uso fuertemente ligado al clima/temporada. |
| ![Viajes por hora del día](output/figures/fig5_rides_by_hour.png) | Miembros muestran dos picos claros de "hora de traslado"; casuales tienen una curva más plana centrada en el día. |
| ![Tipo de bicicleta usada](output/figures/fig6_rides_by_bike_type.png) | Ambos segmentos prefieren la bicicleta eléctrica; no es un diferenciador fuerte. |

**Hallazgo central (responde la pregunta de Moreno):** los miembros anuales usan Cyclistic como **medio de transporte utilitario** (viajes cortos, frecuentes, concentrados en horas y días laborales, estables todo el año). Los ciclistas casuales usan Cyclistic como **actividad recreativa/turística** (viajes más largos, concentrados en fin de semana, fuertemente estacionales, y originados en estaciones cerca de atracciones turísticas del lago).

---

## 6. Act — Top 3 recomendaciones

1. **Campaña de conversión "fin de semana" con prueba de membresía.** Dado que el uso casual se concentra en sábado/domingo con viajes más largos, lanzar una oferta de membresía a prueba (p. ej. 1 mes) activada justo después de un viaje de fin de semana vía notificación in-app, mostrando el ahorro frente a pagar pase por pase en sus próximos fines de semana.

2. **Promoción de "asegura tu tarifa antes del verano" en temporada baja (febrero–abril).** Como el volumen casual se multiplica varias veces entre el valle de invierno y el pico de verano, el mejor momento para convertir a un casual recurrente es *antes* de que entre a la temporada alta donde el pago por viaje aún se siente barato. Una campaña dirigida en estos meses, ofreciendo la membresía anual a precio de pre-venta, captura al cliente antes de que normalice el gasto recreativo de verano.

3. **Marketing geolocalizado en las estaciones turísticas de mayor tráfico casual** (Navy Pier, Millennium Park, Shedd Aquarium, Lake Shore Dr, Streeter Dr & Grand Ave). Colocar señalética/códigos QR y activar notificaciones push por geocerca en estas estaciones específicas, con un mensaje enfocado en "convierte tus paseos frecuentes en ahorro anual" — el canal y el lugar correctos para alcanzar al segmento que ya se identificó como recreativo.

### Próximos pasos / datos adicionales útiles

- Cruzar estos hallazgos de comportamiento con datos de **precio/ingreso por tipo de pase** (no disponibles aquí por privacidad) permitiría calcular el punto de equilibrio de viajes al que le conviene a un casual recurrente convertirse en miembro, y usar esa cifra directamente en el mensaje de marketing.
- Una encuesta corta a ciclistas casuales identificados en las estaciones turísticas (pregunta 2 del roadmap: *"¿por qué compraría un casual una membresía anual?"*) complementaría este análisis cuantitativo con motivación cualitativa.

---

## Apéndice — Reproducibilidad

```
Caso 1/
├── data/raw/extracted/        # 12 CSV originales de Divvy (jun 2025 - may 2026)
├── scripts/
│   ├── 01_clean_and_process.py   # limpieza -> output/summary/trips_clean.parquet
│   └── 02_analyze_and_visualize.py  # agregaciones + gráficas
├── output/
│   ├── summary/                # CSV de tablas resumen + estadísticas de limpieza
│   └── figures/                # 6 gráficas PNG usadas en este reporte
└── caso_de_estudio.md          # este reporte
```

Para reproducir: `python3 -m venv .venv && source .venv/bin/activate && pip install pandas matplotlib numpy pyarrow`, luego ejecutar los dos scripts en orden.
