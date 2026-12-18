# Entrenamiento con los valores elegidos (script 21)

Generado el 2026-12-18 07:48 con el commit bca9593 (cambios sin confirmar en los scripts o las reglas: NO), en la etapa subconjuntos. Tablas para los modelos, versión 1. 180 tablas guardadas. Duración: 137.7 minutos.

## 1. Verificaciones

- ✓ Cada variable y modelo usa la combinación que el script 20 eligió y guardó, con sus valores rehechos desde reglas/parametros.csv (D74)
- ✓ Las listas de referencia tienen en cada vuelta los códigos de la A de esa vuelta, salen de la sin filtro y son las del script 19 (D75); la sin filtro es la de todo el desarrollo (D53) y la sin códigos no tiene ninguno
- ✓ Cada vuelta usa la lista calculada sin su pliegue (la sin filtro, la de todo desarrollo) (D53)
- ✓ Entrenamiento y validación no comparten casos ni pacientes (D52)
- ✓ La matriz tiene las columnas esperadas: 13 numéricas, 3 sí/no, los valores de las categorías y los códigos de la lista
- ✓ Cada código vale 0 o 1 en cada caso
- ✓ Las medianas, los promedios, las desviaciones y las proporciones salen solo del entrenamiento (recalculadas desde las tablas)
- ✓ Entran solo las columnas predictoras (sin HOSPITAL en los entrenamientos sin hospital) y los códigos de la lista; nunca identificadores, pliegue, año ni variables objetivo
- ✓ Cada subconjunto entra con exactamente las columnas de sus candidatas, las mismas en las cinco vueltas (D79 y D80)
- ✓ Cada modelo se entrenó con los valores de la elegida y los fijos de la 3.2, sin ponderar (D62 y D61), leídos de vuelta desde el modelo
- ✓ Cada caso con dato tiene exactamente una probabilidad, de la vuelta en que estuvo en validación
- ✓ Las probabilidades están entre 0 y 1, sin valores vacíos
- ✓ La AUPRC y el AUROC de las predicciones juntas coinciden con las funciones de scikit-learn

## 2. Las elegidas

Las del script 20 (D70 a D73), con los valores de cada una. La AUPRC es la de la lista A, la de la referencia del paso 2.

| Variable | Modelo | Código | Valores | AUPRC con la A | Pendiente con la A |
|---|---|---|---|---|---|
| REING_7D | XGBoost | XGB20 | 990 árboles; tasa 0,0188; profundidad 9; peso mínimo 4,14; casos 0,629; columnas 0,667 | 0,0748 | 1,04 |
| REING_7D | LASSO | LR12 | C = 0,00464 | 0,0583 | 1,03 |
| REING_7D | Random Forest | RF12 | hoja mínima 15; columnas por pregunta: raíz × 2; casos por árbol: 50 % | 0,0714 | 1,02 |
| REING_7D_CDM | XGBoost | XGB20 | 990 árboles; tasa 0,0188; profundidad 9; peso mínimo 4,14; casos 0,629; columnas 0,667 | 0,0683 | 1,04 |
| REING_7D_CDM | LASSO | LR12 | C = 0,00464 | 0,0485 | 1,04 |
| REING_7D_CDM | Random Forest | RF13 | hoja mínima 19; columnas por pregunta: raíz × 3; casos por árbol: todos | 0,0650 | 0,97 |
| REING_30D | XGBoost | XGB21 | 1.500 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1910 | 1,02 |
| REING_30D | LASSO | LR11 | C = 0,00215 | 0,1687 | 1,03 |
| REING_30D | Random Forest | RF04 | hoja mínima 12; columnas por pregunta: raíz × 3; casos por árbol: todos | 0,1846 | 1,03 |
| REING_30D_CDM | XGBoost | XGB21 | 1.500 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1471 | 1,02 |
| REING_30D_CDM | LASSO | LR11 | C = 0,00215 | 0,1217 | 1,04 |
| REING_30D_CDM | Random Forest | RF04 | hoja mínima 12; columnas por pregunta: raíz × 3; casos por árbol: todos | 0,1407 | 1,03 |

## 3. Paso 2: las listas

Caída de la A: (AUPRC de la lista − AUPRC de la A) / AUPRC de la lista, como en D67: si es positiva, la A queda bajo esa lista. Es solo para mirar: los veredictos, con los 1.000 remuestreos por paciente y los márgenes de D64 y D75, los da el script 22.

