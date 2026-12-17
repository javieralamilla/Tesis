# Importancia por permutación (script 23)

Generado el 2026-12-17 05:00 con el commit `bdde434` (cambios sin confirmar en los scripts o las reglas: NO), en 1086,7 minutos. Tablas para los modelos: versión 1. 24 de 24 combinaciones guardadas. Semilla 2026, 5 repeticiones en cada una de las 5 vueltas.

La importancia dice cuánto usa un modelo una candidata, no que cause el reingreso: es cuánto cae la AUPRC del pliegue de validación, como proporción, al desordenarla entre los casos, en el promedio de todas las repeticiones y vueltas (D76). Entre paréntesis, su error estándar entre vueltas, en puntos porcentuales. Aquí no se elige nada: la votación la hace el script 24 (D78).

## 1. Verificaciones

- ✓ Cada variable y modelo usa la combinación que el script 20 eligió y guardó (D74)
- ✓ Se desordena cada candidata del script 19, cada grupo de casi iguales y todos los códigos juntos, cada uno con su número (D77, D80 y D85)
- ✓ Cada vuelta usa la lista calculada sin su pliegue (la sin filtro, la de todo desarrollo) (D53)
- ✓ Entrenamiento y validación no comparten casos ni pacientes (D52)
- ✓ La matriz tiene las columnas esperadas: 13 numéricas, 3 sí/no, los valores de las categorías y los códigos de la lista
- ✓ Cada código vale 0 o 1 en cada caso
- ✓ Las medianas, los promedios, las desviaciones y las proporciones salen solo del entrenamiento (recalculadas desde las tablas)
- ✓ Entran solo las columnas predictoras (sin HOSPITAL en los entrenamientos sin hospital) y los códigos de la lista; nunca identificadores, pliegue, año ni variables objetivo
- ✓ Cada modelo se entrenó con los valores de la elegida y los fijos de la 3.2, sin ponderar, leídos de vuelta desde el modelo
- ✓ Con hospital, cada modelo entrenado otra vez da las predicciones que guardó el script 20 para la elegida
- ✓ En cada vuelta están los códigos que trae su lista, y cada columna es de una sola candidata o de un código que no compite (D80)
- ✓ Predecir solo a los casos que cambian da lo mismo que predecir a todos (tres desórdenes por vuelta)
- ✓ Al desordenar cambian solo las columnas de la candidata, y a cada caso le tocan las de un mismo caso (tres desórdenes por vuelta)
- ✓ En el LASSO, una candidata con todos sus pesos en 0 cae exactamente 0 (D76)
- ✓ La AUPRC y el AUROC de cada pliegue sin desordenar coinciden con las funciones de scikit-learn
- ✓ Cada candidata, grupo o conjunto tiene todas sus repeticiones en las cinco vueltas
- ✓ Cada caso con dato tiene exactamente una probabilidad, de la vuelta en que estuvo en validación
- ✓ Las probabilidades están entre 0 y 1, sin valores vacíos
- ✓ Sin hospital, la matriz pierde solo las columnas de HOSPITAL

## 2. Qué se midió

| Variable | Hospital | Modelo | Candidatas | Grupos | Desórdenes | AUPRC sin desordenar (promedio de vueltas) | Minutos de entrenar | Minutos de desordenar |
|---|---|---|---|---|---|---|---|---|
| `REING_7D` | CON | XGBoost | 138 | 8 | 3.610 | 0,0749 | 63,2 | 13,4 |
| `REING_7D` | CON | Random Forest | 138 | 8 | 3.610 | 0,0715 | 37,2 | 18,5 |
| `REING_7D` | CON | LASSO | 138 | 8 | 3.610 | 0,0584 | 127,2 | 3,1 |
| `REING_7D` | SIN | XGBoost | 137 | 7 | 3.560 | 0,0736 | 4,4 | 10,3 |
| `REING_7D` | SIN | Random Forest | 137 | 7 | 3.560 | 0,0699 | 34,1 | 17,1 |
| `REING_7D` | SIN | LASSO | 137 | 7 | 3.560 | 0,0575 | 127,8 | 2,8 |
| `REING_7D_CDM` | CON | XGBoost | 87 | 4 | 2.200 | 0,0684 | 3,5 | 7,1 |
| `REING_7D_CDM` | CON | Random Forest | 87 | 4 | 2.200 | 0,0652 | 39,2 | 8,3 |
| `REING_7D_CDM` | CON | LASSO | 87 | 4 | 2.200 | 0,0487 | 49,8 | 3,2 |
| `REING_7D_CDM` | SIN | XGBoost | 86 | 3 | 2.150 | 0,0672 | 3,5 | 6,7 |
| `REING_7D_CDM` | SIN | Random Forest | 86 | 3 | 2.150 | 0,0642 | 32,1 | 4,6 |
| `REING_7D_CDM` | SIN | LASSO | 86 | 3 | 2.150 | 0,0480 | 47,5 | 2,9 |
| `REING_30D` | CON | XGBoost | 454 | 10 | 11.410 | 0,1911 | 6,1 | 19,3 |
| `REING_30D` | CON | Random Forest | 454 | 10 | 11.410 | 0,1846 | 96,9 | 14,0 |
| `REING_30D` | CON | LASSO | 454 | 10 | 11.410 | 0,1687 | 183,9 | 8,0 |
| `REING_30D` | SIN | XGBoost | 453 | 9 | 11.360 | 0,1895 | 158,5 | 28,6 |
| `REING_30D` | SIN | Random Forest | 453 | 9 | 11.360 | 0,1835 | 92,1 | 13,2 |
| `REING_30D` | SIN | LASSO | 453 | 9 | 11.360 | 0,1672 | 158,9 | 7,9 |
| `REING_30D_CDM` | CON | XGBoost | 221 | 6 | 5.550 | 0,1472 | 63,0 | 14,3 |
| `REING_30D_CDM` | CON | Random Forest | 221 | 6 | 5.550 | 0,1408 | 56,1 | 7,6 |
| `REING_30D_CDM` | CON | LASSO | 221 | 6 | 5.550 | 0,1218 | 63,2 | 4,8 |
| `REING_30D_CDM` | SIN | XGBoost | 220 | 5 | 5.500 | 0,1458 | 5,2 | 12,3 |
| `REING_30D_CDM` | SIN | Random Forest | 220 | 5 | 5.500 | 0,1398 | 49,3 | 7,0 |
| `REING_30D_CDM` | SIN | LASSO | 220 | 5 | 5.500 | 0,1210 | 64,2 | 4,4 |

