# La votación de los tres modelos (script 24)

Generado el 2026-12-17 10:04 con el commit `a1cee3b` (cambios sin confirmar en los scripts o las reglas: NO), en 1 segundos. Tablas para los modelos: versión 1. Importancias del script 23: commit `bdde434`, del 2026-12-16 12:11 al 2026-12-17 05:00.

Cada modelo vota por sus k primeras candidatas, con k = 10, 15, 20, 25, 30. Una candidata queda elegida con k si junta 2 votos, así que decide su segundo mejor puesto. El subconjunto estable es el de k = 10; las que entran con un k mayor son limítrofes (D78). Con qué puesto cuenta una candidata casi igual a otras, qué pasa si los votos de un grupo se reparten y cómo se ordenan está en D77 y D86.

## 1. Verificaciones

- ✓ Cada variable y modelo usa la combinación que el script 20 eligió y guardó (D74)
- ✓ Están las 24 tablas de importancias del script 23 y las 12 de predicciones sin hospital, hechas con la elegida, las candidatas, la semilla, la versión de las tablas y los procesadores de ahora, y ninguna más
- ✓ Las hizo el script 23 de ahora, y todas sus verificaciones se cumplieron
- ✓ Cada tabla trae las candidatas y los grupos del script 19, con sus números y todas sus caídas (D76, D77 y D80)
- ✓ Las importancias y los puestos calculados aquí son los de reportes/23_importancias.csv
- ✓ Con cada k de 1 al mayor, la lista de cada modelo es la misma si se arma paso a paso, con las palabras de D77 y D78
- ✓ Al subir k solo entran candidatas: cada subconjunto contiene al del k anterior (D78)
- ✓ Cada elegida está entre las k primeras de dos modelos, o su grupo lo está (D78 y D86)
- ✓ El núcleo está dentro del ampliado y de los cuatro subconjuntos estables, y el ampliado de cada variable trae solo candidatas de esa variable
- ✓ La tabla que lee el script 21 trae solo los subconjuntos con hospital, con los nombres que espera el 22 y sin candidatas repetidas (D84)

## 2. El subconjunto estable (k = 10), con hospital

La columna de cada modelo trae el puesto de la candidata; una raya, si su importancia ahí no es mayor que 0. La importancia es cuánto cae la AUPRC al desordenarla, en XGBoost, el Random Forest y el LASSO (D76). El promedio es el de los puestos, y cuenta con 31 a quien no está entre las 30 primeras de un modelo. Las listas son las veces que aparece entre las k primeras, en los tres modelos y los 5 valores de k. El segundo voto es el puesto con que lo junta: el suyo o, si entró por el resguardo o por votos repartidos, el de su grupo. Las vueltas son en cuántas de las 5 sería estable si se votara solo con esa vuelta: solo informa.

**`REING_7D`**: 10 candidatas.

| Orden | Candidata | XGBoost | Random Forest | LASSO | Importancia en cada uno (%) | Promedio | Segundo voto | Cómo entró | Listas (de 15) | Vueltas en que sería estable (de 5) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `TIPO_ALTA` | 2 | 1 | 1 | 12,2 / 13,2 / 15,3 | 1,3 | 1.º | Sola | 15 | 5 |
| 2 | `ESPECIALIDAD_INTERVENCION` | 3 | 5 | 3 | 9,0 / 5,8 / 5,7 | 3,7 | 3.º | Sola | 15 | 5 |
| 3 | `HOSP_PREVIAS_NO_PLANIF` | 4 | 7 | 2 | 8,9 / 4,9 / 8,9 | 4,3 | 4.º | Sola | 15 | 5 |
| 4 | `DIAS_ULTIMA_HOSP` | 6 | 2 | 13 | 7,5 / 7,0 / 0,9 | 7,0 | 6.º | Sola | 14 | 5 |
| 5 | `CDM` | 8 | 9 | 4 | 6,4 / 4,0 / 5,1 | 7,0 | 8.º | Sola | 15 | 5 |
| 6 | `HOSPITAL` | 7 | 10 | 6 | 6,6 / 3,0 / 4,1 | 7,7 | 7.º | Sola | 15 | 5 |
| 7 | `TIPO_INGRESO` | 10 | 8 | 7 | 3,7 / 4,6 / 3,3 | 8,3 | 8.º | Sola | 15 | 5 |
| 8 | `ESTADIA` | 1 | 3 | — | 12,5 / 5,9 / −0,0 | 11,7 | 3.º | Sola | 10 | 5 |
| 9 | `EDAD` | 5 | 4 | — | 8,7 / 5,8 / −0,1 | 13,3 | 5.º | Sola | 10 | 5 |
| 10 | `PESO_GRD` | 9 | 6 | — | 5,5 / 4,9 / 0,0 | 15,3 | 9.º | Sola | 10 | 5 |

**`REING_7D_CDM`**: 10 candidatas.

| Orden | Candidata | XGBoost | Random Forest | LASSO | Importancia en cada uno (%) | Promedio | Segundo voto | Cómo entró | Listas (de 15) | Vueltas en que sería estable (de 5) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `TIPO_ALTA` | 5 | 1 | 1 | 13,1 / 15,2 / 17,4 | 2,3 | 1.º | Sola | 15 | 5 |
| 2 | `CDM` | 1 | 4 | 2 | 18,8 / 10,0 / 10,4 | 2,3 | 2.º | Sola | 15 | 5 |
| 3 | `ESPECIALIDAD_INTERVENCION` | 4 | 8 | 3 | 13,4 / 7,0 / 9,6 | 5,0 | 4.º | Sola | 15 | 5 |
| 4 | `TIPO_INGRESO` | 6 | 5 | 5 | 12,6 / 8,2 / 7,7 | 5,3 | 5.º | Sola | 15 | 5 |
| 5 | `ESTADIA` | 2 | 2 | 14 | 16,4 / 11,9 / 1,1 | 6,0 | 2.º | Sola | 14 | 5 |
| 6 | `HOSP_PREVIAS_NO_PLANIF` | 8 | 10 | 4 | 9,8 / 5,9 / 8,8 | 7,3 | 8.º | Sola | 15 | 5 |
| 7 | `HOSPITAL` | 10 | 9 | 7 | 8,2 / 6,0 / 3,4 | 8,7 | 9.º | Sola | 15 | 5 |
| 8 | `PESO_GRD` | 3 | 3 | 48 | 15,1 / 11,5 / 0,1 | 12,3 | 3.º | Sola | 10 | 5 |
| 9 | `DIAS_ULTIMA_HOSP` | 9 | 7 | 27 | 8,5 / 7,3 / 0,3 | 14,3 | 9.º | Sola | 11 | 5 |
| 10 | `EDAD` | 7 | 6 | — | 12,5 / 7,9 / 0,0 | 14,7 | 7.º | Sola | 10 | 5 |

**`REING_30D`**: 11 candidatas.

