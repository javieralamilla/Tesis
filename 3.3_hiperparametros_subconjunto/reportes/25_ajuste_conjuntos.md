# Ajuste de los hiperparámetros de cada conjunto (script 25)

Última ejecución: etapa `metricas`, el 2026-12-27 13:53, en 37,5 minutos. Commit del código: `0c4251d` (cambios sin confirmar en los scripts o las reglas de la 3.2 o la 3.3: NO). Tablas para los modelos: versión 1 del 2026-11-03. Python 3.14.5, numpy 2.5.3, pandas 3.0.3, scipy 1.18.1, scikit-learn 1.9.0, XGBoost 3.3.0. Semilla 2026; hasta 50 procesadores; el LASSO, hasta 40 ajustes a la vez. Con hospital y sin ponderar, en los cinco pliegues por paciente (D52).

Responde a la revisión del profesor guía del 19 de diciembre de 2026 (D87): cada conjunto se ajusta con el mismo protocolo que la lista A (las combinaciones y la regla del script 20) y se compara con el modelo completo, que es la elegida del script 20 con la lista A. Ninguna cifra sale del conjunto de prueba. LASSO es la regresión logística con penalización L1.

## 1. Verificaciones

- ✓ Cada conjunto prueba las combinaciones del script 20, con sus mismos códigos y valores (D71 a D73), y las elegidas del script 20 son las marcadas en 20_ajuste.csv
- ✓ Las listas de referencia tienen en cada vuelta los códigos de la A de esa vuelta y salen de la sin filtro (D75); la sin filtro es la de todo el desarrollo (D53)
- ✓ Cada vuelta usa la lista calculada sin su pliegue (la sin filtro, la de todo desarrollo) (D53)
- ✓ Entrenamiento y validación no comparten casos ni pacientes (D52)
- ✓ La matriz tiene las columnas esperadas: 13 numéricas, 3 sí/no, los valores de las categorías y los códigos de la lista
- ✓ Cada código vale 0 o 1 en cada caso
- ✓ Las medianas, los promedios, las desviaciones y las proporciones salen solo del entrenamiento (recalculadas desde las tablas)
- ✓ Entran solo las columnas predictoras (sin HOSPITAL en los entrenamientos sin hospital) y los códigos de la lista; nunca identificadores, pliegue, año ni variables objetivo
- ✓ En el LASSO con tramos, cada numérica entra con una columna sí/no por tramo, cortada en los deciles del entrenamiento de su vuelta (los mismos tramos rehechos desde los valores originales), con un solo tramo por caso y ningún tramo vacío en el entrenamiento
- ✓ Cada modelo se entrenó con los valores de su combinación y los fijos de la 3.2, sin ponderar (D62 y D61), leídos de vuelta desde el modelo
- ✓ Cada caso con dato tiene exactamente una probabilidad, de la vuelta en que estuvo en validación
- ✓ Las probabilidades están entre 0 y 1, sin valores vacíos
- ✓ La AUPRC y el AUROC de las predicciones juntas coinciden con las funciones de scikit-learn
- ✓ Cada subconjunto entra con exactamente las columnas de sus candidatas, las mismas en las cinco vueltas (D79 y D80)
- ✓ La información de cada tabla de predicciones es la esperada: la combinación, el conjunto y su firma, con hospital, la semilla, la versión de las tablas y los procesadores (H47) (80 tablas)
- ✓ Cada tabla de predicciones tiene exactamente los casos con dato en su variable, cada uno con su pliegue, y probabilidades entre 0 y 1 (80 tablas)
- ✓ Sin remuestreo, la AUPRC, el AUROC y el Brier coinciden con las funciones de scikit-learn (80 tablas)
- ✓ La calibración (general y por año) llegó a la solución sin remuestreo y en todos los remuestreos (80 tablas)
- ✓ Los remuestreos por paciente son los mismos en todas las tablas, y los del script 22 (la misma huella de la lista de pacientes y del primer remuestreo, D63)
- ✓ Las métricas del modelo completo calculadas aquí son las del script 22 (los mismos remuestreos dan los mismos valores) (12 tablas del script 22)
- ✓ Cada comparación junta dos tablas con los mismos casos

Combinaciones guardadas: 1868 de 1868. Una combinación se guarda solo si pasa todas las verificaciones de su vuelta y de sus predicciones.

## 2. Los conjuntos

El K10 y el núcleo son los del script 24 (H52); el núcleo de una definición que es igual a su K10 no se entrena otra vez. Las cinco de la hipótesis son las de la propuesta: `HOSP_PREVIAS`, `INDICE_COMORBILIDAD`, `ESTADIA`, `CDM`, `EDAD`. La sin filtro y las más frecuentes son las del script 19 (D75). En los conjuntos con tramos, cada numérica del LASSO entra en hasta 10 tramos, cortados en los deciles del entrenamiento de cada vuelta; los cortes repetidos se juntan.

| Variable | Conjunto | Candidatas | Códigos en las vueltas 1 a 5 | Tramos de cada numérica (vuelta 1) |
|---|---|---|---|---|
| `REING_7D` | K10 | 10 | 0, 0, 0, 0, 0 | — |
| `REING_7D` | NUCLEO | igual a K10: no se entrena |  |  |
| `REING_7D` | HIPOTESIS | 5 | 0, 0, 0, 0, 0 | — |
| `REING_7D` | A_TRAMOS | todas las de la lista | 117, 113, 109, 113, 114 | ESTADIA 8; PESO_GRD 10; HOSP_PREVIAS 3; HOSP_PREVIAS_NO_PLANIF 3; CMA_PREVIAS 2; SESIONES_PREVIAS 2; EDAD 10; INDICE_COMORBILIDAD 6; DIAS_ULTIMA_HOSP 3; N_DIAGNOSTICOS 8; N_PROCEDIMIENTOS 10; SEVERIDAD 3; RIESGO_MORTALIDAD 3 |
| `REING_7D` | K10_TRAMOS | 10 | 0, 0, 0, 0, 0 | ESTADIA 8; PESO_GRD 10; HOSP_PREVIAS_NO_PLANIF 3; EDAD 10; DIAS_ULTIMA_HOSP 3 |
| `REING_7D` | NUCLEO_TRAMOS | igual a K10_TRAMOS: no se entrena |  |  |
| `REING_7D` | HIPOTESIS_TRAMOS | 5 | 0, 0, 0, 0, 0 | ESTADIA 8; HOSP_PREVIAS 3; EDAD 10; INDICE_COMORBILIDAD 6 |
| `REING_7D` | SIN_FILTRO | todas las de la lista | 7184, 7184, 7184, 7184, 7184 | — |
| `REING_7D` | FRECUENTES | todas las de la lista | 117, 113, 109, 113, 114 | — |
| `REING_7D_CDM` | K10 | 10 | 0, 0, 0, 0, 0 | — |
| `REING_7D_CDM` | NUCLEO | igual a K10: no se entrena |  |  |
| `REING_7D_CDM` | HIPOTESIS | 5 | 0, 0, 0, 0, 0 | — |
| `REING_7D_CDM` | A_TRAMOS | todas las de la lista | 59, 56, 54, 53, 56 | ESTADIA 9; PESO_GRD 10; HOSP_PREVIAS 3; HOSP_PREVIAS_NO_PLANIF 3; CMA_PREVIAS 2; SESIONES_PREVIAS 2; EDAD 10; INDICE_COMORBILIDAD 7; DIAS_ULTIMA_HOSP 3; N_DIAGNOSTICOS 9; N_PROCEDIMIENTOS 10; SEVERIDAD 3; RIESGO_MORTALIDAD 3 |
| `REING_7D_CDM` | K10_TRAMOS | 10 | 0, 0, 0, 0, 0 | ESTADIA 9; PESO_GRD 10; HOSP_PREVIAS_NO_PLANIF 3; EDAD 10; DIAS_ULTIMA_HOSP 3 |
| `REING_7D_CDM` | NUCLEO_TRAMOS | igual a K10_TRAMOS: no se entrena |  |  |
| `REING_7D_CDM` | HIPOTESIS_TRAMOS | 5 | 0, 0, 0, 0, 0 | ESTADIA 9; HOSP_PREVIAS 3; EDAD 10; INDICE_COMORBILIDAD 7 |
| `REING_7D_CDM` | SIN_FILTRO | todas las de la lista | 6975, 6975, 6975, 6975, 6975 | — |
| `REING_7D_CDM` | FRECUENTES | todas las de la lista | 59, 56, 54, 53, 56 | — |
| `REING_30D` | K10 | 11 | 0, 0, 0, 0, 0 | — |
| `REING_30D` | NUCLEO | 10 | 0, 0, 0, 0, 0 | — |
| `REING_30D` | HIPOTESIS | 5 | 0, 0, 0, 0, 0 | — |
| `REING_30D` | A_TRAMOS | todas las de la lista | 423, 425, 422, 419, 425 | ESTADIA 8; PESO_GRD 10; HOSP_PREVIAS 3; HOSP_PREVIAS_NO_PLANIF 3; CMA_PREVIAS 2; SESIONES_PREVIAS 2; EDAD 10; INDICE_COMORBILIDAD 6; DIAS_ULTIMA_HOSP 3; N_DIAGNOSTICOS 8; N_PROCEDIMIENTOS 10; SEVERIDAD 3; RIESGO_MORTALIDAD 3 |
| `REING_30D` | K10_TRAMOS | 11 | 0, 0, 0, 0, 0 | ESTADIA 8; PESO_GRD 10; HOSP_PREVIAS 3; HOSP_PREVIAS_NO_PLANIF 3; EDAD 10; DIAS_ULTIMA_HOSP 3 |
| `REING_30D` | NUCLEO_TRAMOS | 10 | 0, 0, 0, 0, 0 | ESTADIA 8; PESO_GRD 10; HOSP_PREVIAS_NO_PLANIF 3; EDAD 10; DIAS_ULTIMA_HOSP 3 |
| `REING_30D` | HIPOTESIS_TRAMOS | 5 | 0, 0, 0, 0, 0 | ESTADIA 8; HOSP_PREVIAS 3; EDAD 10; INDICE_COMORBILIDAD 6 |
| `REING_30D` | SIN_FILTRO | todas las de la lista | 7116, 7116, 7116, 7116, 7116 | — |
| `REING_30D` | FRECUENTES | todas las de la lista | 423, 425, 422, 419, 425 | — |
| `REING_30D_CDM` | K10 | 11 | 0, 0, 0, 0, 0 | — |
| `REING_30D_CDM` | NUCLEO | 10 | 0, 0, 0, 0, 0 | — |
| `REING_30D_CDM` | HIPOTESIS | 5 | 0, 0, 0, 0, 0 | — |
| `REING_30D_CDM` | A_TRAMOS | todas las de la lista | 194, 197, 189, 188, 197 | ESTADIA 9; PESO_GRD 10; HOSP_PREVIAS 3; HOSP_PREVIAS_NO_PLANIF 3; CMA_PREVIAS 2; SESIONES_PREVIAS 2; EDAD 10; INDICE_COMORBILIDAD 7; DIAS_ULTIMA_HOSP 3; N_DIAGNOSTICOS 9; N_PROCEDIMIENTOS 10; SEVERIDAD 3; RIESGO_MORTALIDAD 3 |
| `REING_30D_CDM` | K10_TRAMOS | 11 | 0, 0, 0, 0, 0 | ESTADIA 9; PESO_GRD 10; HOSP_PREVIAS 3; HOSP_PREVIAS_NO_PLANIF 3; EDAD 10; DIAS_ULTIMA_HOSP 3 |
| `REING_30D_CDM` | NUCLEO_TRAMOS | 10 | 0, 0, 0, 0, 0 | ESTADIA 9; PESO_GRD 10; HOSP_PREVIAS_NO_PLANIF 3; EDAD 10; DIAS_ULTIMA_HOSP 3 |
| `REING_30D_CDM` | HIPOTESIS_TRAMOS | 5 | 0, 0, 0, 0, 0 | ESTADIA 9; HOSP_PREVIAS 3; EDAD 10; INDICE_COMORBILIDAD 7 |
| `REING_30D_CDM` | SIN_FILTRO | todas las de la lista | 6913, 6913, 6913, 6913, 6913 | — |
| `REING_30D_CDM` | FRECUENTES | todas las de la lista | 194, 197, 189, 188, 197 | — |

