# Prueba independiente del ajuste de los hiperparámetros (script 20)

Generado por `3.3_hiperparametros_subconjunto/pruebas/verificar_20_ajuste.py` el 10-12-2026, para XGB, RF. Revisa por otro camino lo que dejó el script 20: rehace las combinaciones, las medidas y la elección sin las funciones del script, y le pide al script que vuelva a entrenar una vuelta con las respuestas de validación desordenadas y con los valores de la 3.2.

**Resultado: todas las comprobaciones se cumplen** (14 comprobaciones, 0 fallas, 1626 s).

- Las tablas para los modelos son la versión registrada (versión 1): **sí**.
- Los parámetros del ajuste y los fijos de la 3.2 coinciden con la segunda transcripción: **sí**.
- Las combinaciones de reportes/20_combinaciones.csv son las sorteadas otra vez (19 valores de C, 20 del Random Forest con [2026, 1] y 50 de XGBoost con [2026, 2]): **sí**.
- Están las tablas de todas las combinaciones de los modelos revisados en las cuatro variables, y ninguna otra (280 tablas): **sí**.
- La información de cada tabla coincide con su nombre: variable, combinación y sus valores, lista A, con hospital, sin ponderar, semilla, versión de las tablas y número de procesadores (H47): **sí**.
- Todas las tablas se hicieron con los scripts 20 y 17 de ahora (la misma huella SHA-256) y con scikit-learn 1.9.0 y XGBoost 3.3.0 (D65): **sí**.
- Cada tabla tiene exactamente los casos con dato en su variable, cada uno con su pliegue, y probabilidades entre 0 y 1: **sí**.
- Las medidas de reportes/20_ajuste.csv y 20_registro.csv son las calculadas otra vez desde las predicciones (AUPRC y AUROC con scikit-learn, juntas y por vuelta; error estándar; Brier; calibración con scipy; casos en 0) (280 combinaciones): **sí**.
- La elección, rehecha con las medidas calculadas otra vez y la regla de D71 a D73, da las mismas marcas MEJOR, DENTRO_DEL_LIMITE y ELEGIDA (8 variables y modelos): **sí**.
- XGB: la vuelta 1 entrenada otra vez, con un modelo armado en esta prueba y las respuestas de validación desordenadas, da las probabilidades guardadas (REING_7D__XGB20: cambiaron 27100 respuestas; diferencia máxima 0.0e+00): **sí**.
- RF: la vuelta 1 entrenada otra vez, con un modelo armado en esta prueba y las respuestas de validación desordenadas, da las probabilidades guardadas (REING_7D__RF12: cambiaron 27100 respuestas; diferencia máxima 1.7e-16): **sí**.
- XGB con los valores de la 3.2, armado en esta prueba sobre las matrices del script, da en la vuelta 1 de REING_7D_CDM las predicciones de la 3.2 (diferencia máxima 0.0e+00): **sí**.
- RF con los valores de la 3.2, armado en esta prueba sobre las matrices del script, da en la vuelta 1 de REING_7D_CDM las predicciones de la 3.2 (diferencia máxima 2.8e-16): **sí**.
- La prueba corrió entera, sin errores: **sí**.
