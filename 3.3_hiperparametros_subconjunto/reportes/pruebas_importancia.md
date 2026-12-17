# Prueba independiente de la importancia por permutación (script 23)

Generado por `3.3_hiperparametros_subconjunto/pruebas/verificar_23_importancia.py` el 17-12-2026. Revisa por otro camino lo que dejó el script 23, sin usar sus funciones: rehace las candidatas, los promedios y los puestos, vuelve a entrenar una vuelta con cada modelo, con y sin hospital, y calcula otra vez varias caídas moviendo los valores en toda la matriz.

**Resultado: todas las comprobaciones se cumplen** (27 comprobaciones, 0 fallas, 2038 s).

- Las tablas para los modelos son la versión registrada (versión 1): **sí**.
- Los parámetros que usa el script 23 coinciden con la segunda transcripción: **sí**.
- Cada elegida de los parámetros es la que el script 20 marcó ELEGIDA (12 variables y modelos): **sí**.
- Están las 24 tablas de importancias y las 12 de predicciones sin hospital, y ninguna más: **sí**.
- Cada tabla dice lo que es: la elegida con sus valores, la lista A, con o sin hospital, la semilla, las cinco repeticiones, los procesadores de la 3.2 (H47) y los scripts de ahora: **sí**.
- Se desordenó cada candidata de la lista de todo el desarrollo, cada grupo y todos los códigos juntos, con su número, cinco veces en cada vuelta, y un código que falta en la lista de una vuelta cae 0 en ella (D76, D77, D80 y D85) (códigos que faltan en la lista de alguna vuelta: 106 veces, en las cuatro variables): **sí**.
- Al desordenar una candidata cambian los mismos casos en los tres modelos y con y sin hospital (el mismo desorden): **sí**.
- Cada tabla de predicciones sin hospital tiene exactamente los casos con dato en su variable, cada uno con su pliegue, y probabilidades entre 0 y 1: **sí**.
- La AUPRC y el AUROC de cada vuelta sin desordenar son los que calcula scikit-learn desde las predicciones guardadas (con hospital, las del script 20): **sí**.
- Los promedios, los errores estándar entre vueltas y las demás columnas de 23_importancias.csv son los calculados otra vez desde las tablas: **sí**.
- El puesto de cada candidata y de cada grupo es el que le toca por su importancia: **sí**.
- 23_registro.csv trae los casos, los códigos de la lista, los desórdenes y los casos vueltos a predecir de cada vuelta; sin hospital hay una columna menos por cada hospital, y el LASSO llegó siempre a la solución: **sí**.
- XGB, con hospital: la vuelta 1 de REING_7D_CDM, entrenada otra vez aquí con un modelo armado en esta prueba y las respuestas de validación desordenadas, da las probabilidades guardadas (cambiaron 14236 respuestas; diferencia máxima 0.0e+00): **sí**.
- XGB, con hospital: las caídas de la vuelta 1 de REING_7D_CDM, calculadas otra vez moviendo los valores en toda la matriz y prediciendo todos los casos, son las guardadas (8 candidatas y grupos, dos repeticiones de cada uno; diferencia máxima 6.1e-16): **sí**.
- XGB, sin hospital: la vuelta 1 de REING_7D_CDM, entrenada otra vez aquí con un modelo armado en esta prueba y las respuestas de validación desordenadas, da las probabilidades guardadas (cambiaron 14236 respuestas; diferencia máxima 0.0e+00): **sí**.
- XGB, sin hospital: las caídas de la vuelta 1 de REING_7D_CDM, calculadas otra vez moviendo los valores en toda la matriz y prediciendo todos los casos, son las guardadas (8 candidatas y grupos, dos repeticiones de cada uno; diferencia máxima 3.3e-16): **sí**.
- RF, con hospital: la vuelta 1 de REING_7D_CDM, entrenada otra vez aquí con un modelo armado en esta prueba y las respuestas de validación desordenadas, da las probabilidades guardadas (cambiaron 14236 respuestas; diferencia máxima 1.7e-16): **sí**.
- RF, con hospital: las caídas de la vuelta 1 de REING_7D_CDM, calculadas otra vez moviendo los valores en toda la matriz y prediciendo todos los casos, son las guardadas (8 candidatas y grupos, dos repeticiones de cada uno; diferencia máxima 3.2e-16): **sí**.
- RF, sin hospital: la vuelta 1 de REING_7D_CDM, entrenada otra vez aquí con un modelo armado en esta prueba y las respuestas de validación desordenadas, da las probabilidades guardadas (cambiaron 14236 respuestas; diferencia máxima 1.7e-16): **sí**.
- RF, sin hospital: las caídas de la vuelta 1 de REING_7D_CDM, calculadas otra vez moviendo los valores en toda la matriz y prediciendo todos los casos, son las guardadas (8 candidatas y grupos, dos repeticiones de cada uno; diferencia máxima 1.2e-10): **sí**.
- LR, con hospital: la vuelta 1 de REING_7D_CDM, entrenada otra vez aquí con un modelo armado en esta prueba y las respuestas de validación desordenadas, da las probabilidades guardadas (cambiaron 14236 respuestas; diferencia máxima 5.6e-16): **sí**.
- LR, con hospital: las caídas de la vuelta 1 de REING_7D_CDM, calculadas otra vez moviendo los valores en toda la matriz y prediciendo todos los casos, son las guardadas (9 candidatas y grupos, dos repeticiones de cada uno; diferencia máxima 2.9e-16): **sí**.
- LR, con hospital: las candidatas con todos sus pesos en 0 tienen caída 0 exacta (D76) (8 en la vuelta 1): **sí**.
- LR, sin hospital: la vuelta 1 de REING_7D_CDM, entrenada otra vez aquí con un modelo armado en esta prueba y las respuestas de validación desordenadas, da las probabilidades guardadas (cambiaron 14236 respuestas; diferencia máxima 4.4e-16): **sí**.
- LR, sin hospital: las caídas de la vuelta 1 de REING_7D_CDM, calculadas otra vez moviendo los valores en toda la matriz y prediciendo todos los casos, son las guardadas (8 candidatas y grupos, dos repeticiones de cada uno; diferencia máxima 2.2e-16): **sí**.
- LR, sin hospital: las candidatas con todos sus pesos en 0 tienen caída 0 exacta (D76) (8 en la vuelta 1): **sí**.
- La prueba corrió entera, sin errores: **sí**.