## 3. El ajuste de cada conjunto

La elegida con la regla del script 20 (D71 a D73) y, al lado, la AUPRC del mismo conjunto con los valores de la A (la combinación que el script 20 eligió para el modelo completo, que está en la misma grilla): la diferencia es lo que gana el conjunto con su propio ajuste. Con los mismos pliegues con que se elige: algo optimista (D70).

| Variable | Conjunto | Modelo | Elegida | Valores | AUPRC | Error estándar | Pendiente | Dentro del límite | Con los valores de la A | Cambio de la AUPRC |
|---|---|---|---|---|---|---|---|---|---|---|
| `REING_7D` | K10 | LASSO | LR11 | C = 0,00215 | 0,0529 | 0,0004 | 1,05 | 9 de 19 | LR12: 0,0530 | −0,1 % |
| `REING_7D` | K10 | XGBoost | XGB20 | 990 árboles; tasa 0,0188; profundidad 9; peso mínimo 4,14; casos 0,629; columnas 0,667 | 0,0686 | 0,0004 | 1,02 | 1 de 50 | XGB20: 0,0686 | 0,0 % |
| `REING_7D` | K10 | Random Forest | RF08 | hoja mínima 44; columnas por pregunta: raíz × 2; casos por árbol: todos | 0,0663 | 0,0004 | 1,00 | 4 de 20 | RF12: 0,0662 | 0,0 % |
| `REING_7D` | HIPOTESIS | LASSO | LR09 | C = 0,000464 | 0,0420 | 0,0004 | 1,15 | 11 de 19 | LR12: 0,0422 | −0,3 % |
| `REING_7D` | HIPOTESIS | XGBoost | XGB26 | 154 árboles; tasa 0,0442; profundidad 9; peso mínimo 5,68; casos 0,871; columnas 0,906 | 0,0486 | 0,0002 | 1,00 | 9 de 50 | XGB20: 0,0479 | 1,5 % |
| `REING_7D` | HIPOTESIS | Random Forest | RF20 | hoja mínima 159; columnas por pregunta: raíz × 1; casos por árbol: 50 % | 0,0475 | 0,0002 | 1,00 | 2 de 20 | RF12: 0,0421 | 12,9 % |
| `REING_7D` | A_TRAMOS | LASSO | LR12 | C = 0,00464 | 0,0585 | 0,0001 | 1,03 | 8 de 19 | LR12: 0,0585 | 0,0 % |
| `REING_7D` | K10_TRAMOS | LASSO | LR11 | C = 0,00215 | 0,0525 | 0,0002 | 1,05 | 9 de 19 | LR12: 0,0527 | −0,3 % |
| `REING_7D` | HIPOTESIS_TRAMOS | LASSO | LR11 | C = 0,00215 | 0,0399 | 0,0001 | 1,05 | 9 de 19 | LR12: 0,0399 | −0,1 % |
| `REING_7D` | SIN_FILTRO | LASSO | LR11 | C = 0,00215 | 0,0620 | 0,0003 | 1,07 | 2 de 19 | LR12: 0,0619 | 0,0 % |
| `REING_7D` | SIN_FILTRO | XGBoost | XGB21 | 1.500 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,0776 | 0,0002 | 1,04 | 1 de 50 | XGB20: 0,0769 | 1,0 % |
| `REING_7D` | SIN_FILTRO | Random Forest | RF04 | hoja mínima 12; columnas por pregunta: raíz × 3; casos por árbol: todos | 0,0736 | 0,0005 | 1,08 | 2 de 20 | RF12: 0,0716 | 2,7 % |
| `REING_7D` | FRECUENTES | LASSO | LR12 | C = 0,00464 | 0,0567 | 0,0002 | 1,03 | 8 de 19 | LR12: 0,0567 | 0,0 % |
| `REING_7D` | FRECUENTES | XGBoost | XGB20 | 990 árboles; tasa 0,0188; profundidad 9; peso mínimo 4,14; casos 0,629; columnas 0,667 | 0,0735 | 0,0002 | 1,04 | 1 de 50 | XGB20: 0,0735 | 0,0 % |
| `REING_7D` | FRECUENTES | Random Forest | RF13 | hoja mínima 19; columnas por pregunta: raíz × 3; casos por árbol: todos | 0,0703 | 0,0003 | 0,97 | 1 de 20 | RF12: 0,0694 | 1,3 % |
| `REING_7D_CDM` | K10 | LASSO | LR12 | C = 0,00464 | 0,0422 | 0,0006 | 1,04 | 8 de 19 | LR12: 0,0422 | 0,0 % |
| `REING_7D_CDM` | K10 | XGBoost | XGB20 | 990 árboles; tasa 0,0188; profundidad 9; peso mínimo 4,14; casos 0,629; columnas 0,667 | 0,0619 | 0,0007 | 1,02 | 1 de 50 | XGB20: 0,0619 | 0,0 % |
| `REING_7D_CDM` | K10 | Random Forest | RF08 | hoja mínima 44; columnas por pregunta: raíz × 2; casos por árbol: todos | 0,0585 | 0,0009 | 1,01 | 5 de 20 | RF13: 0,0580 | 1,0 % |
| `REING_7D_CDM` | HIPOTESIS | LASSO | LR10 | C = 0,001 | 0,0284 | 0,0008 | 1,17 | 10 de 19 | LR12: 0,0286 | −0,7 % |
| `REING_7D_CDM` | HIPOTESIS | XGBoost | XGB35 | 431 árboles; tasa 0,142; profundidad 3; peso mínimo 1,49; casos 0,747; columnas 0,917 | 0,0365 | 0,0006 | 1,00 | 6 de 50 | XGB20: 0,0364 | 0,5 % |
| `REING_7D_CDM` | HIPOTESIS | Random Forest | RF18 | hoja mínima 123; columnas por pregunta: raíz × 2; casos por árbol: 50 % | 0,0350 | 0,0002 | 0,92 | 3 de 20 | RF13: 0,0285 | 22,5 % |
| `REING_7D_CDM` | A_TRAMOS | LASSO | LR12 | C = 0,00464 | 0,0484 | 0,0007 | 1,04 | 8 de 19 | LR12: 0,0484 | 0,0 % |
| `REING_7D_CDM` | K10_TRAMOS | LASSO | LR12 | C = 0,00464 | 0,0418 | 0,0005 | 1,04 | 8 de 19 | LR12: 0,0418 | 0,0 % |
| `REING_7D_CDM` | HIPOTESIS_TRAMOS | LASSO | LR12 | C = 0,00464 | 0,0270 | 0,0001 | 1,05 | 8 de 19 | LR12: 0,0270 | 0,0 % |
| `REING_7D_CDM` | SIN_FILTRO | LASSO | LR12 | C = 0,00464 | 0,0537 | 0,0008 | 1,04 | 2 de 19 | LR12: 0,0537 | 0,0 % |
| `REING_7D_CDM` | SIN_FILTRO | XGBoost | XGB21 | 1.500 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,0732 | 0,0004 | 1,04 | 1 de 50 | XGB20: 0,0723 | 1,2 % |
| `REING_7D_CDM` | SIN_FILTRO | Random Forest | RF04 | hoja mínima 12; columnas por pregunta: raíz × 3; casos por árbol: todos | 0,0674 | 0,0007 | 1,09 | 1 de 20 | RF13: 0,0661 | 2,0 % |
| `REING_7D_CDM` | FRECUENTES | LASSO | LR12 | C = 0,00464 | 0,0438 | 0,0006 | 1,04 | 8 de 19 | LR12: 0,0438 | 0,0 % |
| `REING_7D_CDM` | FRECUENTES | XGBoost | XGB20 | 990 árboles; tasa 0,0188; profundidad 9; peso mínimo 4,14; casos 0,629; columnas 0,667 | 0,0658 | 0,0006 | 1,04 | 2 de 50 | XGB20: 0,0658 | 0,0 % |
| `REING_7D_CDM` | FRECUENTES | Random Forest | RF13 | hoja mínima 19; columnas por pregunta: raíz × 3; casos por árbol: todos | 0,0625 | 0,0007 | 0,98 | 2 de 20 | RF13: 0,0625 | 0,0 % |
| `REING_30D` | K10 | LASSO | LR10 | C = 0,001 | 0,1524 | 0,0006 | 1,04 | 10 de 19 | LR11: 0,1526 | −0,1 % |
| `REING_30D` | K10 | XGBoost | XGB50 | 1.291 árboles; tasa 0,0753; profundidad 6; peso mínimo 41; casos 0,663; columnas 0,604 | 0,1781 | 0,0006 | 1,00 | 5 de 50 | XGB21: 0,1778 | 0,1 % |
| `REING_30D` | K10 | Random Forest | RF12 | hoja mínima 15; columnas por pregunta: raíz × 2; casos por árbol: 50 % | 0,1739 | 0,0005 | 1,01 | 1 de 20 | RF04: 0,1715 | 1,4 % |
| `REING_30D` | NUCLEO | LASSO | LR10 | C = 0,001 | 0,1521 | 0,0006 | 1,04 | 10 de 19 | LR11: 0,1523 | −0,1 % |
| `REING_30D` | NUCLEO | XGBoost | XGB50 | 1.291 árboles; tasa 0,0753; profundidad 6; peso mínimo 41; casos 0,663; columnas 0,604 | 0,1780 | 0,0007 | 1,00 | 9 de 50 | XGB21: 0,1779 | 0,0 % |
| `REING_30D` | NUCLEO | Random Forest | RF12 | hoja mínima 15; columnas por pregunta: raíz × 2; casos por árbol: 50 % | 0,1742 | 0,0005 | 1,01 | 1 de 20 | RF04: 0,1720 | 1,3 % |
| `REING_30D` | HIPOTESIS | LASSO | LR08 | C = 0,000215 | 0,1364 | 0,0004 | 1,09 | 12 de 19 | LR11: 0,1366 | −0,2 % |
| `REING_30D` | HIPOTESIS | XGBoost | XGB06 | 1.473 árboles; tasa 0,011; profundidad 8; peso mínimo 9,6; casos 0,919; columnas 0,809 | 0,1496 | 0,0003 | 1,00 | 6 de 50 | XGB21: 0,1453 | 3,0 % |
| `REING_30D` | HIPOTESIS | Random Forest | RF18 | hoja mínima 123; columnas por pregunta: raíz × 2; casos por árbol: 50 % | 0,1476 | 0,0003 | 0,99 | 4 de 20 | RF04: 0,1312 | 12,5 % |
| `REING_30D` | A_TRAMOS | LASSO | LR11 | C = 0,00215 | 0,1678 | 0,0003 | 1,03 | 9 de 19 | LR11: 0,1678 | 0,0 % |
| `REING_30D` | K10_TRAMOS | LASSO | LR10 | C = 0,001 | 0,1485 | 0,0005 | 1,04 | 10 de 19 | LR11: 0,1489 | −0,2 % |
| `REING_30D` | NUCLEO_TRAMOS | LASSO | LR10 | C = 0,001 | 0,1485 | 0,0005 | 1,04 | 10 de 19 | LR11: 0,1489 | −0,2 % |
| `REING_30D` | HIPOTESIS_TRAMOS | LASSO | LR09 | C = 0,000464 | 0,1305 | 0,0002 | 1,07 | 11 de 19 | LR11: 0,1305 | −0,0 % |
| `REING_30D` | SIN_FILTRO | LASSO | LR11 | C = 0,00215 | 0,1732 | 0,0002 | 1,03 | 1 de 19 | LR11: 0,1732 | 0,0 % |
| `REING_30D` | SIN_FILTRO | XGBoost | XGB21 | 1.500 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1931 | 0,0002 | 1,05 | 1 de 50 | XGB21: 0,1931 | 0,0 % |
| `REING_30D` | SIN_FILTRO | Random Forest | RF04 | hoja mínima 12; columnas por pregunta: raíz × 3; casos por árbol: todos | 0,1856 | 0,0002 | 1,12 | 1 de 20 | RF04: 0,1856 | 0,0 % |
| `REING_30D` | FRECUENTES | LASSO | LR12 | C = 0,00464 | 0,1668 | 0,0001 | 1,01 | 8 de 19 | LR11: 0,1666 | 0,1 % |
| `REING_30D` | FRECUENTES | XGBoost | XGB21 | 1.500 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1903 | 0,0004 | 1,02 | 1 de 50 | XGB21: 0,1903 | 0,0 % |
| `REING_30D` | FRECUENTES | Random Forest | RF04 | hoja mínima 12; columnas por pregunta: raíz × 3; casos por árbol: todos | 0,1834 | 0,0002 | 1,03 | 2 de 20 | RF04: 0,1834 | 0,0 % |
| `REING_30D_CDM` | K10 | LASSO | LR11 | C = 0,00215 | 0,1082 | 0,0004 | 1,03 | 9 de 19 | LR11: 0,1082 | 0,0 % |
| `REING_30D_CDM` | K10 | XGBoost | XGB04 | 656 árboles; tasa 0,058; profundidad 8; peso mínimo 10,8; casos 0,851; columnas 0,825 | 0,1354 | 0,0006 | 1,01 | 3 de 50 | XGB21: 0,1345 | 0,7 % |
| `REING_30D_CDM` | K10 | Random Forest | RF12 | hoja mínima 15; columnas por pregunta: raíz × 2; casos por árbol: 50 % | 0,1305 | 0,0006 | 1,01 | 3 de 20 | RF04: 0,1283 | 1,7 % |
| `REING_30D_CDM` | NUCLEO | LASSO | LR11 | C = 0,00215 | 0,1081 | 0,0004 | 1,03 | 9 de 19 | LR11: 0,1081 | 0,0 % |
| `REING_30D_CDM` | NUCLEO | XGBoost | XGB21 | 1.500 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1351 | 0,0007 | 0,99 | 7 de 50 | XGB21: 0,1351 | 0,0 % |
| `REING_30D_CDM` | NUCLEO | Random Forest | RF12 | hoja mínima 15; columnas por pregunta: raíz × 2; casos por árbol: 50 % | 0,1311 | 0,0007 | 1,02 | 3 de 20 | RF04: 0,1287 | 1,9 % |
| `REING_30D_CDM` | HIPOTESIS | LASSO | LR09 | C = 0,000464 | 0,0832 | 0,0006 | 1,11 | 11 de 19 | LR11: 0,0834 | −0,3 % |
| `REING_30D_CDM` | HIPOTESIS | XGBoost | XGB06 | 1.473 árboles; tasa 0,011; profundidad 8; peso mínimo 9,6; casos 0,919; columnas 0,809 | 0,0994 | 0,0004 | 1,01 | 5 de 50 | XGB21: 0,0955 | 4,2 % |
| `REING_30D_CDM` | HIPOTESIS | Random Forest | RF18 | hoja mínima 123; columnas por pregunta: raíz × 2; casos por árbol: 50 % | 0,0976 | 0,0004 | 0,99 | 5 de 20 | RF04: 0,0813 | 20,0 % |
| `REING_30D_CDM` | A_TRAMOS | LASSO | LR11 | C = 0,00215 | 0,1197 | 0,0007 | 1,04 | 9 de 19 | LR11: 0,1197 | 0,0 % |
| `REING_30D_CDM` | K10_TRAMOS | LASSO | LR11 | C = 0,00215 | 0,1047 | 0,0005 | 1,04 | 9 de 19 | LR11: 0,1047 | 0,0 % |
| `REING_30D_CDM` | NUCLEO_TRAMOS | LASSO | LR11 | C = 0,00215 | 0,1048 | 0,0005 | 1,03 | 9 de 19 | LR11: 0,1048 | 0,0 % |
| `REING_30D_CDM` | HIPOTESIS_TRAMOS | LASSO | LR11 | C = 0,00215 | 0,0793 | 0,0002 | 1,04 | 9 de 19 | LR11: 0,0793 | 0,0 % |
| `REING_30D_CDM` | SIN_FILTRO | LASSO | LR11 | C = 0,00215 | 0,1276 | 0,0007 | 1,06 | 2 de 19 | LR11: 0,1276 | 0,0 % |
| `REING_30D_CDM` | SIN_FILTRO | XGBoost | XGB21 | 1.500 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1496 | 0,0009 | 1,06 | 1 de 50 | XGB21: 0,1496 | 0,0 % |
| `REING_30D_CDM` | SIN_FILTRO | Random Forest | RF04 | hoja mínima 12; columnas por pregunta: raíz × 3; casos por árbol: todos | 0,1421 | 0,0006 | 1,15 | 1 de 20 | RF04: 0,1421 | 0,0 % |
| `REING_30D_CDM` | FRECUENTES | LASSO | LR12 | C = 0,00464 | 0,1157 | 0,0005 | 1,02 | 8 de 19 | LR11: 0,1151 | 0,5 % |
| `REING_30D_CDM` | FRECUENTES | XGBoost | XGB21 | 1.500 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1436 | 0,0007 | 1,01 | 1 de 50 | XGB21: 0,1436 | 0,0 % |
| `REING_30D_CDM` | FRECUENTES | Random Forest | RF04 | hoja mínima 12; columnas por pregunta: raíz × 3; casos por árbol: todos | 0,1366 | 0,0007 | 1,03 | 2 de 20 | RF04: 0,1366 | 0,0 % |

