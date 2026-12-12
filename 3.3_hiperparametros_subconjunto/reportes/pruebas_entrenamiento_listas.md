# Prueba independiente del entrenamiento con los valores elegidos (script 21)

Generado por `3.3_hiperparametros_subconjunto/pruebas/verificar_21_entrenamiento.py` el 12-12-2026, etapa listas, para LR, RF, XGB. Revisa por otro camino lo que dejó el script 21: rehace las elegidas, las listas y las medidas sin las funciones del script, vuelve a entrenar una vuelta con las respuestas de validación desordenadas y comprueba que con la lista A dé lo mismo que el script 20.

**Resultado: todas las comprobaciones se cumplen** (18 comprobaciones, 0 fallas, 2754 s).

- Las tablas para los modelos son la versión registrada (versión 1): **sí**.
- Los parámetros del script 21 y los fijos de la 3.2 coinciden con la segunda transcripción: **sí**.
- Cada elegida de los parámetros es la que el script 20 marcó ELEGIDA, con sus valores de 20_combinaciones.csv (12 variables y modelos): **sí**.
- Las listas de referencia del script 19 tienen en cada vuelta los códigos de la A de esa vuelta y salen de la sin filtro (D75): **sí**.
- Están las tablas de todos los modelos revisados, y ninguna otra (96 tablas): **sí**.
- La información de cada tabla coincide con su nombre: etapa, variable, modelo, lista o subconjunto, la elegida y sus valores, con hospital, sin ponderar, semilla, versión de las tablas y número de procesadores (H47): **sí**.
- La lista (o el subconjunto) de cada tabla es la armada otra vez en esta prueba (la misma firma): **sí**.
- Todas las tablas se hicieron con los scripts 21, 20 y 17 de ahora (la misma huella SHA-256) y con scikit-learn 1.9.0 y XGBoost 3.3.0 (D65): **sí**.
- Cada tabla tiene exactamente los casos con dato en su variable, cada uno con su pliegue, y probabilidades entre 0 y 1: **sí**.
- Las medidas de reportes/21_resultados.csv y 21_registro.csv son las calculadas otra vez desde las predicciones (AUPRC y AUROC con scikit-learn, juntas y por vuelta; error estándar; Brier; calibración con scipy; casos en 0) (96 tablas): **sí**.
- En cada vuelta, el registro trae los códigos de la lista (o las columnas del subconjunto) contados otra vez en esta prueba: **sí**.
- LR: la vuelta 1 entrenada otra vez aquí, uno tras otro, con un modelo armado en esta prueba y las respuestas de validación desordenadas, da las probabilidades guardadas (REING_7D_CDM LR FRECUENTES: cambiaron 14236 respuestas; diferencia máxima 0.0e+00): **sí**.
- RF: la vuelta 1 entrenada otra vez aquí, uno tras otro, con un modelo armado en esta prueba y las respuestas de validación desordenadas, da las probabilidades guardadas (REING_7D_CDM RF FRECUENTES: cambiaron 14236 respuestas; diferencia máxima 1.7e-16): **sí**.
- XGB: la vuelta 1 entrenada otra vez aquí, uno tras otro, con un modelo armado en esta prueba y las respuestas de validación desordenadas, da las probabilidades guardadas (REING_7D_CDM XGB FRECUENTES: cambiaron 14236 respuestas; diferencia máxima 0.0e+00): **sí**.
- LR: con la lista A y los valores de la elegida, la vuelta 1 de REING_7D_CDM da las predicciones de la elegida del script 20 (LR12: diferencia máxima 0.0e+00): **sí**.
- RF: con la lista A y los valores de la elegida, la vuelta 1 de REING_7D_CDM da las predicciones de la elegida del script 20 (RF13: diferencia máxima 1.7e-16): **sí**.
- XGB: con la lista A y los valores de la elegida, la vuelta 1 de REING_7D_CDM da las predicciones de la elegida del script 20 (XGB20: diferencia máxima 0.0e+00): **sí**.
- La prueba corrió entera, sin errores: **sí**.
