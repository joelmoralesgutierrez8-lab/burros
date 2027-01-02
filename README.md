# Calendario de quemas en México, 2000 a 2025

Une las detecciones de fuego de dos satélites de la NASA, MODIS y VIIRS, en una sola serie comparable por estado y por mes.

**[Abrir el mapa](https://joelmoralesgutierrez8-lab.github.io/calendario-quemas-mexico/)** · [Procedimiento matemático (PDF)](reporte/Extenso_procedimiento_matematico_y_estadistico.pdf)

**Resultado:** en años que no se usaron para calibrar (2020 a 2025), el total anual del país difiere 2.1 % de lo que observó MODIS.

![Factor VIIRS a MODIS y densidad de focos por celda, 2012 a 2025](figuras/mapas_factor_densidad_2012_2025.png)

NASA Space Apps Challenge 2026, reto *Harmonization of MODIS and VIIRS Hot Spots*. Equipo Burros Biónicos.

## Problema

VIIRS ve focos más pequeños que MODIS, así que cuenta varias veces más. Si se pegan las dos series, parece que los incendios se dispararon en 2012, cuando solo cambió el sensor. Para comparar años hace falta una unidad común.

## Datos

| Fuente | Periodo | Uso |
|---|---|---|
| NASA FIRMS, MODIS (Terra y Aqua) | nov. 2000 a dic. 2025 | Referencia: 1.49 millones de detecciones |
| NASA FIRMS, VIIRS S-NPP 375 m | ene. 2012 a dic. 2025 | 3.24 millones de detecciones |
| geoBoundaries (gbOpen, ADM1) | | Límites estatales |

Solo se usan focos de vegetación (`type == 0`) con confianza nominal o alta. Las series ya armonizadas están en [`datos_armonizados/`](datos_armonizados/): por día, por mes y los factores de calibración.

## Método

La unidad es el *foco equivalente a MODIS*. Cada detección de VIIRS se multiplica por un factor que depende del estado $s$ y del mes $m$, calibrado con 2012 a 2019, cuando los dos sensores operaban a la vez:

$$\widetilde{k}_{m,s} = \frac{\sum_y M_{y,m,s} + \tau\,\widehat{k}_{\mathrm{nac},m}}{\sum_y V_{y,m,s} + \tau}, \qquad \tau = 100$$

El término $\tau$ acerca al factor nacional los estados con pocos focos, donde la razón directa sería inestable. Se probaron y se descartaron un factor único, un factor mensual nacional y la fusión de píxeles a 1 km.

El pronóstico toma el promedio de la misma fecha (± 14 días) en los 12 años anteriores y lo ajusta con el nivel de los últimos 28 días.

## Resultados

Error absoluto ponderado (WAPE) contra lo observado por MODIS:

| Prueba | Estado y mes | País y mes | País y año |
|---|---:|---:|---:|
| Un año fuera, 2012 a 2019 | 12.9 % | 3.7 % | 1.3 % |
| **Años no vistos, 2020 a 2025** | **14.5 %** | **5.4 %** | **2.1 %** |
| Factor único, años no vistos | 21.3 % | 8.2 % | 3.3 % |

Pronóstico nacional, evaluado hacia atrás en 2020 a 2025:

| Horizonte | Este modelo | Climatología simple | Año anterior |
|---|---:|---:|---:|
| Diario | 30.9 % | 31.3 % | 37.3 % |
| Semanal | 24.8 % | 24.3 % | 31.3 % |
| Mensual | 17.9 % | 17.5 % | 26.1 % |

**El pronóstico empata con la climatología simple.** Sí mejora a repetir el año anterior. El aporte del proyecto es la serie armonizada, no el modelo de pronóstico.

## Limitaciones

- **Un foco no es un incendio** ni un área quemada: es un píxel con una anomalía térmica.
- **Por celda el error es mayor.** El factor se calibra por estado; en celdas de 0.25°, el 90 % central va de 0.60 a 1.73 veces lo observado por MODIS.
- **La etapa 2000 a 2002 es la más incierta,** porque solo operaba Terra y se escaló.
- **La órbita de Terra y Aqua ha derivado** y puede afectar la comparación en los años recientes.
- **Los scripts de ajuste del pronóstico** (`11`, `12` y `13`) no están en el repositorio. La tabla de pronóstico sale del PDF y todavía no se puede recalcular desde aquí.

## Reproducibilidad

Con el CSV publicado se recalculan los errores de 2020 a 2025 en menos de un minuto:

```bash
git clone https://github.com/joelmoralesgutierrez8-lab/calendario-quemas-mexico.git
cd calendario-quemas-mexico
pip install pandas numpy pytest
python -m pytest -q tests
```

Para ver la app en tu equipo: `python -m http.server 8000 -d docs` y abre `http://localhost:8000`.

Para regenerar las series desde FIRMS hacen falta los archivos parquet y el límite detallado de geoBoundaries (`pip install pyarrow geopandas shapely`):

```bash
python pipeline/01_load.py <carpeta_con_parquet> data/all_points.parquet
python pipeline/03_footprints.py data/all_points.parquet geo/mex_adm1_full.geojson data/points_state.parquet
python pipeline/07_build.py data/points_state.parquet geo/mex_adm1_full.geojson out
python pipeline/08_validation.py data/points_state.parquet out/app_data/validacion.json
```

| Carpeta | Contenido |
|---|---|
| `docs/` | Aplicación web, sin dependencias |
| `pipeline/` | Carga, armonización y validación |
| `datos_armonizados/` | Series y factores en CSV |
| `reporte/` | Procedimiento en LaTeX y PDF |
| `tests/` | Prueba que recalcula el error publicado |

## Equipo

Marcos Rodolfo Macías Mondragón, Lina Ariel Limón Cortés, Joel Morales Gutiérrez y Alejandro David Zacatelco Escobar. Instituto Politécnico Nacional, campus Puebla (UPIIAP). [Repositorio inicial del equipo](https://github.com/Stroper-Flame/NSAC-2026_Harmonization-of-MODIS-and-VIIRS-Hot-Spots_Burros-Bionicos).

Datos: NASA FIRMS y geoBoundaries.