## 4. Los subconjuntos, con su propio ajuste, frente al modelo completo (D79 y D87)

Cuánto cae cada subconjunto desde el modelo completo, con los mismos 1.000 remuestreos por paciente. Márgenes del objetivo específico 3: 10 % de AUPRC y 0,02 de AUROC. **Pierde** si el intervalo de alguna caída pasa entero su margen; **no pierde** si los dos quedan enteros dentro; si no, **no se puede afirmar** (D64 y D79). La última columna es la misma comparación con los valores de la A (script 22, D74).

| Variable | Modelo | Subconjunto | Elegida | Caída de la AUPRC (% relativo) | Caída del AUROC (puntos) | Veredicto | Lectura | Con los valores de la A |
|---|---|---|---|---|---|---|---|---|
| `REING_7D` | LASSO | K10 | LR11 | 9,2 % (8,3 % a 10,2 %) | +0,0223 (+0,0214 a +0,0232) | Pierde | el completo es mejor | 9,1 %; Pierde |
| `REING_7D` | LASSO | HIPOTESIS | LR09 | 27,9 % (26,0 % a 29,5 %) | +0,0541 (+0,0526 a +0,0556) | Pierde | el completo es mejor | — |
| `REING_7D` | XGBoost | K10 | XGB20 | 8,2 % (7,2 % a 9,2 %) | +0,0108 (+0,0101 a +0,0116) | No pierde | el completo es mejor | 8,2 %; No pierde |
| `REING_7D` | XGBoost | HIPOTESIS | XGB26 | 34,9 % (33,7 % a 36,1 %) | +0,0550 (+0,0536 a +0,0564) | Pierde | el completo es mejor | — |
| `REING_7D` | Random Forest | K10 | RF08 | 7,2 % (6,3 % a 8,0 %) | +0,0062 (+0,0052 a +0,0072) | No pierde | el completo es mejor | 7,2 %; No pierde |
| `REING_7D` | Random Forest | HIPOTESIS | RF20 | 33,4 % (32,2 % a 34,6 %) | +0,0491 (+0,0476 a +0,0506) | Pierde | el completo es mejor | — |
| `REING_7D_CDM` | LASSO | K10 | LR12 | 12,9 % (11,5 % a 14,4 %) | +0,0165 (+0,0156 a +0,0175) | Pierde | el completo es mejor | 12,9 %; Pierde |
| `REING_7D_CDM` | LASSO | HIPOTESIS | LR10 | 41,4 % (37,3 % a 44,2 %) | +0,0833 (+0,0810 a +0,0856) | Pierde | el completo es mejor | — |
| `REING_7D_CDM` | XGBoost | K10 | XGB20 | 9,3 % (7,5 % a 11,1 %) | +0,0051 (+0,0043 a +0,0059) | No se puede afirmar | el completo es mejor | 9,3 %; No se puede afirmar |
| `REING_7D_CDM` | XGBoost | HIPOTESIS | XGB35 | 46,5 % (44,6 % a 48,3 %) | +0,0699 (+0,0677 a +0,0719) | Pierde | el completo es mejor | — |
| `REING_7D_CDM` | Random Forest | K10 | RF08 | 9,9 % (8,3 % a 11,4 %) | −0,0052 (−0,0065 a −0,0040) | No se puede afirmar | el completo es mejor | 10,8 %; No se puede afirmar |
| `REING_7D_CDM` | Random Forest | HIPOTESIS | RF18 | 46,2 % (44,3 % a 47,9 %) | +0,0610 (+0,0585 a +0,0634) | Pierde | el completo es mejor | — |
| `REING_30D` | LASSO | K10 | LR10 | 9,6 % (9,1 % a 10,2 %) | +0,0247 (+0,0242 a +0,0252) | Pierde | el completo es mejor | 9,6 %; Pierde |
| `REING_30D` | LASSO | NUCLEO | LR10 | 9,8 % (9,3 % a 10,3 %) | +0,0248 (+0,0243 a +0,0254) | Pierde | el completo es mejor | 9,7 %; Pierde |
| `REING_30D` | LASSO | HIPOTESIS | LR08 | 19,2 % (18,5 % a 19,8 %) | +0,0461 (+0,0453 a +0,0469) | Pierde | el completo es mejor | — |
| `REING_30D` | XGBoost | K10 | XGB50 | 6,8 % (6,4 % a 7,2 %) | +0,0124 (+0,0120 a +0,0128) | No pierde | el completo es mejor | 6,9 %; No pierde |
| `REING_30D` | XGBoost | NUCLEO | XGB50 | 6,8 % (6,4 % a 7,2 %) | +0,0124 (+0,0120 a +0,0129) | No pierde | el completo es mejor | 6,9 %; No pierde |
| `REING_30D` | XGBoost | HIPOTESIS | XGB06 | 21,7 % (21,1 % a 22,2 %) | +0,0438 (+0,0431 a +0,0445) | Pierde | el completo es mejor | — |
| `REING_30D` | Random Forest | K10 | RF12 | 5,8 % (5,5 % a 6,1 %) | +0,0101 (+0,0096 a +0,0106) | No pierde | el completo es mejor | 7,1 %; No pierde |
| `REING_30D` | Random Forest | NUCLEO | RF12 | 5,6 % (5,3 % a 6,0 %) | +0,0099 (+0,0094 a +0,0104) | No pierde | el completo es mejor | 6,8 %; No pierde |
| `REING_30D` | Random Forest | HIPOTESIS | RF18 | 20,1 % (19,6 % a 20,5 %) | +0,0402 (+0,0394 a +0,0409) | Pierde | el completo es mejor | — |
| `REING_30D_CDM` | LASSO | K10 | LR11 | 11,1 % (10,4 % a 11,9 %) | +0,0225 (+0,0217 a +0,0232) | Pierde | el completo es mejor | 11,1 %; Pierde |
| `REING_30D_CDM` | LASSO | NUCLEO | LR11 | 11,2 % (10,6 % a 12,0 %) | +0,0227 (+0,0219 a +0,0234) | Pierde | el completo es mejor | 11,2 %; Pierde |
| `REING_30D_CDM` | LASSO | HIPOTESIS | LR09 | 31,7 % (30,4 % a 32,8 %) | +0,0733 (+0,0720 a +0,0747) | Pierde | el completo es mejor | — |
| `REING_30D_CDM` | XGBoost | K10 | XGB04 | 8,0 % (7,2 % a 8,7 %) | +0,0087 (+0,0082 a +0,0093) | No pierde | el completo es mejor | 8,6 %; No pierde |
| `REING_30D_CDM` | XGBoost | NUCLEO | XGB21 | 8,2 % (7,5 % a 8,9 %) | +0,0079 (+0,0073 a +0,0084) | No pierde | el completo es mejor | 8,2 %; No pierde |
| `REING_30D_CDM` | XGBoost | HIPOTESIS | XGB06 | 32,4 % (31,4 % a 33,4 %) | +0,0624 (+0,0612 a +0,0635) | Pierde | el completo es mejor | — |
| `REING_30D_CDM` | Random Forest | K10 | RF12 | 7,3 % (6,7 % a 7,9 %) | +0,0040 (+0,0033 a +0,0047) | No pierde | el completo es mejor | 8,8 %; No pierde |
| `REING_30D_CDM` | Random Forest | NUCLEO | RF12 | 6,8 % (6,3 % a 7,4 %) | +0,0038 (+0,0031 a +0,0044) | No pierde | el completo es mejor | 8,5 %; No pierde |
| `REING_30D_CDM` | Random Forest | HIPOTESIS | RF18 | 30,7 % (29,8 % a 31,5 %) | +0,0547 (+0,0534 a +0,0559) | Pierde | el completo es mejor | — |