### REING_7D

**XGBoost** (XGB20)

| Lista | Códigos en las vueltas 1 a 5 | AUPRC | Caída de la A | AUROC | Pendiente | Casos en 0 | Minutos |
|---|---|---|---|---|---|---|---|
| A (script 20) | — | 0,0748 | — | 0,738 | 1,04 | 0 | — |
| SIN_FILTRO | 7184, 7184, 7184, 7184, 7184 | 0,0769 | +2,7 % | 0,742 | 1,08 | 0 | 4,1 |
| FRECUENTES | 117, 113, 109, 113, 114 | 0,0735 | −1,7 % | 0,739 | 1,04 | 0 | 3,7 |
| AZAR_1 | 117, 113, 109, 113, 114 | 0,0724 | −3,3 % | 0,734 | 1,04 | 0 | 3,3 |
| AZAR_2 | 117, 113, 109, 113, 114 | 0,0715 | −4,6 % | 0,734 | 1,04 | 0 | 3,1 |
| AZAR_3 | 117, 113, 109, 113, 114 | 0,0714 | −4,7 % | 0,734 | 1,04 | 0 | 5,1 |
| AZAR_4 | 117, 113, 109, 113, 114 | 0,0721 | −3,7 % | 0,734 | 1,04 | 0 | 3,0 |
| AZAR_5 | 117, 113, 109, 113, 114 | 0,0717 | −4,3 % | 0,735 | 1,04 | 0 | 3,2 |
| SIN_CODIGOS | 0, 0, 0, 0, 0 | 0,0715 | −4,6 % | 0,734 | 1,03 | 0 | 4,1 |

**LASSO** (LR12)

| Lista | Códigos en las vueltas 1 a 5 | AUPRC | Caída de la A | AUROC | Pendiente | Casos en 0 | Minutos |
|---|---|---|---|---|---|---|---|
| A (script 20) | — | 0,0583 | — | 0,712 | 1,03 | 0 | — |
| SIN_FILTRO | 7184, 7184, 7184, 7184, 7184 | 0,0619 | +5,9 % | 0,727 | 1,00 | 0 | 287,4 |
| FRECUENTES | 117, 113, 109, 113, 114 | 0,0567 | −2,9 % | 0,711 | 1,03 | 0 | 232,4 |
| AZAR_1 | 117, 113, 109, 113, 114 | 0,0554 | −5,2 % | 0,703 | 1,02 | 0 | 173,2 |
| AZAR_2 | 117, 113, 109, 113, 114 | 0,0554 | −5,3 % | 0,703 | 1,02 | 0 | 169,4 |
| AZAR_3 | 117, 113, 109, 113, 114 | 0,0555 | −5,1 % | 0,703 | 1,02 | 0 | 179,5 |
| AZAR_4 | 117, 113, 109, 113, 114 | 0,0560 | −4,2 % | 0,703 | 1,03 | 0 | 165,0 |
| AZAR_5 | 117, 113, 109, 113, 114 | 0,0554 | −5,2 % | 0,703 | 1,02 | 0 | 168,4 |
| SIN_CODIGOS | 0, 0, 0, 0, 0 | 0,0553 | −5,4 % | 0,702 | 1,03 | 0 | 163,0 |

**Random Forest** (RF12)

| Lista | Códigos en las vueltas 1 a 5 | AUPRC | Caída de la A | AUROC | Pendiente | Casos en 0 | Minutos |
|---|---|---|---|---|---|---|---|
| A (script 20) | — | 0,0714 | — | 0,729 | 1,02 | 423 | — |
| SIN_FILTRO | 7184, 7184, 7184, 7184, 7184 | 0,0716 | +0,3 % | 0,736 | 1,20 | 0 | 22,7 |
| FRECUENTES | 117, 113, 109, 113, 114 | 0,0694 | −2,9 % | 0,727 | 1,02 | 1.302 | 33,3 |
| AZAR_1 | 117, 113, 109, 113, 114 | 0,0690 | −3,4 % | 0,725 | 1,03 | 191 | 21,2 |
| AZAR_2 | 117, 113, 109, 113, 114 | 0,0683 | −4,5 % | 0,725 | 1,03 | 107 | 21,0 |
| AZAR_3 | 117, 113, 109, 113, 114 | 0,0682 | −4,6 % | 0,724 | 1,03 | 117 | 23,3 |
| AZAR_4 | 117, 113, 109, 113, 114 | 0,0687 | −3,9 % | 0,725 | 1,03 | 153 | 26,8 |
| AZAR_5 | 117, 113, 109, 113, 114 | 0,0686 | −4,0 % | 0,725 | 1,03 | 211 | 27,2 |
| SIN_CODIGOS | 0, 0, 0, 0, 0 | 0,0682 | −4,6 % | 0,724 | 1,01 | 402 | 29,3 |