## 3. Las 15 primeras de cada modelo, con hospital

Solo las de importancia mayor que 0: las demás no pueden entrar a la votación (D78).

**`REING_7D`**

| Puesto | XGBoost | Random Forest | LASSO |
|---|---|---|---|
| 1 | `ESTADIA` 12,5 % (0,3) | `TIPO_ALTA` 13,2 % (0,3) | `TIPO_ALTA` 15,3 % (0,2) |
| 2 | `TIPO_ALTA` 12,2 % (0,3) | `DIAS_ULTIMA_HOSP` 7,0 % (0,2) | `HOSP_PREVIAS_NO_PLANIF` 8,9 % (0,4) |
| 3 | `ESPECIALIDAD_INTERVENCION` 9,0 % (0,2) | `ESTADIA` 5,9 % (0,1) | `ESPECIALIDAD_INTERVENCION` 5,7 % (0,2) |
| 4 | `HOSP_PREVIAS_NO_PLANIF` 8,9 % (0,8) | `EDAD` 5,8 % (0,3) | `CDM` 5,1 % (0,2) |
| 5 | `EDAD` 8,7 % (0,3) | `ESPECIALIDAD_INTERVENCION` 5,8 % (0,2) | `ESPECIALIDAD` 4,7 % (0,2) |
| 6 | `DIAS_ULTIMA_HOSP` 7,5 % (0,4) | `PESO_GRD` 4,9 % (0,4) | `HOSPITAL` 4,1 % (0,2) |
| 7 | `HOSPITAL` 6,6 % (0,3) | `HOSP_PREVIAS_NO_PLANIF` 4,9 % (0,4) | `TIPO_INGRESO` 3,3 % (0,1) |
| 8 | `CDM` 6,4 % (0,2) | `TIPO_INGRESO` 4,6 % (0,3) | `73.59` 1,8 % (0,0) |
| 9 | `PESO_GRD` 5,5 % (0,5) | `CDM` 4,0 % (0,1) | `O00.9` 1,4 % (0,1) |
| 10 | `TIPO_INGRESO` 3,7 % (0,3) | `HOSPITAL` 3,0 % (0,1) | `SERVICIO_ALTA` 1,3 % (0,2) |
| 11 | `P07.3` 2,2 % (0,1) | `HOSP_PREVIAS` 2,8 % (0,3) | `51.23` 1,1 % (0,1) |
| 12 | `ESPECIALIDAD` 2,0 % (0,1) | `ESPECIALIDAD` 1,9 % (0,2) | `SERVICIO_INGRESO` 1,0 % (0,1) |
| 13 | `N_PROCEDIMIENTOS` 1,6 % (0,1) | `REGION` 1,7 % (0,2) | `DIAS_ULTIMA_HOSP` 0,9 % (0,1) |
| 14 | `REGION` 1,4 % (0,1) | `INDICE_COMORBILIDAD` 1,6 % (0,1) | `69.02` 0,7 % (0,1) |
| 15 | `TIPO_PROCEDENCIA` 1,2 % (0,1) | `N_PROCEDIMIENTOS` 1,5 % (0,1) | `99.25` 0,7 % (0,1) |

**`REING_7D_CDM`**