| Orden | Candidata | XGBoost | Random Forest | LASSO | Importancia en cada uno (%) | Promedio | Segundo voto | Cómo entró | Listas (de 15) | Vueltas en que sería estable (de 5) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `HOSP_PREVIAS_NO_PLANIF` | 1 | 2 | 1 | 7,6 / 5,6 / 12,0 | 1,3 | 1.º | Sola | 15 | 5 |
| 2 | `CDM` | 2 | 5 | 2 | 5,4 / 2,6 / 7,5 | 3,0 | 2.º | Sola | 15 | 5 |
| 3 | `ESPECIALIDAD_INTERVENCION` | 5 | 3 | 4 | 3,5 / 3,5 / 4,4 | 4,0 | 4.º | Sola | 15 | 5 |
| 4 | `DIAS_ULTIMA_HOSP` | 3 | 1 | 10 | 4,8 / 6,3 / 0,8 | 4,7 | 3.º | Sola | 15 | 5 |
| 5 | `TIPO_INGRESO` | 11 | 4 | 3 | 2,1 / 2,9 / 5,9 | 6,0 | 4.º | Sola | 14 | 5 |
| 6 | `TIPO_ALTA` | 7 | 10 | 5 | 2,4 / 1,9 / 2,8 | 7,3 | 7.º | Sola | 15 | 5 |
| 7 | `HOSPITAL` | 4 | 13 | 6 | 3,5 / 0,9 / 2,4 | 7,7 | 6.º | Sola | 14 | 5 |
| 8 | `HOSP_PREVIAS` | 9 | 7 | 11 | 2,2 / 2,4 / 0,5 | 9,0 | 9.º | Sola | 14 | 4 |
| 9 | `ESTADIA` | 10 | 9 | 18 | 2,2 / 2,2 / 0,3 | 12,3 | 10.º | Sola | 13 | 4 |
| 10 | `EDAD` | 6 | 6 | 32 | 3,3 / 2,5 / 0,1 | 14,3 | 6.º | Sola | 10 | 5 |
| 11 | `PESO_GRD` | 8 | 8 | 63 | 2,4 / 2,3 / 0,1 | 15,7 | 8.º | Sola | 10 | 5 |

**`REING_30D_CDM`**: 11 candidatas.

| Orden | Candidata | XGBoost | Random Forest | LASSO | Importancia en cada uno (%) | Promedio | Segundo voto | Cómo entró | Listas (de 15) | Vueltas en que sería estable (de 5) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `CDM` | 1 | 1 | 2 | 21,6 / 11,9 / 9,2 | 1,3 | 1.º | Sola | 15 | 5 |
| 2 | `HOSP_PREVIAS_NO_PLANIF` | 2 | 2 | 1 | 10,6 / 8,1 / 10,4 | 1,7 | 2.º | Sola | 15 | 5 |
| 3 | `ESPECIALIDAD_INTERVENCION` | 4 | 3 | 4 | 7,6 / 6,0 / 7,0 | 3,7 | 4.º | Sola | 15 | 5 |
| 4 | `TIPO_INGRESO` | 5 | 6 | 3 | 6,6 / 5,4 / 8,0 | 4,7 | 5.º | Sola | 15 | 5 |
| 5 | `PESO_GRD` | 3 | 5 | 16 | 9,1 / 5,9 / 0,6 | 8,0 | 5.º | Sola | 13 | 5 |
| 6 | `TIPO_ALTA` | 10 | 10 | 5 | 3,4 / 3,0 / 3,5 | 8,3 | 10.º | Sola | 15 | 5 |
| 7 | `HOSP_PREVIAS` | 12 | 7 | 7 | 1,8 / 3,7 / 1,5 | 8,7 | 7.º | Sola | 14 | 5 |
| 8 | `HOSPITAL` | 9 | 9 (su grupo; sola, 11) | 8 | 4,2 / 1,7 / 1,4 | 8,7 | 9.º | Sola | 15 | 5 |
| 9 | `DIAS_ULTIMA_HOSP` | 7 | 4 | 36 | 5,6 / 6,0 / 0,2 | 14,0 | 7.º | Sola | 10 | 5 |
| 10 | `EDAD` | 6 | 8 | — | 6,0 / 3,4 / 0,0 | 15,0 | 8.º | Sola | 10 | 5 |
| 11 | `ESTADIA` | 8 | 9 | — | 4,3 / 3,1 / −0,0 | 16,0 | 9.º | Sola | 10 | 5 |

## 3. Las limítrofes, con hospital

Entran con un k mayor que 10: su lugar depende de cuánto se mire en cada modelo.

**`REING_7D`**: 20 candidatas.

| Entra con k = | Candidata | XGBoost | Random Forest | LASSO | Importancia en cada uno (%) | Promedio | Segundo voto | Cómo entró | Listas (de 15) | Vueltas en que sería estable (de 5) |
|---|---|---|---|---|---|---|---|---|---|---|
| 15 | `ESPECIALIDAD` | 12 | 12 | 5 | 2,0 / 1,9 / 4,7 | 9,7 | 12.º | Sola | 13 | 0 |
| 15 | `SERVICIO_ALTA` | 12 (su grupo; sola, 18) | 12 (su grupo; sola, 20) | 10 | 0,9 / 0,9 / 1,3 | 11,3 | 12.º | Por el resguardo | 13 | 0 |
| 15 | `REGION` | 14 | 13 | 42 | 1,4 / 1,7 / 0,1 | 19,3 | 14.º | Sola | 8 | 0 |
| 15 | Z37.0 | 13 (su grupo; sola, 23) | 25 | 21 | 0,5 / 0,5 / 0,4 | 19,7 | 13.º | Votos repartidos | 8 | 0 |
| 15 | `N_PROCEDIMIENTOS` | 13 | 15 | — | 1,6 / 1,5 / 0,0 | 19,7 | 15.º | Sola | 8 | 0 |
| 20 | `HOSP_PREVIAS` | 20 | 11 | 16 | 0,7 / 2,8 / 0,6 | 15,7 | 16.º | Sola | 10 | 0 |
| 20 | O00.9 | 17 | 21 | 9 | 1,0 / 0,8 / 1,4 | 15,7 | 17.º | Sola | 10 | 0 |
| 20 | P07.3 | 11 | 16 | 22 | 2,2 / 1,5 / 0,3 | 16,3 | 16.º | Sola | 9 | 0 |
| 20 | `TIPO_PROCEDENCIA` | 15 | 18 | 19 | 1,2 / 1,3 / 0,5 | 17,3 | 18.º | Sola | 10 | 0 |
| 20 | `INDICE_COMORBILIDAD` | 16 | 14 | 54 | 1,0 / 1,6 / 0,1 | 20,3 | 16.º | Sola | 7 | 0 |
| 20 | `RIESGO_MORTALIDAD` | 18 (su grupo; sola, 25) | 12 (su grupo; sola, 19) | — | 0,4 / 1,2 / −0,2 | 20,3 | 18.º | Por el resguardo | 7 | 0 |
| 20 | 99.25 | 19 | 27 | 15 | 0,7 / 0,4 / 0,7 | 20,3 | 19.º | Sola | 8 | 0 |
| 25 | `SERVICIO_INGRESO` | 21 | 22 | 12 | 0,7 / 0,7 / 1,0 | 18,3 | 21.º | Sola | 8 | 0 |
| 25 | `N_DIAGNOSTICOS` | 22 | 17 | — | 0,7 / 1,3 / −0,3 | 23,3 | 22.º | Sola | 5 | 0 |
| 30 | 75.34 | 27 | 13 (su grupo; sola, 23) | 45 | 0,4 / 0,6 / 0,1 | 23,7 | 27.º | Sola | 5 | 0 |
| 30 | `SEXO` | 24 | 26 | 26 | 0,5 / 0,4 / 0,2 | 25,3 | 26.º | Sola | 4 | 0 |
| 30 | N18.5 | 26 (su grupo; sola, 41) | 30 (su grupo; sola, 31) | 22 (su grupo; sola, 27) | 0,2 / 0,2 / 0,2 | 26,0 | 26.º | Por el resguardo | 4 | 0 |
| 30 | O21.0 | 35 | 30 | 20 | 0,3 / 0,2 / 0,5 | 27,0 | 30.º | Sola | 4 | 0 |
| 30 | `PREVISION_GRUPO` | 29 | 37 | 25 | 0,3 / 0,2 / 0,3 | 28,3 | 29.º | Sola | 3 | 0 |
| 30 | E11.5 | 25 (su grupo; sola, 42) | 30 (su grupo; sola, 41) | 57 | 0,2 / 0,1 / 0,0 | 28,7 | 30.º | Por el resguardo | 3 | 0 |

