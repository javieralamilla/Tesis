# Prueba independiente de los insumos de la 3.3

Generado por `3.3_hiperparametros_subconjunto/pruebas/verificar_19_insumos.py` el 04-12-2026. Revisa por otro camino las listas de referencia, las candidatas, los pares parecidos y los grupos que dejó el script 19: los rehace con pandas, pyarrow y scipy, sin las funciones del script, y le pide al script que calcule todo otra vez con las respuestas desordenadas, para mostrar que no mira el reingreso.

Tablas para los modelos: versión 1.

**Resultado: todas las comprobaciones se cumplen** (13 comprobaciones, 0 fallas).

- Las tablas para los modelos son la versión registrada (versión 1): **sí**.
- Los parámetros del script 19 coinciden con la segunda transcripción: **sí**.
- Cada lista de referencia tiene, en cada variable y vuelta, tantos códigos como la lista A de esa vuelta, sin repetir: **sí**.
- Todos los códigos de las listas de referencia son de la lista sin filtro de todo el desarrollo: **sí**.
- Las más frecuentes coinciden con las armadas otra vez: casos distintos con dato en la variable, contados con pandas, y orden por casos y luego alfabético: **sí**.
- Las listas al azar coinciden con las sorteadas otra vez con las semillas [2026, 1] a [2026, 5]: **sí**.
- Las candidatas son las 30 variables (29 sin hospital) y los códigos de la lista A de todo el desarrollo, con su clase, sus columnas, sus casos y las vueltas cuya lista los trae: **sí**.
- Los pares que forman grupo (Spearman, V de Cramér y phi de 0,7 o más) son los calculados otra vez, con los mismos valores: **sí**.
- Los parecidos entre familias que se informan aparte son los calculados otra vez, con los mismos valores: **sí**.
- Los grupos son las componentes conexas de esos pares, con y sin hospital, numerados desde 1 en el orden de su primera candidata (grupos: REING_7D con hospital 8; REING_7D sin hospital 7; REING_7D_CDM con hospital 4; REING_7D_CDM sin hospital 3; REING_30D con hospital 10; REING_30D sin hospital 9; REING_30D_CDM con hospital 6; REING_30D_CDM sin hospital 5): **sí**.
- Con las respuestas desordenadas, el script deja exactamente las mismas listas, candidatas y pares: no mira el reingreso (cambiaron 761.872 respuestas): **sí**.
- Lo que el script calcula ahora es lo que guardó (las dos tablas y los pares): **sí**.
- La prueba corrió entera, sin errores: **sí**.