**Pierden:** `REING_7D` con LASSO (K10); `REING_7D` con LASSO (HIPOTESIS); `REING_7D` con XGBoost (HIPOTESIS); `REING_7D` con Random Forest (HIPOTESIS); `REING_7D_CDM` con LASSO (K10); `REING_7D_CDM` con LASSO (HIPOTESIS); `REING_7D_CDM` con XGBoost (HIPOTESIS); `REING_7D_CDM` con Random Forest (HIPOTESIS); `REING_30D` con LASSO (K10); `REING_30D` con LASSO (NUCLEO); `REING_30D` con LASSO (HIPOTESIS); `REING_30D` con XGBoost (HIPOTESIS); `REING_30D` con Random Forest (HIPOTESIS); `REING_30D_CDM` con LASSO (K10); `REING_30D_CDM` con LASSO (NUCLEO); `REING_30D_CDM` con LASSO (HIPOTESIS); `REING_30D_CDM` con XGBoost (HIPOTESIS); `REING_30D_CDM` con Random Forest (HIPOTESIS). Se informa tal cual y se lleva al profesor guía antes de la 4.1 (D79).

## 5. El LASSO con las numéricas en tramos (observación 2)

Primero, el modelo completo con tramos frente al de siempre (solo informa: ¿la forma de las numéricas mejora al LASSO?). Después, cada subconjunto con tramos frente al completo con tramos, los dos con la misma forma y cada uno con su propio C. Márgenes del objetivo específico 3: 10 % de AUPRC y 0,02 de AUROC. **Pierde** si el intervalo de alguna caída pasa entero su margen; **no pierde** si los dos quedan enteros dentro; si no, **no se puede afirmar** (D64 y D79).