| Puesto | XGBoost | Random Forest | LASSO |
|---|---|---|---|
| 1 | `CDM` 18,8 % (1,1) | `TIPO_ALTA` 15,2 % (0,5) | `TIPO_ALTA` 17,4 % (0,5) |
| 2 | `ESTADIA` 16,4 % (0,4) | `ESTADIA` 11,9 % (0,4) | `CDM` 10,4 % (0,3) |
| 3 | `PESO_GRD` 15,1 % (0,8) | `PESO_GRD` 11,5 % (0,4) | `ESPECIALIDAD_INTERVENCION` 9,6 % (0,3) |
| 4 | `ESPECIALIDAD_INTERVENCION` 13,4 % (0,4) | `CDM` 10,0 % (0,6) | `HOSP_PREVIAS_NO_PLANIF` 8,8 % (0,9) |
| 5 | `TIPO_ALTA` 13,1 % (0,4) | `TIPO_INGRESO` 8,2 % (0,5) | `TIPO_INGRESO` 7,7 % (0,3) |
| 6 | `TIPO_INGRESO` 12,6 % (0,4) | `EDAD` 7,9 % (0,5) | `O00.9` 3,9 % (0,3) |
| 7 | `EDAD` 12,5 % (0,1) | `DIAS_ULTIMA_HOSP` 7,3 % (0,3) | `HOSPITAL` 3,4 % (0,2) |
| 8 | `HOSP_PREVIAS_NO_PLANIF` 9,8 % (1,1) | `ESPECIALIDAD_INTERVENCION` 7,0 % (0,5) | `ESPECIALIDAD` 3,3 % (0,4) |
| 9 | `DIAS_ULTIMA_HOSP` 8,5 % (0,5) | `HOSPITAL` 6,0 % (0,5) | `51.23` 2,3 % (0,1) |
| 10 | `HOSPITAL` 8,2 % (0,4) | `HOSP_PREVIAS_NO_PLANIF` 5,9 % (0,5) | `Z76.2` 1,8 % (0,1) |
| 11 | `N_DIAGNOSTICOS` 3,8 % (0,4) | `HOSP_PREVIAS` 3,2 % (0,3) | `HOSP_PREVIAS` 1,5 % (0,2) |
| 12 | `99.21` 2,7 % (0,2) | `REGION` 2,5 % (0,3) | `O14.0` 1,1 % (0,3) |
| 13 | `ESPECIALIDAD` 2,6 % (0,3) | `N_PROCEDIMIENTOS` 2,0 % (0,2) | `K35.8` 1,1 % (0,1) |
| 14 | `N_PROCEDIMIENTOS` 2,3 % (0,1) | `ESPECIALIDAD` 2,0 % (0,1) | `ESTADIA` 1,1 % (0,1) |
| 15 | `REGION` 2,1 % (0,2) | `99.21` 1,6 % (0,2) | `O21.0` 1,0 % (0,2) |

**`REING_30D`**

| Puesto | XGBoost | Random Forest | LASSO |
|---|---|---|---|
| 1 | `HOSP_PREVIAS_NO_PLANIF` 7,6 % (0,1) | `DIAS_ULTIMA_HOSP` 6,3 % (0,1) | `HOSP_PREVIAS_NO_PLANIF` 12,0 % (0,2) |
| 2 | `CDM` 5,4 % (0,1) | `HOSP_PREVIAS_NO_PLANIF` 5,6 % (0,4) | `CDM` 7,5 % (0,4) |
| 3 | `DIAS_ULTIMA_HOSP` 4,8 % (0,1) | `ESPECIALIDAD_INTERVENCION` 3,5 % (0,1) | `TIPO_INGRESO` 5,9 % (0,2) |
| 4 | `HOSPITAL` 3,5 % (0,1) | `TIPO_INGRESO` 2,9 % (0,1) | `ESPECIALIDAD_INTERVENCION` 4,4 % (0,1) |
| 5 | `ESPECIALIDAD_INTERVENCION` 3,5 % (0,1) | `CDM` 2,6 % (0,1) | `TIPO_ALTA` 2,8 % (0,1) |
| 6 | `EDAD` 3,3 % (0,0) | `EDAD` 2,5 % (0,0) | `HOSPITAL` 2,4 % (0,1) |
| 7 | `TIPO_ALTA` 2,4 % (0,1) | `HOSP_PREVIAS` 2,4 % (0,5) | `ESPECIALIDAD` 2,0 % (0,0) |
| 8 | `PESO_GRD` 2,4 % (0,1) | `PESO_GRD` 2,3 % (0,1) | `51.23` 1,2 % (0,0) |
| 9 | `HOSP_PREVIAS` 2,2 % (0,2) | `ESTADIA` 2,2 % (0,0) | `73.59` 0,9 % (0,0) |
| 10 | `ESTADIA` 2,2 % (0,1) | `TIPO_ALTA` 1,9 % (0,1) | `DIAS_ULTIMA_HOSP` 0,8 % (0,0) |
| 11 | `TIPO_INGRESO` 2,1 % (0,1) | `INDICE_COMORBILIDAD` 1,5 % (0,1) | `HOSP_PREVIAS` 0,5 % (0,0) |
| 12 | `ESPECIALIDAD` 1,3 % (0,1) | `ESPECIALIDAD` 1,0 % (0,0) | `69.02` 0,5 % (0,0) |
| 13 | `INDICE_COMORBILIDAD` 1,0 % (0,1) | `HOSPITAL` 0,9 % (0,0) | `PREVISION_GRUPO` 0,5 % (0,0) |
| 14 | `N_DIAGNOSTICOS` 0,8 % (0,0) | `N_DIAGNOSTICOS` 0,8 % (0,0) | `TIPO_PROCEDENCIA` 0,4 % (0,0) |
| 15 | `TIPO_PROCEDENCIA` 0,7 % (0,1) | `RIESGO_MORTALIDAD` 0,8 % (0,0) | `SERVICIO_ALTA` 0,4 % (0,0) |

**`REING_30D_CDM`**

