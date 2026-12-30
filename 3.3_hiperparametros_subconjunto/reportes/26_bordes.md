# Revisión de los bordes de los rangos de búsqueda (script 26)

Última ejecución: etapa `conjuntos`, el 2026-12-29 19:45, en 1683,0 minutos. Commit del código: `0c4251d` (cambios sin confirmar en los scripts o las reglas de la 3.2 o la 3.3: NO). Tablas para los modelos: versión 1 del 2026-11-03. Python 3.14.5, numpy 2.5.3, scikit-learn 1.9.0, XGBoost 3.3.0. Semilla 2026. Cada ajuste usa 50 procesadores en el Random Forest y uno en XGBoost (D91) y en el LASSO. Con hospital y sin ponderar, en los cinco pliegues por paciente (D52).

Responde a la observación 5 de la revisión del profesor guía del 19 de diciembre de 2026 (D90 y D92): si el valor elegido de un hiperparámetro quedó en un extremo del rango que se probó, se prueba más allá con el mismo protocolo. Ninguna cifra sale del conjunto de prueba. LASSO es la regresión logística con penalización L1.

## 1. Verificaciones

- ✓ Las combinaciones anteriores son las del script 20 (D71 a D73), y las elegidas de la lista A, las marcadas en 20_ajuste.csv
- ✓ Las listas de referencia y los subconjuntos son los del script 25 (D53, D75 y D87)
- ✓ Las partidas de la lista A son las de reglas/parametros.csv, están guardadas por el script 20 y tienen alguna perilla que se puede ampliar en un extremo de su rango (D90 y D92)
- ✓ Cada combinación nueva cambia, respecto de su partida, solo perillas que estaban en un extremo, con valores que quedan fuera del rango del script 20
- ✓ Cada vuelta usa la lista calculada sin su pliegue (la sin filtro, la de todo desarrollo) (D53)
- ✓ Entrenamiento y validación no comparten casos ni pacientes (D52)
- ✓ La matriz tiene las columnas esperadas: 13 numéricas, 3 sí/no, los valores de las categorías y los códigos de la lista
- ✓ Cada código vale 0 o 1 en cada caso
- ✓ Las medianas, los promedios, las desviaciones y las proporciones salen solo del entrenamiento (recalculadas desde las tablas)
- ✓ Entran solo las columnas predictoras (sin HOSPITAL en los entrenamientos sin hospital) y los códigos de la lista; nunca identificadores, pliegue, año ni variables objetivo
- ✓ Cada subconjunto entra con exactamente las columnas de sus candidatas, las mismas en las cinco vueltas (D79 y D80)
- ✓ Cada modelo se entrenó con los valores de su combinación y los fijos de la 3.2, sin ponderar (D62 y D61), leídos de vuelta desde el modelo; en XGBoost, con todos sus árboles y con la matriz de su conjunto y su vuelta
- ✓ Cada caso con dato tiene exactamente una probabilidad, de la vuelta en que estuvo en validación
- ✓ Las probabilidades están entre 0 y 1, sin valores vacíos
- ✓ La AUPRC y el AUROC de las predicciones juntas coinciden con las funciones de scikit-learn
- ✓ Cada ajuste de XGBoost usó un solo procesador: su tiempo de procesador no pasa del de reloj (D91)
- ✓ En XGBoost, el corte con los árboles de la partida da las predicciones que ya estaban guardadas: el script 26 arma y entrena igual que los anteriores
- ✓ En el LASSO con tramos, cada numérica entra con los tramos del script 25 (D87)

Combinaciones nuevas guardadas: 110 de 110. Una combinación se guarda solo si pasa todas las verificaciones de su vuelta y de sus predicciones.

## 2. La regla y el resultado

La **vara** es la AUPRC de la elegida más 1 error estándar de la mejor combinación anterior de esa variable y modelo (D82 y D90). Si ninguna combinación nueva la pasa, el rango queda como está; si alguna la pasa, se lleva al profesor guía antes de cambiar nada, porque cambiar una elegida obliga a rehacer los scripts 21 a 25. La pendiente no desempata aquí. Las cifras salen de los mismos pliegues con que se elige: son algo optimistas (D70).