| Variable | Elegida | Mejora de la AUPRC (% relativo) | Mejora del AUROC (puntos) | Lectura |
|---|---|---|---|---|
| `REING_7D` | LR12 | 0,3 % (−0,3 % a 0,8 %) | +0,0019 (+0,0015 a +0,0022) | no se distinguen |
| `REING_7D_CDM` | LR12 | −0,2 % (−1,1 % a 0,6 %) | +0,0017 (+0,0012 a +0,0022) | no se distinguen |
| `REING_30D` | LR11 | −0,5 % (−0,9 % a −0,2 %) | +0,0008 (+0,0006 a +0,0010) | sin tramos es mejor |
| `REING_30D_CDM` | LR11 | −1,7 % (−2,3 % a −1,1 %) | +0,0008 (+0,0006 a +0,0011) | sin tramos es mejor |

| Variable | Subconjunto | Elegida | Caída de la AUPRC (% relativo) | Caída del AUROC (puntos) | Veredicto | Lectura |
|---|---|---|---|---|---|---|
| `REING_7D` | K10_TRAMOS | LR11 | 10,2 % (9,3 % a 11,0 %) | +0,0210 (+0,0201 a +0,0219) | Pierde | el completo es mejor |
| `REING_7D` | HIPOTESIS_TRAMOS | LR11 | 31,8 % (30,6 % a 32,8 %) | +0,0516 (+0,0502 a +0,0531) | Pierde | el completo es mejor |
| `REING_7D_CDM` | K10_TRAMOS | LR12 | 13,6 % (12,4 % a 14,9 %) | +0,0152 (+0,0142 a +0,0162) | Pierde | el completo es mejor |
| `REING_7D_CDM` | HIPOTESIS_TRAMOS | LR12 | 44,2 % (42,7 % a 45,7 %) | +0,0782 (+0,0759 a +0,0806) | Pierde | el completo es mejor |
| `REING_30D` | K10_TRAMOS | LR10 | 11,5 % (11,1 % a 11,9 %) | +0,0237 (+0,0232 a +0,0242) | Pierde | el completo es mejor |
| `REING_30D` | NUCLEO_TRAMOS | LR10 | 11,5 % (11,1 % a 11,9 %) | +0,0238 (+0,0233 a +0,0243) | Pierde | el completo es mejor |
| `REING_30D` | HIPOTESIS_TRAMOS | LR09 | 22,2 % (21,7 % a 22,7 %) | +0,0440 (+0,0433 a +0,0448) | Pierde | el completo es mejor |
| `REING_30D_CDM` | K10_TRAMOS | LR11 | 12,5 % (11,9 % a 13,1 %) | +0,0219 (+0,0212 a +0,0226) | Pierde | el completo es mejor |
| `REING_30D_CDM` | NUCLEO_TRAMOS | LR11 | 12,5 % (11,9 % a 13,1 %) | +0,0220 (+0,0213 a +0,0227) | Pierde | el completo es mejor |
| `REING_30D_CDM` | HIPOTESIS_TRAMOS | LR11 | 33,7 % (33,0 % a 34,4 %) | +0,0690 (+0,0676 a +0,0703) | Pierde | el completo es mejor |

## 6. La lista A frente a la sin filtro y a las más frecuentes, cada una con su propio ajuste (D64, D75 y D87)

La A desde la sin filtro, con la regla de D64; las más frecuentes desde la A, con la regla al revés (D75): la A **la supera** si el intervalo de alguna caída pasa entero el margen; **no la supera** si los dos quedan dentro; si no, **no se puede afirmar**; si las más frecuentes fueran mejores que la A más allá del margen, **la A pierde frente a ella**. Las cinco listas al azar quedan con los valores de la A (D74). La última columna es la misma comparación con los valores de la A (script 22).