| Puesto | XGBoost | Random Forest | LASSO |
|---|---|---|---|
| 1 | `CDM` 21,6 % (0,4) | `CDM` 11,9 % (0,7) | `HOSP_PREVIAS_NO_PLANIF` 10,4 % (0,5) |
| 2 | `HOSP_PREVIAS_NO_PLANIF` 10,6 % (0,4) | `HOSP_PREVIAS_NO_PLANIF` 8,1 % (0,6) | `CDM` 9,2 % (0,2) |
| 3 | `PESO_GRD` 9,1 % (0,4) | `ESPECIALIDAD_INTERVENCION` 6,0 % (0,3) | `TIPO_INGRESO` 8,0 % (0,4) |
| 4 | `ESPECIALIDAD_INTERVENCION` 7,6 % (0,2) | `DIAS_ULTIMA_HOSP` 6,0 % (0,4) | `ESPECIALIDAD_INTERVENCION` 7,0 % (0,1) |
| 5 | `TIPO_INGRESO` 6,6 % (0,3) | `PESO_GRD` 5,9 % (0,4) | `TIPO_ALTA` 3,5 % (0,1) |
| 6 | `EDAD` 6,0 % (0,2) | `TIPO_INGRESO` 5,4 % (0,2) | `51.23` 2,4 % (0,1) |
| 7 | `DIAS_ULTIMA_HOSP` 5,6 % (0,4) | `HOSP_PREVIAS` 3,7 % (0,1) | `HOSP_PREVIAS` 1,5 % (0,2) |
| 8 | `ESTADIA` 4,3 % (0,2) | `EDAD` 3,4 % (0,2) | `HOSPITAL` 1,4 % (0,1) |
| 9 | `HOSPITAL` 4,2 % (0,2) | `ESTADIA` 3,1 % (0,1) | `ESPECIALIDAD` 1,1 % (0,1) |
| 10 | `TIPO_ALTA` 3,4 % (0,2) | `TIPO_ALTA` 3,0 % (0,1) | `69.02` 1,0 % (0,0) |
| 11 | `ESPECIALIDAD` 2,0 % (0,1) | `HOSPITAL` 1,7 % (0,2) | `K35.8` 0,8 % (0,0) |
| 12 | `HOSP_PREVIAS` 1,8 % (0,1) | `INDICE_COMORBILIDAD` 1,3 % (0,1) | `T84.0` 0,7 % (0,1) |
| 13 | `99.21` 1,2 % (0,1) | `ESPECIALIDAD` 1,2 % (0,1) | `SERVICIO_INGRESO` 0,6 % (0,0) |
| 14 | `N_PROCEDIMIENTOS` 1,1 % (0,1) | `REGION` 1,0 % (0,1) | `O21.0` 0,6 % (0,1) |
| 15 | `REGION` 1,0 % (0,1) | `N_DIAGNOSTICOS` 1,0 % (0,2) | `O00.9` 0,6 % (0,0) |

## 4. Las 15 primeras de cada modelo, sin hospital

Solo las de importancia mayor que 0: las demás no pueden entrar a la votación (D78).

**`REING_7D`**

| Puesto | XGBoost | Random Forest | LASSO |
|---|---|---|---|
| 1 | `ESTADIA` 14,3 % (0,5) | `TIPO_ALTA` 13,5 % (0,2) | `TIPO_ALTA` 15,5 % (0,2) |
| 2 | `TIPO_ALTA` 12,3 % (0,3) | `DIAS_ULTIMA_HOSP` 7,1 % (0,2) | `HOSP_PREVIAS_NO_PLANIF` 9,6 % (0,4) |
| 3 | `ESPECIALIDAD_INTERVENCION` 9,2 % (0,2) | `ESTADIA` 6,0 % (0,2) | `ESPECIALIDAD_INTERVENCION` 5,8 % (0,1) |
| 4 | `HOSP_PREVIAS_NO_PLANIF` 9,1 % (0,6) | `EDAD` 5,8 % (0,2) | `CDM` 4,9 % (0,1) |
| 5 | `EDAD` 8,8 % (0,3) | `ESPECIALIDAD_INTERVENCION` 5,7 % (0,4) | `ESPECIALIDAD` 4,7 % (0,2) |
| 6 | `DIAS_ULTIMA_HOSP` 7,8 % (0,3) | `HOSP_PREVIAS_NO_PLANIF` 5,4 % (0,6) | `TIPO_INGRESO` 3,1 % (0,1) |
| 7 | `CDM` 6,6 % (0,1) | `PESO_GRD` 5,1 % (0,3) | `73.59` 1,8 % (0,0) |
| 8 | `PESO_GRD` 4,9 % (0,4) | `CDM` 4,0 % (0,1) | `SERVICIO_ALTA` 1,4 % (0,2) |
| 9 | `REGION` 4,3 % (0,2) | `TIPO_INGRESO` 4,0 % (0,3) | `O00.9` 1,4 % (0,1) |
| 10 | `TIPO_INGRESO` 3,9 % (0,3) | `HOSP_PREVIAS` 2,7 % (0,3) | `SERVICIO_INGRESO` 1,4 % (0,1) |
| 11 | `P07.3` 2,1 % (0,1) | `REGION` 2,7 % (0,1) | `51.23` 1,1 % (0,1) |
| 12 | `ESPECIALIDAD` 2,0 % (0,2) | `ESPECIALIDAD` 2,3 % (0,2) | `DIAS_ULTIMA_HOSP` 0,9 % (0,1) |
| 13 | `N_PROCEDIMIENTOS` 2,0 % (0,1) | `N_PROCEDIMIENTOS` 1,5 % (0,1) | `TIPO_PROCEDENCIA` 0,8 % (0,1) |
| 14 | `TIPO_PROCEDENCIA` 1,4 % (0,1) | `P07.3` 1,5 % (0,0) | `69.02` 0,7 % (0,1) |
| 15 | `SERVICIO_INGRESO` 1,3 % (0,0) | `INDICE_COMORBILIDAD` 1,4 % (0,1) | `99.25` 0,7 % (0,1) |