**`REING_7D_CDM`**: 20 candidatas.

| Entra con k = | Candidata | XGBoost | Random Forest | LASSO | Importancia en cada uno (%) | Promedio | Segundo voto | Cómo entró | Listas (de 15) | Vueltas en que sería estable (de 5) |
|---|---|---|---|---|---|---|---|---|---|---|
| 15 | `ESPECIALIDAD` | 13 | 14 | 8 | 2,6 / 2,0 / 3,3 | 11,7 | 13.º | Sola | 13 | 0 |
| 15 | `HOSP_PREVIAS` | 20 | 11 | 11 | 1,0 / 3,2 / 1,5 | 14,0 | 11.º | Sola | 11 | 0 |
| 15 | 99.21 | 12 | 15 | 18 | 2,7 / 1,6 / 0,8 | 15,0 | 15.º | Sola | 11 | 0 |
| 15 | `N_PROCEDIMIENTOS` | 14 | 13 | 25 | 2,3 / 2,0 / 0,4 | 17,3 | 14.º | Sola | 10 | 0 |
| 15 | `SERVICIO_INGRESO` | 16 (su grupo; sola, 21) | 28 | 11 (su grupo; sola, 16) | 0,8 / 0,5 / 1,0 | 18,3 | 12.º | Votos repartidos | 8 | 0 |
| 15 | `REGION` | 15 | 12 | 36 | 2,1 / 2,5 / 0,2 | 19,3 | 15.º | Sola | 8 | 0 |
| 20 | O00.9 | 16 | 20 | 6 | 1,7 / 1,1 / 3,9 | 14,0 | 16.º | Sola | 11 | 0 |
| 20 | `SERVICIO_ALTA` | 24 | 12 (su grupo; sola, 22) | 17 | 0,7 / 0,8 / 0,9 | 17,7 | 17.º | Por el resguardo | 9 | 0 |
| 20 | O14.0 | 19 | 23 | 12 | 1,1 / 0,7 / 1,1 | 18,0 | 19.º | Sola | 9 | 0 |
| 20 | O99.0 | 17 | 17 | 23 | 1,6 / 1,4 / 0,5 | 19,0 | 17.º | Sola | 8 | 0 |
| 20 | `N_DIAGNOSTICOS` | 11 | 16 | — | 3,8 / 1,6 / 0,0 | 19,3 | 16.º | Sola | 7 | 0 |
| 20 | `TIPO_PROCEDENCIA` | 18 | 18 | 30 | 1,2 / 1,2 / 0,3 | 22,0 | 18.º | Sola | 7 | 0 |
| 25 | 99.28 | 26 | 24 | 19 | 0,6 / 0,6 / 0,7 | 23,0 | 24.º | Sola | 6 | 0 |
| 25 | `INDICE_COMORBILIDAD` | 22 | 19 | 43 | 0,8 / 1,1 / 0,1 | 24,0 | 22.º | Sola | 5 | 0 |
| 25 | O11 | 23 | 35 | 20 | 0,7 / 0,3 / 0,7 | 24,7 | 23.º | Sola | 5 | 0 |
| 25 | O36.5 | 27 | 25 | 22 | 0,6 / 0,6 / 0,6 | 24,7 | 25.º | Sola | 5 | 0 |
| 30 | `SEXO` | 25 | 30 | 26 | 0,6 / 0,5 / 0,4 | 27,0 | 26.º | Sola | 4 | 0 |
| 30 | `RIESGO_MORTALIDAD` | 30 (su grupo; sola, 36) | 22 (su grupo; sola, 29) | — | 0,3 / 0,5 / −0,1 | 27,7 | 30.º | Por el resguardo | 3 | 0 |
| 30 | 88.78 | 28 | 26 | — | 0,5 / 0,5 / −0,0 | 28,3 | 28.º | Sola | 2 | 0 |
| 30 | `PREVISION_GRUPO` | 30 | 40 | 28 | 0,4 / 0,2 / 0,3 | 29,7 | 30.º | Sola | 2 | 0 |

**`REING_30D`**: 20 candidatas.