| Variable | Modelo | Comparación | Elegida de la lista | Caída de la AUPRC (% relativo) | Caída del AUROC (puntos) | Veredicto | Lectura | Con los valores de la A |
|---|---|---|---|---|---|---|---|---|
| `REING_7D` | LASSO | la A desde la sin filtro | LR11 | 5,9 % (5,3 % a 6,5 %) | +0,0123 (+0,0116 a +0,0130) | No pierde | la sin filtro es mejor | 5,9 %; No pierde |
| `REING_7D` | XGBoost | la A desde la sin filtro | XGB21 | 3,7 % (2,8 % a 4,4 %) | +0,0071 (+0,0064 a +0,0077) | No pierde | la sin filtro es mejor | 2,7 %; No pierde |
| `REING_7D` | Random Forest | la A desde la sin filtro | RF04 | 3,0 % (2,2 % a 3,7 %) | +0,0066 (+0,0057 a +0,0074) | No pierde | la sin filtro es mejor | 0,3 %; No pierde |
| `REING_7D_CDM` | LASSO | la A desde la sin filtro | LR12 | 9,7 % (8,4 % a 11,0 %) | +0,0203 (+0,0192 a +0,0214) | No se puede afirmar | la sin filtro es mejor | 9,7 %; No se puede afirmar |
| `REING_7D_CDM` | XGBoost | la A desde la sin filtro | XGB21 | 6,7 % (5,5 % a 8,1 %) | +0,0077 (+0,0068 a +0,0086) | No pierde | la sin filtro es mejor | 5,5 %; No pierde |
| `REING_7D_CDM` | Random Forest | la A desde la sin filtro | RF04 | 3,6 % (2,6 % a 4,8 %) | +0,0084 (+0,0071 a +0,0098) | No pierde | la sin filtro es mejor | 1,7 %; No pierde |
| `REING_30D` | LASSO | la A desde la sin filtro | LR11 | 2,6 % (2,4 % a 2,8 %) | +0,0084 (+0,0081 a +0,0087) | No pierde | la sin filtro es mejor | 2,6 %; No pierde |
| `REING_30D` | XGBoost | la A desde la sin filtro | XGB21 | 1,1 % (0,8 % a 1,3 %) | +0,0023 (+0,0021 a +0,0026) | No pierde | la sin filtro es mejor | 1,1 %; No pierde |
| `REING_30D` | Random Forest | la A desde la sin filtro | RF04 | 0,6 % (0,3 % a 0,8 %) | +0,0032 (+0,0029 a +0,0035) | No pierde | la sin filtro es mejor | 0,6 %; No pierde |
| `REING_30D_CDM` | LASSO | la A desde la sin filtro | LR11 | 4,6 % (4,2 % a 5,0 %) | +0,0141 (+0,0136 a +0,0146) | No pierde | la sin filtro es mejor | 4,6 %; No pierde |
| `REING_30D_CDM` | XGBoost | la A desde la sin filtro | XGB21 | 1,7 % (1,1 % a 2,2 %) | +0,0035 (+0,0030 a +0,0039) | No pierde | la sin filtro es mejor | 1,7 %; No pierde |
| `REING_30D_CDM` | Random Forest | la A desde la sin filtro | RF04 | 0,9 % (0,5 % a 1,4 %) | +0,0051 (+0,0046 a +0,0057) | No pierde | la sin filtro es mejor | 0,9 %; No pierde |
| `REING_7D` | LASSO | las más frecuentes desde la A | LR12 | 2,8 % (2,2 % a 3,4 %) | +0,0017 (+0,0013 a +0,0022) | La A no la supera | la A es mejor | 2,8 %; La A no la supera |
| `REING_7D` | XGBoost | las más frecuentes desde la A | XGB20 | 1,7 % (1,0 % a 2,5 %) | −0,0005 (−0,0009 a −0,0001) | La A no la supera | la A es mejor | 1,7 %; La A no la supera |
| `REING_7D` | Random Forest | las más frecuentes desde la A | RF13 | 1,5 % (0,8 % a 2,2 %) | +0,0025 (+0,0018 a +0,0033) | La A no la supera | la A es mejor | 2,8 %; La A no la supera |
| `REING_7D_CDM` | LASSO | las más frecuentes desde la A | LR12 | 9,6 % (8,2 % a 10,9 %) | +0,0052 (+0,0046 a +0,0058) | No se puede afirmar | la A es mejor | 9,6 %; No se puede afirmar |
| `REING_7D_CDM` | XGBoost | las más frecuentes desde la A | XGB20 | 3,6 % (2,3 % a 4,8 %) | +0,0000 (−0,0005 a +0,0006) | La A no la supera | la A es mejor | 3,6 %; La A no la supera |
| `REING_7D_CDM` | Random Forest | las más frecuentes desde la A | RF13 | 3,9 % (2,6 % a 5,1 %) | +0,0004 (−0,0008 a +0,0014) | La A no la supera | la A es mejor | 3,9 %; La A no la supera |
| `REING_30D` | LASSO | las más frecuentes desde la A | LR12 | 1,1 % (0,8 % a 1,4 %) | +0,0001 (−0,0002 a +0,0004) | La A no la supera | la A es mejor | 1,3 %; La A no la supera |
| `REING_30D` | XGBoost | las más frecuentes desde la A | XGB21 | 0,4 % (0,1 % a 0,6 %) | −0,0005 (−0,0007 a −0,0002) | La A no la supera | la A es mejor | 0,4 %; La A no la supera |
| `REING_30D` | Random Forest | las más frecuentes desde la A | RF04 | 0,6 % (0,4 % a 0,8 %) | +0,0005 (+0,0002 a +0,0008) | La A no la supera | la A es mejor | 0,6 %; La A no la supera |
| `REING_30D_CDM` | LASSO | las más frecuentes desde la A | LR12 | 5,0 % (4,4 % a 5,6 %) | +0,0025 (+0,0021 a +0,0029) | La A no la supera | la A es mejor | 5,4 %; La A no la supera |
| `REING_30D_CDM` | XGBoost | las más frecuentes desde la A | XGB21 | 2,4 % (1,8 % a 3,1 %) | +0,0005 (+0,0001 a +0,0009) | La A no la supera | la A es mejor | 2,4 %; La A no la supera |
| `REING_30D_CDM` | Random Forest | las más frecuentes desde la A | RF04 | 2,9 % (2,5 % a 3,4 %) | +0,0026 (+0,0020 a +0,0031) | La A no la supera | la A es mejor | 2,9 %; La A no la supera |

La A no pierde frente a ninguna de las dos listas ajustadas.

## 7. Las métricas de cada tabla

Entre paréntesis, el intervalo de los remuestreos por paciente. El cociente es la AUPRC dividida por la prevalencia. Intercepto con el logit como offset (ideal 0) y pendiente (ideal 1) (D43). La última columna, los casos con probabilidad 0 y, entre paréntesis, cuántos reingresaron (D67).