**`REING_7D_CDM`**

| Puesto | XGBoost | Random Forest | LASSO |
|---|---|---|---|
| 1 | `ESTADIA` 18,6 % (0,6) | `TIPO_ALTA` 15,2 % (0,5) | `TIPO_ALTA` 17,3 % (0,5) |
| 2 | `CDM` 17,5 % (1,0) | `ESTADIA` 13,6 % (0,6) | `CDM` 10,2 % (0,3) |
| 3 | `PESO_GRD` 14,9 % (0,7) | `PESO_GRD` 12,2 % (0,3) | `ESPECIALIDAD_INTERVENCION` 9,7 % (0,3) |
| 4 | `TIPO_INGRESO` 14,6 % (0,5) | `CDM` 9,9 % (0,5) | `HOSP_PREVIAS_NO_PLANIF` 9,3 % (0,9) |
| 5 | `ESPECIALIDAD_INTERVENCION` 14,0 % (0,6) | `TIPO_INGRESO` 8,7 % (0,4) | `TIPO_INGRESO` 7,3 % (0,2) |
| 6 | `TIPO_ALTA` 13,3 % (0,5) | `EDAD` 8,6 % (0,5) | `O00.9` 4,0 % (0,3) |
| 7 | `EDAD` 12,4 % (0,3) | `DIAS_ULTIMA_HOSP` 7,9 % (0,4) | `ESPECIALIDAD` 3,1 % (0,4) |
| 8 | `HOSP_PREVIAS_NO_PLANIF` 10,3 % (1,2) | `ESPECIALIDAD_INTERVENCION` 7,2 % (0,4) | `51.23` 2,4 % (0,1) |
| 9 | `DIAS_ULTIMA_HOSP` 8,9 % (0,7) | `HOSP_PREVIAS_NO_PLANIF` 6,6 % (0,6) | `Z76.2` 1,8 % (0,2) |
| 10 | `REGION` 7,6 % (0,4) | `REGION` 6,0 % (0,5) | `ESTADIA` 1,4 % (0,1) |
| 11 | `N_DIAGNOSTICOS` 4,8 % (0,3) | `HOSP_PREVIAS` 3,3 % (0,4) | `HOSP_PREVIAS` 1,4 % (0,2) |
| 12 | `ESPECIALIDAD` 2,8 % (0,2) | `ESPECIALIDAD` 2,5 % (0,2) | `SERVICIO_INGRESO` 1,2 % (0,1) |
| 13 | `N_PROCEDIMIENTOS` 2,6 % (0,2) | `N_DIAGNOSTICOS` 2,0 % (0,1) | `O14.0` 1,1 % (0,3) |
| 14 | `99.21` 2,4 % (0,1) | `N_PROCEDIMIENTOS` 2,0 % (0,2) | `K35.8` 1,1 % (0,1) |
| 15 | `O99.0` 1,8 % (0,4) | `99.21` 1,7 % (0,2) | `SERVICIO_ALTA` 1,1 % (0,1) |

**`REING_30D`**

| Puesto | XGBoost | Random Forest | LASSO |
|---|---|---|---|
| 1 | `HOSP_PREVIAS_NO_PLANIF` 8,9 % (0,3) | `HOSP_PREVIAS_NO_PLANIF` 6,6 % (0,2) | `HOSP_PREVIAS_NO_PLANIF` 12,7 % (0,2) |
| 2 | `CDM` 5,1 % (0,1) | `DIAS_ULTIMA_HOSP` 6,4 % (0,4) | `CDM` 7,4 % (0,4) |
| 3 | `DIAS_ULTIMA_HOSP` 5,1 % (0,2) | `ESPECIALIDAD_INTERVENCION` 3,6 % (0,1) | `TIPO_INGRESO` 5,8 % (0,2) |
| 4 | `ESPECIALIDAD_INTERVENCION` 3,5 % (0,1) | `TIPO_INGRESO` 2,8 % (0,2) | `ESPECIALIDAD_INTERVENCION` 4,5 % (0,1) |
| 5 | `EDAD` 3,5 % (0,1) | `CDM` 2,6 % (0,1) | `TIPO_ALTA` 2,8 % (0,1) |
| 6 | `PESO_GRD` 2,6 % (0,1) | `EDAD` 2,6 % (0,0) | `ESPECIALIDAD` 1,9 % (0,0) |
| 7 | `TIPO_ALTA` 2,4 % (0,1) | `PESO_GRD` 2,3 % (0,1) | `51.23` 1,3 % (0,0) |
| 8 | `ESTADIA` 2,3 % (0,1) | `ESTADIA` 2,0 % (0,1) | `73.59` 0,8 % (0,0) |
| 9 | `TIPO_INGRESO` 2,1 % (0,2) | `HOSP_PREVIAS` 2,0 % (0,1) | `DIAS_ULTIMA_HOSP` 0,8 % (0,0) |
| 10 | `REGION` 1,9 % (0,1) | `TIPO_ALTA` 1,9 % (0,1) | `TIPO_PROCEDENCIA` 0,6 % (0,0) |
| 11 | `HOSP_PREVIAS` 1,7 % (0,1) | `INDICE_COMORBILIDAD` 1,5 % (0,1) | `69.02` 0,5 % (0,0) |
| 12 | `ESPECIALIDAD` 1,3 % (0,0) | `ESPECIALIDAD` 1,1 % (0,0) | `HOSP_PREVIAS` 0,5 % (0,0) |
| 13 | `N_DIAGNOSTICOS` 1,1 % (0,1) | `REGION` 1,0 % (0,0) | `PREVISION_GRUPO` 0,5 % (0,0) |
| 14 | `INDICE_COMORBILIDAD` 1,0 % (0,1) | `N_DIAGNOSTICOS` 0,9 % (0,0) | `SERVICIO_ALTA` 0,4 % (0,0) |
| 15 | `TIPO_PROCEDENCIA` 0,9 % (0,1) | `RIESGO_MORTALIDAD` 0,9 % (0,0) | `N18.5` 0,4 % (0,0) |