### REING_7D_CDM

**XGBoost** (XGB20)

| Lista | Códigos en las vueltas 1 a 5 | AUPRC | Caída de la A | AUROC | Pendiente | Casos en 0 | Minutos |
|---|---|---|---|---|---|---|---|
| A (script 20) | — | 0,0683 | — | 0,776 | 1,04 | 0 | — |
| SIN_FILTRO | 6975, 6975, 6975, 6975, 6975 | 0,0723 | +5,5 % | 0,781 | 1,09 | 0 | 55,3 |
| FRECUENTES | 59, 56, 54, 53, 56 | 0,0658 | −3,7 % | 0,776 | 1,04 | 0 | 75,2 |
| AZAR_1 | 59, 56, 54, 53, 56 | 0,0640 | −6,6 % | 0,774 | 1,04 | 0 | 3,5 |
| AZAR_2 | 59, 56, 54, 53, 56 | 0,0640 | −6,7 % | 0,774 | 1,04 | 0 | 3,5 |
| AZAR_3 | 59, 56, 54, 53, 56 | 0,0644 | −6,0 % | 0,775 | 1,04 | 0 | 3,7 |
| AZAR_4 | 59, 56, 54, 53, 56 | 0,0640 | −6,7 % | 0,774 | 1,04 | 0 | 3,7 |
| AZAR_5 | 59, 56, 54, 53, 56 | 0,0645 | −5,8 % | 0,774 | 1,04 | 0 | 3,6 |
| SIN_CODIGOS | 0, 0, 0, 0, 0 | 0,0641 | −6,4 % | 0,774 | 1,04 | 0 | 3,6 |

**LASSO** (LR12)

| Lista | Códigos en las vueltas 1 a 5 | AUPRC | Caída de la A | AUROC | Pendiente | Casos en 0 | Minutos |
|---|---|---|---|---|---|---|---|
| A (script 20) | — | 0,0485 | — | 0,739 | 1,04 | 0 | — |
| SIN_FILTRO | 6975, 6975, 6975, 6975, 6975 | 0,0537 | +9,7 % | 0,760 | 1,04 | 0 | 129,9 |
| FRECUENTES | 59, 56, 54, 53, 56 | 0,0438 | −10,6 % | 0,734 | 1,04 | 0 | 124,3 |
| AZAR_1 | 59, 56, 54, 53, 56 | 0,0431 | −12,4 % | 0,731 | 1,04 | 0 | 102,1 |
| AZAR_2 | 59, 56, 54, 53, 56 | 0,0431 | −12,4 % | 0,731 | 1,04 | 0 | 105,6 |
| AZAR_3 | 59, 56, 54, 53, 56 | 0,0433 | −12,1 % | 0,731 | 1,04 | 0 | 106,2 |
| AZAR_4 | 59, 56, 54, 53, 56 | 0,0431 | −12,4 % | 0,730 | 1,04 | 0 | 101,1 |
| AZAR_5 | 59, 56, 54, 53, 56 | 0,0437 | −11,0 % | 0,731 | 1,04 | 0 | 101,8 |
| SIN_CODIGOS | 0, 0, 0, 0, 0 | 0,0431 | −12,5 % | 0,730 | 1,04 | 0 | 96,9 |

**Random Forest** (RF13)