| Entra con k = | Candidata | XGBoost | Random Forest | LASSO | Importancia en cada uno (%) | Promedio | Segundo voto | Cómo entró | Listas (de 15) | Vueltas en que sería estable (de 5) |
|---|---|---|---|---|---|---|---|---|---|---|
| 15 | `ESPECIALIDAD` | 12 | 12 | 7 | 1,3 / 1,0 / 2,0 | 10,3 | 12.º | Sola | 13 | 0 |
| 15 | `SERVICIO_ALTA` | 13 (su grupo; sola, 17) | 14 (su grupo; sola, 23) | 15 | 0,5 / 0,4 / 0,4 | 14,0 | 13.º | Por el resguardo | 12 | 0 |
| 15 | `TIPO_PROCEDENCIA` | 15 | 16 | 14 | 0,7 / 0,7 / 0,4 | 15,0 | 15.º | Sola | 11 | 0 |
| 15 | `RIESGO_MORTALIDAD` | 17 (su grupo; sola, 25) | 15 | 15 (su grupo; sola, 71) | 0,3 / 0,8 / 0,0 | 15,7 | 15.º | Por el resguardo | 11 | 0 |
| 15 | `INDICE_COMORBILIDAD` | 13 | 11 | 30 | 1,0 / 1,5 / 0,1 | 18,0 | 13.º | Sola | 9 | 0 |
| 15 | `N_DIAGNOSTICOS` | 14 | 14 | — | 0,8 / 0,8 / −0,0 | 19,7 | 14.º | Sola | 8 | 0 |
| 15 | Z37.0 | 12 (su grupo; sola, 16) | 22 | 31 | 0,6 / 0,4 / 0,1 | 21,7 | 12.º | Votos repartidos | 6 | 0 |
| 20 | N18.5 | 19 (su grupo; sola, 22) | 24 (su grupo; sola, 27) | 15 (su grupo; sola, 16) | 0,4 / 0,2 / 0,4 | 19,3 | 19.º | Por el resguardo | 9 | 0 |
| 20 | E11.5 | 22 (su grupo; sola, 32) | 18 (su grupo; sola, 24) | 20 (su grupo; sola, 51) | 0,2 / 0,3 / 0,1 | 20,0 | 20.º | Por el resguardo | 8 | 0 |
| 20 | `PREVISION_GRUPO` | 20 | 39 | 13 | 0,4 / 0,1 / 0,5 | 21,3 | 20.º | Sola | 7 | 0 |
| 20 | `REGION` | 18 | 17 | 129 | 0,5 / 0,6 / 0,0 | 22,0 | 18.º | Sola | 6 | 0 |
| 20 | `N_PROCEDIMIENTOS` | 19 | 18 | — | 0,4 / 0,5 / 0,0 | 22,7 | 19.º | Sola | 6 | 0 |
| 25 | 51.23 | 21 | 42 | 8 | 0,4 / 0,1 / 1,2 | 20,0 | 21.º | Sola | 7 | 0 |
| 25 | 75.34 | 24 | 12 (su grupo; sola, 21) | 178 | 0,3 / 0,4 / 0,0 | 22,3 | 24.º | Sola | 6 | 0 |
| 30 | 73.59 | 29 | 44 | 9 | 0,2 / 0,1 / 0,9 | 23,0 | 29.º | Sola | 6 | 0 |
| 30 | 99.04 | 27 | 19 | 41 | 0,3 / 0,4 / 0,1 | 25,7 | 27.º | Sola | 4 | 0 |
| 30 | `VENTANA_CORTADA` | 23 | 26 | 29 | 0,3 / 0,2 / 0,1 | 26,0 | 26.º | Sola | 4 | 0 |
| 30 | `SERVICIO_INGRESO` | 26 | 25 | 28 | 0,3 / 0,3 / 0,2 | 26,3 | 26.º | Sola | 4 | 0 |
| 30 | 99.25 | 28 | 29 | 23 | 0,2 / 0,2 / 0,2 | 26,7 | 28.º | Sola | 4 | 0 |
| 30 | 54.91 | 33 | 28 | 24 | 0,2 / 0,2 / 0,2 | 27,7 | 28.º | Sola | 3 | 0 |

**`REING_30D_CDM`**: 19 candidatas.

| Entra con k = | Candidata | XGBoost | Random Forest | LASSO | Importancia en cada uno (%) | Promedio | Segundo voto | Cómo entró | Listas (de 15) | Vueltas en que sería estable (de 5) |
|---|---|---|---|---|---|---|---|---|---|---|
| 15 | `ESPECIALIDAD` | 11 | 13 | 9 | 2,0 / 1,2 / 1,1 | 11,0 | 11.º | Sola | 13 | 0 |
| 15 | `SERVICIO_INGRESO` | 13 (su grupo; sola, 21) | 28 | 9 (su grupo; sola, 13) | 0,5 / 0,3 / 0,6 | 16,7 | 13.º | Por el resguardo | 10 | 0 |
| 15 | `REGION` | 15 | 14 | 63 | 1,0 / 1,0 / 0,1 | 20,0 | 15.º | Sola | 8 | 0 |
| 20 | 99.21 | 13 | 17 | 18 | 1,2 / 0,8 / 0,5 | 16,0 | 17.º | Sola | 10 | 0 |
| 20 | 51.23 | 18 | 41 | 6 | 0,8 / 0,1 / 2,4 | 18,3 | 18.º | Sola | 8 | 0 |
| 20 | `N_PROCEDIMIENTOS` | 14 | 18 | 24 | 1,1 / 0,8 / 0,3 | 18,7 | 18.º | Sola | 9 | 0 |
| 20 | `N_DIAGNOSTICOS` | 16 | 15 | 37 | 1,0 / 1,0 / 0,2 | 20,7 | 16.º | Sola | 7 | 0 |
| 20 | `INDICE_COMORBILIDAD` | 19 | 12 | — | 0,7 / 1,3 / −0,1 | 20,7 | 19.º | Sola | 7 | 0 |
| 20 | `TIPO_PROCEDENCIA` | 17 | 19 | 43 | 0,8 / 0,7 / 0,2 | 22,3 | 19.º | Sola | 6 | 0 |
| 20 | `PREVISION_GRUPO` | 20 | 65 | 20 | 0,7 / 0,1 / 0,4 | 23,7 | 20.º | Sola | 6 | 0 |
| 25 | `SERVICIO_ALTA` | 23 | 14 (su grupo; sola, 27) | 21 | 0,5 / 0,3 / 0,4 | 19,3 | 23.º | Sola | 8 | 0 |
| 25 | `RIESGO_MORTALIDAD` | 21 (su grupo; sola, 28) | 14 (su grupo; sola, 20) | 92 | 0,4 / 0,5 / 0,0 | 22,0 | 21.º | Por el resguardo | 6 | 0 |
| 25 | O34.3 | 22 | 21 | 25 | 0,5 / 0,4 / 0,3 | 22,7 | 22.º | Sola | 6 | 0 |
| 25 | J84.1 | 25 | 25 | 19 | 0,4 / 0,4 / 0,5 | 23,0 | 25.º | Sola | 7 | 0 |
| 25 | 75.34 | 24 | 16 | — | 0,5 / 0,9 / −0,0 | 23,7 | 24.º | Sola | 5 | 0 |
| 30 | O21.0 | 27 | 33 | 14 | 0,4 / 0,2 / 0,6 | 24,0 | 27.º | Sola | 5 | 0 |
| 30 | O21.1 | 29 | 29 | 17 | 0,4 / 0,2 / 0,5 | 25,0 | 29.º | Sola | 5 | 0 |
| 30 | 99.23 | 26 | 22 | 51 | 0,4 / 0,4 / 0,1 | 26,3 | 26.º | Sola | 3 | 0 |
| 30 | 54.91 | 30 | 30 | 32 | 0,3 / 0,2 / 0,2 | 30,3 | 30.º | Sola | 2 | 0 |

## 4. Cuántas candidatas tiene cada subconjunto

Entre paréntesis, cuántas de ellas son códigos.

