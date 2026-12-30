# Prueba independiente de la revisión de los bordes (script 26)

Generado por `3.3_hiperparametros_subconjunto/pruebas/verificar_26_bordes.py` el 29-12-2026, para la lista A y los conjuntos del script 25. Revisa por otro camino lo que dejó el script 26: rehace la regla de los bordes, las combinaciones nuevas, las medidas, la vara y las decisiones sin las funciones del script, y vuelve a entrenar una vuelta con modelos armados aquí y las respuestas de validación desordenadas.

**Resultado: todas las comprobaciones se cumplen** (23 comprobaciones, 0 fallas, 2311 s).

- Las tablas para los modelos son la versión registrada (versión 1): **sí**.
- Los parámetros del script 26 y los fijos de la 3.2 coinciden con la segunda transcripción: **sí**.
- Cada conjunto y modelo de los scripts 20 y 25 tiene todas sus combinaciones, una mejor y una elegida (80 conjuntos y modelos): **sí**.
- En la carpeta están las combinaciones que da la regla de D90 y D92, escrita aquí, y ninguna otra (27 de la lista A y 83 de los conjuntos): **sí**.
- La información de cada tabla coincide con su nombre: variable, conjunto, modelo, partida, la combinación y sus valores, con hospital, sin ponderar, semilla, versión de las tablas y número de procesadores (H47): **sí**.
- El conjunto de cada tabla es el armado otra vez en esta prueba (la misma firma): **sí**.
- Todas las tablas se hicieron con los scripts 26, 27, 25, 21, 20 y 17 de ahora (la misma huella SHA-256) y con scikit-learn 1.9.0 y XGBoost 3.3.0 (D65): **sí**.
- En XGBoost, las que solo difieren en el número de árboles salieron de la de más árboles, y donde la partida es parte del grupo, su corte dio lo que ya estaba guardado: **sí**.
- Cada ajuste se hizo con los procesadores que corresponden: uno en XGBoost, sin más tiempo de procesador que de reloj (D91), uno en el LASSO y los de la 3.2 en el Random Forest: **sí**.
- Cada tabla tiene exactamente los casos con dato en su variable, cada uno con su pliegue, y probabilidades entre 0 y 1: **sí**.
- Las medidas de reportes/26_bordes.csv y 26_registro.csv son las calculadas otra vez desde las predicciones (AUPRC y AUROC con scikit-learn, juntas y por vuelta; error estándar; Brier; calibración con scipy; casos en 0) (110 tablas): **sí**.
- En el Random Forest, las columnas por pregunta son las de la regla: la parte entera de la raíz por el multiplicador (58 combinaciones): **sí**.
- 26_decisiones.csv tiene un caso por cada conjunto y modelo que se revisa, con sus partidas (74 casos): **sí**.
- La vara (la AUPRC de la elegida más un error estándar de la mejor anterior), la mejor nueva y sus diferencias coinciden con las recalculadas aquí desde las predicciones: **sí**.
- El resultado de cada caso es el de la regla de D90, escrita aquí (7 pasan la vara: REING_30D SIN_FILTRO RF (RF04_COL5), REING_30D SIN_FILTRO XGB (XGB21_ARB3000), REING_30D_CDM SIN_FILTRO RF (RF04_COL5), REING_30D_CDM SIN_FILTRO XGB (XGB21_ARB3000), REING_7D SIN_FILTRO RF (RF04_COL5), REING_7D_CDM HIPOTESIS RF (RF18_CASOS25), REING_7D_CDM SIN_FILTRO RF (RF04_COL5)): **sí**.
- 26_rangos.csv dice dónde cae cada elegida en el rango de cada perilla y si quedó en un extremo (234 filas): **sí**.
- RF, lista A: la partida, entrenada otra vez aquí en la vuelta 1 con las respuestas de validación desordenadas, da lo que guardó el script 20 (REING_7D_CDM A RF13: cambiaron 14236 respuestas; diferencia máxima 1.4e-16): **sí**.
- RF, lista A: la combinación nueva, entrenada otra vez aquí de la misma manera, da lo que guardó el script 26 (REING_7D_CDM A RF13_COL4: cambiaron 14236 respuestas; diferencia máxima 2.2e-16): **sí**.
- XGB, lista A: la combinación nueva, entrenada aquí aparte, sola y con sus propios árboles, da lo que el script 26 leyó de una con más árboles (REING_30D_CDM A XGB21_PROF12: cambiaron 38296 respuestas; diferencia máxima 0.0e+00): **sí**.
- RF, un conjunto: una combinación nueva, entrenada otra vez aquí en la vuelta 1 con las respuestas de validación desordenadas, da lo que guardó el script 26 (REING_7D_CDM FRECUENTES RF13_COL4: cambiaron 14236 respuestas; diferencia máxima 1.9e-16): **sí**.
- XGB, un conjunto: una combinación nueva, entrenada otra vez aquí en la vuelta 1 con las respuestas de validación desordenadas, da lo que guardó el script 26 (REING_7D_CDM SIN_FILTRO XGB21_ARB2000: cambiaron 14236 respuestas; diferencia máxima 0.0e+00): **sí**.
- LR, un conjunto: una combinación nueva, entrenada otra vez aquí en la vuelta 1 con las respuestas de validación desordenadas, da lo que guardó el script 26 (REING_30D_CDM NUCLEO_TRAMOS LR19_C2_15: cambiaron 38296 respuestas; diferencia máxima 0.0e+00): **sí**.
- La prueba corrió entera, sin errores: **sí**.