| Lista | Códigos en las vueltas 1 a 5 | AUPRC | Caída de la A | AUROC | Pendiente | Casos en 0 | Minutos |
|---|---|---|---|---|---|---|---|
| A (script 20) | — | 0,0650 | — | 0,759 | 0,97 | 48.451 | — |
| SIN_FILTRO | 6975, 6975, 6975, 6975, 6975 | 0,0661 | +1,7 % | 0,770 | 1,15 | 2.568 | 39,1 |
| FRECUENTES | 59, 56, 54, 53, 56 | 0,0625 | −4,0 % | 0,758 | 0,98 | 59.992 | 52,2 |
| AZAR_1 | 59, 56, 54, 53, 56 | 0,0608 | −6,9 % | 0,758 | 0,96 | 38.912 | 39,4 |
| AZAR_2 | 59, 56, 54, 53, 56 | 0,0608 | −7,0 % | 0,757 | 0,96 | 41.592 | 33,5 |
| AZAR_3 | 59, 56, 54, 53, 56 | 0,0613 | −6,1 % | 0,758 | 0,96 | 40.729 | 33,3 |
| AZAR_4 | 59, 56, 54, 53, 56 | 0,0606 | −7,2 % | 0,757 | 0,96 | 41.057 | 35,4 |
| AZAR_5 | 59, 56, 54, 53, 56 | 0,0612 | −6,3 % | 0,756 | 0,96 | 38.823 | 39,2 |
| SIN_CODIGOS | 0, 0, 0, 0, 0 | 0,0605 | −7,4 % | 0,756 | 0,95 | 47.941 | 40,8 |

### REING_30D

**XGBoost** (XGB21)

| Lista | Códigos en las vueltas 1 a 5 | AUPRC | Caída de la A | AUROC | Pendiente | Casos en 0 | Minutos |
|---|---|---|---|---|---|---|---|
| A (script 20) | — | 0,1910 | — | 0,766 | 1,02 | 0 | — |
| SIN_FILTRO | 7116, 7116, 7116, 7116, 7116 | 0,1931 | +1,1 % | 0,768 | 1,05 | 0 | 7,7 |
| FRECUENTES | 423, 425, 422, 419, 425 | 0,1903 | −0,4 % | 0,766 | 1,02 | 0 | 6,4 |
| AZAR_1 | 423, 425, 422, 419, 425 | 0,1853 | −3,1 % | 0,762 | 1,02 | 0 | 5,6 |
| AZAR_2 | 423, 425, 422, 419, 425 | 0,1857 | −2,9 % | 0,762 | 1,02 | 0 | 5,6 |
| AZAR_3 | 423, 425, 422, 419, 425 | 0,1849 | −3,3 % | 0,761 | 1,02 | 0 | 5,6 |
| AZAR_4 | 423, 425, 422, 419, 425 | 0,1850 | −3,2 % | 0,761 | 1,02 | 0 | 5,5 |
| AZAR_5 | 423, 425, 422, 419, 425 | 0,1849 | −3,3 % | 0,761 | 1,02 | 0 | 5,5 |
| SIN_CODIGOS | 0, 0, 0, 0, 0 | 0,1843 | −3,7 % | 0,761 | 1,01 | 0 | 5,9 |

**LASSO** (LR11)

| Lista | Códigos en las vueltas 1 a 5 | AUPRC | Caída de la A | AUROC | Pendiente | Casos en 0 | Minutos |
|---|---|---|---|---|---|---|---|
| A (script 20) | — | 0,1687 | — | 0,748 | 1,03 | 0 | — |
| SIN_FILTRO | 7116, 7116, 7116, 7116, 7116 | 0,1732 | +2,6 % | 0,757 | 1,03 | 0 | 279,2 |
| FRECUENTES | 423, 425, 422, 419, 425 | 0,1666 | −1,3 % | 0,748 | 1,03 | 0 | 252,6 |
| AZAR_1 | 423, 425, 422, 419, 425 | 0,1617 | −4,3 % | 0,740 | 1,02 | 0 | 181,8 |
| AZAR_2 | 423, 425, 422, 419, 425 | 0,1604 | −5,2 % | 0,738 | 1,02 | 0 | 190,9 |
| AZAR_3 | 423, 425, 422, 419, 425 | 0,1607 | −5,0 % | 0,738 | 1,02 | 0 | 179,9 |
| AZAR_4 | 423, 425, 422, 419, 425 | 0,1602 | −5,3 % | 0,737 | 1,02 | 0 | 172,4 |
| AZAR_5 | 423, 425, 422, 419, 425 | 0,1604 | −5,2 % | 0,738 | 1,02 | 0 | 172,6 |
| SIN_CODIGOS | 0, 0, 0, 0, 0 | 0,1592 | −6,0 % | 0,735 | 1,02 | 0 | 180,8 |