| Variable | Hospital | k = 10 | k = 15 | k = 20 | k = 25 | k = 30 | Núcleo | Ampliado |
|---|---|---|---|---|---|---|---|---|
| `REING_7D` | CON | 10 (0) | 15 (1) | 22 (4) | 24 (4) | 30 (8) | 10 (0) | 10 (0) |
| `REING_7D_CDM` | CON | 10 (0) | 16 (1) | 22 (4) | 26 (7) | 30 (8) | 10 (0) | 10 (0) |
| `REING_30D` | CON | 11 (0) | 18 (1) | 23 (3) | 25 (5) | 31 (9) | 10 (0) | 10 (0) |
| `REING_30D_CDM` | CON | 11 (0) | 14 (0) | 21 (2) | 26 (5) | 30 (9) | 10 (0) | 10 (0) |
| `REING_7D` | SIN | 10 (0) | 17 (2) | 22 (3) | 24 (4) | 32 (10) | 9 (0) | 9 (0) |
| `REING_7D_CDM` | SIN | 10 (0) | 17 (1) | 21 (4) | 26 (7) | 31 (10) | 9 (0) | 9 (0) |
| `REING_30D` | SIN | 9 (0) | 18 (1) | 22 (2) | 26 (5) | 32 (11) | 9 (0) | 9 (0) |
| `REING_30D_CDM` | SIN | 10 (0) | 14 (0) | 21 (2) | 25 (5) | 30 (10) | 9 (0) | 9 (0) |

## 5. Las cuatro definiciones

Las candidatas estables en al menos una definición, con su promedio de puestos en cada una; una raya, si ahí no es estable. La última columna dice en cuántas es estable, de aquellas en que compite: un código compite solo si está en la lista A de esa definición (D80).

| Candidata | `REING_7D` | `REING_7D_CDM` | `REING_30D` | `REING_30D_CDM` | Estable en |
|---|---|---|---|---|---|
| `CDM` | 7,0 | 2,3 | 3,0 | 1,3 | 4 de 4 |
| `HOSP_PREVIAS_NO_PLANIF` | 4,3 | 7,3 | 1,3 | 1,7 | 4 de 4 |
| `ESPECIALIDAD_INTERVENCION` | 3,7 | 5,0 | 4,0 | 3,7 | 4 de 4 |
| `TIPO_ALTA` | 1,3 | 2,3 | 7,3 | 8,3 | 4 de 4 |
| `TIPO_INGRESO` | 8,3 | 5,3 | 6,0 | 4,7 | 4 de 4 |
| `HOSPITAL` | 7,7 | 8,7 | 7,7 | 8,7 | 4 de 4 |
| `DIAS_ULTIMA_HOSP` | 7,0 | 14,3 | 4,7 | 14,0 | 4 de 4 |
| `ESTADIA` | 11,7 | 6,0 | 12,3 | 16,0 | 4 de 4 |
| `PESO_GRD` | 15,3 | 12,3 | 15,7 | 8,0 | 4 de 4 |
| `EDAD` | 13,3 | 14,7 | 14,3 | 15,0 | 4 de 4 |
| `HOSP_PREVIAS` | — | — | 9,0 | 8,7 | 2 de 4 |

- Con hospital. Núcleo común, 10: `CDM`, `HOSP_PREVIAS_NO_PLANIF`, `ESPECIALIDAD_INTERVENCION`, `TIPO_ALTA`, `TIPO_INGRESO`, `HOSPITAL`, `DIAS_ULTIMA_HOSP`, `ESTADIA`, `PESO_GRD` y `EDAD`. Ampliado, 10: las mismas.
- Sin hospital. Núcleo común, 9: `CDM`, `HOSP_PREVIAS_NO_PLANIF`, `ESPECIALIDAD_INTERVENCION`, `TIPO_ALTA`, `TIPO_INGRESO`, `DIAS_ULTIMA_HOSP`, `ESTADIA`, `PESO_GRD` y `EDAD`. Ampliado, 9: las mismas.

El índice de Jaccard de cada par: las estables en las dos, divididas por las que lo son en alguna.

| Par | Con hospital | Sin hospital |
|---|---|---|
| `REING_7D` y `REING_7D_CDM` | 1,00 (10 de 10) | 0,82 (9 de 11) |
| `REING_7D` y `REING_30D` | 0,91 (10 de 11) | 0,90 (9 de 10) |
| `REING_7D` y `REING_30D_CDM` | 0,91 (10 de 11) | 0,82 (9 de 11) |
| `REING_7D_CDM` y `REING_30D` | 0,91 (10 de 11) | 0,90 (9 de 10) |
| `REING_7D_CDM` y `REING_30D_CDM` | 0,91 (10 de 11) | 0,82 (9 de 11) |
| `REING_30D` y `REING_30D_CDM` | 1,00 (11 de 11) | 0,90 (9 de 10) |

## 6. Las cinco variables de la hipótesis, con hospital

El subconjunto al que alude la hipótesis es el núcleo común. Aquí se ve qué pasó con las cinco que nombra la propuesta.

| Variable | En la hipótesis | `REING_7D` | `REING_7D_CDM` | `REING_30D` | `REING_30D_CDM` |
|---|---|---|---|---|---|
| `HOSP_PREVIAS` | Número de hospitalizaciones previas | Desde k = 20; estables, sus casi iguales `HOSP_PREVIAS_NO_PLANIF` y `DIAS_ULTIMA_HOSP` | Desde k = 15; estables, sus casi iguales `HOSP_PREVIAS_NO_PLANIF` y `DIAS_ULTIMA_HOSP` | Estable | Estable |
| `INDICE_COMORBILIDAD` | Índice de comorbilidad | Desde k = 20 | Desde k = 25 | Desde k = 15 | Desde k = 20 |
| `ESTADIA` | Duración de la estadía índice | Estable | Estable | Estable | Estable |
| `CDM` | Grupo diagnóstico | Estable | Estable | Estable | Estable |
| `EDAD` | Edad | Estable | Estable | Estable | Estable |

## 7. Con y sin hospital

Los modelos sin hospital votan igual. `HOSPITAL` no se cuenta en la comparación, porque sin él no puede estar. Solo informa.

**`REING_7D`**

| k | `HOSPITAL` elegida | Salen al quitar el hospital | Entran al quitar el hospital | Comunes (Jaccard) |
|---|---|---|---|---|
| 10 | Sí | — | `SERVICIO_ALTA` | 9 de 10 (0,90) |
| 15 | Sí | — | `TIPO_PROCEDENCIA`, `SERVICIO_INGRESO`; código P07.3 | 14 de 17 (0,82) |
| 20 | Sí | código 99.25 | `SERVICIO_INGRESO`, `N_DIAGNOSTICOS` | 20 de 23 (0,87) |
| 25 | Sí | — | `PREVISION_GRUPO` | 23 de 24 (0,96) |
| 30 | Sí | código 75.34 | `SEVERIDAD`; códigos 73.59, 99.26, 99.23 | 28 de 33 (0,85) |

**`REING_7D_CDM`**

| k | `HOSPITAL` elegida | Salen al quitar el hospital | Entran al quitar el hospital | Comunes (Jaccard) |
|---|---|---|---|---|
| 10 | Sí | — | `REGION` | 9 de 10 (0,90) |
| 15 | Sí | — | `SERVICIO_ALTA`, `N_DIAGNOSTICOS` | 15 de 17 (0,88) |
| 20 | Sí | — | — | 21 de 21 (1,00) |
| 25 | Sí | — | `RIESGO_MORTALIDAD` | 25 de 26 (0,96) |
| 30 | Sí | código 88.78 | códigos 51.23, O21.0, Z35.8 | 28 de 32 (0,88) |