**`REING_30D_CDM`**

| Puesto | XGBoost | Random Forest | LASSO |
|---|---|---|---|
| 1 | `CDM` 22,6 % (0,5) | `CDM` 12,9 % (0,4) | `HOSP_PREVIAS_NO_PLANIF` 10,8 % (0,4) |
| 2 | `HOSP_PREVIAS_NO_PLANIF` 10,4 % (0,4) | `HOSP_PREVIAS_NO_PLANIF` 8,1 % (0,2) | `CDM` 9,1 % (0,2) |
| 3 | `PESO_GRD` 9,8 % (0,4) | `ESPECIALIDAD_INTERVENCION` 6,5 % (0,1) | `TIPO_INGRESO` 7,9 % (0,4) |
| 4 | `ESPECIALIDAD_INTERVENCION` 7,3 % (0,2) | `DIAS_ULTIMA_HOSP` 6,3 % (0,4) | `ESPECIALIDAD_INTERVENCION` 7,0 % (0,1) |
| 5 | `TIPO_INGRESO` 6,3 % (0,5) | `PESO_GRD` 5,9 % (0,3) | `TIPO_ALTA` 3,5 % (0,1) |
| 6 | `EDAD` 6,2 % (0,2) | `TIPO_INGRESO` 5,2 % (0,1) | `51.23` 2,5 % (0,1) |
| 7 | `DIAS_ULTIMA_HOSP` 5,5 % (0,2) | `HOSP_PREVIAS` 4,1 % (0,3) | `HOSP_PREVIAS` 1,5 % (0,1) |
| 8 | `ESTADIA` 4,6 % (0,3) | `EDAD` 3,6 % (0,2) | `ESPECIALIDAD` 1,1 % (0,1) |
| 9 | `TIPO_ALTA` 3,4 % (0,2) | `TIPO_ALTA` 3,0 % (0,1) | `69.02` 1,0 % (0,0) |
| 10 | `REGION` 3,3 % (0,1) | `ESTADIA` 3,0 % (0,1) | `K35.8` 0,8 % (0,0) |
| 11 | `HOSP_PREVIAS` 2,2 % (0,2) | `REGION` 1,9 % (0,1) | `SERVICIO_INGRESO` 0,7 % (0,0) |
| 12 | `ESPECIALIDAD` 1,9 % (0,1) | `INDICE_COMORBILIDAD` 1,3 % (0,1) | `T84.0` 0,6 % (0,1) |
| 13 | `N_PROCEDIMIENTOS` 1,5 % (0,1) | `ESPECIALIDAD` 1,2 % (0,1) | `O21.0` 0,6 % (0,1) |
| 14 | `N_DIAGNOSTICOS` 1,2 % (0,1) | `N_DIAGNOSTICOS` 1,1 % (0,1) | `O00.9` 0,6 % (0,0) |
| 15 | `99.21` 1,2 % (0,1) | `75.34` 0,9 % (0,1) | `PESO_GRD` 0,6 % (0,1) |

## 5. Los grupos de casi iguales y todos los códigos juntos (D77 y D85)

Entre paréntesis, el puesto que tendría si compitiera entero (solo si su importancia es mayor que 0). Los casi iguales se tapan entre sí: juntos pueden pesar más que la suma de cada uno por separado. Los grupos cuentan para la votación, por el resguardo de D77; todos los códigos juntos solo informa.

**`REING_7D`**

