# Prueba independiente de las métricas de la 3.3 (script 22)

Generado por `3.3_hiperparametros_subconjunto/pruebas/verificar_22_metricas.py` el 18-12-2026. Revisa por otro camino lo que dejó el script 22: las áreas y el Brier con scikit-learn, la calibración con scipy, los remuestreos con la receta de D63 escrita aquí, y las comparaciones, sus veredictos y sus lecturas con una segunda transcripción de D64, D75 y D79.

Tablas para los modelos: versión 1. Tablas de métricas revisadas: 204 (ajuste 12, listas 96, subconjuntos 84, sin_hospital 12).

**Resultado: todas las comprobaciones se cumplen** (19 comprobaciones, 0 fallas, 120 s).

- Las tablas para los modelos son la versión registrada (versión 1): **sí**.
- Los parámetros que usa el script 22 coinciden con la segunda transcripción y la semilla es 2026 (distintos: ninguno): **sí**.
- Las elegidas de los parámetros son las que el script 20 marcó ELEGIDA (distintas: ninguna): **sí**.
- La información de cada tabla de predicciones es la que debe tener (elegida, lista o subconjunto y su firma, hospital, semilla, versión y procesadores) (204 tablas; distintas: ninguna): **sí**.
- Hay una tabla de métricas por cada tabla de predicciones, y ninguna de más (204 de 204; sin métricas: ninguna; de más: ninguna): **sí**.
- Cada tabla de métricas se hizo con las predicciones y los scripts 22 y 18 de ahora (las mismas huellas) (distintas: ninguna): **sí**.
- Cada tabla de métricas tiene el valor sin remuestreo y los 1000 remuestreos, sin valores vacíos (distintas: ninguna): **sí**.
- Los remuestreos por paciente, rehechos aquí, son los de todas las tablas de la 3.3 y de la 3.2 (lista de pacientes y primer remuestreo) (3.3: 1 huellas; 3.2: 1 huellas): **sí**.
- Cada tabla de predicciones tiene exactamente los casos con dato en su variable, cada uno con su pliegue (distintas: ninguna): **sí**.
- Sin remuestreo, la AUPRC, el AUROC, el Brier y la prevalencia coinciden con scikit-learn (204 tablas; distintas: ninguna): **sí**.
- Los casos, los reingresos, los casos con probabilidad 0 y sus reingresos coinciden con un recuento (distintas: ninguna): **sí**.
- Sin remuestreo, el intercepto y la pendiente, en general y de cada año, coinciden con scipy (distintas: ninguna): **sí**.
- El primer y el último remuestreo, rehechos desde cero, dan las métricas guardadas en todas las tablas (408 remuestreos; distintas: ninguna): **sí**.
- Cada valor e intervalo de 22_metricas.csv coincide con el recalculado aquí (8976 filas, se esperaban 8976; distintas: ninguna): **sí**.
- 22_comparaciones.csv tiene exactamente las comparaciones posibles con las tablas que hay (420 filas; faltan 0, sobran 0): **sí**.
- Los valores, los intervalos, los márgenes y las caídas por vuelta de 22_comparaciones.csv coinciden con los recalculados aquí (distintas: ninguna): **sí**.
- Los veredictos de D64, D75 y D79, el aporte del filtro y las lecturas coinciden con la segunda transcripción de las reglas (distintos: ninguna): **sí**.
- Cada comparación junta tablas con los mismos casos (distintas: ninguna): **sí**.
- La prueba corrió entera, sin errores: **sí**.