**Random Forest** (RF04)

| Lista | Códigos en las vueltas 1 a 5 | AUPRC | Caída de la A | AUROC | Pendiente | Casos en 0 | Minutos |
|---|---|---|---|---|---|---|---|
| A (script 20) | — | 0,1846 | — | 0,760 | 1,03 | 224 | — |
| SIN_FILTRO | 7116, 7116, 7116, 7116, 7116 | 0,1856 | +0,6 % | 0,763 | 1,12 | 0 | 80,7 |
| FRECUENTES | 423, 425, 422, 419, 425 | 0,1834 | −0,6 % | 0,759 | 1,03 | 416 | 133,0 |
| AZAR_1 | 423, 425, 422, 419, 425 | 0,1797 | −2,7 % | 0,755 | 1,03 | 22 | 60,7 |
| AZAR_2 | 423, 425, 422, 419, 425 | 0,1795 | −2,9 % | 0,755 | 1,03 | 43 | 63,3 |
| AZAR_3 | 423, 425, 422, 419, 425 | 0,1789 | −3,2 % | 0,754 | 1,03 | 21 | 67,9 |
| AZAR_4 | 423, 425, 422, 419, 425 | 0,1790 | −3,2 % | 0,754 | 1,03 | 26 | 66,4 |
| AZAR_5 | 423, 425, 422, 419, 425 | 0,1791 | −3,1 % | 0,755 | 1,03 | 20 | 68,7 |
| SIN_CODIGOS | 0, 0, 0, 0, 0 | 0,1781 | −3,6 % | 0,753 | 1,00 | 290 | 69,6 |

### REING_30D_CDM

**XGBoost** (XGB21)

| Lista | Códigos en las vueltas 1 a 5 | AUPRC | Caída de la A | AUROC | Pendiente | Casos en 0 | Minutos |
|---|---|---|---|---|---|---|---|
| A (script 20) | — | 0,1471 | — | 0,788 | 1,02 | 0 | — |
| SIN_FILTRO | 6913, 6913, 6913, 6913, 6913 | 0,1496 | +1,7 % | 0,791 | 1,06 | 0 | 6,0 |
| FRECUENTES | 194, 197, 189, 188, 197 | 0,1436 | −2,5 % | 0,787 | 1,01 | 0 | 5,7 |
| AZAR_1 | 194, 197, 189, 188, 197 | 0,1390 | −5,9 % | 0,783 | 1,02 | 0 | 4,9 |
| AZAR_2 | 194, 197, 189, 188, 197 | 0,1390 | −5,9 % | 0,783 | 1,02 | 0 | 4,8 |
| AZAR_3 | 194, 197, 189, 188, 197 | 0,1395 | −5,4 % | 0,783 | 1,02 | 0 | 4,8 |
| AZAR_4 | 194, 197, 189, 188, 197 | 0,1397 | −5,3 % | 0,783 | 1,02 | 0 | 4,8 |
| AZAR_5 | 194, 197, 189, 188, 197 | 0,1396 | −5,4 % | 0,784 | 1,02 | 0 | 4,8 |
| SIN_CODIGOS | 0, 0, 0, 0, 0 | 0,1386 | −6,2 % | 0,783 | 1,01 | 0 | 5,0 |

**LASSO** (LR11)

| Lista | Códigos en las vueltas 1 a 5 | AUPRC | Caída de la A | AUROC | Pendiente | Casos en 0 | Minutos |
|---|---|---|---|---|---|---|---|
| A (script 20) | — | 0,1217 | — | 0,757 | 1,04 | 0 | — |
| SIN_FILTRO | 6913, 6913, 6913, 6913, 6913 | 0,1276 | +4,6 % | 0,771 | 1,06 | 0 | 124,8 |
| FRECUENTES | 194, 197, 189, 188, 197 | 0,1151 | −5,7 % | 0,753 | 1,04 | 0 | 114,3 |
| AZAR_1 | 194, 197, 189, 188, 197 | 0,1109 | −9,8 % | 0,742 | 1,04 | 0 | 110,2 |
| AZAR_2 | 194, 197, 189, 188, 197 | 0,1107 | −9,9 % | 0,742 | 1,04 | 0 | 72,7 |
| AZAR_3 | 194, 197, 189, 188, 197 | 0,1111 | −9,5 % | 0,742 | 1,04 | 0 | 91,4 |
| AZAR_4 | 194, 197, 189, 188, 197 | 0,1111 | −9,5 % | 0,743 | 1,04 | 0 | 96,8 |
| AZAR_5 | 194, 197, 189, 188, 197 | 0,1113 | −9,4 % | 0,743 | 1,04 | 0 | 84,9 |
| SIN_CODIGOS | 0, 0, 0, 0, 0 | 0,1104 | −10,3 % | 0,741 | 1,04 | 0 | 73,9 |