| Grupo | XGBoost, con hospital | Random Forest, con hospital | LASSO, con hospital | XGBoost, sin hospital | Random Forest, sin hospital | LASSO, sin hospital |
|---|---|---|---|---|---|---|
| `REGION` + `HOSPITAL` | 8,7 % (6.º) | 5,6 % (6.º) | 4,2 % (6.º) | — | — | — |
| `HOSP_PREVIAS` + `HOSP_PREVIAS_NO_PLANIF` + `DIAS_ULTIMA_HOSP` | 21,6 % (1.º) | 26,8 % (1.º) | 18,9 % (1.º) | 22,5 % (1.º) | 27,2 % (1.º) | 19,5 % (1.º) |
| `SEVERIDAD` + `RIESGO_MORTALIDAD` | 0,9 % (18.º) | 2,0 % (12.º) | 0,0 % (55.º) | 1,0 % (17.º) | 2,2 % (13.º) | 0,0 % (68.º) |
| `SERVICIO_INGRESO` + `SERVICIO_ALTA` | 2,1 % (12.º) | 2,2 % (12.º) | 2,3 % (8.º) | 3,2 % (11.º) | 2,9 % (10.º) | 2,9 % (7.º) |
| `E11.5` + `I79.2` | 0,5 % (25.º) | 0,3 % (30.º) | 0,1 % (43.º) | 0,4 % (25.º) | 0,3 % (29.º) | 0,1 % (45.º) |
| `N18.5` + `39.95` | 0,4 % (26.º) | 0,3 % (30.º) | 0,4 % (22.º) | 0,4 % (27.º) | 0,4 % (29.º) | 0,3 % (26.º) |
| `O70.0` + `75.69` | 0,0 % (71.º) | 0,0 % (98.º) | 0,0 % (74.º) | 0,0 % (71.º) | 0,0 % (102.º) | 0,0 % (75.º) |
| `O80.0` + `Z37.0` + `73.59` + `75.34` + `99.24` | 1,8 % (13.º) | 1,7 % (13.º) | 3,3 % (7.º) | 1,8 % (14.º) | 1,8 % (13.º) | 3,4 % (6.º) |
| TODOS LOS CODIGOS | 14,9 % (1.º) | 13,7 % (1.º) | 17,3 % (1.º) | 16,3 % (1.º) | 14,1 % (1.º) | 17,8 % (1.º) |

**`REING_7D_CDM`**

| Grupo | XGBoost, con hospital | Random Forest, con hospital | LASSO, con hospital | XGBoost, sin hospital | Random Forest, sin hospital | LASSO, sin hospital |
|---|---|---|---|---|---|---|
| `REGION` + `HOSPITAL` | 11,7 % (8.º) | 10,8 % (4.º) | 3,5 % (7.º) | — | — | — |
| `HOSP_PREVIAS` + `HOSP_PREVIAS_NO_PLANIF` + `DIAS_ULTIMA_HOSP` | 20,5 % (1.º) | 25,0 % (1.º) | 19,7 % (1.º) | 21,1 % (1.º) | 26,5 % (1.º) | 20,1 % (1.º) |
| `SEVERIDAD` + `RIESGO_MORTALIDAD` | 0,5 % (30.º) | 0,8 % (22.º) | −0,1 % | 0,8 % (22.º) | 1,2 % (21.º) | −0,1 % |
| `SERVICIO_INGRESO` + `SERVICIO_ALTA` | 2,0 % (16.º) | 2,5 % (12.º) | 1,7 % (11.º) | 3,8 % (12.º) | 4,1 % (11.º) | 2,2 % (9.º) |
| TODOS LOS CODIGOS | 15,8 % (3.º) | 15,6 % (1.º) | 22,5 % (1.º) | 16,2 % (3.º) | 16,6 % (1.º) | 22,8 % (1.º) |

**`REING_30D`**

| Grupo | XGBoost, con hospital | Random Forest, con hospital | LASSO, con hospital | XGBoost, sin hospital | Random Forest, sin hospital | LASSO, sin hospital |
|---|---|---|---|---|---|---|
| `REGION` + `HOSPITAL` | 4,5 % (4.º) | 1,8 % (11.º) | 2,4 % (6.º) | — | — | — |
| `HOSP_PREVIAS` + `HOSP_PREVIAS_NO_PLANIF` + `DIAS_ULTIMA_HOSP` | 21,7 % (1.º) | 29,5 % (1.º) | 20,7 % (1.º) | 22,2 % (1.º) | 29,9 % (1.º) | 21,1 % (1.º) |
| `SEVERIDAD` + `RIESGO_MORTALIDAD` | 0,6 % (17.º) | 1,3 % (12.º) | 0,4 % (15.º) | 0,7 % (16.º) | 1,4 % (12.º) | 0,4 % (15.º) |
| `SERVICIO_INGRESO` + `SERVICIO_ALTA` | 1,0 % (13.º) | 0,8 % (14.º) | 0,6 % (11.º) | 1,4 % (12.º) | 1,0 % (13.º) | 0,8 % (10.º) |
| `E11.3` + `H36.0` | −0,0 % | 0,0 % (265.º) | −0,0 % | −0,0 % | 0,0 % (211.º) | −0,0 % |
| `E11.4` + `G63.2` | 0,0 % (288.º) | −0,0 % | −0,0 % | 0,0 % (243.º) | 0,0 % (223.º) | −0,0 % |
| `E11.5` + `I79.2` | 0,4 % (22.º) | 0,6 % (18.º) | 0,2 % (20.º) | 0,3 % (25.º) | 0,6 % (17.º) | 0,2 % (20.º) |
| `N18.5` + `39.95` | 0,4 % (19.º) | 0,3 % (24.º) | 0,4 % (15.º) | 0,5 % (22.º) | 0,3 % (25.º) | 0,4 % (15.º) |
| `O70.0` + `75.69` | 0,1 % (66.º) | 0,0 % (193.º) | 0,0 % (211.º) | 0,1 % (49.º) | 0,0 % (259.º) | 0,0 % (220.º) |
| `O80.0` + `Z37.0` + `73.59` + `75.34` + `99.24` | 1,6 % (12.º) | 1,3 % (12.º) | 1,5 % (8.º) | 1,8 % (11.º) | 1,3 % (12.º) | 1,5 % (7.º) |
| TODOS LOS CODIGOS | 19,3 % (1.º) | 13,2 % (1.º) | 19,4 % (1.º) | 21,1 % (1.º) | 13,5 % (1.º) | 19,8 % (1.º) |

