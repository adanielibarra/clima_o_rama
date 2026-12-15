# Clima-o-rama

Plugin de QGIS (3.28 o superior): pinchas un punto en el mapa y te da su climograma, los meses secos y el clima de Köppen-Geiger explicado paso a paso, con datos de NASA POWER. Vale para todo el mundo. Interfaz en español e inglés. Sin dependencias extra.

Autores: Daniel Ibarra-Marinas, Alejandro Fenollar-Rueda y Alejandra Alemán-Báez.

## Instalar

QGIS, Complementos, Administrar e instalar, Instalar a partir de ZIP.

## Pestañas

| Pestaña | Qué hace |
|---|---|
| (portada) | Créditos |
| Inicio | Instrucciones, idioma |
| 1 · Punto | Punto en el mapa o coordenadas, periodo, altitud automática (Copernicus DEM) con corrección opcional; un ejemplo de cada uno de los 30 tipos de clima |
| 2 · Climograma | Barras y línea (P = 2T) o Walter-Lieth; clasificación paso a paso |
| 3 · Comparar | Dos sitios con la misma escala |
| 4 · Exportar | PNG, SVG, PDF, Excel con el climograma dentro, CSV, GeoPackage, capa de puntos con los colores de Köppen |

## Límites

- Los datos son un reanálisis (MERRA-2, celdas de 0,5° × 0,625°), no una estación. En montaña y en costa pueden alejarse mucho de la realidad.
- La corrección por altitud solo toca la temperatura.

## Referencias

- Beck, H. E. et al. (2018). Scientific Data, 5, 180214. https://doi.org/10.1038/sdata.2018.214
- Rubel, F., Brugger, K., Haslinger, K. y Auer, I. (2017). Meteorologische Zeitschrift. https://doi.org/10.1127/metz/2016/0816
- Peel, M. C., Finlayson, B. L. y McMahon, T. A. (2007). Hydrology and Earth System Sciences, 11, 1633-1644. https://doi.org/10.5194/hess-11-1633-2007
- Datos: NASA POWER, https://power.larc.nasa.gov/ ; nombres de ciudades, GeoNames (CC BY 4.0, con cambios); altitud, Copernicus DEM GLO-30 (ESA)

Licencia: GPL-2.0 o posterior.
