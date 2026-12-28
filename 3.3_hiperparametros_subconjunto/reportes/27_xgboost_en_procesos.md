# XGBoost con un procesador por ajuste (script 27)

Última ejecución: etapa `ajuste`, el 2026-12-27 13:15, en 194,7 minutos. Commit del código: `0c4251d` (cambios sin confirmar en los scripts o las reglas de la 3.2 o la 3.3: NO). Tablas para los modelos: versión 1 del 2026-11-03. Python 3.14.5, XGBoost 3.3.0, joblib 1.6.0. Semilla 2026.

Entrena el XGBoost del script 25 con un procesador por ajuste y muchos ajustes a la vez, para que la carga de otros usuarios no lo frene (D91). Las combinaciones, los conjuntos, los pliegues y la semilla son los del 25, que calcula las métricas y los veredictos en `25_ajuste_conjuntos.md`. Ninguna cifra sale del conjunto de prueba.

## 1. El control: un procesador frente a los del script 20

La combinación que eligió el script 20 en cada variable, con la lista A y el hospital, entrenada otra vez con un procesador y comparada caso por caso con la tabla que guardó el script 20 con 50. Pasa si están las cinco vueltas de las cuatro variables y ninguna probabilidad difiere en más de 1 × 10⁻¹².

| Variable | Combinación | Vueltas | Casos comparados | Mayor diferencia | Casos que cambian | Minutos por vuelta en el script 20 (50 procesadores) | Minutos por vuelta, de reloj (uno) | Minutos por vuelta, de procesador (uno) |
|---|---|---|---|---|---|---|---|---|
| `REING_7D` | XGB20 | 1, 2, 3, 4, 5 | 3.347.652 | 0,0e+00 | 0 | 0,6 | 6,2 | 6,2 |
| `REING_7D_CDM` | XGB20 | 1, 2, 3, 4, 5 | 2.855.319 | 0,0e+00 | 0 | 0,6 | 5,3 | 5,3 |
| `REING_30D` | XGB21 | 1, 2, 3, 4, 5 | 3.275.432 | 0,0e+00 | 0 | 1,6 | 8,2 | 8,2 |
| `REING_30D_CDM` | XGB21 | 1, 2, 3, 4, 5 | 2.792.482 | 0,0e+00 | 0 | 0,7 | 7,1 | 7,1 |

**El control pasa.**

## 2. Verificaciones

- ✓ Las combinaciones son las del script 20, con sus códigos y valores (D73), y las elegidas, las marcadas en 20_ajuste.csv
- ✓ Las listas de referencia y la sin filtro son las que usa el script 25 (D53 y D75)
- ✓ Cada ajuste usó un solo procesador: su tiempo de procesador no pasa del de reloj
- ✓ Cada tabla de este script pasó todas las verificaciones del 25: sus matrices, los valores de su modelo leídos de vuelta, la matriz que recibió cada proceso, una probabilidad por caso y sus medidas

## 3. Quién entrenó cada tabla de XGBoost

Las tablas de los conjuntos del script 25. Las que ya había entrenado el 25 se conservan. Las horas de procesador suman las cinco vueltas de las combinaciones de este script.

| Variable | Conjunto | Guardadas | De este script | Del script 25 | Horas de procesador | El ajuste más largo (minutos de reloj) |
|---|---|---|---|---|---|---|
| `REING_7D` | K10 | 50 de 50 | 50 | 0 | 20,9 | 15,0 |
| `REING_7D` | HIPOTESIS | 50 de 50 | 50 | 0 | 20,3 | 15,8 |
| `REING_7D` | SIN_FILTRO | 50 de 50 | 50 | 0 | 25,7 | 14,8 |
| `REING_7D` | FRECUENTES | 50 de 50 | 50 | 0 | 22,7 | 13,4 |
| `REING_7D_CDM` | K10 | 50 de 50 | 50 | 0 | 19,9 | 13,5 |
| `REING_7D_CDM` | HIPOTESIS | 50 de 50 | 50 | 0 | 18,7 | 13,2 |
| `REING_7D_CDM` | SIN_FILTRO | 50 de 50 | 50 | 0 | 18,5 | 10,5 |
| `REING_7D_CDM` | FRECUENTES | 50 de 50 | 50 | 0 | 15,5 | 9,4 |
| `REING_30D` | K10 | 50 de 50 | 50 | 0 | 19,8 | 13,1 |
| `REING_30D` | NUCLEO | 50 de 50 | 50 | 0 | 19,3 | 15,8 |
| `REING_30D` | HIPOTESIS | 50 de 50 | 50 | 0 | 18,9 | 14,8 |
| `REING_30D` | SIN_FILTRO | 50 de 50 | 50 | 0 | 21,4 | 13,3 |
| `REING_30D` | FRECUENTES | 50 de 50 | 50 | 0 | 17,9 | 10,9 |
| `REING_30D_CDM` | K10 | 50 de 50 | 50 | 0 | 17,0 | 13,7 |
| `REING_30D_CDM` | NUCLEO | 50 de 50 | 50 | 0 | 16,2 | 11,9 |
| `REING_30D_CDM` | HIPOTESIS | 50 de 50 | 50 | 0 | 15,6 | 12,6 |
| `REING_30D_CDM` | SIN_FILTRO | 50 de 50 | 50 | 0 | 18,2 | 10,7 |
| `REING_30D_CDM` | FRECUENTES | 50 de 50 | 50 | 0 | 15,7 | 9,4 |