**Random Forest** (RF04)

| Lista | Códigos en las vueltas 1 a 5 | AUPRC | Caída de la A | AUROC | Pendiente | Casos en 0 | Minutos |
|---|---|---|---|---|---|---|---|
| A (script 20) | — | 0,1407 | — | 0,776 | 1,03 | 19.778 | — |
| SIN_FILTRO | 6913, 6913, 6913, 6913, 6913 | 0,1421 | +0,9 % | 0,781 | 1,15 | 839 | 57,6 |
| FRECUENTES | 194, 197, 189, 188, 197 | 0,1366 | −3,0 % | 0,773 | 1,03 | 23.054 | 85,6 |
| AZAR_1 | 194, 197, 189, 188, 197 | 0,1330 | −5,8 % | 0,771 | 1,02 | 12.504 | 51,9 |
| AZAR_2 | 194, 197, 189, 188, 197 | 0,1327 | −6,0 % | 0,771 | 1,02 | 11.551 | 46,2 |
| AZAR_3 | 194, 197, 189, 188, 197 | 0,1335 | −5,4 % | 0,771 | 1,02 | 12.314 | 43,2 |
| AZAR_4 | 194, 197, 189, 188, 197 | 0,1334 | −5,5 % | 0,771 | 1,02 | 12.663 | 43,5 |
| AZAR_5 | 194, 197, 189, 188, 197 | 0,1337 | −5,3 % | 0,772 | 1,02 | 11.937 | 42,9 |
| SIN_CODIGOS | 0, 0, 0, 0, 0 | 0,1324 | −6,3 % | 0,770 | 1,00 | 20.233 | 47,2 |

## 4. Paso 4: los subconjuntos

### REING_7D

**XGBoost**

| Subconjunto | Candidatas | Columnas | AUPRC | Caída frente al completo | Pendiente |
|---|---|---|---|---|---|
| Modelo completo (la A, script 20) | — | — | 0,0748 | — | 1,04 |
| K10 | 10 | 156 | 0,0686 | +8,2 % | 1,02 |
| K15 | 15 | 317 | 0,0698 | +6,6 % | 1,03 |
| K20 | 22 | 341 | 0,0727 | +2,7 % | 1,03 |
| K25 | 24 | 427 | 0,0731 | +2,2 % | 1,03 |
| K30 | 30 | 443 | 0,0738 | +1,4 % | 1,03 |
| NUCLEO | 10 | 156 | 0,0686 | +8,2 % | 1,02 |
| AMPLIADO | 10 | 156 | 0,0686 | +8,2 % | 1,02 |

**LASSO**

| Subconjunto | Candidatas | Columnas | AUPRC | Caída frente al completo | Pendiente |
|---|---|---|---|---|---|
| Modelo completo (la A, script 20) | — | — | 0,0583 | — | 1,03 |
| K10 | 10 | 156 | 0,0530 | +9,1 % | 1,02 |
| K15 | 15 | 317 | 0,0539 | +7,5 % | 1,02 |
| K20 | 22 | 341 | 0,0556 | +4,6 % | 1,02 |
| K25 | 24 | 427 | 0,0559 | +4,2 % | 1,02 |
| K30 | 30 | 443 | 0,0564 | +3,3 % | 1,02 |
| NUCLEO | 10 | 156 | 0,0530 | +9,1 % | 1,02 |
| AMPLIADO | 10 | 156 | 0,0530 | +9,1 % | 1,02 |

**Random Forest**