| Variable | Conjunto | Modelo | Elegida | Vara | Nuevas | La mejor nueva | Cambio de la AUPRC (en errores estándar) | Resultado |
|---|---|---|---|---|---|---|---|---|
| `REING_7D` | lista A | Random Forest | RF12: 0,0714 | 0,0717 | 5 de 5 | RF13_COL5: 0,0714 | −0,01 % (−0,02) | No pasa la vara: el rango queda como está |
| `REING_7D_CDM` | lista A | Random Forest | RF13: 0,0650 | 0,0654 | 4 de 4 | RF13_COL4: 0,0652 | +0,33 % (+0,48) | No pasa la vara: el rango queda como está |
| `REING_30D` | lista A | XGBoost | XGB21: 0,1910 | 0,1914 | 5 de 5 | XGB21_ARB2000: 0,1909 | −0,07 % (−0,33) | No pasa la vara: el rango queda como está |
| `REING_30D` | lista A | Random Forest | RF04: 0,1846 | 0,1849 | 4 de 4 | RF13_COL4: 0,1841 | −0,26 % (−1,60) | No pasa la vara: el rango queda como está |
| `REING_30D_CDM` | lista A | XGBoost | XGB21: 0,1471 | 0,1479 | 5 de 5 | XGB21_ARB2000: 0,1465 | −0,40 % (−0,82) | No pasa la vara: el rango queda como está |
| `REING_30D_CDM` | lista A | Random Forest | RF04: 0,1407 | 0,1415 | 4 de 4 | RF13_COL4: 0,1410 | +0,16 % (+0,31) | No pasa la vara: el rango queda como está |
| `REING_7D` | K10 | XGBoost | XGB20: 0,0686 | 0,0691 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_7D` | K10 | Random Forest | RF08: 0,0663 | 0,0667 | 1 de 1 | RF01_CASOS25: 0,0656 | −0,98 % (−1,56) | No pasa la vara: el rango queda como está |
| `REING_7D` | K10 | LASSO | LR11: 0,0529 | 0,0533 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_7D_CDM` | K10 | XGBoost | XGB20: 0,0619 | 0,0626 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_7D_CDM` | K10 | Random Forest | RF08: 0,0585 | 0,0594 | 1 de 1 | RF01_CASOS25: 0,0576 | −1,65 % (−1,12) | No pasa la vara: el rango queda como está |
| `REING_7D_CDM` | K10 | LASSO | LR12: 0,0422 | 0,0429 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_30D` | K10 | XGBoost | XGB50: 0,1781 | 0,1787 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_30D` | K10 | Random Forest | RF12: 0,1739 | 0,1744 | 1 de 1 | RF12_CASOS25: 0,1732 | −0,41 % (−1,41) | No pasa la vara: el rango queda como está |
| `REING_30D` | K10 | LASSO | LR10: 0,1524 | 0,1530 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_30D_CDM` | K10 | XGBoost | XGB04: 0,1354 | 0,1361 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_30D_CDM` | K10 | Random Forest | RF12: 0,1305 | 0,1311 | 1 de 1 | RF12_CASOS25: 0,1299 | −0,46 % (−0,95) | No pasa la vara: el rango queda como está |
| `REING_30D_CDM` | K10 | LASSO | LR11: 0,1082 | 0,1086 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_30D` | NUCLEO | XGBoost | XGB50: 0,1780 | 0,1787 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_30D` | NUCLEO | Random Forest | RF12: 0,1742 | 0,1748 | 1 de 1 | RF12_CASOS25: 0,1736 | −0,38 % (−1,21) | No pasa la vara: el rango queda como está |
| `REING_30D` | NUCLEO | LASSO | LR10: 0,1521 | 0,1527 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_30D_CDM` | NUCLEO | XGBoost | XGB21: 0,1351 | 0,1358 | 5 de 5 | XGB21_ARB2000: 0,1336 | −1,09 % (−2,04) | No pasa la vara: el rango queda como está |
| `REING_30D_CDM` | NUCLEO | Random Forest | RF12: 0,1311 | 0,1318 | 1 de 1 | RF12_CASOS25: 0,1303 | −0,60 % (−1,09) | No pasa la vara: el rango queda como está |
| `REING_30D_CDM` | NUCLEO | LASSO | LR11: 0,1081 | 0,1085 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_7D` | HIPOTESIS | XGBoost | XGB26: 0,0486 | 0,0489 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_7D` | HIPOTESIS | Random Forest | RF20: 0,0475 | 0,0477 | 6 de 6 | RF02_CASOS25: 0,0474 | −0,36 % (−0,94) | No pasa la vara: el rango queda como está |
| `REING_7D` | HIPOTESIS | LASSO | LR09: 0,0420 | 0,0425 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_7D_CDM` | HIPOTESIS | XGBoost | XGB35: 0,0365 | 0,0371 | 1 de 1 | XGB35_PROF2: 0,0350 | −4,17 % (−2,97) | No pasa la vara: el rango queda como está |
| `REING_7D_CDM` | HIPOTESIS | Random Forest | RF18: 0,0350 | 0,0351 | 3 de 3 | RF18_CASOS25: 0,0352 | +0,69 % (+1,49) | Pasa la vara: al profesor guía antes de cambiar nada |
| `REING_7D_CDM` | HIPOTESIS | LASSO | LR10: 0,0284 | 0,0292 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_30D` | HIPOTESIS | XGBoost | XGB06: 0,1496 | 0,1499 | 2 de 2 | XGB06_ARB2000: 0,1493 | −0,21 % (−1,08) | No pasa la vara: el rango queda como está |
| `REING_30D` | HIPOTESIS | Random Forest | RF18: 0,1476 | 0,1480 | 4 de 4 | RF18_CASOS25: 0,1473 | −0,15 % (−0,51) | No pasa la vara: el rango queda como está |
| `REING_30D` | HIPOTESIS | LASSO | LR08: 0,1364 | 0,1367 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_30D_CDM` | HIPOTESIS | XGBoost | XGB06: 0,0994 | 0,0998 | 2 de 2 | XGB06_ARB2000: 0,0992 | −0,26 % (−0,65) | No pasa la vara: el rango queda como está |
| `REING_30D_CDM` | HIPOTESIS | Random Forest | RF18: 0,0976 | 0,0983 | 4 de 4 | RF18_CASOS25: 0,0973 | −0,31 % (−0,41) | No pasa la vara: el rango queda como está |
| `REING_30D_CDM` | HIPOTESIS | LASSO | LR09: 0,0832 | 0,0837 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_7D` | A_TRAMOS | LASSO | LR12: 0,0585 | 0,0586 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_7D_CDM` | A_TRAMOS | LASSO | LR12: 0,0484 | 0,0491 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_30D` | A_TRAMOS | LASSO | LR11: 0,1678 | 0,1681 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_30D_CDM` | A_TRAMOS | LASSO | LR11: 0,1197 | 0,1204 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_7D` | K10_TRAMOS | LASSO | LR11: 0,0525 | 0,0527 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_7D_CDM` | K10_TRAMOS | LASSO | LR12: 0,0418 | 0,0423 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_30D` | K10_TRAMOS | LASSO | LR10: 0,1485 | 0,1490 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_30D_CDM` | K10_TRAMOS | LASSO | LR11: 0,1047 | 0,1052 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_30D` | NUCLEO_TRAMOS | LASSO | LR10: 0,1485 | 0,1490 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_30D_CDM` | NUCLEO_TRAMOS | LASSO | LR11: 0,1048 | 0,1053 | 2 de 2 | LR19_C4_64: 0,1052 | +0,41 % (+0,77) | No pasa la vara: el rango queda como está |
| `REING_7D` | HIPOTESIS_TRAMOS | LASSO | LR11: 0,0399 | 0,0400 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_7D_CDM` | HIPOTESIS_TRAMOS | LASSO | LR12: 0,0270 | 0,0271 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_30D` | HIPOTESIS_TRAMOS | LASSO | LR09: 0,1305 | 0,1308 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_30D_CDM` | HIPOTESIS_TRAMOS | LASSO | LR11: 0,0793 | 0,0795 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_7D` | SIN_FILTRO | XGBoost | XGB21: 0,0776 | 0,0778 | 5 de 5 | XGB21_ARB2000: 0,0775 | −0,11 % (−0,39) | No pasa la vara: el rango queda como está |
| `REING_7D` | SIN_FILTRO | Random Forest | RF04: 0,0736 | 0,0740 | 2 de 2 | RF04_COL5: 0,0741 | +0,71 % (+1,13) | Pasa la vara: al profesor guía antes de cambiar nada |
| `REING_7D` | SIN_FILTRO | LASSO | LR11: 0,0620 | 0,0623 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_7D_CDM` | SIN_FILTRO | XGBoost | XGB21: 0,0732 | 0,0736 | 5 de 5 | XGB21_PROF12: 0,0734 | +0,39 % (+0,72) | No pasa la vara: el rango queda como está |
| `REING_7D_CDM` | SIN_FILTRO | Random Forest | RF04: 0,0674 | 0,0681 | 2 de 2 | RF04_COL5: 0,0684 | +1,36 % (+1,40) | Pasa la vara: al profesor guía antes de cambiar nada |
| `REING_7D_CDM` | SIN_FILTRO | LASSO | LR12: 0,0537 | 0,0545 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_30D` | SIN_FILTRO | XGBoost | XGB21: 0,1931 | 0,1933 | 5 de 5 | XGB21_ARB3000: 0,1939 | +0,41 % (+3,30) | Pasa la vara: al profesor guía antes de cambiar nada |
| `REING_30D` | SIN_FILTRO | Random Forest | RF04: 0,1856 | 0,1859 | 2 de 2 | RF04_COL5: 0,1863 | +0,36 % (+2,86) | Pasa la vara: al profesor guía antes de cambiar nada |
| `REING_30D` | SIN_FILTRO | LASSO | LR11: 0,1732 | 0,1735 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_30D_CDM` | SIN_FILTRO | XGBoost | XGB21: 0,1496 | 0,1505 | 5 de 5 | XGB21_ARB3000: 0,1506 | +0,67 % (+1,12) | Pasa la vara: al profesor guía antes de cambiar nada |
| `REING_30D_CDM` | SIN_FILTRO | Random Forest | RF04: 0,1421 | 0,1427 | 2 de 2 | RF04_COL5: 0,1434 | +0,90 % (+2,02) | Pasa la vara: al profesor guía antes de cambiar nada |
| `REING_30D_CDM` | SIN_FILTRO | LASSO | LR11: 0,1276 | 0,1283 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_7D` | FRECUENTES | XGBoost | XGB20: 0,0735 | 0,0737 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_7D` | FRECUENTES | Random Forest | RF13: 0,0703 | 0,0706 | 2 de 2 | RF13_COL4: 0,0700 | −0,42 % (−0,99) | No pasa la vara: el rango queda como está |
| `REING_7D` | FRECUENTES | LASSO | LR12: 0,0567 | 0,0569 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_7D_CDM` | FRECUENTES | XGBoost | XGB20: 0,0658 | 0,0664 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_7D_CDM` | FRECUENTES | Random Forest | RF13: 0,0625 | 0,0632 | 2 de 2 | RF13_COL4: 0,0623 | −0,34 % (−0,32) | No pasa la vara: el rango queda como está |
| `REING_7D_CDM` | FRECUENTES | LASSO | LR12: 0,0438 | 0,0444 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_30D` | FRECUENTES | XGBoost | XGB21: 0,1903 | 0,1907 | 5 de 5 | XGB21_ARB2000: 0,1902 | −0,05 % (−0,24) | No pasa la vara: el rango queda como está |
| `REING_30D` | FRECUENTES | Random Forest | RF04: 0,1834 | 0,1836 | 2 de 2 | RF04_COL5: 0,1830 | −0,26 % (−2,63) | No pasa la vara: el rango queda como está |
| `REING_30D` | FRECUENTES | LASSO | LR12: 0,1668 | 0,1669 | 0 de 0 | — | — | Ninguna perilla que ampliar |
| `REING_30D_CDM` | FRECUENTES | XGBoost | XGB21: 0,1436 | 0,1443 | 5 de 5 | XGB21_ARB2000: 0,1431 | −0,33 % (−0,66) | No pasa la vara: el rango queda como está |
| `REING_30D_CDM` | FRECUENTES | Random Forest | RF04: 0,1366 | 0,1373 | 4 de 4 | RF13_COL4: 0,1370 | +0,29 % (+0,56) | No pasa la vara: el rango queda como está |
| `REING_30D_CDM` | FRECUENTES | LASSO | LR12: 0,1157 | 0,1161 | 0 de 0 | — | — | Ninguna perilla que ampliar |

**Pasan la vara:** `REING_7D_CDM`, HIPOTESIS, Random Forest (RF18_CASOS25); `REING_7D`, SIN_FILTRO, Random Forest (RF04_COL5); `REING_7D_CDM`, SIN_FILTRO, Random Forest (RF04_COL5); `REING_30D`, SIN_FILTRO, XGBoost (XGB21_ARB3000); `REING_30D`, SIN_FILTRO, Random Forest (RF04_COL5); `REING_30D_CDM`, SIN_FILTRO, XGBoost (XGB21_ARB3000); `REING_30D_CDM`, SIN_FILTRO, Random Forest (RF04_COL5). Se lleva al profesor guía antes de cambiar nada (D90).

## 3. La mejor combinación nueva de cada caso

Frente a la mejor anterior (que no siempre es la elegida: en los árboles, la elegida es la de pendiente más cercana a 1 entre las que quedan a menos de un error estándar), en cuántas de las vueltas supera a la elegida, y si su valor nuevo es el más lejano que se probó: si lo es y pasa la vara, habría que mirar todavía más allá.

| Variable | Conjunto | Modelo | Combinación | Valores | Frente a la mejor anterior | Vueltas en que gana | Pendiente | Casos en 0 | ¿El valor más lejano? |
|---|---|---|---|---|---|---|---|---|---|
| `REING_7D` | lista A | Random Forest | RF13_COL5 | hoja mínima 19; columnas por pregunta: raíz × 5; casos por árbol: todos | −0,41 % (RF13) | 2 de 5 | 0,91 | 17.491 | sí |
| `REING_7D_CDM` | lista A | Random Forest | RF13_COL4 | hoja mínima 19; columnas por pregunta: raíz × 4; casos por árbol: todos | +0,33 % (RF13) | 4 de 5 | 0,93 | 85.228 | no |
| `REING_30D` | lista A | XGBoost | XGB21_ARB2000 | 2.000 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | −0,07 % (XGB21) | 2 de 5 | 1,01 | 0 | no |
| `REING_30D` | lista A | Random Forest | RF13_COL4 | hoja mínima 19; columnas por pregunta: raíz × 4; casos por árbol: todos | −0,26 % (RF04) | 0 de 5 | 1,03 | 161 | no |
| `REING_30D_CDM` | lista A | XGBoost | XGB21_ARB2000 | 2.000 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | −0,40 % (XGB21) | 0 de 5 | 1,00 | 0 | no |
| `REING_30D_CDM` | lista A | Random Forest | RF13_COL4 | hoja mínima 19; columnas por pregunta: raíz × 4; casos por árbol: todos | +0,06 % (RF13) | 4 de 5 | 1,03 | 17.471 | no |
| `REING_7D` | K10 | Random Forest | RF01_CASOS25 | hoja mínima 30; columnas por pregunta: raíz × 2; casos por árbol: 25 % | −1,08 % (RF01) | 1 de 5 | 1,04 | 0 | sí |
| `REING_7D_CDM` | K10 | Random Forest | RF01_CASOS25 | hoja mínima 30; columnas por pregunta: raíz × 2; casos por árbol: 25 % | −1,71 % (RF01) | 0 de 5 | 1,06 | 757 | sí |
| `REING_30D` | K10 | Random Forest | RF12_CASOS25 | hoja mínima 15; columnas por pregunta: raíz × 2; casos por árbol: 25 % | −0,41 % (RF12) | 0 de 5 | 1,03 | 0 | sí |
| `REING_30D_CDM` | K10 | Random Forest | RF12_CASOS25 | hoja mínima 15; columnas por pregunta: raíz × 2; casos por árbol: 25 % | −0,46 % (RF12) | 0 de 5 | 1,04 | 1.396 | sí |
| `REING_30D` | NUCLEO | Random Forest | RF12_CASOS25 | hoja mínima 15; columnas por pregunta: raíz × 2; casos por árbol: 25 % | −0,38 % (RF12) | 0 de 5 | 1,04 | 0 | sí |
| `REING_30D_CDM` | NUCLEO | XGBoost | XGB21_ARB2000 | 2.000 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | −1,48 % (XGB20) | 0 de 5 | 0,97 | 0 | no |
| `REING_30D_CDM` | NUCLEO | Random Forest | RF12_CASOS25 | hoja mínima 15; columnas por pregunta: raíz × 2; casos por árbol: 25 % | −0,60 % (RF12) | 0 de 5 | 1,05 | 841 | sí |
| `REING_7D` | HIPOTESIS | Random Forest | RF02_CASOS25 | hoja mínima 153; columnas por pregunta: raíz × 1; casos por árbol: 25 % | −0,63 % (RF02) | 1 de 5 | 1,04 | 0 | sí |
| `REING_7D_CDM` | HIPOTESIS | XGBoost | XGB35_PROF2 | 431 árboles; tasa 0,142; profundidad 2; peso mínimo 1,49; casos 0,747; columnas 0,917 | −5,21 % (XGB26) | 0 de 5 | 1,04 | 0 | sí |
| `REING_7D_CDM` | HIPOTESIS | Random Forest | RF18_CASOS25 | hoja mínima 123; columnas por pregunta: raíz × 2; casos por árbol: 25 % | +0,29 % (RF03) | 5 de 5 | 0,99 | 25 | sí |
| `REING_30D` | HIPOTESIS | XGBoost | XGB06_ARB2000 | 2.000 árboles; tasa 0,011; profundidad 8; peso mínimo 9,6; casos 0,919; columnas 0,809 | −0,23 % (XGB31) | 0 de 5 | 0,99 | 0 | no |
| `REING_30D` | HIPOTESIS | Random Forest | RF18_CASOS25 | hoja mínima 123; columnas por pregunta: raíz × 2; casos por árbol: 25 % | −0,22 % (RF02) | 0 de 5 | 1,01 | 0 | sí |
| `REING_30D_CDM` | HIPOTESIS | XGBoost | XGB06_ARB2000 | 2.000 árboles; tasa 0,011; profundidad 8; peso mínimo 9,6; casos 0,919; columnas 0,809 | −0,26 % (XGB06) | 0 de 5 | 0,99 | 0 | no |
| `REING_30D_CDM` | HIPOTESIS | Random Forest | RF18_CASOS25 | hoja mínima 123; columnas por pregunta: raíz × 2; casos por árbol: 25 % | −0,31 % (RF20) | 1 de 5 | 1,02 | 0 | sí |
| `REING_30D_CDM` | NUCLEO_TRAMOS | LASSO | LR19_C4_64 | C = 4,64 | +0,00 % (LR19) | 5 de 5 | 1,00 | 0 | sí |
| `REING_7D` | SIN_FILTRO | XGBoost | XGB21_ARB2000 | 2.000 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | −0,11 % (XGB21) | 1 de 5 | 1,03 | 0 | no |
| `REING_7D` | SIN_FILTRO | Random Forest | RF04_COL5 | hoja mínima 12; columnas por pregunta: raíz × 5; casos por árbol: todos | +0,71 % (RF04) | 5 de 5 | 1,00 | 4.405 | sí |
| `REING_7D_CDM` | SIN_FILTRO | XGBoost | XGB21_PROF12 | 1.500 árboles; tasa 0,0288; profundidad 12; peso mínimo 2,32; casos 0,838; columnas 0,481 | +0,39 % (XGB21) | 3 de 5 | 1,02 | 0 | sí |
| `REING_7D_CDM` | SIN_FILTRO | Random Forest | RF04_COL5 | hoja mínima 12; columnas por pregunta: raíz × 5; casos por árbol: todos | +1,36 % (RF04) | 4 de 5 | 1,00 | 67.074 | sí |
| `REING_30D` | SIN_FILTRO | XGBoost | XGB21_ARB3000 | 3.000 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | +0,41 % (XGB21) | 5 de 5 | 1,03 | 0 | sí |
| `REING_30D` | SIN_FILTRO | Random Forest | RF04_COL5 | hoja mínima 12; columnas por pregunta: raíz × 5; casos por árbol: todos | +0,36 % (RF04) | 5 de 5 | 1,07 | 28 | sí |
| `REING_30D_CDM` | SIN_FILTRO | XGBoost | XGB21_ARB3000 | 3.000 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | +0,67 % (XGB21) | 5 de 5 | 1,03 | 0 | sí |
| `REING_30D_CDM` | SIN_FILTRO | Random Forest | RF04_COL5 | hoja mínima 12; columnas por pregunta: raíz × 5; casos por árbol: todos | +0,90 % (RF04) | 5 de 5 | 1,09 | 9.943 | sí |
| `REING_7D` | FRECUENTES | Random Forest | RF13_COL4 | hoja mínima 19; columnas por pregunta: raíz × 4; casos por árbol: todos | −0,42 % (RF13) | 1 de 5 | 0,94 | 13.501 | no |
| `REING_7D_CDM` | FRECUENTES | Random Forest | RF13_COL4 | hoja mínima 19; columnas por pregunta: raíz × 4; casos por árbol: todos | −0,34 % (RF13) | 1 de 5 | 0,94 | 91.978 | no |
| `REING_30D` | FRECUENTES | XGBoost | XGB21_ARB2000 | 2.000 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | −0,05 % (XGB21) | 2 de 5 | 1,00 | 0 | no |
| `REING_30D` | FRECUENTES | Random Forest | RF04_COL5 | hoja mínima 12; columnas por pregunta: raíz × 5; casos por árbol: todos | −0,26 % (RF04) | 1 de 5 | 0,99 | 3.803 | sí |
| `REING_30D_CDM` | FRECUENTES | XGBoost | XGB21_ARB2000 | 2.000 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | −0,33 % (XGB21) | 0 de 5 | 1,00 | 0 | no |
| `REING_30D_CDM` | FRECUENTES | Random Forest | RF13_COL4 | hoja mínima 19; columnas por pregunta: raíz × 4; casos por árbol: todos | +0,24 % (RF13) | 5 de 5 | 1,04 | 17.954 | no |

## 4. Las combinaciones nuevas

El código dice de qué combinación parte y qué cambia: COL, las columnas por pregunta (veces la raíz; COL05 es la mitad); CASOS, los casos por árbol (%); ARB, los árboles; PROF, la profundidad; C, el C. En XGBoost, las que solo difieren en el número de árboles salen del mismo entrenamiento, que se cuenta una sola vez, en la de más árboles. Los minutos suman los cinco ajustes de cada combinación, que en XGBoost corren a la vez.

| Variable | Conjunto | Combinación | Valores | AUPRC | Error estándar | Frente a la elegida | AUROC | Pendiente | Casos en 0 | Minutos |
|---|---|---|---|---|---|---|---|---|---|---|
| `REING_7D` | lista A | RF04_COL4 | hoja mínima 12; columnas por pregunta: raíz × 4; casos por árbol: todos | 0,0706 | 0,0003 | −1,09 % | 0,723 | 0,87 | 30.379 | 96,1 |
| `REING_7D` | lista A | RF04_COL5 | hoja mínima 12; columnas por pregunta: raíz × 5; casos por árbol: todos | 0,0702 | 0,0004 | −1,69 % | 0,723 | 0,84 | 48.566 | 104,0 |
| `REING_7D` | lista A | RF13_COL4 | hoja mínima 19; columnas por pregunta: raíz × 4; casos por árbol: todos | 0,0711 | 0,0002 | −0,33 % | 0,727 | 0,93 | 9.744 | 63,0 |
| `REING_7D` | lista A | RF13_COL5 | hoja mínima 19; columnas por pregunta: raíz × 5; casos por árbol: todos | 0,0714 | 0,0002 | −0,01 % | 0,727 | 0,91 | 17.491 | 103,8 |
| `REING_7D` | lista A | RF12_CASOS25 | hoja mínima 15; columnas por pregunta: raíz × 2; casos por árbol: 25 % | 0,0698 | 0,0004 | −2,27 % | 0,728 | 1,05 | 264 | 12,7 |
| `REING_7D_CDM` | lista A | RF04_COL4 | hoja mínima 12; columnas por pregunta: raíz × 4; casos por árbol: todos | 0,0648 | 0,0005 | −0,29 % | 0,753 | 0,86 | 155.561 | 52,6 |
| `REING_7D_CDM` | lista A | RF04_COL5 | hoja mínima 12; columnas por pregunta: raíz × 5; casos por árbol: todos | 0,0645 | 0,0005 | −0,75 % | 0,752 | 0,83 | 197.358 | 56,6 |
| `REING_7D_CDM` | lista A | RF13_COL4 | hoja mínima 19; columnas por pregunta: raíz × 4; casos por árbol: todos | 0,0652 | 0,0005 | +0,33 % | 0,758 | 0,93 | 85.228 | 51,8 |
| `REING_7D_CDM` | lista A | RF13_COL5 | hoja mínima 19; columnas por pregunta: raíz × 5; casos por árbol: todos | 0,0651 | 0,0006 | +0,12 % | 0,758 | 0,90 | 115.538 | 53,1 |
| `REING_30D` | lista A | XGB21_PROF12 | 1.500 árboles; tasa 0,0288; profundidad 12; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1903 | 0,0005 | −0,36 % | 0,766 | 1,00 | 0 | 0,0 |
| `REING_30D` | lista A | XGB21_ARB2000 | 2.000 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1909 | 0,0004 | −0,07 % | 0,766 | 1,01 | 0 | 0,0 |
| `REING_30D` | lista A | XGB21_ARB2000_PROF12 | 2.000 árboles; tasa 0,0288; profundidad 12; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1896 | 0,0005 | −0,76 % | 0,766 | 0,99 | 0 | 0,0 |
| `REING_30D` | lista A | XGB21_ARB3000 | 3.000 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1896 | 0,0005 | −0,75 % | 0,766 | 0,99 | 0 | 87,6 |
| `REING_30D` | lista A | XGB21_ARB3000_PROF12 | 3.000 árboles; tasa 0,0288; profundidad 12; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1873 | 0,0006 | −1,93 % | 0,765 | 0,97 | 0 | 107,2 |
| `REING_30D` | lista A | RF04_COL4 | hoja mínima 12; columnas por pregunta: raíz × 4; casos por árbol: todos | 0,1841 | 0,0003 | −0,26 % | 0,759 | 1,00 | 1.275 | 99,5 |
| `REING_30D` | lista A | RF04_COL5 | hoja mínima 12; columnas por pregunta: raíz × 5; casos por árbol: todos | 0,1838 | 0,0003 | −0,41 % | 0,759 | 0,99 | 3.053 | 141,2 |
| `REING_30D` | lista A | RF13_COL4 | hoja mínima 19; columnas por pregunta: raíz × 4; casos por árbol: todos | 0,1841 | 0,0003 | −0,26 % | 0,760 | 1,03 | 161 | 114,7 |
| `REING_30D` | lista A | RF13_COL5 | hoja mínima 19; columnas por pregunta: raíz × 5; casos por árbol: todos | 0,1840 | 0,0003 | −0,31 % | 0,760 | 1,02 | 552 | 144,1 |
| `REING_30D_CDM` | lista A | XGB21_PROF12 | 1.500 árboles; tasa 0,0288; profundidad 12; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1462 | 0,0008 | −0,63 % | 0,788 | 0,99 | 0 | 0,0 |
| `REING_30D_CDM` | lista A | XGB21_ARB2000 | 2.000 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1465 | 0,0008 | −0,40 % | 0,788 | 1,00 | 0 | 0,0 |
| `REING_30D_CDM` | lista A | XGB21_ARB2000_PROF12 | 2.000 árboles; tasa 0,0288; profundidad 12; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1449 | 0,0009 | −1,53 % | 0,787 | 0,97 | 0 | 0,0 |
| `REING_30D_CDM` | lista A | XGB21_ARB3000 | 3.000 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1448 | 0,0008 | −1,59 % | 0,787 | 0,97 | 0 | 61,8 |
| `REING_30D_CDM` | lista A | XGB21_ARB3000_PROF12 | 3.000 árboles; tasa 0,0288; profundidad 12; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1416 | 0,0010 | −3,76 % | 0,784 | 0,93 | 0 | 73,6 |
| `REING_30D_CDM` | lista A | RF04_COL4 | hoja mínima 12; columnas por pregunta: raíz × 4; casos por árbol: todos | 0,1406 | 0,0009 | −0,08 % | 0,775 | 1,00 | 38.129 | 53,8 |
| `REING_30D_CDM` | lista A | RF04_COL5 | hoja mínima 12; columnas por pregunta: raíz × 5; casos por árbol: todos | 0,1403 | 0,0008 | −0,33 % | 0,775 | 0,97 | 54.151 | 64,7 |
| `REING_30D_CDM` | lista A | RF13_COL4 | hoja mínima 19; columnas por pregunta: raíz × 4; casos por árbol: todos | 0,1410 | 0,0008 | +0,16 % | 0,777 | 1,03 | 17.471 | 70,9 |
| `REING_30D_CDM` | lista A | RF13_COL5 | hoja mínima 19; columnas por pregunta: raíz × 5; casos por árbol: todos | 0,1405 | 0,0009 | −0,18 % | 0,777 | 1,02 | 26.344 | 76,9 |
| `REING_7D` | K10 | RF01_CASOS25 | hoja mínima 30; columnas por pregunta: raíz × 2; casos por árbol: 25 % | 0,0656 | 0,0006 | −0,98 % | 0,724 | 1,04 | 0 | 5,0 |
| `REING_7D_CDM` | K10 | RF01_CASOS25 | hoja mínima 30; columnas por pregunta: raíz × 2; casos por árbol: 25 % | 0,0576 | 0,0010 | −1,65 % | 0,763 | 1,06 | 757 | 3,4 |
| `REING_30D` | K10 | RF12_CASOS25 | hoja mínima 15; columnas por pregunta: raíz × 2; casos por árbol: 25 % | 0,1732 | 0,0004 | −0,41 % | 0,750 | 1,03 | 0 | 6,7 |
| `REING_30D_CDM` | K10 | RF12_CASOS25 | hoja mínima 15; columnas por pregunta: raíz × 2; casos por árbol: 25 % | 0,1299 | 0,0007 | −0,46 % | 0,772 | 1,04 | 1.396 | 4,8 |
| `REING_30D` | NUCLEO | RF12_CASOS25 | hoja mínima 15; columnas por pregunta: raíz × 2; casos por árbol: 25 % | 0,1736 | 0,0005 | −0,38 % | 0,750 | 1,04 | 0 | 6,7 |
| `REING_30D_CDM` | NUCLEO | XGB21_PROF12 | 1.500 árboles; tasa 0,0288; profundidad 12; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1324 | 0,0006 | −1,93 % | 0,778 | 0,96 | 0 | 0,0 |
| `REING_30D_CDM` | NUCLEO | XGB21_ARB2000 | 2.000 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1336 | 0,0007 | −1,09 % | 0,779 | 0,97 | 0 | 0,0 |
| `REING_30D_CDM` | NUCLEO | XGB21_ARB2000_PROF12 | 2.000 árboles; tasa 0,0288; profundidad 12; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1300 | 0,0007 | −3,77 % | 0,776 | 0,93 | 0 | 0,0 |
| `REING_30D_CDM` | NUCLEO | XGB21_ARB3000 | 3.000 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1304 | 0,0007 | −3,47 % | 0,776 | 0,93 | 0 | 51,7 |
| `REING_30D_CDM` | NUCLEO | XGB21_ARB3000_PROF12 | 3.000 árboles; tasa 0,0288; profundidad 12; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1252 | 0,0006 | −7,33 % | 0,771 | 0,88 | 0 | 62,5 |
| `REING_30D_CDM` | NUCLEO | RF12_CASOS25 | hoja mínima 15; columnas por pregunta: raíz × 2; casos por árbol: 25 % | 0,1303 | 0,0007 | −0,60 % | 0,772 | 1,05 | 841 | 4,8 |
| `REING_7D` | HIPOTESIS | RF20_CASOS25 | hoja mínima 159; columnas por pregunta: raíz × 1; casos por árbol: 25 % | 0,0473 | 0,0002 | −0,43 % | 0,682 | 1,04 | 0 | 1,6 |
| `REING_7D` | HIPOTESIS | RF20_COL05 | hoja mínima 159; columnas por pregunta: la mitad de la raíz; casos por árbol: 50 % | 0,0473 | 0,0001 | −0,51 % | 0,680 | 1,05 | 0 | 2,1 |
| `REING_7D` | HIPOTESIS | RF20_COL05_CASOS25 | hoja mínima 159; columnas por pregunta: la mitad de la raíz; casos por árbol: 25 % | 0,0471 | 0,0002 | −0,83 % | 0,682 | 1,12 | 0 | 1,3 |
| `REING_7D` | HIPOTESIS | RF02_CASOS25 | hoja mínima 153; columnas por pregunta: raíz × 1; casos por árbol: 25 % | 0,0474 | 0,0002 | −0,36 % | 0,681 | 1,04 | 0 | 1,6 |
| `REING_7D` | HIPOTESIS | RF02_COL05 | hoja mínima 153; columnas por pregunta: la mitad de la raíz; casos por árbol: 50 % | 0,0473 | 0,0002 | −0,51 % | 0,680 | 1,05 | 0 | 2,2 |
| `REING_7D` | HIPOTESIS | RF02_COL05_CASOS25 | hoja mínima 153; columnas por pregunta: la mitad de la raíz; casos por árbol: 25 % | 0,0470 | 0,0001 | −1,07 % | 0,681 | 1,11 | 0 | 1,4 |
| `REING_7D_CDM` | HIPOTESIS | XGB35_PROF2 | 431 árboles; tasa 0,142; profundidad 2; peso mínimo 1,49; casos 0,747; columnas 0,917 | 0,0350 | 0,0003 | −4,17 % | 0,702 | 1,04 | 0 | 2,4 |
| `REING_7D_CDM` | HIPOTESIS | RF18_CASOS25 | hoja mínima 123; columnas por pregunta: raíz × 2; casos por árbol: 25 % | 0,0352 | 0,0002 | +0,69 % | 0,702 | 0,99 | 25 | 1,7 |
| `REING_7D_CDM` | HIPOTESIS | RF03_COL4 | hoja mínima 320; columnas por pregunta: raíz × 4; casos por árbol: todos | 0,0347 | 0,0002 | −0,85 % | 0,698 | 0,87 | 378 | 5,0 |
| `REING_7D_CDM` | HIPOTESIS | RF03_COL5 | hoja mínima 320; columnas por pregunta: raíz × 5; casos por árbol: todos | 0,0342 | 0,0001 | −2,30 % | 0,695 | 0,83 | 32.791 | 5,8 |
| `REING_30D` | HIPOTESIS | XGB06_ARB2000 | 2.000 árboles; tasa 0,011; profundidad 8; peso mínimo 9,6; casos 0,919; columnas 0,809 | 0,1493 | 0,0003 | −0,21 % | 0,722 | 0,99 | 0 | 0,0 |
| `REING_30D` | HIPOTESIS | XGB06_ARB3000 | 3.000 árboles; tasa 0,011; profundidad 8; peso mínimo 9,6; casos 0,919; columnas 0,809 | 0,1486 | 0,0004 | −0,70 % | 0,722 | 0,98 | 0 | 58,3 |
| `REING_30D` | HIPOTESIS | RF18_CASOS25 | hoja mínima 123; columnas por pregunta: raíz × 2; casos por árbol: 25 % | 0,1473 | 0,0003 | −0,15 % | 0,720 | 1,01 | 0 | 2,5 |
| `REING_30D` | HIPOTESIS | RF02_CASOS25 | hoja mínima 153; columnas por pregunta: raíz × 1; casos por árbol: 25 % | 0,1471 | 0,0003 | −0,34 % | 0,720 | 1,06 | 0 | 1,6 |
| `REING_30D` | HIPOTESIS | RF02_COL05 | hoja mínima 153; columnas por pregunta: la mitad de la raíz; casos por árbol: 50 % | 0,1459 | 0,0004 | −1,10 % | 0,720 | 1,11 | 0 | 2,2 |
| `REING_30D` | HIPOTESIS | RF02_COL05_CASOS25 | hoja mínima 153; columnas por pregunta: la mitad de la raíz; casos por árbol: 25 % | 0,1449 | 0,0003 | −1,79 % | 0,720 | 1,15 | 0 | 1,3 |
| `REING_30D_CDM` | HIPOTESIS | XGB06_ARB2000 | 2.000 árboles; tasa 0,011; profundidad 8; peso mínimo 9,6; casos 0,919; columnas 0,809 | 0,0992 | 0,0004 | −0,26 % | 0,725 | 0,99 | 0 | 0,0 |
| `REING_30D_CDM` | HIPOTESIS | XGB06_ARB3000 | 3.000 árboles; tasa 0,011; profundidad 8; peso mínimo 9,6; casos 0,919; columnas 0,809 | 0,0985 | 0,0004 | −0,93 % | 0,724 | 0,98 | 0 | 38,6 |
| `REING_30D_CDM` | HIPOTESIS | RF18_CASOS25 | hoja mínima 123; columnas por pregunta: raíz × 2; casos por árbol: 25 % | 0,0973 | 0,0005 | −0,31 % | 0,722 | 1,02 | 0 | 1,9 |
| `REING_30D_CDM` | HIPOTESIS | RF20_CASOS25 | hoja mínima 159; columnas por pregunta: raíz × 1; casos por árbol: 25 % | 0,0967 | 0,0006 | −0,94 % | 0,722 | 1,09 | 0 | 1,3 |
| `REING_30D_CDM` | HIPOTESIS | RF20_COL05 | hoja mínima 159; columnas por pregunta: la mitad de la raíz; casos por árbol: 50 % | 0,0962 | 0,0006 | −1,44 % | 0,722 | 1,12 | 0 | 1,8 |
| `REING_30D_CDM` | HIPOTESIS | RF20_COL05_CASOS25 | hoja mínima 159; columnas por pregunta: la mitad de la raíz; casos por árbol: 25 % | 0,0952 | 0,0006 | −2,48 % | 0,722 | 1,19 | 0 | 1,1 |
| `REING_30D_CDM` | NUCLEO_TRAMOS | LR19_C2_15 | C = 2,15 | 0,1052 | 0,0006 | +0,41 % | 0,737 | 1,00 | 0 | 0,5 |
| `REING_30D_CDM` | NUCLEO_TRAMOS | LR19_C4_64 | C = 4,64 | 0,1052 | 0,0006 | +0,41 % | 0,737 | 1,00 | 0 | 0,5 |
| `REING_7D` | SIN_FILTRO | XGB21_PROF12 | 1.500 árboles; tasa 0,0288; profundidad 12; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,0774 | 0,0004 | −0,23 % | 0,746 | 1,03 | 0 | 0,0 |
| `REING_7D` | SIN_FILTRO | XGB21_ARB2000 | 2.000 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,0775 | 0,0003 | −0,11 % | 0,746 | 1,03 | 0 | 0,0 |
| `REING_7D` | SIN_FILTRO | XGB21_ARB2000_PROF12 | 2.000 árboles; tasa 0,0288; profundidad 12; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,0772 | 0,0004 | −0,51 % | 0,746 | 1,01 | 0 | 0,0 |
| `REING_7D` | SIN_FILTRO | XGB21_ARB3000 | 3.000 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,0771 | 0,0003 | −0,62 % | 0,746 | 1,00 | 0 | 93,0 |
| `REING_7D` | SIN_FILTRO | XGB21_ARB3000_PROF12 | 3.000 árboles; tasa 0,0288; profundidad 12; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,0766 | 0,0003 | −1,32 % | 0,745 | 0,98 | 0 | 106,0 |
| `REING_7D` | SIN_FILTRO | RF04_COL4 | hoja mínima 12; columnas por pregunta: raíz × 4; casos por árbol: todos | 0,0739 | 0,0004 | +0,48 % | 0,735 | 1,03 | 1.175 | 83,4 |
| `REING_7D` | SIN_FILTRO | RF04_COL5 | hoja mínima 12; columnas por pregunta: raíz × 5; casos por árbol: todos | 0,0741 | 0,0004 | +0,71 % | 0,734 | 1,00 | 4.405 | 97,5 |
| `REING_7D_CDM` | SIN_FILTRO | XGB21_PROF12 | 1.500 árboles; tasa 0,0288; profundidad 12; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,0734 | 0,0003 | +0,39 % | 0,785 | 1,02 | 0 | 0,0 |
| `REING_7D_CDM` | SIN_FILTRO | XGB21_ARB2000 | 2.000 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,0730 | 0,0004 | −0,28 % | 0,785 | 1,02 | 0 | 0,0 |
| `REING_7D_CDM` | SIN_FILTRO | XGB21_ARB2000_PROF12 | 2.000 árboles; tasa 0,0288; profundidad 12; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,0731 | 0,0003 | −0,08 % | 0,785 | 1,00 | 0 | 0,0 |
| `REING_7D_CDM` | SIN_FILTRO | XGB21_ARB3000 | 3.000 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,0723 | 0,0004 | −1,12 % | 0,784 | 0,99 | 0 | 68,8 |
| `REING_7D_CDM` | SIN_FILTRO | XGB21_ARB3000_PROF12 | 3.000 árboles; tasa 0,0288; profundidad 12; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,0721 | 0,0003 | −1,41 % | 0,783 | 0,96 | 0 | 77,5 |
| `REING_7D_CDM` | SIN_FILTRO | RF04_COL4 | hoja mínima 12; columnas por pregunta: raíz × 4; casos por árbol: todos | 0,0677 | 0,0007 | +0,39 % | 0,766 | 1,04 | 35.403 | 42,6 |
| `REING_7D_CDM` | SIN_FILTRO | RF04_COL5 | hoja mínima 12; columnas por pregunta: raíz × 5; casos por árbol: todos | 0,0684 | 0,0006 | +1,36 % | 0,766 | 1,00 | 67.074 | 63,4 |
| `REING_30D` | SIN_FILTRO | XGB21_PROF12 | 1.500 árboles; tasa 0,0288; profundidad 12; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1935 | 0,0003 | +0,20 % | 0,769 | 1,04 | 0 | 0,0 |
| `REING_30D` | SIN_FILTRO | XGB21_ARB2000 | 2.000 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1935 | 0,0002 | +0,23 % | 0,769 | 1,04 | 0 | 0,0 |
| `REING_30D` | SIN_FILTRO | XGB21_ARB2000_PROF12 | 2.000 árboles; tasa 0,0288; profundidad 12; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1937 | 0,0003 | +0,34 % | 0,770 | 1,03 | 0 | 0,0 |
| `REING_30D` | SIN_FILTRO | XGB21_ARB3000 | 3.000 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1939 | 0,0003 | +0,41 % | 0,770 | 1,03 | 0 | 106,6 |
| `REING_30D` | SIN_FILTRO | XGB21_ARB3000_PROF12 | 3.000 árboles; tasa 0,0288; profundidad 12; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1937 | 0,0003 | +0,33 % | 0,770 | 1,01 | 0 | 121,6 |
| `REING_30D` | SIN_FILTRO | RF04_COL4 | hoja mínima 12; columnas por pregunta: raíz × 4; casos por árbol: todos | 0,1862 | 0,0003 | +0,31 % | 0,763 | 1,09 | 2 | 98,6 |
| `REING_30D` | SIN_FILTRO | RF04_COL5 | hoja mínima 12; columnas por pregunta: raíz × 5; casos por árbol: todos | 0,1863 | 0,0003 | +0,36 % | 0,763 | 1,07 | 28 | 80,3 |
| `REING_30D_CDM` | SIN_FILTRO | XGB21_PROF12 | 1.500 árboles; tasa 0,0288; profundidad 12; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1502 | 0,0009 | +0,38 % | 0,792 | 1,05 | 0 | 0,0 |
| `REING_30D_CDM` | SIN_FILTRO | XGB21_ARB2000 | 2.000 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1502 | 0,0009 | +0,38 % | 0,792 | 1,05 | 0 | 0,0 |
| `REING_30D_CDM` | SIN_FILTRO | XGB21_ARB2000_PROF12 | 2.000 árboles; tasa 0,0288; profundidad 12; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1504 | 0,0009 | +0,56 % | 0,793 | 1,03 | 0 | 0,0 |
| `REING_30D_CDM` | SIN_FILTRO | XGB21_ARB3000 | 3.000 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1506 | 0,0009 | +0,67 % | 0,793 | 1,03 | 0 | 75,6 |
| `REING_30D_CDM` | SIN_FILTRO | XGB21_ARB3000_PROF12 | 3.000 árboles; tasa 0,0288; profundidad 12; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1503 | 0,0008 | +0,48 % | 0,793 | 1,01 | 0 | 84,4 |
| `REING_30D_CDM` | SIN_FILTRO | RF04_COL4 | hoja mínima 12; columnas por pregunta: raíz × 4; casos por árbol: todos | 0,1428 | 0,0007 | +0,52 % | 0,782 | 1,12 | 4.017 | 46,4 |
| `REING_30D_CDM` | SIN_FILTRO | RF04_COL5 | hoja mínima 12; columnas por pregunta: raíz × 5; casos por árbol: todos | 0,1434 | 0,0008 | +0,90 % | 0,782 | 1,09 | 9.943 | 86,6 |
| `REING_7D` | FRECUENTES | RF13_COL4 | hoja mínima 19; columnas por pregunta: raíz × 4; casos por árbol: todos | 0,0700 | 0,0004 | −0,42 % | 0,726 | 0,94 | 13.501 | 99,6 |
| `REING_7D` | FRECUENTES | RF13_COL5 | hoja mínima 19; columnas por pregunta: raíz × 5; casos por árbol: todos | 0,0698 | 0,0004 | −0,79 % | 0,725 | 0,91 | 20.344 | 113,2 |
| `REING_7D_CDM` | FRECUENTES | RF13_COL4 | hoja mínima 19; columnas por pregunta: raíz × 4; casos por árbol: todos | 0,0623 | 0,0006 | −0,34 % | 0,756 | 0,94 | 91.978 | 63,5 |
| `REING_7D_CDM` | FRECUENTES | RF13_COL5 | hoja mínima 19; columnas por pregunta: raíz × 5; casos por árbol: todos | 0,0621 | 0,0007 | −0,55 % | 0,756 | 0,91 | 116.301 | 49,9 |
| `REING_30D` | FRECUENTES | XGB21_PROF12 | 1.500 árboles; tasa 0,0288; profundidad 12; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1898 | 0,0005 | −0,29 % | 0,767 | 1,00 | 0 | 0,0 |
| `REING_30D` | FRECUENTES | XGB21_ARB2000 | 2.000 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1902 | 0,0004 | −0,05 % | 0,767 | 1,00 | 0 | 0,0 |
| `REING_30D` | FRECUENTES | XGB21_ARB2000_PROF12 | 2.000 árboles; tasa 0,0288; profundidad 12; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1891 | 0,0005 | −0,66 % | 0,766 | 0,99 | 0 | 0,0 |
| `REING_30D` | FRECUENTES | XGB21_ARB3000 | 3.000 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1894 | 0,0005 | −0,50 % | 0,766 | 0,99 | 0 | 102,0 |
| `REING_30D` | FRECUENTES | XGB21_ARB3000_PROF12 | 3.000 árboles; tasa 0,0288; profundidad 12; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1870 | 0,0007 | −1,75 % | 0,765 | 0,96 | 0 | 129,2 |
| `REING_30D` | FRECUENTES | RF04_COL4 | hoja mínima 12; columnas por pregunta: raíz × 4; casos por árbol: todos | 0,1829 | 0,0002 | −0,27 % | 0,758 | 1,00 | 1.863 | 118,0 |
| `REING_30D` | FRECUENTES | RF04_COL5 | hoja mínima 12; columnas por pregunta: raíz × 5; casos por árbol: todos | 0,1830 | 0,0004 | −0,26 % | 0,758 | 0,99 | 3.803 | 161,0 |
| `REING_30D_CDM` | FRECUENTES | XGB21_PROF12 | 1.500 árboles; tasa 0,0288; profundidad 12; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1428 | 0,0008 | −0,54 % | 0,787 | 0,99 | 0 | 0,0 |
| `REING_30D_CDM` | FRECUENTES | XGB21_ARB2000 | 2.000 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1431 | 0,0007 | −0,33 % | 0,787 | 1,00 | 0 | 0,0 |
| `REING_30D_CDM` | FRECUENTES | XGB21_ARB2000_PROF12 | 2.000 árboles; tasa 0,0288; profundidad 12; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1415 | 0,0008 | −1,42 % | 0,785 | 0,96 | 0 | 0,0 |
| `REING_30D_CDM` | FRECUENTES | XGB21_ARB3000 | 3.000 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1415 | 0,0008 | −1,46 % | 0,785 | 0,96 | 0 | 76,8 |
| `REING_30D_CDM` | FRECUENTES | XGB21_ARB3000_PROF12 | 3.000 árboles; tasa 0,0288; profundidad 12; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1385 | 0,0009 | −3,56 % | 0,781 | 0,91 | 0 | 91,1 |
| `REING_30D_CDM` | FRECUENTES | RF04_COL4 | hoja mínima 12; columnas por pregunta: raíz × 4; casos por árbol: todos | 0,1363 | 0,0008 | −0,24 % | 0,772 | 1,00 | 40.296 | 95,2 |
| `REING_30D_CDM` | FRECUENTES | RF04_COL5 | hoja mínima 12; columnas por pregunta: raíz × 5; casos por árbol: todos | 0,1359 | 0,0007 | −0,48 % | 0,772 | 0,98 | 54.461 | 132,0 |
| `REING_30D_CDM` | FRECUENTES | RF13_COL4 | hoja mínima 19; columnas por pregunta: raíz × 4; casos por árbol: todos | 0,1370 | 0,0008 | +0,29 % | 0,775 | 1,04 | 17.954 | 70,1 |
| `REING_30D_CDM` | FRECUENTES | RF13_COL5 | hoja mínima 19; columnas por pregunta: raíz × 5; casos por árbol: todos | 0,1368 | 0,0007 | +0,13 % | 0,775 | 1,02 | 25.941 | 103,1 |

## 5. Dónde cae cada elegida en su rango

Las perillas que quedaron en un extremo: en el 5 % final de su rango, en la escala con que se sorteó (D92). La posición va de 0 (el mínimo) a 1 (el máximo). Todas las perillas de todas las elegidas están en `26_rangos.csv`.

| Variable | Conjunto | Elegida | Perilla | Valor | Rango | Posición | Más allá |
|---|---|---|---|---|---|---|---|
| `REING_7D` | lista A | RF12 | casos por árbol | 0,5 | 0,5 a TODOS | 0,0000 | 0,25 |
| `REING_7D_CDM` | lista A | RF13 | columnas por pregunta (veces la raíz) | 3 | 1 a 3 | 1,0000 | 4 y 5 |
| `REING_7D_CDM` | lista A | RF13 | casos por árbol | TODOS | 0,5 a TODOS | 1,0000 | es el máximo posible |
| `REING_30D` | lista A | XGB21 | árboles | 1500 | 100 a 1500 | 1,0000 | 2000 y 3000 |
| `REING_30D` | lista A | XGB21 | profundidad | 10 | 3 a 10 | 1,0000 | 12 |
| `REING_30D` | lista A | RF04 | columnas por pregunta (veces la raíz) | 3 | 1 a 3 | 1,0000 | 4 y 5 |
| `REING_30D` | lista A | RF04 | casos por árbol | TODOS | 0,5 a TODOS | 1,0000 | es el máximo posible |
| `REING_30D_CDM` | lista A | XGB21 | árboles | 1500 | 100 a 1500 | 1,0000 | 2000 y 3000 |
| `REING_30D_CDM` | lista A | XGB21 | profundidad | 10 | 3 a 10 | 1,0000 | 12 |
| `REING_30D_CDM` | lista A | RF04 | columnas por pregunta (veces la raíz) | 3 | 1 a 3 | 1,0000 | 4 y 5 |
| `REING_30D_CDM` | lista A | RF04 | casos por árbol | TODOS | 0,5 a TODOS | 1,0000 | es el máximo posible |
| `REING_7D` | K10 | RF08 | casos por árbol | TODOS | 0,5 a TODOS | 1,0000 | es el máximo posible |
| `REING_7D_CDM` | K10 | RF08 | casos por árbol | TODOS | 0,5 a TODOS | 1,0000 | es el máximo posible |
| `REING_30D` | K10 | RF12 | casos por árbol | 0,5 | 0,5 a TODOS | 0,0000 | 0,25 |
| `REING_30D_CDM` | K10 | RF12 | casos por árbol | 0,5 | 0,5 a TODOS | 0,0000 | 0,25 |
| `REING_30D` | NUCLEO | RF12 | casos por árbol | 0,5 | 0,5 a TODOS | 0,0000 | 0,25 |
| `REING_30D_CDM` | NUCLEO | XGB21 | árboles | 1500 | 100 a 1500 | 1,0000 | 2000 y 3000 |
| `REING_30D_CDM` | NUCLEO | XGB21 | profundidad | 10 | 3 a 10 | 1,0000 | 12 |
| `REING_30D_CDM` | NUCLEO | RF12 | casos por árbol | 0,5 | 0,5 a TODOS | 0,0000 | 0,25 |
| `REING_7D` | HIPOTESIS | XGB26 | árboles | 154 | 100 a 1500 | 0,0386 | no se amplía (D92) |
| `REING_7D` | HIPOTESIS | RF20 | columnas por pregunta (veces la raíz) | 1 | 1 a 3 | 0,0000 | 0,5 |
| `REING_7D` | HIPOTESIS | RF20 | casos por árbol | 0,5 | 0,5 a TODOS | 0,0000 | 0,25 |
| `REING_7D_CDM` | HIPOTESIS | XGB35 | profundidad | 3 | 3 a 10 | 0,0000 | 2 |
| `REING_7D_CDM` | HIPOTESIS | RF18 | casos por árbol | 0,5 | 0,5 a TODOS | 0,0000 | 0,25 |
| `REING_30D` | HIPOTESIS | XGB06 | árboles | 1473 | 100 a 1500 | 0,9807 | 2000 y 3000 |
| `REING_30D` | HIPOTESIS | XGB06 | tasa de aprendizaje | 0,011 | 0,01 a 0,3 | 0,0280 | no se amplía (D92) |
| `REING_30D` | HIPOTESIS | RF18 | casos por árbol | 0,5 | 0,5 a TODOS | 0,0000 | 0,25 |
| `REING_30D_CDM` | HIPOTESIS | XGB06 | árboles | 1473 | 100 a 1500 | 0,9807 | 2000 y 3000 |
| `REING_30D_CDM` | HIPOTESIS | XGB06 | tasa de aprendizaje | 0,011 | 0,01 a 0,3 | 0,0280 | no se amplía (D92) |
| `REING_30D_CDM` | HIPOTESIS | RF18 | casos por árbol | 0,5 | 0,5 a TODOS | 0,0000 | 0,25 |
| `REING_7D` | SIN_FILTRO | XGB21 | árboles | 1500 | 100 a 1500 | 1,0000 | 2000 y 3000 |
| `REING_7D` | SIN_FILTRO | XGB21 | profundidad | 10 | 3 a 10 | 1,0000 | 12 |
| `REING_7D` | SIN_FILTRO | RF04 | columnas por pregunta (veces la raíz) | 3 | 1 a 3 | 1,0000 | 4 y 5 |
| `REING_7D` | SIN_FILTRO | RF04 | casos por árbol | TODOS | 0,5 a TODOS | 1,0000 | es el máximo posible |
| `REING_7D_CDM` | SIN_FILTRO | XGB21 | árboles | 1500 | 100 a 1500 | 1,0000 | 2000 y 3000 |
| `REING_7D_CDM` | SIN_FILTRO | XGB21 | profundidad | 10 | 3 a 10 | 1,0000 | 12 |
| `REING_7D_CDM` | SIN_FILTRO | RF04 | columnas por pregunta (veces la raíz) | 3 | 1 a 3 | 1,0000 | 4 y 5 |
| `REING_7D_CDM` | SIN_FILTRO | RF04 | casos por árbol | TODOS | 0,5 a TODOS | 1,0000 | es el máximo posible |
| `REING_30D` | SIN_FILTRO | XGB21 | árboles | 1500 | 100 a 1500 | 1,0000 | 2000 y 3000 |
| `REING_30D` | SIN_FILTRO | XGB21 | profundidad | 10 | 3 a 10 | 1,0000 | 12 |
| `REING_30D` | SIN_FILTRO | RF04 | columnas por pregunta (veces la raíz) | 3 | 1 a 3 | 1,0000 | 4 y 5 |
| `REING_30D` | SIN_FILTRO | RF04 | casos por árbol | TODOS | 0,5 a TODOS | 1,0000 | es el máximo posible |
| `REING_30D_CDM` | SIN_FILTRO | XGB21 | árboles | 1500 | 100 a 1500 | 1,0000 | 2000 y 3000 |
| `REING_30D_CDM` | SIN_FILTRO | XGB21 | profundidad | 10 | 3 a 10 | 1,0000 | 12 |
| `REING_30D_CDM` | SIN_FILTRO | RF04 | columnas por pregunta (veces la raíz) | 3 | 1 a 3 | 1,0000 | 4 y 5 |
| `REING_30D_CDM` | SIN_FILTRO | RF04 | casos por árbol | TODOS | 0,5 a TODOS | 1,0000 | es el máximo posible |
| `REING_7D` | FRECUENTES | RF13 | columnas por pregunta (veces la raíz) | 3 | 1 a 3 | 1,0000 | 4 y 5 |
| `REING_7D` | FRECUENTES | RF13 | casos por árbol | TODOS | 0,5 a TODOS | 1,0000 | es el máximo posible |
| `REING_7D_CDM` | FRECUENTES | RF13 | columnas por pregunta (veces la raíz) | 3 | 1 a 3 | 1,0000 | 4 y 5 |
| `REING_7D_CDM` | FRECUENTES | RF13 | casos por árbol | TODOS | 0,5 a TODOS | 1,0000 | es el máximo posible |
| `REING_30D` | FRECUENTES | XGB21 | árboles | 1500 | 100 a 1500 | 1,0000 | 2000 y 3000 |
| `REING_30D` | FRECUENTES | XGB21 | profundidad | 10 | 3 a 10 | 1,0000 | 12 |
| `REING_30D` | FRECUENTES | RF04 | columnas por pregunta (veces la raíz) | 3 | 1 a 3 | 1,0000 | 4 y 5 |
| `REING_30D` | FRECUENTES | RF04 | casos por árbol | TODOS | 0,5 a TODOS | 1,0000 | es el máximo posible |
| `REING_30D_CDM` | FRECUENTES | XGB21 | árboles | 1500 | 100 a 1500 | 1,0000 | 2000 y 3000 |
| `REING_30D_CDM` | FRECUENTES | XGB21 | profundidad | 10 | 3 a 10 | 1,0000 | 12 |
| `REING_30D_CDM` | FRECUENTES | RF04 | columnas por pregunta (veces la raíz) | 3 | 1 a 3 | 1,0000 | 4 y 5 |
| `REING_30D_CDM` | FRECUENTES | RF04 | casos por árbol | TODOS | 0,5 a TODOS | 1,0000 | es el máximo posible |

