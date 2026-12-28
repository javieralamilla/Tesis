# Prueba independiente del ajuste de cada conjunto (script 25)

Generado por `3.3_hiperparametros_subconjunto/pruebas/verificar_25_ajuste_conjuntos.py` el 27-12-2026, para los conjuntos K10, NUCLEO, HIPOTESIS, A_TRAMOS, K10_TRAMOS, NUCLEO_TRAMOS, HIPOTESIS_TRAMOS, SIN_FILTRO, FRECUENTES y los modelos LR, XGB, RF. Revisa por otro camino lo que dejó el script 25: rehace los conjuntos, las medidas, las elecciones y los veredictos sin las funciones del script, compara con el script 21 y vuelve a entrenar una vuelta, con los tramos armados aquí y las respuestas de validación desordenadas.

**Resultado: todas las comprobaciones se cumplen** (24 comprobaciones, 0 fallas, 331 s).

- Las tablas para los modelos son la versión registrada (versión 1): **sí**.
- Los parámetros del script 25 y los fijos de la 3.2 coinciden con la segunda transcripción: **sí**.
- Cada elegida de los parámetros es la que el script 20 marcó ELEGIDA, con sus valores de 20_combinaciones.csv (12 de 12): **sí**.
- Cada conjunto se arma desde las tablas de los scripts 14, 19 y 24 (y las cinco de la hipótesis, de la transcripción): **sí**.
- Las cinco de la hipótesis son variables candidatas en las cuatro definiciones: **sí**.
- Están las tablas de todas las combinaciones de los conjuntos y modelos revisados, y ninguna otra (1868 tablas): **sí**.
- La información de cada tabla coincide con su nombre: variable, conjunto, forma, modelo, la combinación y sus valores, con hospital, sin ponderar, semilla, versión de las tablas y número de procesadores (H47): **sí**.
- El conjunto de cada tabla es el armado otra vez en esta prueba (la misma firma): **sí**.
- Todas las tablas se hicieron con los scripts 25, 21, 20 y 17 de ahora (la misma huella SHA-256) y con scikit-learn 1.9.0 y XGBoost 3.3.0 (D65): **sí**.
- Cada tabla tiene exactamente los casos con dato en su variable, cada uno con su pliegue, y probabilidades entre 0 y 1: **sí**.
- Las medidas de reportes/25_ajuste.csv y 25_registro.csv son las calculadas otra vez desde las predicciones (AUPRC y AUROC con scikit-learn, juntas y por vuelta; error estándar; Brier; calibración con scipy; casos en 0) (1868 tablas; 156 del LASSO, sin pendiente en el script y todas fuera del límite, por ejemplo REING_30D A_TRAMOS LR01, REING_30D A_TRAMOS LR02, REING_30D A_TRAMOS LR03): **sí**.
- La regla de D71 a D73, escrita aquí, elige en cada conjunto y modelo la combinación marcada ELEGIDA en 25_ajuste.csv (68 conjuntos y modelos): **sí**.
- Con la combinación elegida por el script 20, el K10, el núcleo, la sin filtro y las más frecuentes dan las predicciones del script 21 (42 tablas; diferencia máxima 6.7e-16): **sí**.
- LR: la vuelta 1 entrenada otra vez aquí, uno tras otro, con un modelo armado en esta prueba y los tramos rehechos aquí desde la tabla de casos y las respuestas de validación desordenadas, da las probabilidades guardadas (REING_7D_CDM HIPOTESIS_TRAMOS LR12: cambiaron 14236 respuestas; diferencia máxima 4.2e-17): **sí**.
- XGB: la vuelta 1 entrenada otra vez aquí, uno tras otro, con un modelo armado en esta prueba y las respuestas de validación desordenadas, da las probabilidades guardadas (REING_7D_CDM HIPOTESIS XGB35: cambiaron 14236 respuestas; diferencia máxima 0.0e+00): **sí**.
- RF: la vuelta 1 entrenada otra vez aquí, uno tras otro, con un modelo armado en esta prueba y las respuestas de validación desordenadas, da las probabilidades guardadas (REING_7D_CDM HIPOTESIS RF18: cambiaron 14236 respuestas; diferencia máxima 8.3e-17): **sí**.
- Hay una tabla de métricas por cada modelo completo y cada elegida de los conjuntos revisados, y ninguna de más (80 tablas): **sí**.
- Cada tabla de métricas se hizo con las predicciones de ahora (la misma huella), 1.000 remuestreos y la semilla 2026: **sí**.
- Las métricas del modelo completo son las del script 22 (si están): los mismos remuestreos dan lo mismo (12 tablas comparadas): **sí**.
- 25_comparaciones.csv tiene exactamente las comparaciones posibles con las tablas de métricas que hay (136 filas): **sí**.
- Los valores, los intervalos, los márgenes y las caídas por vuelta de 25_comparaciones.csv coinciden con los recalculados aquí: **sí**.
- Los veredictos de D64, D75 y D79 y las lecturas coinciden con la segunda transcripción de las reglas: **sí**.
- Cada comparación junta tablas con los mismos casos: **sí**.
- La prueba corrió entera, sin errores: **sí**.