**`REING_30D`**

| k | `HOSPITAL` elegida | Salen al quitar el hospital | Entran al quitar el hospital | Comunes (Jaccard) |
|---|---|---|---|---|
| 10 | Sí | `HOSP_PREVIAS` | — | 9 de 10 (0,90) |
| 15 | Sí | — | `REGION` | 17 de 18 (0,94) |
| 20 | Sí | código N18.5 | `SERVICIO_INGRESO` | 21 de 23 (0,91) |
| 25 | Sí | — | `SERVICIO_INGRESO`, `VENTANA_CORTADA` | 24 de 26 (0,92) |
| 30 | Sí | — | códigos C91.0, O34.3 | 30 de 32 (0,94) |

**`REING_30D_CDM`**

| k | `HOSPITAL` elegida | Salen al quitar el hospital | Entran al quitar el hospital | Comunes (Jaccard) |
|---|---|---|---|---|
| 10 | Sí | — | — | 10 de 10 (1,00) |
| 15 | Sí | — | `N_DIAGNOSTICOS` | 13 de 14 (0,93) |
| 20 | Sí | `PREVISION_GRUPO` | `SERVICIO_ALTA`, `RIESGO_MORTALIDAD` | 19 de 22 (0,86) |
| 25 | Sí | código J84.1 | código O21.1 | 24 de 26 (0,92) |
| 30 | Sí | — | código O00.9 | 29 de 30 (0,97) |

## 8. El acuerdo entre los tres modelos, con hospital

Cuántas candidatas comparten entre sus k primeras, y el índice de Jaccard. La propuesta lo pide como criterio de estabilidad.

| Variable | k | En los tres | XGBoost y Random Forest | XGBoost y LASSO | Random Forest y LASSO |
|---|---|---|---|---|---|
| `REING_7D` | 10 | 6 de 14 | 10 (1,00) | 6 (0,43) | 6 (0,43) |
| `REING_7D` | 15 | 9 de 27 | 14 (0,67) | 9 (0,39) | 9 (0,38) |
| `REING_7D` | 20 | 11 de 31 | 19 (0,79) | 13 (0,45) | 11 (0,37) |
| `REING_7D` | 25 | 15 de 38 | 23 (0,82) | 16 (0,44) | 15 (0,42) |
| `REING_7D` | 30 | 18 de 46 | 28 (0,78) | 19 (0,44) | 19 (0,44) |
| `REING_7D_CDM` | 10 | 6 de 14 | 10 (1,00) | 6 (0,43) | 6 (0,43) |
| `REING_7D_CDM` | 15 | 8 de 24 | 14 (0,82) | 8 (0,35) | 9 (0,39) |
| `REING_7D_CDM` | 20 | 11 de 29 | 19 (0,83) | 13 (0,46) | 12 (0,41) |
| `REING_7D_CDM` | 25 | 15 de 35 | 22 (0,76) | 17 (0,52) | 17 (0,50) |
| `REING_7D_CDM` | 30 | 21 de 40 | 28 (0,85) | 23 (0,61) | 21 (0,54) |
| `REING_30D` | 10 | 5 de 14 | 9 (0,82) | 6 (0,43) | 6 (0,43) |
| `REING_30D` | 15 | 10 de 24 | 15 (0,79) | 11 (0,48) | 11 (0,48) |
| `REING_30D` | 20 | 13 de 32 | 19 (0,73) | 15 (0,52) | 14 (0,45) |
| `REING_30D` | 25 | 15 de 39 | 23 (0,79) | 17 (0,47) | 15 (0,39) |
| `REING_30D` | 30 | 19 de 43 | 27 (0,79) | 22 (0,54) | 20 (0,48) |
| `REING_30D_CDM` | 10 | 6 de 15 | 10 (0,91) | 6 (0,40) | 7 (0,47) |
| `REING_30D_CDM` | 15 | 8 de 26 | 13 (0,65) | 9 (0,41) | 8 (0,33) |
| `REING_30D_CDM` | 20 | 10 de 31 | 18 (0,75) | 13 (0,46) | 10 (0,32) |
| `REING_30D_CDM` | 25 | 14 de 37 | 23 (0,79) | 17 (0,50) | 14 (0,38) |
| `REING_30D_CDM` | 30 | 16 de 44 | 27 (0,82) | 19 (0,46) | 16 (0,36) |

## 9. Dónde actuaron el resguardo y los votos repartidos (D77 y D86)

- En la diálisis (grupo en `REING_7D`, `REING_30D` y `REING_30D_CDM`), el resguardo actuó. En `REING_7D`, puso a N18.5 en la lista de XGBoost (k = 30), a N18.5 en la lista del Random Forest (k = 30) y a N18.5 en la lista del LASSO (k = 25). Con eso, N18.5 entra con k = 30, y sola no entraría. En `REING_30D`, puso a N18.5 en la lista de XGBoost (k = 20), a N18.5 en la lista del Random Forest (k = 25) y a N18.5 en la lista del LASSO (k = 15). Con eso, N18.5 entra con k = 20 en vez de 25.
- En el parto (grupo en `REING_7D` y `REING_30D`), el resguardo actuó. En `REING_7D`, puso a Z37.0 en la lista de XGBoost (k = 15 y 20) y a 75.34 en la lista del Random Forest (k = 15 y 20). Con eso, Z37.0 entra con k = 15 en vez de 25, por votos repartidos. En `REING_30D`, puso a Z37.0 en la lista de XGBoost (k = 15) y a 75.34 en la lista del Random Forest (k = 15 y 20). Con eso, Z37.0 entra con k = 15 en vez de 25, por votos repartidos.

El resguardo puso a un miembro en la lista de un modelo en estos casos. La última columna dice si eso cambió con qué k queda elegida.