**`REING_30D_CDM`**

| Grupo | XGBoost, con hospital | Random Forest, con hospital | LASSO, con hospital | XGBoost, sin hospital | Random Forest, sin hospital | LASSO, sin hospital |
|---|---|---|---|---|---|---|
| `REGION` + `HOSPITAL` | 6,2 % (6.º) | 3,4 % (9.º) | 1,4 % (8.º) | — | — | — |
| `HOSP_PREVIAS` + `HOSP_PREVIAS_NO_PLANIF` + `DIAS_ULTIMA_HOSP` | 21,6 % (1.º) | 29,6 % (1.º) | 22,4 % (1.º) | 22,3 % (2.º) | 30,1 % (1.º) | 22,7 % (1.º) |
| `SEVERIDAD` + `RIESGO_MORTALIDAD` | 0,6 % (21.º) | 1,2 % (14.º) | 0,1 % (69.º) | 0,8 % (20.º) | 1,2 % (14.º) | 0,0 % (82.º) |
| `SERVICIO_INGRESO` + `SERVICIO_ALTA` | 1,3 % (13.º) | 1,0 % (14.º) | 1,1 % (9.º) | 2,2 % (12.º) | 1,4 % (12.º) | 1,3 % (8.º) |
| `E11.5` + `I79.2` | 0,1 % (68.º) | 0,2 % (34.º) | −0,0 % | 0,1 % (74.º) | 0,2 % (35.º) | −0,0 % |
| `N18.5` + `39.95` | 0,1 % (59.º) | 0,1 % (59.º) | −0,0 % | 0,1 % (56.º) | 0,1 % (68.º) | −0,0 % |
| TODOS LOS CODIGOS | 18,4 % (2.º) | 16,1 % (1.º) | 25,5 % (1.º) | 19,1 % (2.º) | 16,5 % (1.º) | 25,7 % (1.º) |

## 6. Cuántas usa cada modelo

Solo las de importancia mayor que 0 pueden entrar a la votación (D78). La penúltima columna, que solo informa, cuenta las que pasan el doble de su error estándar: las demás apenas se distinguen del ruido.

| Variable | Hospital | Modelo | Candidatas | Con importancia mayor que 0 | De ellas, códigos | Más que el doble de su error estándar | Con 0 exacto |
|---|---|---|---|---|---|---|---|
| `REING_7D` | CON | XGBoost | 138 | 106 | 78 | 67 | 0 |
| `REING_7D` | CON | Random Forest | 138 | 123 | 95 | 87 | 0 |
| `REING_7D` | CON | LASSO | 138 | 76 | 56 | 52 | 13 |
| `REING_7D` | SIN | XGBoost | 137 | 118 | 90 | 63 | 0 |
| `REING_7D` | SIN | Random Forest | 137 | 117 | 91 | 80 | 0 |
| `REING_7D` | SIN | LASSO | 137 | 76 | 56 | 55 | 13 |
| `REING_7D_CDM` | CON | XGBoost | 87 | 72 | 44 | 46 | 1 |
| `REING_7D_CDM` | CON | Random Forest | 87 | 75 | 48 | 52 | 1 |
| `REING_7D_CDM` | CON | LASSO | 87 | 60 | 37 | 44 | 6 |
| `REING_7D_CDM` | SIN | XGBoost | 86 | 69 | 43 | 45 | 1 |
| `REING_7D_CDM` | SIN | Random Forest | 86 | 75 | 48 | 50 | 1 |
| `REING_7D_CDM` | SIN | LASSO | 86 | 59 | 37 | 42 | 7 |
| `REING_30D` | CON | XGBoost | 454 | 353 | 324 | 184 | 0 |
| `REING_30D` | CON | Random Forest | 454 | 334 | 306 | 195 | 0 |
| `REING_30D` | CON | LASSO | 454 | 263 | 238 | 161 | 53 |
| `REING_30D` | SIN | XGBoost | 453 | 345 | 318 | 200 | 0 |
| `REING_30D` | SIN | Random Forest | 453 | 332 | 304 | 198 | 0 |
| `REING_30D` | SIN | LASSO | 453 | 267 | 243 | 157 | 40 |
| `REING_30D_CDM` | CON | XGBoost | 221 | 189 | 160 | 116 | 1 |
| `REING_30D_CDM` | CON | Random Forest | 221 | 183 | 155 | 124 | 1 |
| `REING_30D_CDM` | CON | LASSO | 221 | 145 | 121 | 99 | 25 |
| `REING_30D_CDM` | SIN | XGBoost | 220 | 185 | 157 | 121 | 1 |
| `REING_30D_CDM` | SIN | Random Forest | 220 | 188 | 160 | 130 | 1 |
| `REING_30D_CDM` | SIN | LASSO | 220 | 145 | 122 | 101 | 25 |

## 7. Lo que falta

Nada.
