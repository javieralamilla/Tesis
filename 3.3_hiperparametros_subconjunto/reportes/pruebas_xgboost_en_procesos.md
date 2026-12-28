# Prueba independiente del XGBoost con un procesador por ajuste (script 27)

Generado por `3.3_hiperparametros_subconjunto/pruebas/verificar_27_xgboost_en_procesos.py` el 27-12-2026, para los conjuntos K10, NUCLEO, HIPOTESIS, SIN_FILTRO, FRECUENTES. Revisa por otro camino lo que dejó el script 27: compara el control con las tablas del script 20 caso por caso y revisa cómo dice cada tabla que se entrenó; y vuelve a entrenar cuatro vueltas, una tras otra, con un modelo armado aquí y las respuestas de validación desordenadas.

**Resultado: todas las comprobaciones se cumplen** (14 comprobaciones, 0 fallas, 545 s).

- Las tablas para los modelos son la versión registrada (versión 1): **sí**.
- Los parámetros que usa XGBoost y las carpetas coinciden con la segunda transcripción: **sí**.
- La combinación del control de cada variable es la que el script 20 marcó ELEGIDA (XGB20, XGB20, XGB21, XGB21): **sí**.
- Hay una tabla del control por variable, y ninguna otra: **sí**.
- Cada tabla del control se hizo con los scripts 27, 20 y 17 de ahora (la misma huella SHA-256), con la combinación, la semilla y la lista de su nombre, un procesador por ajuste, XGBoost 3.3.0 y frente a la tabla del script 20 de ahora: **sí**.
- Cada tabla del control tiene exactamente los casos con dato en su variable, cada uno con su pliegue, y probabilidades entre 0 y 1: **sí**.
- Comparadas aquí caso por caso, las 20 vueltas con un procesador dan las probabilidades del script 20 (mayor diferencia, 0.0e+00; cambian 0 de 12270885 casos): **sí**.
- reportes/27_control.csv trae las 20 vueltas, con lo que se calcula aquí y los segundos de 20_registro.csv: **sí**.
- En los conjuntos revisados están todas las combinaciones de XGBoost (900 del script 27 y 0 del 25): **sí**.
- Cada tabla del script 27 dice cómo se entrenó: su huella de ahora, un procesador por ajuste, cinco tiempos de procesador que no pasan de los de reloj, y los valores de su combinación: **sí**.
- Ninguna tabla del script 27 es anterior al control: **sí**.
- La vuelta 1 del control entrenada otra vez aquí, con un modelo armado en esta prueba, da las probabilidades guardadas (REING_7D_CDM A XGB20 vuelta 1: 0.0e+00, con 14236 respuestas cambiadas): **sí**.
- 3 ajustes sorteados entre los del script 27, entrenados otra vez aquí, uno tras otro, dan las probabilidades guardadas (REING_7D_CDM K10 XGB33 vuelta 3: 0.0e+00, con 14152 respuestas cambiadas; REING_30D FRECUENTES XGB19 vuelta 2: 0.0e+00, con 72752 respuestas cambiadas; REING_30D_CDM NUCLEO XGB17 vuelta 5: 0.0e+00, con 38358 respuestas cambiadas): **sí**.
- La prueba corrió entera, sin errores: **sí**.