| Variable | Hospital | Modelo | Grupo | Puesto del grupo | Entra (su puesto, sola) | Con k = | ¿Cambia el subconjunto? |
|---|---|---|---|---|---|---|---|
| `REING_7D` | CON | XGBoost | `SEVERIDAD` + `RIESGO_MORTALIDAD` | 18.º | `RIESGO_MORTALIDAD` (25.º) | 20 | Sí: entra con k = 20 en vez de 25 |
| `REING_7D` | CON | Random Forest | `SEVERIDAD` + `RIESGO_MORTALIDAD` | 12.º | `RIESGO_MORTALIDAD` (19.º) | 15 | Sí: entra con k = 20 en vez de 25 |
| `REING_7D` | CON | XGBoost | `SERVICIO_INGRESO` + `SERVICIO_ALTA` | 12.º | `SERVICIO_ALTA` (18.º) | 15 | Sí: entra con k = 15 en vez de 20 |
| `REING_7D` | CON | Random Forest | `SERVICIO_INGRESO` + `SERVICIO_ALTA` | 12.º | `SERVICIO_ALTA` (20.º) | 15 | Sí: entra con k = 15 en vez de 20 |
| `REING_7D` | CON | XGBoost | E11.5 + I79.2 | 25.º | E11.5 (42.º) | 25, 30 | Sí: entra con k = 30; sola no entraría |
| `REING_7D` | CON | Random Forest | E11.5 + I79.2 | 30.º | E11.5 (41.º) | 30 | Sí: entra con k = 30; sola no entraría |
| `REING_7D` | CON | XGBoost | N18.5 + 39.95 | 26.º | N18.5 (41.º) | 30 | Sí: entra con k = 30; sola no entraría |
| `REING_7D` | CON | Random Forest | N18.5 + 39.95 | 30.º | N18.5 (31.º) | 30 | Sí: entra con k = 30; sola no entraría |
| `REING_7D` | CON | LASSO | N18.5 + 39.95 | 22.º | N18.5 (27.º) | 25 | Sí: entra con k = 30; sola no entraría |
| `REING_7D` | CON | XGBoost | O80.0 + Z37.0 + 73.59 + 75.34 + 99.24 | 13.º | Z37.0 (23.º) | 15, 20 | Sí: entra con k = 15 en vez de 25 |
| `REING_7D` | CON | Random Forest | O80.0 + Z37.0 + 73.59 + 75.34 + 99.24 | 13.º | 75.34 (23.º) | 15, 20 | No |
| `REING_7D_CDM` | CON | XGBoost | `SEVERIDAD` + `RIESGO_MORTALIDAD` | 30.º | `RIESGO_MORTALIDAD` (36.º) | 30 | Sí: entra con k = 30; sola no entraría |
| `REING_7D_CDM` | CON | Random Forest | `SEVERIDAD` + `RIESGO_MORTALIDAD` | 22.º | `RIESGO_MORTALIDAD` (29.º) | 25 | Sí: entra con k = 30; sola no entraría |
| `REING_7D_CDM` | CON | XGBoost | `SERVICIO_INGRESO` + `SERVICIO_ALTA` | 16.º | `SERVICIO_INGRESO` (21.º) | 20 | Sí: entra con k = 15 en vez de 25 |
| `REING_7D_CDM` | CON | Random Forest | `SERVICIO_INGRESO` + `SERVICIO_ALTA` | 12.º | `SERVICIO_ALTA` (22.º) | 15, 20 | Sí: entra con k = 20 en vez de 25 |
| `REING_7D_CDM` | CON | LASSO | `SERVICIO_INGRESO` + `SERVICIO_ALTA` | 11.º | `SERVICIO_INGRESO` (16.º) | 15 | Sí: entra con k = 15 en vez de 25 |
| `REING_30D` | CON | XGBoost | `SEVERIDAD` + `RIESGO_MORTALIDAD` | 17.º | `RIESGO_MORTALIDAD` (25.º) | 20 | Sí: entra con k = 15 en vez de 25 |
| `REING_30D` | CON | LASSO | `SEVERIDAD` + `RIESGO_MORTALIDAD` | 15.º | `RIESGO_MORTALIDAD` (71.º) | 15, 20, 25, 30 | Sí: entra con k = 15 en vez de 25 |
| `REING_30D` | CON | XGBoost | `SERVICIO_INGRESO` + `SERVICIO_ALTA` | 13.º | `SERVICIO_ALTA` (17.º) | 15 | Sí: entra con k = 15 en vez de 20 |
| `REING_30D` | CON | Random Forest | `SERVICIO_INGRESO` + `SERVICIO_ALTA` | 14.º | `SERVICIO_ALTA` (23.º) | 15, 20 | Sí: entra con k = 15 en vez de 20 |
| `REING_30D` | CON | XGBoost | E11.5 + I79.2 | 22.º | E11.5 (32.º) | 25, 30 | Sí: entra con k = 20; sola no entraría |
| `REING_30D` | CON | Random Forest | E11.5 + I79.2 | 18.º | E11.5 (24.º) | 20 | Sí: entra con k = 20; sola no entraría |
| `REING_30D` | CON | LASSO | E11.5 + I79.2 | 20.º | E11.5 (51.º) | 20, 25, 30 | Sí: entra con k = 20; sola no entraría |
| `REING_30D` | CON | XGBoost | N18.5 + 39.95 | 19.º | N18.5 (22.º) | 20 | Sí: entra con k = 20 en vez de 25 |
| `REING_30D` | CON | Random Forest | N18.5 + 39.95 | 24.º | N18.5 (27.º) | 25 | Sí: entra con k = 20 en vez de 25 |
| `REING_30D` | CON | LASSO | N18.5 + 39.95 | 15.º | N18.5 (16.º) | 15 | Sí: entra con k = 20 en vez de 25 |
| `REING_30D` | CON | XGBoost | O80.0 + Z37.0 + 73.59 + 75.34 + 99.24 | 12.º | Z37.0 (16.º) | 15 | Sí: entra con k = 15 en vez de 25 |
| `REING_30D` | CON | Random Forest | O80.0 + Z37.0 + 73.59 + 75.34 + 99.24 | 12.º | 75.34 (21.º) | 15, 20 | No |
| `REING_30D_CDM` | CON | Random Forest | `REGION` + `HOSPITAL` | 9.º | `HOSPITAL` (11.º) | 10 | No |
| `REING_30D_CDM` | CON | XGBoost | `SEVERIDAD` + `RIESGO_MORTALIDAD` | 21.º | `RIESGO_MORTALIDAD` (28.º) | 25 | Sí: entra con k = 25 en vez de 30 |
| `REING_30D_CDM` | CON | Random Forest | `SEVERIDAD` + `RIESGO_MORTALIDAD` | 14.º | `RIESGO_MORTALIDAD` (20.º) | 15 | Sí: entra con k = 25 en vez de 30 |
| `REING_30D_CDM` | CON | XGBoost | `SERVICIO_INGRESO` + `SERVICIO_ALTA` | 13.º | `SERVICIO_INGRESO` (21.º) | 15, 20 | Sí: entra con k = 15 en vez de 25 |
| `REING_30D_CDM` | CON | Random Forest | `SERVICIO_INGRESO` + `SERVICIO_ALTA` | 14.º | `SERVICIO_ALTA` (27.º) | 15, 20, 25 | No |
| `REING_30D_CDM` | CON | LASSO | `SERVICIO_INGRESO` + `SERVICIO_ALTA` | 9.º | `SERVICIO_INGRESO` (13.º) | 10 | Sí: entra con k = 15 en vez de 25 |
| `REING_7D` | SIN | XGBoost | `SEVERIDAD` + `RIESGO_MORTALIDAD` | 17.º | `RIESGO_MORTALIDAD` (22.º) | 20 | Sí: entra con k = 20 en vez de 25 |
| `REING_7D` | SIN | Random Forest | `SEVERIDAD` + `RIESGO_MORTALIDAD` | 13.º | `RIESGO_MORTALIDAD` (18.º) | 15 | Sí: entra con k = 20 en vez de 25 |
| `REING_7D` | SIN | Random Forest | `SERVICIO_INGRESO` + `SERVICIO_ALTA` | 10.º | `SERVICIO_ALTA` (16.º) | 10, 15 | Sí: entra con k = 10 en vez de 20 |
| `REING_7D` | SIN | XGBoost | E11.5 + I79.2 | 25.º | E11.5 (42.º) | 25, 30 | Sí: entra con k = 30; sola no entraría |
| `REING_7D` | SIN | Random Forest | E11.5 + I79.2 | 29.º | E11.5 (40.º) | 30 | Sí: entra con k = 30; sola no entraría |
| `REING_7D` | SIN | XGBoost | N18.5 + 39.95 | 27.º | N18.5 (39.º) | 30 | Sí: entra con k = 30; sola no entraría |
| `REING_7D` | SIN | Random Forest | N18.5 + 39.95 | 29.º | N18.5 (35.º) | 30 | Sí: entra con k = 30; sola no entraría |
| `REING_7D` | SIN | XGBoost | O80.0 + Z37.0 + 73.59 + 75.34 + 99.24 | 14.º | Z37.0 (24.º) | 15, 20 | Sí: entra con k = 15 en vez de 25 |
| `REING_7D` | SIN | Random Forest | O80.0 + Z37.0 + 73.59 + 75.34 + 99.24 | 13.º | 75.34 (23.º) | 15, 20 | No |
| `REING_7D_CDM` | SIN | XGBoost | `SEVERIDAD` + `RIESGO_MORTALIDAD` | 22.º | `RIESGO_MORTALIDAD` (27.º) | 25 | Sí: entra con k = 25 en vez de 30 |
| `REING_7D_CDM` | SIN | XGBoost | `SERVICIO_INGRESO` + `SERVICIO_ALTA` | 12.º | `SERVICIO_ALTA` (17.º) | 15 | Sí: entra con k = 15 en vez de 20 |
| `REING_7D_CDM` | SIN | Random Forest | `SERVICIO_INGRESO` + `SERVICIO_ALTA` | 11.º | `SERVICIO_INGRESO` (20.º) | 15 | Sí: entra con k = 15 en vez de 20 |
| `REING_7D_CDM` | SIN | LASSO | `SERVICIO_INGRESO` + `SERVICIO_ALTA` | 9.º | `SERVICIO_INGRESO` (12.º) | 10 | Sí: entra con k = 15 en vez de 20 |
| `REING_30D` | SIN | XGBoost | `SEVERIDAD` + `RIESGO_MORTALIDAD` | 16.º | `RIESGO_MORTALIDAD` (21.º) | 20 | Sí: entra con k = 15 en vez de 25 |
| `REING_30D` | SIN | LASSO | `SEVERIDAD` + `RIESGO_MORTALIDAD` | 15.º | `RIESGO_MORTALIDAD` (86.º) | 15, 20, 25, 30 | Sí: entra con k = 15 en vez de 25 |
| `REING_30D` | SIN | XGBoost | `SERVICIO_INGRESO` + `SERVICIO_ALTA` | 12.º | `SERVICIO_ALTA` (16.º) | 15 | Sí: entra con k = 15 en vez de 20 |
| `REING_30D` | SIN | Random Forest | `SERVICIO_INGRESO` + `SERVICIO_ALTA` | 13.º | `SERVICIO_ALTA` (18.º) | 15 | Sí: entra con k = 15 en vez de 20 |
| `REING_30D` | SIN | LASSO | `SERVICIO_INGRESO` + `SERVICIO_ALTA` | 10.º | `SERVICIO_ALTA` (14.º) | 10 | Sí: entra con k = 15 en vez de 20 |
| `REING_30D` | SIN | XGBoost | E11.5 + I79.2 | 25.º | E11.5 (31.º) | 25, 30 | Sí: entra con k = 20; sola no entraría |
| `REING_30D` | SIN | Random Forest | E11.5 + I79.2 | 17.º | E11.5 (24.º) | 20 | Sí: entra con k = 20; sola no entraría |
| `REING_30D` | SIN | LASSO | E11.5 + I79.2 | 20.º | E11.5 (49.º) | 20, 25, 30 | Sí: entra con k = 20; sola no entraría |
| `REING_30D` | SIN | Random Forest | N18.5 + 39.95 | 25.º | N18.5 (26.º) | 25 | No |
| `REING_30D` | SIN | XGBoost | O80.0 + Z37.0 + 73.59 + 75.34 + 99.24 | 11.º | Z37.0 (17.º) | 15 | Sí: entra con k = 15 en vez de 25 |
| `REING_30D` | SIN | Random Forest | O80.0 + Z37.0 + 73.59 + 75.34 + 99.24 | 12.º | 75.34 (21.º) | 15, 20 | No |
| `REING_30D_CDM` | SIN | XGBoost | `SEVERIDAD` + `RIESGO_MORTALIDAD` | 20.º | `RIESGO_MORTALIDAD` (22.º) | 20 | Sí: entra con k = 20 en vez de 25 |
| `REING_30D_CDM` | SIN | Random Forest | `SEVERIDAD` + `RIESGO_MORTALIDAD` | 14.º | `RIESGO_MORTALIDAD` (19.º) | 15 | Sí: entra con k = 20 en vez de 25 |
| `REING_30D_CDM` | SIN | XGBoost | `SERVICIO_INGRESO` + `SERVICIO_ALTA` | 12.º | `SERVICIO_INGRESO` (17.º) | 15 | Sí: entra con k = 15 en vez de 20 |
| `REING_30D_CDM` | SIN | Random Forest | `SERVICIO_INGRESO` + `SERVICIO_ALTA` | 12.º | `SERVICIO_ALTA` (20.º) | 15 | No |
| `REING_30D_CDM` | SIN | LASSO | `SERVICIO_INGRESO` + `SERVICIO_ALTA` | 8.º | `SERVICIO_INGRESO` (11.º) | 10 | Sí: entra con k = 15 en vez de 20 |

Entraron por votos repartidos: su grupo juntó dos votos y ningún miembro los juntó solo.

| Variable | Hospital | Entra | Con k = | Grupo |
|---|---|---|---|---|
| `REING_7D` | CON | Z37.0 | 15 | O80.0 + Z37.0 + 73.59 + 75.34 + 99.24 |
| `REING_7D_CDM` | CON | `SERVICIO_INGRESO` | 15 | `SERVICIO_INGRESO` + `SERVICIO_ALTA` |
| `REING_30D` | CON | Z37.0 | 15 | O80.0 + Z37.0 + 73.59 + 75.34 + 99.24 |
| `REING_7D` | SIN | Z37.0 | 15 | O80.0 + Z37.0 + 73.59 + 75.34 + 99.24 |
| `REING_30D` | SIN | Z37.0 | 15 | O80.0 + Z37.0 + 73.59 + 75.34 + 99.24 |

## 10. Lo que sigue

El paso 4 (D79): el script 21 con `--etapa subconjuntos` entrena los tres modelos solo con las candidatas de cada subconjunto con hospital, y el 22 los compara con el modelo completo.