| Subconjunto | Candidatas | Columnas | AUPRC | Caída frente al completo | Pendiente |
|---|---|---|---|---|---|
| Modelo completo (la A, script 20) | — | — | 0,0714 | — | 1,02 |
| K10 | 10 | 156 | 0,0662 | +7,2 % | 0,93 |
| K15 | 15 | 317 | 0,0679 | +4,8 % | 0,99 |
| K20 | 22 | 341 | 0,0700 | +1,9 % | 1,00 |
| K25 | 24 | 427 | 0,0700 | +1,9 % | 1,01 |
| K30 | 30 | 443 | 0,0702 | +1,7 % | 1,01 |
| NUCLEO | 10 | 156 | 0,0662 | +7,2 % | 0,93 |
| AMPLIADO | 10 | 156 | 0,0662 | +7,2 % | 0,93 |

### REING_7D_CDM

**XGBoost**

| Subconjunto | Candidatas | Columnas | AUPRC | Caída frente al completo | Pendiente |
|---|---|---|---|---|---|
| Modelo completo (la A, script 20) | — | — | 0,0683 | — | 1,04 |
| K10 | 10 | 156 | 0,0619 | +9,3 % | 1,02 |
| K15 | 16 | 320 | 0,0635 | +7,0 % | 1,03 |
| K20 | 22 | 425 | 0,0660 | +3,3 % | 1,03 |
| K25 | 26 | 429 | 0,0669 | +2,0 % | 1,04 |
| K30 | 30 | 443 | 0,0675 | +1,0 % | 1,04 |
| NUCLEO | 10 | 156 | 0,0619 | +9,3 % | 1,02 |
| AMPLIADO | 10 | 156 | 0,0619 | +9,3 % | 1,02 |

**LASSO**

| Subconjunto | Candidatas | Columnas | AUPRC | Caída frente al completo | Pendiente |
|---|---|---|---|---|---|
| Modelo completo (la A, script 20) | — | — | 0,0485 | — | 1,04 |
| K10 | 10 | 156 | 0,0422 | +12,9 % | 1,04 |
| K15 | 16 | 320 | 0,0430 | +11,3 % | 1,04 |
| K20 | 22 | 425 | 0,0453 | +6,6 % | 1,04 |
| K25 | 26 | 429 | 0,0460 | +5,1 % | 1,04 |
| K30 | 30 | 443 | 0,0461 | +4,9 % | 1,04 |
| NUCLEO | 10 | 156 | 0,0422 | +12,9 % | 1,04 |
| AMPLIADO | 10 | 156 | 0,0422 | +12,9 % | 1,04 |

**Random Forest**

| Subconjunto | Candidatas | Columnas | AUPRC | Caída frente al completo | Pendiente |
|---|---|---|---|---|---|
| Modelo completo (la A, script 20) | — | — | 0,0650 | — | 0,97 |
| K10 | 10 | 156 | 0,0580 | +10,8 % | 0,85 |
| K15 | 16 | 320 | 0,0601 | +7,6 % | 0,91 |
| K20 | 22 | 425 | 0,0628 | +3,4 % | 0,94 |
| K25 | 26 | 429 | 0,0637 | +2,0 % | 0,95 |
| K30 | 30 | 443 | 0,0640 | +1,6 % | 0,95 |
| NUCLEO | 10 | 156 | 0,0580 | +10,8 % | 0,85 |
| AMPLIADO | 10 | 156 | 0,0580 | +10,8 % | 0,85 |

### REING_30D

**XGBoost**

| Subconjunto | Candidatas | Columnas | AUPRC | Caída frente al completo | Pendiente |
|---|---|---|---|---|---|
| Modelo completo (la A, script 20) | — | — | 0,1910 | — | 1,02 |
| K10 | 11 | 157 | 0,1778 | +6,9 % | 1,00 |
| K15 | 18 | 321 | 0,1829 | +4,2 % | 1,00 |
| K20 | 23 | 350 | 0,1840 | +3,7 % | 1,00 |
| K25 | 25 | 352 | 0,1841 | +3,6 % | 1,00 |
| K30 | 31 | 442 | 0,1857 | +2,8 % | 1,00 |
| NUCLEO | 10 | 156 | 0,1779 | +6,9 % | 1,00 |
| AMPLIADO | 10 | 156 | 0,1779 | +6,9 % | 1,00 |

**LASSO**