| Variable | Modelo | Conjunto | Combinación | Casos | AUPRC | Cociente | AUROC | Intercepto | Pendiente | Casos en 0 (reingresan) |
|---|---|---|---|---|---|---|---|---|---|---|
| `REING_7D` | LASSO | A | LR12 | 3.347.652 | 0,0583 (0,0570 a 0,0598) | 2,82 | 0,712 (0,711 a 0,715) | +0,000 (−0,007 a +0,009) | 1,03 (1,02 a 1,04) | 0 (0) |
| `REING_7D` | LASSO | A_TRAMOS | LR12 | 3.347.652 | 0,0585 (0,0573 a 0,0599) | 2,83 | 0,714 (0,712 a 0,716) | +0,000 (−0,007 a +0,009) | 1,03 (1,02 a 1,04) | 0 (0) |
| `REING_7D` | LASSO | FRECUENTES | LR12 | 3.347.652 | 0,0567 (0,0554 a 0,0581) | 2,74 | 0,711 (0,709 a 0,713) | +0,000 (−0,007 a +0,009) | 1,03 (1,02 a 1,04) | 0 (0) |
| `REING_7D` | LASSO | HIPOTESIS | LR09 | 3.347.652 | 0,0420 (0,0408 a 0,0437) | 2,03 | 0,658 (0,656 a 0,661) | −0,000 (−0,008 a +0,008) | 1,15 (1,13 a 1,16) | 0 (0) |
| `REING_7D` | LASSO | HIPOTESIS_TRAMOS | LR11 | 3.347.652 | 0,0399 (0,0393 a 0,0406) | 1,93 | 0,663 (0,661 a 0,665) | −0,000 (−0,008 a +0,009) | 1,05 (1,03 a 1,06) | 0 (0) |
| `REING_7D` | LASSO | K10 | LR11 | 3.347.652 | 0,0529 (0,0517 a 0,0544) | 2,56 | 0,690 (0,688 a 0,692) | −0,000 (−0,007 a +0,008) | 1,05 (1,04 a 1,06) | 0 (0) |
| `REING_7D` | LASSO | K10_TRAMOS | LR11 | 3.347.652 | 0,0525 (0,0514 a 0,0538) | 2,54 | 0,693 (0,691 a 0,695) | −0,000 (−0,007 a +0,008) | 1,05 (1,04 a 1,06) | 0 (0) |
| `REING_7D` | LASSO | SIN_FILTRO | LR11 | 3.347.652 | 0,0620 (0,0606 a 0,0635) | 3,00 | 0,725 (0,723 a 0,727) | +0,001 (−0,007 a +0,009) | 1,07 (1,06 a 1,08) | 0 (0) |
| `REING_7D` | XGBoost | A | XGB20 | 3.347.652 | 0,0748 (0,0729 a 0,0768) | 3,62 | 0,738 (0,736 a 0,740) | +0,005 (−0,002 a +0,013) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D` | XGBoost | FRECUENTES | XGB20 | 3.347.652 | 0,0735 (0,0716 a 0,0756) | 3,56 | 0,739 (0,737 a 0,741) | +0,005 (−0,002 a +0,013) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D` | XGBoost | HIPOTESIS | XGB26 | 3.347.652 | 0,0486 (0,0474 a 0,0502) | 2,35 | 0,683 (0,681 a 0,685) | +0,001 (−0,006 a +0,009) | 1,00 (0,99 a 1,01) | 0 (0) |
| `REING_7D` | XGBoost | K10 | XGB20 | 3.347.652 | 0,0686 (0,0667 a 0,0709) | 3,32 | 0,728 (0,726 a 0,730) | +0,003 (−0,004 a +0,011) | 1,02 (1,01 a 1,03) | 0 (0) |
| `REING_7D` | XGBoost | SIN_FILTRO | XGB21 | 3.347.652 | 0,0776 (0,0757 a 0,0796) | 3,76 | 0,745 (0,744 a 0,747) | +0,011 (+0,004 a +0,019) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D` | Random Forest | A | RF12 | 3.347.652 | 0,0714 (0,0695 a 0,0737) | 3,45 | 0,729 (0,728 a 0,731) | −0,002 (−0,009 a +0,006) | 1,02 (1,01 a 1,04) | 423 (0) |
| `REING_7D` | Random Forest | FRECUENTES | RF13 | 3.347.652 | 0,0703 (0,0684 a 0,0725) | 3,40 | 0,727 (0,725 a 0,729) | −0,005 (−0,013 a +0,003) | 0,97 (0,96 a 0,98) | 5.833 (9) |
| `REING_7D` | Random Forest | HIPOTESIS | RF20 | 3.347.652 | 0,0475 (0,0464 a 0,0489) | 2,30 | 0,680 (0,678 a 0,683) | −0,000 (−0,008 a +0,008) | 1,00 (0,99 a 1,02) | 0 (0) |
| `REING_7D` | Random Forest | K10 | RF08 | 3.347.652 | 0,0663 (0,0645 a 0,0684) | 3,21 | 0,723 (0,721 a 0,725) | +0,000 (−0,007 a +0,008) | 1,00 (0,99 a 1,01) | 0 (0) |
| `REING_7D` | Random Forest | SIN_FILTRO | RF04 | 3.347.652 | 0,0736 (0,0717 a 0,0758) | 3,56 | 0,736 (0,734 a 0,738) | +0,003 (−0,004 a +0,011) | 1,08 (1,06 a 1,09) | 126 (0) |
| `REING_7D_CDM` | LASSO | A | LR12 | 2.855.319 | 0,0485 (0,0466 a 0,0507) | 3,83 | 0,739 (0,736 a 0,742) | +0,001 (−0,010 a +0,012) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D_CDM` | LASSO | A_TRAMOS | LR12 | 2.855.319 | 0,0484 (0,0467 a 0,0504) | 3,82 | 0,741 (0,738 a 0,744) | +0,001 (−0,010 a +0,012) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D_CDM` | LASSO | FRECUENTES | LR12 | 2.855.319 | 0,0438 (0,0422 a 0,0457) | 3,46 | 0,734 (0,731 a 0,737) | +0,000 (−0,011 a +0,011) | 1,04 (1,03 a 1,06) | 0 (0) |
| `REING_7D_CDM` | LASSO | HIPOTESIS | LR10 | 2.855.319 | 0,0284 (0,0267 a 0,0308) | 2,25 | 0,656 (0,653 a 0,659) | −0,000 (−0,011 a +0,011) | 1,17 (1,14 a 1,19) | 0 (0) |
| `REING_7D_CDM` | LASSO | HIPOTESIS_TRAMOS | LR12 | 2.855.319 | 0,0270 (0,0262 a 0,0279) | 2,13 | 0,663 (0,660 a 0,666) | −0,000 (−0,011 a +0,011) | 1,05 (1,03 a 1,07) | 0 (0) |
| `REING_7D_CDM` | LASSO | K10 | LR12 | 2.855.319 | 0,0422 (0,0406 a 0,0441) | 3,34 | 0,723 (0,720 a 0,726) | +0,000 (−0,011 a +0,011) | 1,04 (1,02 a 1,05) | 0 (0) |
| `REING_7D_CDM` | LASSO | K10_TRAMOS | LR12 | 2.855.319 | 0,0418 (0,0404 a 0,0434) | 3,30 | 0,726 (0,723 a 0,729) | +0,000 (−0,011 a +0,011) | 1,04 (1,02 a 1,05) | 0 (0) |
| `REING_7D_CDM` | LASSO | SIN_FILTRO | LR12 | 2.855.319 | 0,0537 (0,0518 a 0,0560) | 4,24 | 0,760 (0,757 a 0,762) | +0,002 (−0,010 a +0,012) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D_CDM` | XGBoost | A | XGB20 | 2.855.319 | 0,0683 (0,0652 a 0,0716) | 5,39 | 0,776 (0,774 a 0,779) | +0,008 (−0,003 a +0,019) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D_CDM` | XGBoost | FRECUENTES | XGB20 | 2.855.319 | 0,0658 (0,0629 a 0,0690) | 5,20 | 0,776 (0,774 a 0,779) | +0,009 (−0,002 a +0,019) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D_CDM` | XGBoost | HIPOTESIS | XGB35 | 2.855.319 | 0,0365 (0,0350 a 0,0384) | 2,89 | 0,707 (0,704 a 0,709) | +0,001 (−0,010 a +0,012) | 1,00 (0,99 a 1,02) | 0 (0) |
| `REING_7D_CDM` | XGBoost | K10 | XGB20 | 2.855.319 | 0,0619 (0,0590 a 0,0652) | 4,89 | 0,771 (0,769 a 0,774) | +0,005 (−0,005 a +0,016) | 1,02 (1,01 a 1,03) | 0 (0) |
| `REING_7D_CDM` | XGBoost | SIN_FILTRO | XGB21 | 2.855.319 | 0,0732 (0,0700 a 0,0766) | 5,78 | 0,784 (0,782 a 0,787) | +0,018 (+0,007 a +0,028) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D_CDM` | Random Forest | A | RF13 | 2.855.319 | 0,0650 (0,0620 a 0,0683) | 5,13 | 0,759 (0,756 a 0,762) | −0,003 (−0,014 a +0,007) | 0,97 (0,95 a 0,98) | 48.451 (29) |
| `REING_7D_CDM` | Random Forest | FRECUENTES | RF13 | 2.855.319 | 0,0625 (0,0595 a 0,0658) | 4,94 | 0,758 (0,756 a 0,761) | −0,006 (−0,016 a +0,005) | 0,98 (0,97 a 0,99) | 59.992 (42) |
| `REING_7D_CDM` | Random Forest | HIPOTESIS | RF18 | 2.855.319 | 0,0350 (0,0336 a 0,0366) | 2,76 | 0,698 (0,695 a 0,701) | +0,001 (−0,010 a +0,012) | 0,92 (0,90 a 0,94) | 75 (0) |
| `REING_7D_CDM` | Random Forest | K10 | RF08 | 2.855.319 | 0,0585 (0,0560 a 0,0614) | 4,62 | 0,764 (0,761 a 0,766) | +0,001 (−0,010 a +0,011) | 1,01 (1,00 a 1,02) | 1.237 (0) |
| `REING_7D_CDM` | Random Forest | SIN_FILTRO | RF04 | 2.855.319 | 0,0674 (0,0643 a 0,0710) | 5,33 | 0,767 (0,764 a 0,770) | +0,004 (−0,007 a +0,015) | 1,09 (1,08 a 1,11) | 10.098 (7) |
| `REING_30D` | LASSO | A | LR11 | 3.275.432 | 0,1687 (0,1667 a 0,1709) | 2,86 | 0,748 (0,747 a 0,750) | +0,000 (−0,005 a +0,005) | 1,03 (1,02 a 1,03) | 0 (0) |
| `REING_30D` | LASSO | A_TRAMOS | LR11 | 3.275.432 | 0,1678 (0,1659 a 0,1697) | 2,85 | 0,749 (0,748 a 0,750) | +0,000 (−0,005 a +0,005) | 1,03 (1,02 a 1,03) | 0 (0) |
| `REING_30D` | LASSO | FRECUENTES | LR12 | 3.275.432 | 0,1668 (0,1648 a 0,1690) | 2,83 | 0,748 (0,747 a 0,749) | +0,000 (−0,005 a +0,005) | 1,01 (1,00 a 1,02) | 0 (0) |
| `REING_30D` | LASSO | HIPOTESIS | LR08 | 3.275.432 | 0,1364 (0,1344 a 0,1386) | 2,31 | 0,702 (0,701 a 0,704) | −0,000 (−0,005 a +0,005) | 1,09 (1,08 a 1,10) | 0 (0) |
| `REING_30D` | LASSO | HIPOTESIS_TRAMOS | LR09 | 3.275.432 | 0,1305 (0,1293 a 0,1319) | 2,21 | 0,705 (0,704 a 0,706) | −0,000 (−0,005 a +0,005) | 1,07 (1,06 a 1,07) | 0 (0) |
| `REING_30D` | LASSO | K10 | LR10 | 3.275.432 | 0,1524 (0,1503 a 0,1548) | 2,58 | 0,724 (0,722 a 0,725) | −0,000 (−0,005 a +0,005) | 1,04 (1,03 a 1,04) | 0 (0) |
| `REING_30D` | LASSO | K10_TRAMOS | LR10 | 3.275.432 | 0,1485 (0,1469 a 0,1503) | 2,52 | 0,725 (0,724 a 0,727) | −0,000 (−0,005 a +0,005) | 1,04 (1,04 a 1,05) | 0 (0) |
| `REING_30D` | LASSO | NUCLEO | LR10 | 3.275.432 | 0,1521 (0,1500 a 0,1544) | 2,58 | 0,723 (0,722 a 0,725) | −0,000 (−0,005 a +0,005) | 1,04 (1,03 a 1,04) | 0 (0) |
| `REING_30D` | LASSO | NUCLEO_TRAMOS | LR10 | 3.275.432 | 0,1485 (0,1469 a 0,1503) | 2,52 | 0,725 (0,724 a 0,727) | −0,000 (−0,005 a +0,005) | 1,04 (1,04 a 1,05) | 0 (0) |
| `REING_30D` | LASSO | SIN_FILTRO | LR11 | 3.275.432 | 0,1732 (0,1712 a 0,1754) | 2,94 | 0,757 (0,756 a 0,758) | +0,001 (−0,004 a +0,006) | 1,03 (1,02 a 1,03) | 0 (0) |
| `REING_30D` | XGBoost | A | XGB21 | 3.275.432 | 0,1910 (0,1885 a 0,1937) | 3,24 | 0,766 (0,765 a 0,767) | +0,011 (+0,007 a +0,016) | 1,02 (1,01 a 1,02) | 0 (0) |
| `REING_30D` | XGBoost | FRECUENTES | XGB21 | 3.275.432 | 0,1903 (0,1878 a 0,1931) | 3,23 | 0,766 (0,765 a 0,768) | +0,011 (+0,007 a +0,016) | 1,02 (1,01 a 1,02) | 0 (0) |
| `REING_30D` | XGBoost | HIPOTESIS | XGB06 | 3.275.432 | 0,1496 (0,1473 a 0,1520) | 2,54 | 0,722 (0,721 a 0,723) | +0,001 (−0,004 a +0,006) | 1,00 (0,99 a 1,01) | 0 (0) |
| `REING_30D` | XGBoost | K10 | XGB50 | 3.275.432 | 0,1781 (0,1754 a 0,1807) | 3,02 | 0,753 (0,752 a 0,755) | +0,002 (−0,003 a +0,007) | 1,00 (1,00 a 1,01) | 0 (0) |
| `REING_30D` | XGBoost | NUCLEO | XGB50 | 3.275.432 | 0,1780 (0,1753 a 0,1806) | 3,02 | 0,753 (0,752 a 0,755) | +0,002 (−0,003 a +0,007) | 1,00 (1,00 a 1,01) | 0 (0) |
| `REING_30D` | XGBoost | SIN_FILTRO | XGB21 | 3.275.432 | 0,1931 (0,1905 a 0,1958) | 3,27 | 0,768 (0,767 a 0,769) | +0,007 (+0,002 a +0,012) | 1,05 (1,04 a 1,05) | 0 (0) |
| `REING_30D` | Random Forest | A | RF04 | 3.275.432 | 0,1846 (0,1820 a 0,1873) | 3,13 | 0,760 (0,758 a 0,761) | −0,004 (−0,009 a +0,001) | 1,03 (1,02 a 1,03) | 224 (3) |
| `REING_30D` | Random Forest | FRECUENTES | RF04 | 3.275.432 | 0,1834 (0,1809 a 0,1861) | 3,11 | 0,759 (0,758 a 0,760) | −0,005 (−0,010 a +0,000) | 1,03 (1,02 a 1,03) | 416 (1) |
| `REING_30D` | Random Forest | HIPOTESIS | RF18 | 3.275.432 | 0,1476 (0,1453 a 0,1499) | 2,50 | 0,719 (0,718 a 0,721) | +0,000 (−0,005 a +0,005) | 0,99 (0,99 a 1,00) | 0 (0) |
| `REING_30D` | Random Forest | K10 | RF12 | 3.275.432 | 0,1739 (0,1713 a 0,1766) | 2,95 | 0,750 (0,748 a 0,751) | +0,000 (−0,005 a +0,005) | 1,01 (1,00 a 1,01) | 0 (0) |
| `REING_30D` | Random Forest | NUCLEO | RF12 | 3.275.432 | 0,1742 (0,1716 a 0,1769) | 2,95 | 0,750 (0,749 a 0,751) | +0,000 (−0,004 a +0,005) | 1,01 (1,00 a 1,02) | 0 (0) |
| `REING_30D` | Random Forest | SIN_FILTRO | RF04 | 3.275.432 | 0,1856 (0,1832 a 0,1883) | 3,15 | 0,763 (0,762 a 0,764) | +0,002 (−0,003 a +0,007) | 1,12 (1,11 a 1,13) | 0 (0) |
| `REING_30D_CDM` | LASSO | A | LR11 | 2.792.482 | 0,1217 (0,1194 a 0,1241) | 3,43 | 0,757 (0,755 a 0,758) | +0,000 (−0,007 a +0,007) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_30D_CDM` | LASSO | A_TRAMOS | LR11 | 2.792.482 | 0,1197 (0,1177 a 0,1218) | 3,37 | 0,758 (0,756 a 0,759) | +0,000 (−0,006 a +0,008) | 1,04 (1,04 a 1,05) | 0 (0) |
| `REING_30D_CDM` | LASSO | FRECUENTES | LR12 | 2.792.482 | 0,1157 (0,1134 a 0,1180) | 3,26 | 0,754 (0,753 a 0,756) | +0,000 (−0,007 a +0,007) | 1,02 (1,01 a 1,03) | 0 (0) |
| `REING_30D_CDM` | LASSO | HIPOTESIS | LR09 | 2.792.482 | 0,0832 (0,0809 a 0,0857) | 2,34 | 0,684 (0,682 a 0,686) | −0,000 (−0,007 a +0,007) | 1,11 (1,10 a 1,12) | 0 (0) |
| `REING_30D_CDM` | LASSO | HIPOTESIS_TRAMOS | LR11 | 2.792.482 | 0,0793 (0,0780 a 0,0807) | 2,23 | 0,689 (0,687 a 0,691) | −0,000 (−0,007 a +0,007) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_30D_CDM` | LASSO | K10 | LR11 | 2.792.482 | 0,1082 (0,1058 a 0,1107) | 3,04 | 0,734 (0,733 a 0,736) | +0,000 (−0,007 a +0,007) | 1,03 (1,02 a 1,04) | 0 (0) |
| `REING_30D_CDM` | LASSO | K10_TRAMOS | LR11 | 2.792.482 | 0,1047 (0,1030 a 0,1065) | 2,95 | 0,736 (0,734 a 0,738) | +0,000 (−0,007 a +0,007) | 1,04 (1,03 a 1,04) | 0 (0) |
| `REING_30D_CDM` | LASSO | NUCLEO | LR11 | 2.792.482 | 0,1081 (0,1057 a 0,1105) | 3,04 | 0,734 (0,732 a 0,736) | +0,000 (−0,007 a +0,007) | 1,03 (1,02 a 1,04) | 0 (0) |
| `REING_30D_CDM` | LASSO | NUCLEO_TRAMOS | LR11 | 2.792.482 | 0,1048 (0,1030 a 0,1065) | 2,95 | 0,736 (0,734 a 0,737) | +0,000 (−0,007 a +0,007) | 1,03 (1,03 a 1,04) | 0 (0) |
| `REING_30D_CDM` | LASSO | SIN_FILTRO | LR11 | 2.792.482 | 0,1276 (0,1251 a 0,1301) | 3,59 | 0,771 (0,769 a 0,772) | +0,001 (−0,006 a +0,008) | 1,06 (1,05 a 1,06) | 0 (0) |
| `REING_30D_CDM` | XGBoost | A | XGB21 | 2.792.482 | 0,1471 (0,1441 a 0,1506) | 4,14 | 0,788 (0,786 a 0,789) | +0,018 (+0,011 a +0,025) | 1,02 (1,01 a 1,02) | 0 (0) |
| `REING_30D_CDM` | XGBoost | FRECUENTES | XGB21 | 2.792.482 | 0,1436 (0,1405 a 0,1470) | 4,04 | 0,787 (0,785 a 0,789) | +0,021 (+0,014 a +0,028) | 1,01 (1,01 a 1,02) | 0 (0) |
| `REING_30D_CDM` | XGBoost | HIPOTESIS | XGB06 | 2.792.482 | 0,0994 (0,0969 a 0,1021) | 2,80 | 0,725 (0,723 a 0,727) | +0,002 (−0,005 a +0,009) | 1,01 (1,00 a 1,02) | 0 (0) |
| `REING_30D_CDM` | XGBoost | K10 | XGB04 | 2.792.482 | 0,1354 (0,1323 a 0,1389) | 3,81 | 0,779 (0,777 a 0,780) | +0,005 (−0,002 a +0,012) | 1,01 (1,00 a 1,02) | 0 (0) |
| `REING_30D_CDM` | XGBoost | NUCLEO | XGB21 | 2.792.482 | 0,1351 (0,1320 a 0,1385) | 3,80 | 0,780 (0,778 a 0,781) | +0,012 (+0,004 a +0,018) | 0,99 (0,99 a 1,00) | 0 (0) |
| `REING_30D_CDM` | XGBoost | SIN_FILTRO | XGB21 | 2.792.482 | 0,1496 (0,1466 a 0,1532) | 4,21 | 0,791 (0,789 a 0,792) | +0,012 (+0,005 a +0,018) | 1,06 (1,05 a 1,07) | 0 (0) |
| `REING_30D_CDM` | Random Forest | A | RF04 | 2.792.482 | 0,1407 (0,1376 a 0,1443) | 3,96 | 0,776 (0,774 a 0,778) | −0,005 (−0,012 a +0,002) | 1,03 (1,02 a 1,03) | 19.778 (21) |
| `REING_30D_CDM` | Random Forest | FRECUENTES | RF04 | 2.792.482 | 0,1366 (0,1334 a 0,1402) | 3,84 | 0,773 (0,772 a 0,775) | −0,006 (−0,013 a +0,001) | 1,03 (1,02 a 1,04) | 23.054 (37) |
| `REING_30D_CDM` | Random Forest | HIPOTESIS | RF18 | 2.792.482 | 0,0976 (0,0952 a 0,1002) | 2,75 | 0,721 (0,719 a 0,723) | +0,000 (−0,007 a +0,007) | 0,99 (0,98 a 1,00) | 0 (0) |
| `REING_30D_CDM` | Random Forest | K10 | RF12 | 2.792.482 | 0,1305 (0,1274 a 0,1339) | 3,67 | 0,772 (0,770 a 0,774) | +0,001 (−0,006 a +0,007) | 1,01 (1,00 a 1,02) | 1.389 (0) |
| `REING_30D_CDM` | Random Forest | NUCLEO | RF12 | 2.792.482 | 0,1311 (0,1281 a 0,1345) | 3,69 | 0,772 (0,771 a 0,774) | +0,001 (−0,006 a +0,008) | 1,02 (1,01 a 1,02) | 1.105 (0) |
| `REING_30D_CDM` | Random Forest | SIN_FILTRO | RF04 | 2.792.482 | 0,1421 (0,1389 a 0,1456) | 4,00 | 0,781 (0,779 a 0,783) | +0,003 (−0,004 a +0,010) | 1,15 (1,14 a 1,16) | 839 (0) |

## 8. Lo que falta

Nada: están las 1868 combinaciones.