| Subconjunto | Candidatas | Columnas | AUPRC | Caída frente al completo | Pendiente |
|---|---|---|---|---|---|
| Modelo completo (la A, script 20) | — | — | 0,1687 | — | 1,03 |
| K10 | 11 | 157 | 0,1526 | +9,6 % | 1,02 |
| K15 | 18 | 321 | 0,1582 | +6,2 % | 1,02 |
| K20 | 23 | 350 | 0,1590 | +5,8 % | 1,02 |
| K25 | 25 | 352 | 0,1598 | +5,3 % | 1,02 |
| K30 | 31 | 442 | 0,1614 | +4,3 % | 1,02 |
| NUCLEO | 10 | 156 | 0,1523 | +9,7 % | 1,02 |
| AMPLIADO | 10 | 156 | 0,1523 | +9,7 % | 1,02 |

**Random Forest**

| Subconjunto | Candidatas | Columnas | AUPRC | Caída frente al completo | Pendiente |
|---|---|---|---|---|---|
| Modelo completo (la A, script 20) | — | — | 0,1846 | — | 1,03 |
| K10 | 11 | 157 | 0,1715 | +7,1 % | 0,91 |
| K15 | 18 | 321 | 0,1775 | +3,8 % | 0,98 |
| K20 | 23 | 350 | 0,1781 | +3,5 % | 0,98 |
| K25 | 25 | 352 | 0,1788 | +3,1 % | 0,98 |
| K30 | 31 | 442 | 0,1800 | +2,5 % | 0,99 |
| NUCLEO | 10 | 156 | 0,1720 | +6,8 % | 0,91 |
| AMPLIADO | 10 | 156 | 0,1720 | +6,8 % | 0,91 |

### REING_30D_CDM

**XGBoost**

| Subconjunto | Candidatas | Columnas | AUPRC | Caída frente al completo | Pendiente |
|---|---|---|---|---|---|
| Modelo completo (la A, script 20) | — | — | 0,1471 | — | 1,02 |
| K10 | 11 | 157 | 0,1345 | +8,6 % | 1,00 |
| K15 | 14 | 318 | 0,1364 | +7,3 % | 1,00 |
| K20 | 21 | 350 | 0,1384 | +5,9 % | 1,00 |
| K25 | 26 | 437 | 0,1401 | +4,8 % | 1,01 |
| K30 | 30 | 441 | 0,1414 | +3,9 % | 1,01 |
| NUCLEO | 10 | 156 | 0,1351 | +8,2 % | 0,99 |
| AMPLIADO | 10 | 156 | 0,1351 | +8,2 % | 0,99 |

**LASSO**

| Subconjunto | Candidatas | Columnas | AUPRC | Caída frente al completo | Pendiente |
|---|---|---|---|---|---|
| Modelo completo (la A, script 20) | — | — | 0,1217 | — | 1,04 |
| K10 | 11 | 157 | 0,1082 | +11,1 % | 1,03 |
| K15 | 14 | 318 | 0,1094 | +10,1 % | 1,04 |
| K20 | 21 | 350 | 0,1109 | +8,9 % | 1,04 |
| K25 | 26 | 437 | 0,1120 | +8,0 % | 1,04 |
| K30 | 30 | 441 | 0,1138 | +6,5 % | 1,04 |
| NUCLEO | 10 | 156 | 0,1081 | +11,2 % | 1,03 |
| AMPLIADO | 10 | 156 | 0,1081 | +11,2 % | 1,03 |

**Random Forest**

| Subconjunto | Candidatas | Columnas | AUPRC | Caída frente al completo | Pendiente |
|---|---|---|---|---|---|
| Modelo completo (la A, script 20) | — | — | 0,1407 | — | 1,03 |
| K10 | 11 | 157 | 0,1283 | +8,8 % | 0,90 |
| K15 | 14 | 318 | 0,1309 | +7,0 % | 0,95 |
| K20 | 21 | 350 | 0,1323 | +6,0 % | 0,99 |
| K25 | 26 | 437 | 0,1347 | +4,3 % | 1,00 |
| K30 | 30 | 441 | 0,1361 | +3,3 % | 0,99 |
| NUCLEO | 10 | 156 | 0,1287 | +8,5 % | 0,90 |
| AMPLIADO | 10 | 156 | 0,1287 | +8,5 % | 0,90 |

## 5. Lo que falta

Nada en el paso 2.
