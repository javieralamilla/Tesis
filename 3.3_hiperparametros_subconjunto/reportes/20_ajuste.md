# Ajuste de los hiperparámetros con validación cruzada (script 20)

Última ejecución: etapa `reporte`, el 2026-12-10 04:26, en 0,0 minutos. Commit del código: `3328783` (cambios sin confirmar en los scripts o las reglas de la 3.2 o la 3.3: NO). Tablas para los modelos: versión 1 del 2026-11-03. Python 3.14.5, numpy 2.5.3, pandas 3.0.3, scipy 1.18.1, scikit-learn 1.9.0, XGBoost 3.3.0. Semilla 2026; hasta 50 procesadores. Lista A de cada vuelta, con hospital y sin ponderar (D70).

## 1. Verificaciones

- ✓ Cada vuelta usa la lista calculada sin su pliegue (la sin filtro, la de todo desarrollo) (D53)
- ✓ Entrenamiento y validación no comparten casos ni pacientes (D52)
- ✓ La matriz tiene las columnas esperadas: 13 numéricas, 3 sí/no, los valores de las categorías y los códigos de la lista
- ✓ Cada código vale 0 o 1 en cada caso
- ✓ Las medianas, los promedios, las desviaciones y las proporciones salen solo del entrenamiento (recalculadas desde las tablas)
- ✓ Entran solo las columnas predictoras (sin HOSPITAL en los entrenamientos sin hospital) y los códigos de la lista; nunca identificadores, pliegue, año ni variables objetivo
- ✓ Cada caso con dato tiene exactamente una probabilidad, de la vuelta en que estuvo en validación
- ✓ Las probabilidades están entre 0 y 1, sin valores vacíos
- ✓ Las combinaciones salen de reglas/parametros.csv: tantas como dice, distintas entre sí y dentro de sus rangos (D71 a D73)
- ✓ Cada modelo se entrenó con los valores de su combinación y los fijos de la 3.2, sin ponderar (D62 y D61), leídos de vuelta desde el modelo
- ✓ La AUPRC y el AUROC de las predicciones juntas coinciden con las funciones de scikit-learn

Combinaciones guardadas: 356 de 356. Una combinación se guarda solo si pasa todas las verificaciones; las de las matrices se hacen en cada vuelta de cada variable.

## 2. Prueba de tiempos

| Modelo | La combinación más cara | Variable | Casos de entrenamiento | Columnas | Minutos de la vuelta 1 | Procesadores | Memoria máxima (GB) | Segundos de una permutación |
|---|---|---|---|---|---|---|---|---|
| XGBoost | 1.500 árboles; tasa 0,01; profundidad 10; peso mínimo 1; casos 1; columnas 1 | REING_30D | 2.620.256 | 870 | 0,9 | 50 | 11,0 | 0,9 |
| XGBoost | 1.500 árboles; tasa 0,01; profundidad 10; peso mínimo 1; casos 1; columnas 1 | REING_7D_CDM | 2.284.061 | 506 | 0,7 | 50 | 11,0 | — |
| Random Forest | hoja mínima 1; columnas por pregunta: raíz × 3; casos por árbol: todos | REING_30D | 2.620.256 | 870 | 21,8 | 50 | 19,9 | 1,4 |
| Random Forest | hoja mínima 1; columnas por pregunta: raíz × 3; casos por árbol: todos | REING_7D_CDM | 2.284.061 | 506 | 6,7 | 50 | 19,9 | — |
| LASSO | C = 1 | REING_30D | 2.620.256 | 870 | 1,0 | 1 | 19,9 | 0,4 |
| LASSO | C = 1 | REING_7D_CDM | 2.284.061 | 506 | 6,5 | 1 | 19,9 | — |

| Modelo | Combinaciones | Horas como máximo (todas como la más cara) | Horas como máximo, según las perillas sorteadas | Horas de las permutaciones del script 23 |
|---|---|---|---|---|
| XGBoost | 50 | 14,1 | 4,3 | 11,2 |
| Random Forest | 20 | 120,4 | 50,1 | 17,5 |
| LASSO | 19 | 32,5 | — | 5,0 |

Las horas son de las cinco vueltas en las cuatro variables, una combinación tras otra; una variable que no se midió cuenta como la más lenta de las medidas. La segunda columna escala el tiempo con las perillas que lo mueven casi en proporción (en el Random Forest, las columnas por pregunta y los casos por árbol; en XGBoost, los árboles y las fracciones de casos y de columnas) y deja las demás en su lado más caro, así que sigue siendo un máximo. Las permutaciones del script 23 son las candidatas de cada variable (las 30 variables y los códigos de la lista de todo el desarrollo), con y sin hospital, por 5 repeticiones y 5 vueltas, con el modelo más caro; con el elegido tardan menos, y faltan los grupos de D77.

## 3. Las combinaciones

Salen solo de `reglas/parametros.csv` y se guardan en `reportes/20_combinaciones.csv` antes de entrenar. El LASSO prueba 19 valores de C (D71): 0,000001, 0,00000215, 0,00000464, 0,00001, 0,0000215, 0,0000464, 0,0001, 0,000215, 0,000464, 0,001, 0,00215, 0,00464, 0,01, 0,0215, 0,0464, 0,1, 0,215, 0,464, 1. El Random Forest sortea 20 combinaciones con el generador [2026, 1] (D72) y XGBoost 50 con el [2026, 2] (D73); una combinación repetida se sortea de nuevo, y los valores reales quedan con 3 cifras significativas.

| Código | Valores |
|---|---|
| RF01 | hoja mínima 30; columnas por pregunta: raíz × 2; casos por árbol: 50 % |
| RF02 | hoja mínima 153; columnas por pregunta: raíz × 1; casos por árbol: 50 % |
| RF03 | hoja mínima 320; columnas por pregunta: raíz × 3; casos por árbol: todos |
| RF04 | hoja mínima 12; columnas por pregunta: raíz × 3; casos por árbol: todos |
| RF05 | hoja mínima 23; columnas por pregunta: raíz × 1; casos por árbol: 50 % |
| RF06 | hoja mínima 332; columnas por pregunta: raíz × 1; casos por árbol: 50 % |
| RF07 | hoja mínima 476; columnas por pregunta: raíz × 2; casos por árbol: 50 % |
| RF08 | hoja mínima 44; columnas por pregunta: raíz × 2; casos por árbol: todos |
| RF09 | hoja mínima 174; columnas por pregunta: raíz × 3; casos por árbol: 50 % |
| RF10 | hoja mínima 3; columnas por pregunta: raíz × 1; casos por árbol: todos |
| RF11 | hoja mínima 4; columnas por pregunta: raíz × 1; casos por árbol: todos |
| RF12 | hoja mínima 15; columnas por pregunta: raíz × 2; casos por árbol: 50 % |
| RF13 | hoja mínima 19; columnas por pregunta: raíz × 3; casos por árbol: todos |
| RF14 | hoja mínima 5; columnas por pregunta: raíz × 2; casos por árbol: todos |
| RF15 | hoja mínima 440; columnas por pregunta: raíz × 2; casos por árbol: 50 % |
| RF16 | hoja mínima 50; columnas por pregunta: raíz × 1; casos por árbol: 50 % |
| RF17 | hoja mínima 1; columnas por pregunta: raíz × 1; casos por árbol: 50 % |
| RF18 | hoja mínima 123; columnas por pregunta: raíz × 2; casos por árbol: 50 % |
| RF19 | hoja mínima 5; columnas por pregunta: raíz × 1; casos por árbol: 50 % |
| RF20 | hoja mínima 159; columnas por pregunta: raíz × 1; casos por árbol: 50 % |
| XGB01 | 544 árboles; tasa 0,0244; profundidad 3; peso mínimo 1,25; casos 0,819; columnas 0,407 |
| XGB02 | 1.178 árboles; tasa 0,0429; profundidad 7; peso mínimo 1,02; casos 0,773; columnas 0,783 |
| XGB03 | 997 árboles; tasa 0,206; profundidad 10; peso mínimo 3,66; casos 0,872; columnas 0,414 |
| XGB04 | 656 árboles; tasa 0,058; profundidad 8; peso mínimo 10,8; casos 0,851; columnas 0,825 |
| XGB05 | 504 árboles; tasa 0,015; profundidad 10; peso mínimo 9,8; casos 0,839; columnas 0,764 |
| XGB06 | 1.473 árboles; tasa 0,011; profundidad 8; peso mínimo 9,6; casos 0,919; columnas 0,809 |
| XGB07 | 1.369 árboles; tasa 0,0501; profundidad 5; peso mínimo 8,31; casos 0,712; columnas 0,954 |
| XGB08 | 705 árboles; tasa 0,205; profundidad 3; peso mínimo 60,7; casos 0,756; columnas 0,662 |
| XGB09 | 525 árboles; tasa 0,142; profundidad 7; peso mínimo 2,64; casos 0,714; columnas 0,764 |
| XGB10 | 1.215 árboles; tasa 0,0886; profundidad 7; peso mínimo 36,1; casos 0,64; columnas 0,948 |
| XGB11 | 503 árboles; tasa 0,0668; profundidad 3; peso mínimo 45,2; casos 0,637; columnas 0,777 |
| XGB12 | 992 árboles; tasa 0,151; profundidad 6; peso mínimo 1,59; casos 0,628; columnas 0,947 |
| XGB13 | 681 árboles; tasa 0,157; profundidad 6; peso mínimo 6,06; casos 0,941; columnas 0,575 |
| XGB14 | 938 árboles; tasa 0,0464; profundidad 4; peso mínimo 66,3; casos 0,554; columnas 0,854 |
| XGB15 | 620 árboles; tasa 0,0174; profundidad 9; peso mínimo 31,4; casos 0,969; columnas 0,532 |
| XGB16 | 622 árboles; tasa 0,0112; profundidad 7; peso mínimo 15,1; casos 0,978; columnas 0,959 |
| XGB17 | 993 árboles; tasa 0,111; profundidad 4; peso mínimo 11,5; casos 0,869; columnas 0,404 |
| XGB18 | 164 árboles; tasa 0,0253; profundidad 6; peso mínimo 33,5; casos 0,693; columnas 0,874 |
| XGB19 | 567 árboles; tasa 0,0426; profundidad 3; peso mínimo 22,1; casos 0,565; columnas 0,907 |
| XGB20 | 990 árboles; tasa 0,0188; profundidad 9; peso mínimo 4,14; casos 0,629; columnas 0,667 |
| XGB21 | 1.500 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 |
| XGB22 | 1.361 árboles; tasa 0,155; profundidad 10; peso mínimo 12; casos 0,945; columnas 0,778 |
| XGB23 | 894 árboles; tasa 0,0768; profundidad 10; peso mínimo 27,1; casos 0,736; columnas 0,759 |
| XGB24 | 966 árboles; tasa 0,105; profundidad 5; peso mínimo 22,6; casos 0,862; columnas 0,644 |
| XGB25 | 1.111 árboles; tasa 0,092; profundidad 8; peso mínimo 1,34; casos 0,935; columnas 0,576 |
| XGB26 | 154 árboles; tasa 0,0442; profundidad 9; peso mínimo 5,68; casos 0,871; columnas 0,906 |
| XGB27 | 856 árboles; tasa 0,18; profundidad 6; peso mínimo 1,88; casos 0,86; columnas 0,766 |
| XGB28 | 1.413 árboles; tasa 0,0806; profundidad 8; peso mínimo 4,88; casos 0,709; columnas 0,909 |
| XGB29 | 322 árboles; tasa 0,0566; profundidad 3; peso mínimo 8,65; casos 0,501; columnas 0,52 |
| XGB30 | 1.313 árboles; tasa 0,218; profundidad 6; peso mínimo 1,7; casos 0,966; columnas 0,497 |
| XGB31 | 482 árboles; tasa 0,0763; profundidad 5; peso mínimo 59,3; casos 0,879; columnas 0,896 |
| XGB32 | 1.104 árboles; tasa 0,0485; profundidad 5; peso mínimo 1,32; casos 0,807; columnas 0,446 |
| XGB33 | 645 árboles; tasa 0,0244; profundidad 5; peso mínimo 7,52; casos 0,932; columnas 0,832 |
| XGB34 | 1.248 árboles; tasa 0,0172; profundidad 3; peso mínimo 40,4; casos 0,9; columnas 0,627 |
| XGB35 | 431 árboles; tasa 0,142; profundidad 3; peso mínimo 1,49; casos 0,747; columnas 0,917 |
| XGB36 | 1.178 árboles; tasa 0,128; profundidad 8; peso mínimo 7,41; casos 0,905; columnas 0,523 |
| XGB37 | 127 árboles; tasa 0,126; profundidad 10; peso mínimo 20,2; casos 0,658; columnas 0,472 |
| XGB38 | 388 árboles; tasa 0,0546; profundidad 9; peso mínimo 2,8; casos 0,637; columnas 0,367 |
| XGB39 | 864 árboles; tasa 0,0462; profundidad 7; peso mínimo 82,1; casos 0,833; columnas 0,974 |
| XGB40 | 1.165 árboles; tasa 0,0114; profundidad 4; peso mínimo 1,12; casos 0,898; columnas 0,311 |
| XGB41 | 787 árboles; tasa 0,0812; profundidad 6; peso mínimo 5,57; casos 0,737; columnas 0,475 |
| XGB42 | 1.168 árboles; tasa 0,0109; profundidad 9; peso mínimo 1,03; casos 0,732; columnas 0,997 |
| XGB43 | 1.240 árboles; tasa 0,0785; profundidad 4; peso mínimo 45,7; casos 0,648; columnas 0,75 |
| XGB44 | 577 árboles; tasa 0,0111; profundidad 4; peso mínimo 98,8; casos 0,826; columnas 0,946 |
| XGB45 | 152 árboles; tasa 0,0289; profundidad 9; peso mínimo 1,09; casos 0,531; columnas 0,752 |
| XGB46 | 1.198 árboles; tasa 0,072; profundidad 5; peso mínimo 97,5; casos 0,539; columnas 0,956 |
| XGB47 | 855 árboles; tasa 0,0588; profundidad 4; peso mínimo 20,6; casos 0,591; columnas 0,577 |
| XGB48 | 1.000 árboles; tasa 0,208; profundidad 4; peso mínimo 2,26; casos 0,582; columnas 0,666 |
| XGB49 | 198 árboles; tasa 0,123; profundidad 8; peso mínimo 5,57; casos 0,972; columnas 0,96 |
| XGB50 | 1.291 árboles; tasa 0,0753; profundidad 6; peso mínimo 41; casos 0,663; columnas 0,604 |

## 4. Resultados por variable

AUPRC: la precisión promedio de las predicciones fuera de pliegue juntas (D63), la que decide (D70). Al lado, el promedio de la AUPRC de las cinco vueltas y su error estándar (la desviación típica de las cinco dividida por la raíz de 5), que fija el límite (D71). Pendiente: la de calibración, con la regla de los 0 de D67. Un LASSO sin ninguna candidata con peso predice en cada vuelta una sola probabilidad, la tasa de reingreso de las otras cuatro: su pendiente no tiene sentido (suele salir negativa, porque una vuelta con más reingresos deja menos en las otras) y, si el cálculo no llega a la solución, queda «—».

### REING_7D

**XGBoost** (50 de 50 combinaciones). En la 3.2: AUPRC 0,0678 y pendiente 0,96.

| Código | Árboles | Tasa | Profundidad | Peso mínimo | Casos | Columnas | AUPRC | Promedio de las vueltas | Error estándar | AUROC | Pendiente | Casos en 0 | Minutos |  |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| XGB20 | 990 | 0,0188 | 9 | 4,14 | 0,629 | 0,667 | 0,0748 | 0,0749 | 0,0002 | 0,738 | 1,04 | 0 | 3,1 | mejor, **elegida** |
| XGB42 | 1.168 | 0,0109 | 9 | 1,03 | 0,732 | 0,997 | 0,0742 | 0,0743 | 0,0002 | 0,736 | 1,05 | 0 | 3,7 |  |
| XGB06 | 1.473 | 0,011 | 8 | 9,6 | 0,919 | 0,809 | 0,0739 | 0,0740 | 0,0001 | 0,736 | 1,06 | 0 | 3,6 |  |
| XGB21 | 1.500 | 0,0288 | 10 | 2,32 | 0,838 | 0,481 | 0,0739 | 0,0739 | 0,0003 | 0,739 | 0,98 | 0 | 4,3 |  |
| XGB04 | 656 | 0,058 | 8 | 10,8 | 0,851 | 0,825 | 0,0738 | 0,0739 | 0,0001 | 0,738 | 0,99 | 0 | 1,7 |  |
| XGB05 | 504 | 0,015 | 10 | 9,8 | 0,839 | 0,764 | 0,0737 | 0,0738 | 0,0002 | 0,734 | 1,08 | 0 | 1,8 |  |
| XGB02 | 1.178 | 0,0429 | 7 | 1,02 | 0,773 | 0,783 | 0,0736 | 0,0737 | 0,0002 | 0,738 | 0,99 | 0 | 2,8 |  |
| XGB38 | 388 | 0,0546 | 9 | 2,8 | 0,637 | 0,367 | 0,0735 | 0,0736 | 0,0003 | 0,737 | 1,03 | 0 | 1,4 |  |
| XGB07 | 1.369 | 0,0501 | 5 | 8,31 | 0,712 | 0,954 | 0,0733 | 0,0734 | 0,0001 | 0,737 | 1,00 | 0 | 3,0 |  |
| XGB50 | 1.291 | 0,0753 | 6 | 41 | 0,663 | 0,604 | 0,0731 | 0,0732 | 0,0002 | 0,738 | 0,98 | 0 | 3,1 |  |
| XGB41 | 787 | 0,0812 | 6 | 5,57 | 0,737 | 0,475 | 0,0731 | 0,0732 | 0,0004 | 0,737 | 1,00 | 0 | 1,9 |  |
| XGB24 | 966 | 0,105 | 5 | 22,6 | 0,862 | 0,644 | 0,0730 | 0,0731 | 0,0002 | 0,737 | 0,99 | 0 | 2,0 |  |
| XGB15 | 620 | 0,0174 | 9 | 31,4 | 0,969 | 0,532 | 0,0730 | 0,0731 | 0,0003 | 0,733 | 1,08 | 0 | 1,8 |  |
| XGB32 | 1.104 | 0,0485 | 5 | 1,32 | 0,807 | 0,446 | 0,0730 | 0,0730 | 0,0002 | 0,736 | 1,03 | 0 | 2,3 |  |
| XGB39 | 864 | 0,0462 | 7 | 82,1 | 0,833 | 0,974 | 0,0729 | 0,0730 | 0,0002 | 0,737 | 1,01 | 0 | 2,1 |  |
| XGB17 | 993 | 0,111 | 4 | 11,5 | 0,869 | 0,404 | 0,0726 | 0,0727 | 0,0002 | 0,736 | 1,01 | 0 | 1,8 |  |
| XGB43 | 1.240 | 0,0785 | 4 | 45,7 | 0,648 | 0,75 | 0,0724 | 0,0725 | 0,0003 | 0,736 | 1,01 | 0 | 2,8 |  |
| XGB26 | 154 | 0,0442 | 9 | 5,68 | 0,871 | 0,906 | 0,0724 | 0,0725 | 0,0002 | 0,731 | 1,08 | 0 | 0,7 |  |
| XGB37 | 127 | 0,126 | 10 | 20,2 | 0,658 | 0,472 | 0,0722 | 0,0723 | 0,0002 | 0,735 | 1,01 | 0 | 0,7 |  |
| XGB49 | 198 | 0,123 | 8 | 5,57 | 0,972 | 0,96 | 0,0719 | 0,0720 | 0,0001 | 0,735 | 0,99 | 0 | 0,7 |  |
| XGB47 | 855 | 0,0588 | 4 | 20,6 | 0,591 | 0,577 | 0,0718 | 0,0719 | 0,0004 | 0,733 | 1,04 | 0 | 2,1 |  |
| XGB23 | 894 | 0,0768 | 10 | 27,1 | 0,736 | 0,759 | 0,0718 | 0,0719 | 0,0002 | 0,736 | 0,92 | 0 | 2,7 |  |
| XGB10 | 1.215 | 0,0886 | 7 | 36,1 | 0,64 | 0,948 | 0,0717 | 0,0718 | 0,0002 | 0,736 | 0,93 | 0 | 3,1 |  |
| XGB46 | 1.198 | 0,072 | 5 | 97,5 | 0,539 | 0,956 | 0,0717 | 0,0718 | 0,0003 | 0,736 | 1,00 | 0 | 3,0 |  |
| XGB45 | 152 | 0,0289 | 9 | 1,09 | 0,531 | 0,752 | 0,0715 | 0,0716 | 0,0003 | 0,728 | 1,13 | 0 | 0,8 |  |
| XGB31 | 482 | 0,0763 | 5 | 59,3 | 0,879 | 0,896 | 0,0714 | 0,0716 | 0,0003 | 0,733 | 1,04 | 0 | 1,1 |  |
| XGB08 | 705 | 0,205 | 3 | 60,7 | 0,756 | 0,662 | 0,0709 | 0,0710 | 0,0003 | 0,734 | 1,00 | 0 | 1,4 |  |
| XGB13 | 681 | 0,157 | 6 | 6,06 | 0,941 | 0,575 | 0,0707 | 0,0708 | 0,0002 | 0,735 | 0,94 | 0 | 1,5 |  |
| XGB16 | 622 | 0,0112 | 7 | 15,1 | 0,978 | 0,959 | 0,0705 | 0,0707 | 0,0002 | 0,727 | 1,11 | 0 | 1,7 |  |
| XGB14 | 938 | 0,0464 | 4 | 66,3 | 0,554 | 0,854 | 0,0703 | 0,0704 | 0,0003 | 0,732 | 1,04 | 0 | 2,3 |  |
| XGB25 | 1.111 | 0,092 | 8 | 1,34 | 0,935 | 0,576 | 0,0700 | 0,0700 | 0,0005 | 0,733 | 0,91 | 0 | 2,7 |  |
| XGB33 | 645 | 0,0244 | 5 | 7,52 | 0,932 | 0,832 | 0,0698 | 0,0700 | 0,0004 | 0,727 | 1,09 | 0 | 1,4 |  |
| XGB35 | 431 | 0,142 | 3 | 1,49 | 0,747 | 0,917 | 0,0695 | 0,0696 | 0,0003 | 0,730 | 1,04 | 0 | 1,0 |  |
| XGB09 | 525 | 0,142 | 7 | 2,64 | 0,714 | 0,764 | 0,0689 | 0,0690 | 0,0004 | 0,733 | 0,91 | 0 | 1,5 |  |
| XGB48 | 1.000 | 0,208 | 4 | 2,26 | 0,582 | 0,666 | 0,0683 | 0,0684 | 0,0001 | 0,732 | 0,92 | 0 | 2,4 |  |
| XGB28 | 1.413 | 0,0806 | 8 | 4,88 | 0,709 | 0,909 | 0,0681 | 0,0681 | 0,0003 | 0,731 | 0,87 | 0 | 3,7 |  |
| XGB36 | 1.178 | 0,128 | 8 | 7,41 | 0,905 | 0,523 | 0,0676 | 0,0677 | 0,0003 | 0,729 | 0,85 | 0 | 2,8 |  |
| XGB11 | 503 | 0,0668 | 3 | 45,2 | 0,637 | 0,777 | 0,0676 | 0,0677 | 0,0004 | 0,725 | 1,07 | 0 | 1,2 |  |
| XGB27 | 856 | 0,18 | 6 | 1,88 | 0,86 | 0,766 | 0,0671 | 0,0672 | 0,0003 | 0,730 | 0,87 | 0 | 1,8 |  |
| XGB18 | 164 | 0,0253 | 6 | 33,5 | 0,693 | 0,874 | 0,0668 | 0,0670 | 0,0004 | 0,719 | 1,16 | 0 | 0,6 |  |
| XGB19 | 567 | 0,0426 | 3 | 22,1 | 0,565 | 0,907 | 0,0666 | 0,0668 | 0,0005 | 0,722 | 1,08 | 0 | 1,4 |  |
| XGB40 | 1.165 | 0,0114 | 4 | 1,12 | 0,898 | 0,311 | 0,0665 | 0,0667 | 0,0004 | 0,720 | 1,13 | 0 | 2,2 |  |
| XGB12 | 992 | 0,151 | 6 | 1,59 | 0,628 | 0,947 | 0,0665 | 0,0667 | 0,0004 | 0,728 | 0,85 | 0 | 2,5 |  |
| XGB34 | 1.248 | 0,0172 | 3 | 40,4 | 0,9 | 0,627 | 0,0655 | 0,0656 | 0,0004 | 0,719 | 1,10 | 0 | 2,1 |  |
| XGB29 | 322 | 0,0566 | 3 | 8,65 | 0,501 | 0,52 | 0,0654 | 0,0655 | 0,0004 | 0,719 | 1,10 | 0 | 0,9 |  |
| XGB30 | 1.313 | 0,218 | 6 | 1,7 | 0,966 | 0,497 | 0,0643 | 0,0644 | 0,0006 | 0,723 | 0,81 | 0 | 2,6 |  |
| XGB01 | 544 | 0,0244 | 3 | 1,25 | 0,819 | 0,407 | 0,0640 | 0,0641 | 0,0004 | 0,714 | 1,13 | 0 | 1,1 |  |
| XGB44 | 577 | 0,0111 | 4 | 98,8 | 0,826 | 0,946 | 0,0628 | 0,0629 | 0,0004 | 0,714 | 1,15 | 0 | 1,3 |  |
| XGB22 | 1.361 | 0,155 | 10 | 12 | 0,945 | 0,778 | 0,0602 | 0,0602 | 0,0003 | 0,709 | 0,70 | 0 | 3,6 |  |
| XGB03 | 997 | 0,206 | 10 | 3,66 | 0,872 | 0,414 | 0,0559 | 0,0560 | 0,0005 | 0,697 | 0,63 | 0 | 2,8 |  |

La mejor es XGB20; su error estándar, 0,0002, y el límite, 0,0746. Quedan dentro 1 de 50; se elige la de pendiente más cercana a 1: **XGB20**.

**Random Forest** (20 de 20 combinaciones). En la 3.2: AUPRC 0,0639 y pendiente 0,63.

| Código | Hoja mínima | Columnas por pregunta | Casos por árbol | AUPRC | Promedio de las vueltas | Error estándar | AUROC | Pendiente | Casos en 0 | Minutos |  |
|---|---|---|---|---|---|---|---|---|---|---|---|
| RF13 | 19 | raíz × 3 | todos | 0,0717 | 0,0718 | 0,0003 | 0,729 | 0,97 | 3.278 | 66,5 | mejor |
| RF12 | 15 | raíz × 2 | 0,5 | 0,0714 | 0,0715 | 0,0004 | 0,729 | 1,02 | 423 | 28,0 | **elegida** |
| RF04 | 12 | raíz × 3 | todos | 0,0712 | 0,0713 | 0,0004 | 0,725 | 0,91 | 11.807 | 77,4 |  |
| RF08 | 44 | raíz × 2 | todos | 0,0710 | 0,0711 | 0,0004 | 0,732 | 1,09 | 10 | 31,1 |  |
| RF01 | 30 | raíz × 2 | 0,5 | 0,0704 | 0,0706 | 0,0004 | 0,731 | 1,09 | 19 | 23,9 |  |
| RF19 | 5 | raíz × 1 | 0,5 | 0,0702 | 0,0703 | 0,0003 | 0,725 | 1,00 | 37 | 24,7 |  |
| RF11 | 4 | raíz × 1 | todos | 0,0701 | 0,0702 | 0,0004 | 0,722 | 0,94 | 100 | 39,4 |  |
| RF05 | 23 | raíz × 1 | 0,5 | 0,0696 | 0,0698 | 0,0004 | 0,730 | 1,16 | 0 | 15,8 |  |
| RF14 | 5 | raíz × 2 | todos | 0,0692 | 0,0693 | 0,0003 | 0,719 | 0,82 | 14.888 | 65,7 |  |
| RF10 | 3 | raíz × 1 | todos | 0,0688 | 0,0689 | 0,0004 | 0,719 | 0,89 | 320 | 40,9 |  |
| RF16 | 50 | raíz × 1 | 0,5 | 0,0681 | 0,0682 | 0,0005 | 0,729 | 1,21 | 0 | 9,6 |  |
| RF18 | 123 | raíz × 2 | 0,5 | 0,0674 | 0,0675 | 0,0005 | 0,729 | 1,17 | 0 | 17,5 |  |
| RF09 | 174 | raíz × 3 | 0,5 | 0,0672 | 0,0674 | 0,0005 | 0,729 | 1,15 | 0 | 21,5 |  |
| RF03 | 320 | raíz × 3 | todos | 0,0664 | 0,0666 | 0,0005 | 0,729 | 1,15 | 0 | 25,7 |  |
| RF17 | 1 | raíz × 1 | 0,5 | 0,0655 | 0,0656 | 0,0005 | 0,708 | 0,69 | 208.802 | 24,9 |  |
| RF02 | 153 | raíz × 1 | 0,5 | 0,0652 | 0,0654 | 0,0005 | 0,725 | 1,27 | 0 | 6,0 |  |
| RF20 | 159 | raíz × 1 | 0,5 | 0,0649 | 0,0651 | 0,0005 | 0,724 | 1,27 | 0 | 7,3 |  |
| RF15 | 440 | raíz × 2 | 0,5 | 0,0629 | 0,0631 | 0,0006 | 0,723 | 1,22 | 0 | 7,0 |  |
| RF07 | 476 | raíz × 2 | 0,5 | 0,0627 | 0,0630 | 0,0005 | 0,722 | 1,23 | 0 | 8,5 |  |
| RF06 | 332 | raíz × 1 | 0,5 | 0,0627 | 0,0629 | 0,0005 | 0,720 | 1,31 | 0 | 5,9 |  |

La mejor es RF13; su error estándar, 0,0003, y el límite, 0,0713. Quedan dentro 2 de 20; se elige la de pendiente más cercana a 1: **RF12**.

**LASSO** (19 de 19 combinaciones). En la 3.2: AUPRC 0,0582 y pendiente 0,98.

| Código | C | AUPRC | Promedio de las vueltas | Error estándar | AUROC | Pendiente | Candidatas con peso | Pasadas (máximo) | Minutos |  |
|---|---|---|---|---|---|---|---|---|---|---|
| LR01 | 0,000001 | 0,0206 | 0,0207 | 0,0000 | 0,499 | — | 0 a 0 | 7 | 0,4 |  |
| LR02 | 0,00000215 | 0,0206 | 0,0207 | 0,0000 | 0,499 | — | 0 a 0 | 8 | 0,4 |  |
| LR03 | 0,00000464 | 0,0206 | 0,0207 | 0,0000 | 0,499 | — | 0 a 0 | 7 | 0,4 |  |
| LR04 | 0,00001 | 0,0206 | 0,0207 | 0,0000 | 0,499 | — | 0 a 0 | 9 | 0,5 |  |
| LR05 | 0,0000215 | 0,0206 | 0,0207 | 0,0000 | 0,499 | — | 0 a 0 | 12 | 0,6 |  |
| LR06 | 0,0000464 | 0,0361 | 0,0329 | 0,0004 | 0,579 | 3,91 | 1 a 1 | 19 | 0,7 |  |
| LR07 | 0,0001 | 0,0477 | 0,0476 | 0,0004 | 0,656 | 1,60 | 7 a 7 | 32 | 1,4 |  |
| LR08 | 0,000215 | 0,0516 | 0,0517 | 0,0004 | 0,680 | 1,29 | 21 a 23 | 31 | 2,7 |  |
| LR09 | 0,000464 | 0,0544 | 0,0545 | 0,0003 | 0,694 | 1,16 | 48 a 55 | 27 | 4,7 |  |
| LR10 | 0,001 | 0,0567 | 0,0568 | 0,0002 | 0,705 | 1,10 | 81 a 88 | 21 | 12,6 |  |
| LR11 | 0,00215 | 0,0579 | 0,0580 | 0,0001 | 0,710 | 1,06 | 100 a 108 | 26 | 34,8 |  |
| LR12 | 0,00464 | 0,0583 | 0,0584 | 0,0001 | 0,712 | 1,03 | 115 a 120 | 37 | 79,3 | **elegida** |
| LR13 | 0,01 | 0,0583 | 0,0584 | 0,0001 | 0,713 | 1,01 | 128 a 130 | 36 | 210,1 | mejor |
| LR14 | 0,0215 | 0,0583 | 0,0584 | 0,0001 | 0,713 | 0,99 | 132 a 140 | 77 | 484,5 | dentro del límite |
| LR15 | 0,0464 | 0,0583 | 0,0583 | 0,0001 | 0,713 | 0,99 | 136 a 144 | 50 | 424,1 | dentro del límite |
| LR16 | 0,1 | 0,0582 | 0,0583 | 0,0001 | 0,713 | 0,98 | 138 a 145 | 56 | 232,0 |  |
| LR17 | 0,215 | 0,0582 | 0,0583 | 0,0001 | 0,713 | 0,98 | 138 a 146 | 48 | 233,8 |  |
| LR18 | 0,464 | 0,0582 | 0,0583 | 0,0001 | 0,713 | 0,98 | 138 a 147 | 29 | 159,2 |  |
| LR19 | 1 | 0,0582 | 0,0583 | 0,0001 | 0,713 | 0,98 | 138 a 147 | 21 | 66,0 |  |

La mejor es LR13; su error estándar, 0,0001, y el límite, 0,0583. Quedan dentro 4 de 19; se elige el C más chico: **LR12**.

### REING_7D_CDM

**XGBoost** (50 de 50 combinaciones). En la 3.2: AUPRC 0,0596 y pendiente 0,95.

| Código | Árboles | Tasa | Profundidad | Peso mínimo | Casos | Columnas | AUPRC | Promedio de las vueltas | Error estándar | AUROC | Pendiente | Casos en 0 | Minutos |  |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| XGB20 | 990 | 0,0188 | 9 | 4,14 | 0,629 | 0,667 | 0,0683 | 0,0684 | 0,0005 | 0,776 | 1,04 | 0 | 2,8 | mejor, **elegida** |
| XGB42 | 1.168 | 0,0109 | 9 | 1,03 | 0,732 | 0,997 | 0,0676 | 0,0678 | 0,0004 | 0,774 | 1,06 | 0 | 7,0 |  |
| XGB06 | 1.473 | 0,011 | 8 | 9,6 | 0,919 | 0,809 | 0,0673 | 0,0676 | 0,0006 | 0,773 | 1,06 | 0 | 3,1 |  |
| XGB05 | 504 | 0,015 | 10 | 9,8 | 0,839 | 0,764 | 0,0672 | 0,0674 | 0,0005 | 0,772 | 1,09 | 0 | 1,5 |  |
| XGB04 | 656 | 0,058 | 8 | 10,8 | 0,851 | 0,825 | 0,0672 | 0,0673 | 0,0005 | 0,776 | 0,99 | 0 | 1,5 |  |
| XGB02 | 1.178 | 0,0429 | 7 | 1,02 | 0,773 | 0,783 | 0,0669 | 0,0670 | 0,0005 | 0,776 | 0,99 | 0 | 2,5 |  |
| XGB38 | 388 | 0,0546 | 9 | 2,8 | 0,637 | 0,367 | 0,0668 | 0,0670 | 0,0005 | 0,774 | 1,03 | 0 | 1,1 |  |
| XGB07 | 1.369 | 0,0501 | 5 | 8,31 | 0,712 | 0,954 | 0,0668 | 0,0671 | 0,0008 | 0,775 | 1,01 | 0 | 2,5 |  |
| XGB21 | 1.500 | 0,0288 | 10 | 2,32 | 0,838 | 0,481 | 0,0668 | 0,0669 | 0,0005 | 0,776 | 0,97 | 0 | 4,0 |  |
| XGB41 | 787 | 0,0812 | 6 | 5,57 | 0,737 | 0,475 | 0,0667 | 0,0669 | 0,0006 | 0,776 | 1,00 | 0 | 4,8 |  |
| XGB32 | 1.104 | 0,0485 | 5 | 1,32 | 0,807 | 0,446 | 0,0667 | 0,0668 | 0,0006 | 0,774 | 1,04 | 0 | 4,9 |  |
| XGB24 | 966 | 0,105 | 5 | 22,6 | 0,862 | 0,644 | 0,0664 | 0,0666 | 0,0006 | 0,775 | 0,99 | 0 | 2,9 |  |
| XGB26 | 154 | 0,0442 | 9 | 5,68 | 0,871 | 0,906 | 0,0662 | 0,0664 | 0,0006 | 0,768 | 1,10 | 0 | 0,8 |  |
| XGB17 | 993 | 0,111 | 4 | 11,5 | 0,869 | 0,404 | 0,0661 | 0,0663 | 0,0006 | 0,774 | 1,01 | 0 | 1,6 |  |
| XGB15 | 620 | 0,0174 | 9 | 31,4 | 0,969 | 0,532 | 0,0653 | 0,0655 | 0,0008 | 0,770 | 1,09 | 0 | 1,5 |  |
| XGB50 | 1.291 | 0,0753 | 6 | 41 | 0,663 | 0,604 | 0,0651 | 0,0652 | 0,0007 | 0,774 | 0,98 | 0 | 3,1 |  |
| XGB23 | 894 | 0,0768 | 10 | 27,1 | 0,736 | 0,759 | 0,0650 | 0,0651 | 0,0006 | 0,773 | 0,92 | 0 | 2,6 |  |
| XGB49 | 198 | 0,123 | 8 | 5,57 | 0,972 | 0,96 | 0,0649 | 0,0651 | 0,0005 | 0,773 | 1,00 | 0 | 0,9 |  |
| XGB37 | 127 | 0,126 | 10 | 20,2 | 0,658 | 0,472 | 0,0648 | 0,0650 | 0,0008 | 0,772 | 1,02 | 0 | 0,5 |  |
| XGB45 | 152 | 0,0289 | 9 | 1,09 | 0,531 | 0,752 | 0,0645 | 0,0647 | 0,0003 | 0,765 | 1,13 | 0 | 0,6 |  |
| XGB43 | 1.240 | 0,0785 | 4 | 45,7 | 0,648 | 0,75 | 0,0644 | 0,0646 | 0,0008 | 0,773 | 1,01 | 0 | 4,7 |  |
| XGB39 | 864 | 0,0462 | 7 | 82,1 | 0,833 | 0,974 | 0,0643 | 0,0645 | 0,0009 | 0,773 | 1,01 | 0 | 3,9 |  |
| XGB10 | 1.215 | 0,0886 | 7 | 36,1 | 0,64 | 0,948 | 0,0641 | 0,0643 | 0,0007 | 0,772 | 0,93 | 0 | 2,6 |  |
| XGB47 | 855 | 0,0588 | 4 | 20,6 | 0,591 | 0,577 | 0,0641 | 0,0644 | 0,0009 | 0,771 | 1,04 | 0 | 3,6 |  |
| XGB13 | 681 | 0,157 | 6 | 6,06 | 0,941 | 0,575 | 0,0639 | 0,0641 | 0,0004 | 0,773 | 0,94 | 0 | 1,3 |  |
| XGB33 | 645 | 0,0244 | 5 | 7,52 | 0,932 | 0,832 | 0,0633 | 0,0635 | 0,0008 | 0,764 | 1,11 | 0 | 1,7 |  |
| XGB31 | 482 | 0,0763 | 5 | 59,3 | 0,879 | 0,896 | 0,0629 | 0,0632 | 0,0009 | 0,771 | 1,04 | 0 | 1,6 |  |
| XGB16 | 622 | 0,0112 | 7 | 15,1 | 0,978 | 0,959 | 0,0628 | 0,0630 | 0,0007 | 0,762 | 1,13 | 0 | 1,4 |  |
| XGB08 | 705 | 0,205 | 3 | 60,7 | 0,756 | 0,662 | 0,0623 | 0,0625 | 0,0007 | 0,770 | 1,00 | 0 | 1,2 |  |
| XGB46 | 1.198 | 0,072 | 5 | 97,5 | 0,539 | 0,956 | 0,0623 | 0,0625 | 0,0007 | 0,771 | 1,00 | 0 | 2,5 |  |
| XGB35 | 431 | 0,142 | 3 | 1,49 | 0,747 | 0,917 | 0,0622 | 0,0625 | 0,0008 | 0,767 | 1,04 | 0 | 1,4 |  |
| XGB09 | 525 | 0,142 | 7 | 2,64 | 0,714 | 0,764 | 0,0618 | 0,0620 | 0,0011 | 0,770 | 0,90 | 0 | 1,4 |  |
| XGB25 | 1.111 | 0,092 | 8 | 1,34 | 0,935 | 0,576 | 0,0616 | 0,0618 | 0,0004 | 0,769 | 0,89 | 0 | 2,8 |  |
| XGB48 | 1.000 | 0,208 | 4 | 2,26 | 0,582 | 0,666 | 0,0616 | 0,0617 | 0,0007 | 0,769 | 0,91 | 0 | 4,0 |  |
| XGB28 | 1.413 | 0,0806 | 8 | 4,88 | 0,709 | 0,909 | 0,0607 | 0,0609 | 0,0006 | 0,766 | 0,85 | 0 | 3,3 |  |
| XGB14 | 938 | 0,0464 | 4 | 66,3 | 0,554 | 0,854 | 0,0604 | 0,0606 | 0,0010 | 0,768 | 1,04 | 0 | 1,9 |  |
| XGB36 | 1.178 | 0,128 | 8 | 7,41 | 0,905 | 0,523 | 0,0596 | 0,0597 | 0,0006 | 0,764 | 0,84 | 0 | 2,4 |  |
| XGB27 | 856 | 0,18 | 6 | 1,88 | 0,86 | 0,766 | 0,0595 | 0,0596 | 0,0005 | 0,766 | 0,85 | 0 | 3,3 |  |
| XGB40 | 1.165 | 0,0114 | 4 | 1,12 | 0,898 | 0,311 | 0,0594 | 0,0596 | 0,0009 | 0,755 | 1,15 | 0 | 2,2 |  |
| XGB19 | 567 | 0,0426 | 3 | 22,1 | 0,565 | 0,907 | 0,0589 | 0,0591 | 0,0010 | 0,758 | 1,10 | 0 | 1,3 |  |
| XGB12 | 992 | 0,151 | 6 | 1,59 | 0,628 | 0,947 | 0,0588 | 0,0589 | 0,0007 | 0,763 | 0,83 | 0 | 2,1 |  |
| XGB11 | 503 | 0,0668 | 3 | 45,2 | 0,637 | 0,777 | 0,0585 | 0,0587 | 0,0009 | 0,761 | 1,07 | 0 | 1,0 |  |
| XGB18 | 164 | 0,0253 | 6 | 33,5 | 0,693 | 0,874 | 0,0578 | 0,0581 | 0,0010 | 0,752 | 1,17 | 0 | 0,6 |  |
| XGB29 | 322 | 0,0566 | 3 | 8,65 | 0,501 | 0,52 | 0,0576 | 0,0579 | 0,0008 | 0,753 | 1,12 | 0 | 0,8 |  |
| XGB34 | 1.248 | 0,0172 | 3 | 40,4 | 0,9 | 0,627 | 0,0573 | 0,0575 | 0,0009 | 0,755 | 1,12 | 0 | 2,0 |  |
| XGB30 | 1.313 | 0,218 | 6 | 1,7 | 0,966 | 0,497 | 0,0562 | 0,0563 | 0,0008 | 0,758 | 0,79 | 0 | 2,8 |  |
| XGB01 | 544 | 0,0244 | 3 | 1,25 | 0,819 | 0,407 | 0,0560 | 0,0563 | 0,0009 | 0,747 | 1,16 | 0 | 1,0 |  |
| XGB22 | 1.361 | 0,155 | 10 | 12 | 0,945 | 0,778 | 0,0523 | 0,0525 | 0,0005 | 0,746 | 0,69 | 0 | 3,2 |  |
| XGB44 | 577 | 0,0111 | 4 | 98,8 | 0,826 | 0,946 | 0,0522 | 0,0525 | 0,0009 | 0,744 | 1,17 | 0 | 1,1 |  |
| XGB03 | 997 | 0,206 | 10 | 3,66 | 0,872 | 0,414 | 0,0481 | 0,0484 | 0,0004 | 0,735 | 0,61 | 0 | 2,4 |  |

La mejor es XGB20; su error estándar, 0,0005, y el límite, 0,0677. Quedan dentro 1 de 50; se elige la de pendiente más cercana a 1: **XGB20**.

**Random Forest** (20 de 20 combinaciones). En la 3.2: AUPRC 0,0571 y pendiente 0,63.

| Código | Hoja mínima | Columnas por pregunta | Casos por árbol | AUPRC | Promedio de las vueltas | Error estándar | AUROC | Pendiente | Casos en 0 | Minutos |  |
|---|---|---|---|---|---|---|---|---|---|---|---|
| RF13 | 19 | raíz × 3 | todos | 0,0650 | 0,0652 | 0,0004 | 0,759 | 0,97 | 48.451 | 28,8 | mejor, **elegida** |
| RF04 | 12 | raíz × 3 | todos | 0,0649 | 0,0652 | 0,0005 | 0,754 | 0,90 | 93.705 | 31,2 | dentro del límite |
| RF12 | 15 | raíz × 2 | 0,5 | 0,0638 | 0,0641 | 0,0008 | 0,759 | 1,03 | 15.070 | 19,6 |  |
| RF08 | 44 | raíz × 2 | todos | 0,0635 | 0,0638 | 0,0008 | 0,765 | 1,11 | 1.128 | 23,7 |  |
| RF19 | 5 | raíz × 1 | 0,5 | 0,0633 | 0,0635 | 0,0009 | 0,751 | 1,02 | 2.366 | 14,1 |  |
| RF11 | 4 | raíz × 1 | todos | 0,0633 | 0,0635 | 0,0009 | 0,750 | 0,96 | 3.899 | 20,8 |  |
| RF14 | 5 | raíz × 2 | todos | 0,0631 | 0,0633 | 0,0006 | 0,746 | 0,81 | 107.768 | 34,0 |  |
| RF01 | 30 | raíz × 2 | 0,5 | 0,0627 | 0,0630 | 0,0008 | 0,762 | 1,10 | 2.356 | 15,5 |  |
| RF10 | 3 | raíz × 1 | todos | 0,0625 | 0,0627 | 0,0008 | 0,746 | 0,90 | 8.528 | 23,1 |  |
| RF05 | 23 | raíz × 1 | 0,5 | 0,0613 | 0,0615 | 0,0008 | 0,761 | 1,19 | 1 | 9,9 |  |
| RF16 | 50 | raíz × 1 | 0,5 | 0,0594 | 0,0597 | 0,0008 | 0,760 | 1,24 | 0 | 8,6 |  |
| RF17 | 1 | raíz × 1 | 0,5 | 0,0588 | 0,0591 | 0,0006 | 0,731 | 0,67 | 405.681 | 14,2 |  |
| RF18 | 123 | raíz × 2 | 0,5 | 0,0585 | 0,0590 | 0,0008 | 0,762 | 1,19 | 1 | 11,8 |  |
| RF09 | 174 | raíz × 3 | 0,5 | 0,0581 | 0,0586 | 0,0009 | 0,763 | 1,16 | 1 | 12,9 |  |
| RF03 | 320 | raíz × 3 | todos | 0,0578 | 0,0582 | 0,0011 | 0,763 | 1,17 | 0 | 18,7 |  |
| RF02 | 153 | raíz × 1 | 0,5 | 0,0558 | 0,0561 | 0,0008 | 0,755 | 1,30 | 0 | 5,1 |  |
| RF20 | 159 | raíz × 1 | 0,5 | 0,0550 | 0,0554 | 0,0010 | 0,755 | 1,30 | 0 | 4,5 |  |
| RF15 | 440 | raíz × 2 | 0,5 | 0,0535 | 0,0537 | 0,0005 | 0,755 | 1,25 | 0 | 6,1 |  |
| RF07 | 476 | raíz × 2 | 0,5 | 0,0528 | 0,0532 | 0,0009 | 0,754 | 1,25 | 0 | 6,4 |  |
| RF06 | 332 | raíz × 1 | 0,5 | 0,0522 | 0,0524 | 0,0008 | 0,750 | 1,34 | 0 | 3,7 |  |

La mejor es RF13; su error estándar, 0,0004, y el límite, 0,0645. Quedan dentro 2 de 20; se elige la de pendiente más cercana a 1: **RF13**.

**LASSO** (19 de 19 combinaciones). En la 3.2: AUPRC 0,0486 y pendiente 0,98.

| Código | C | AUPRC | Promedio de las vueltas | Error estándar | AUROC | Pendiente | Candidatas con peso | Pasadas (máximo) | Minutos |  |
|---|---|---|---|---|---|---|---|---|---|---|
| LR01 | 0,000001 | 0,0126 | 0,0127 | 0,0000 | 0,499 | — | 0 a 0 | 8 | 0,4 |  |
| LR02 | 0,00000215 | 0,0126 | 0,0127 | 0,0000 | 0,499 | — | 0 a 0 | 9 | 0,4 |  |
| LR03 | 0,00000464 | 0,0126 | 0,0127 | 0,0000 | 0,499 | — | 0 a 0 | 8 | 0,4 |  |
| LR04 | 0,00001 | 0,0126 | 0,0127 | 0,0000 | 0,499 | — | 0 a 0 | 9 | 0,4 |  |
| LR05 | 0,0000215 | 0,0126 | 0,0127 | 0,0000 | 0,499 | −4,07 | 0 a 0 | 12 | 0,5 |  |
| LR06 | 0,0000464 | 0,0126 | 0,0127 | 0,0000 | 0,499 | — | 0 a 0 | 10 | 0,6 |  |
| LR07 | 0,0001 | 0,0346 | 0,0330 | 0,0004 | 0,670 | 2,98 | 4 a 4 | 24 | 1,0 |  |
| LR08 | 0,000215 | 0,0380 | 0,0369 | 0,0005 | 0,691 | 1,44 | 6 a 10 | 35 | 1,4 |  |
| LR09 | 0,000464 | 0,0422 | 0,0421 | 0,0006 | 0,705 | 1,20 | 29 a 32 | 27 | 2,7 |  |
| LR10 | 0,001 | 0,0458 | 0,0459 | 0,0008 | 0,725 | 1,13 | 52 a 58 | 27 | 6,1 |  |
| LR11 | 0,00215 | 0,0476 | 0,0479 | 0,0008 | 0,735 | 1,08 | 67 a 75 | 26 | 22,1 |  |
| LR12 | 0,00464 | 0,0485 | 0,0487 | 0,0008 | 0,739 | 1,04 | 73 a 81 | 30 | 52,0 | **elegida** |
| LR13 | 0,01 | 0,0487 | 0,0488 | 0,0008 | 0,740 | 1,01 | 76 a 84 | 30 | 91,5 | mejor |
| LR14 | 0,0215 | 0,0487 | 0,0488 | 0,0007 | 0,740 | 1,00 | 79 a 85 | 49 | 176,0 | dentro del límite |
| LR15 | 0,0464 | 0,0486 | 0,0488 | 0,0007 | 0,740 | 0,99 | 82 a 89 | 55 | 369,7 | dentro del límite |
| LR16 | 0,1 | 0,0486 | 0,0488 | 0,0007 | 0,740 | 0,98 | 83 a 89 | 94 | 255,6 | dentro del límite |
| LR17 | 0,215 | 0,0486 | 0,0488 | 0,0007 | 0,740 | 0,98 | 83 a 89 | 43 | 130,8 | dentro del límite |
| LR18 | 0,464 | 0,0486 | 0,0487 | 0,0007 | 0,740 | 0,98 | 83 a 89 | 42 | 95,8 | dentro del límite |
| LR19 | 1 | 0,0486 | 0,0487 | 0,0007 | 0,740 | 0,98 | 83 a 89 | 34 | 53,2 | dentro del límite |

La mejor es LR13; su error estándar, 0,0008, y el límite, 0,0479. Quedan dentro 8 de 19; se elige el C más chico: **LR12**.

### REING_30D

**XGBoost** (50 de 50 combinaciones). En la 3.2: AUPRC 0,1812 y pendiente 1,00.

| Código | Árboles | Tasa | Profundidad | Peso mínimo | Casos | Columnas | AUPRC | Promedio de las vueltas | Error estándar | AUROC | Pendiente | Casos en 0 | Minutos |  |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| XGB21 | 1.500 | 0,0288 | 10 | 2,32 | 0,838 | 0,481 | 0,1910 | 0,1911 | 0,0004 | 0,766 | 1,02 | 0 | 7,9 | mejor, **elegida** |
| XGB50 | 1.291 | 0,0753 | 6 | 41 | 0,663 | 0,604 | 0,1901 | 0,1901 | 0,0004 | 0,765 | 1,00 | 0 | 4,9 |  |
| XGB02 | 1.178 | 0,0429 | 7 | 1,02 | 0,773 | 0,783 | 0,1898 | 0,1898 | 0,0004 | 0,764 | 1,02 | 0 | 2,9 |  |
| XGB20 | 990 | 0,0188 | 9 | 4,14 | 0,629 | 0,667 | 0,1898 | 0,1898 | 0,0003 | 0,763 | 1,05 | 0 | 3,3 |  |
| XGB04 | 656 | 0,058 | 8 | 10,8 | 0,851 | 0,825 | 0,1895 | 0,1896 | 0,0002 | 0,764 | 1,02 | 0 | 1,7 |  |
| XGB24 | 966 | 0,105 | 5 | 22,6 | 0,862 | 0,644 | 0,1894 | 0,1894 | 0,0002 | 0,763 | 1,01 | 0 | 2,3 |  |
| XGB07 | 1.369 | 0,0501 | 5 | 8,31 | 0,712 | 0,954 | 0,1891 | 0,1891 | 0,0003 | 0,762 | 1,03 | 0 | 3,2 |  |
| XGB10 | 1.215 | 0,0886 | 7 | 36,1 | 0,64 | 0,948 | 0,1889 | 0,1889 | 0,0006 | 0,765 | 0,98 | 0 | 4,2 |  |
| XGB41 | 787 | 0,0812 | 6 | 5,57 | 0,737 | 0,475 | 0,1888 | 0,1888 | 0,0001 | 0,763 | 1,02 | 0 | 2,3 |  |
| XGB39 | 864 | 0,0462 | 7 | 82,1 | 0,833 | 0,974 | 0,1887 | 0,1888 | 0,0004 | 0,762 | 1,03 | 0 | 2,0 |  |
| XGB23 | 894 | 0,0768 | 10 | 27,1 | 0,736 | 0,759 | 0,1886 | 0,1887 | 0,0004 | 0,765 | 0,97 | 0 | 7,4 |  |
| XGB38 | 388 | 0,0546 | 9 | 2,8 | 0,637 | 0,367 | 0,1882 | 0,1882 | 0,0003 | 0,762 | 1,04 | 0 | 1,4 |  |
| XGB46 | 1.198 | 0,072 | 5 | 97,5 | 0,539 | 0,956 | 0,1880 | 0,1880 | 0,0004 | 0,763 | 1,01 | 0 | 3,0 |  |
| XGB42 | 1.168 | 0,0109 | 9 | 1,03 | 0,732 | 0,997 | 0,1880 | 0,1880 | 0,0003 | 0,761 | 1,06 | 0 | 4,4 |  |
| XGB43 | 1.240 | 0,0785 | 4 | 45,7 | 0,648 | 0,75 | 0,1880 | 0,1880 | 0,0003 | 0,762 | 1,02 | 0 | 6,2 |  |
| XGB17 | 993 | 0,111 | 4 | 11,5 | 0,869 | 0,404 | 0,1876 | 0,1876 | 0,0002 | 0,761 | 1,03 | 0 | 3,4 |  |
| XGB32 | 1.104 | 0,0485 | 5 | 1,32 | 0,807 | 0,446 | 0,1876 | 0,1876 | 0,0002 | 0,761 | 1,04 | 0 | 2,3 |  |
| XGB06 | 1.473 | 0,011 | 8 | 9,6 | 0,919 | 0,809 | 0,1876 | 0,1876 | 0,0003 | 0,760 | 1,06 | 0 | 3,6 |  |
| XGB13 | 681 | 0,157 | 6 | 6,06 | 0,941 | 0,575 | 0,1873 | 0,1873 | 0,0003 | 0,763 | 0,99 | 0 | 1,5 |  |
| XGB05 | 504 | 0,015 | 10 | 9,8 | 0,839 | 0,764 | 0,1869 | 0,1869 | 0,0003 | 0,760 | 1,08 | 0 | 1,8 |  |
| XGB25 | 1.111 | 0,092 | 8 | 1,34 | 0,935 | 0,576 | 0,1866 | 0,1867 | 0,0005 | 0,764 | 0,97 | 0 | 2,7 |  |
| XGB15 | 620 | 0,0174 | 9 | 31,4 | 0,969 | 0,532 | 0,1865 | 0,1865 | 0,0004 | 0,759 | 1,08 | 0 | 2,6 |  |
| XGB28 | 1.413 | 0,0806 | 8 | 4,88 | 0,709 | 0,909 | 0,1861 | 0,1862 | 0,0005 | 0,764 | 0,95 | 0 | 9,2 |  |
| XGB49 | 198 | 0,123 | 8 | 5,57 | 0,972 | 0,96 | 0,1861 | 0,1862 | 0,0004 | 0,761 | 1,02 | 0 | 0,8 |  |
| XGB37 | 127 | 0,126 | 10 | 20,2 | 0,658 | 0,472 | 0,1855 | 0,1855 | 0,0004 | 0,761 | 1,03 | 0 | 0,7 |  |
| XGB08 | 705 | 0,205 | 3 | 60,7 | 0,756 | 0,662 | 0,1854 | 0,1854 | 0,0003 | 0,760 | 1,02 | 0 | 1,8 |  |
| XGB09 | 525 | 0,142 | 7 | 2,64 | 0,714 | 0,764 | 0,1852 | 0,1853 | 0,0005 | 0,763 | 0,97 | 0 | 1,6 |  |
| XGB31 | 482 | 0,0763 | 5 | 59,3 | 0,879 | 0,896 | 0,1852 | 0,1853 | 0,0003 | 0,759 | 1,04 | 0 | 1,1 |  |
| XGB47 | 855 | 0,0588 | 4 | 20,6 | 0,591 | 0,577 | 0,1850 | 0,1850 | 0,0003 | 0,758 | 1,04 | 0 | 2,1 |  |
| XGB48 | 1.000 | 0,208 | 4 | 2,26 | 0,582 | 0,666 | 0,1848 | 0,1848 | 0,0003 | 0,762 | 0,97 | 0 | 7,1 |  |
| XGB26 | 154 | 0,0442 | 9 | 5,68 | 0,871 | 0,906 | 0,1846 | 0,1847 | 0,0003 | 0,757 | 1,08 | 0 | 0,8 |  |
| XGB36 | 1.178 | 0,128 | 8 | 7,41 | 0,905 | 0,523 | 0,1841 | 0,1841 | 0,0004 | 0,763 | 0,94 | 0 | 2,7 |  |
| XGB27 | 856 | 0,18 | 6 | 1,88 | 0,86 | 0,766 | 0,1839 | 0,1839 | 0,0003 | 0,762 | 0,95 | 0 | 4,2 |  |
| XGB14 | 938 | 0,0464 | 4 | 66,3 | 0,554 | 0,854 | 0,1837 | 0,1837 | 0,0002 | 0,757 | 1,04 | 0 | 2,3 |  |
| XGB45 | 152 | 0,0289 | 9 | 1,09 | 0,531 | 0,752 | 0,1829 | 0,1829 | 0,0003 | 0,755 | 1,11 | 0 | 1,2 |  |
| XGB12 | 992 | 0,151 | 6 | 1,59 | 0,628 | 0,947 | 0,1827 | 0,1828 | 0,0003 | 0,762 | 0,94 | 0 | 4,3 |  |
| XGB35 | 431 | 0,142 | 3 | 1,49 | 0,747 | 0,917 | 0,1817 | 0,1817 | 0,0002 | 0,756 | 1,04 | 0 | 1,0 |  |
| XGB16 | 622 | 0,0112 | 7 | 15,1 | 0,978 | 0,959 | 0,1813 | 0,1814 | 0,0003 | 0,753 | 1,10 | 0 | 3,0 |  |
| XGB33 | 645 | 0,0244 | 5 | 7,52 | 0,932 | 0,832 | 0,1810 | 0,1810 | 0,0002 | 0,753 | 1,08 | 0 | 1,4 |  |
| XGB30 | 1.313 | 0,218 | 6 | 1,7 | 0,966 | 0,497 | 0,1798 | 0,1799 | 0,0004 | 0,760 | 0,91 | 0 | 2,5 |  |
| XGB11 | 503 | 0,0668 | 3 | 45,2 | 0,637 | 0,777 | 0,1783 | 0,1783 | 0,0001 | 0,752 | 1,06 | 0 | 1,9 |  |
| XGB19 | 567 | 0,0426 | 3 | 22,1 | 0,565 | 0,907 | 0,1765 | 0,1766 | 0,0001 | 0,750 | 1,07 | 0 | 1,6 |  |
| XGB40 | 1.165 | 0,0114 | 4 | 1,12 | 0,898 | 0,311 | 0,1761 | 0,1762 | 0,0002 | 0,748 | 1,10 | 0 | 2,2 |  |
| XGB18 | 164 | 0,0253 | 6 | 33,5 | 0,693 | 0,874 | 0,1759 | 0,1760 | 0,0003 | 0,747 | 1,14 | 0 | 1,0 |  |
| XGB34 | 1.248 | 0,0172 | 3 | 40,4 | 0,9 | 0,627 | 0,1750 | 0,1750 | 0,0002 | 0,748 | 1,08 | 0 | 2,1 |  |
| XGB29 | 322 | 0,0566 | 3 | 8,65 | 0,501 | 0,52 | 0,1741 | 0,1741 | 0,0003 | 0,747 | 1,08 | 0 | 1,4 |  |
| XGB22 | 1.361 | 0,155 | 10 | 12 | 0,945 | 0,778 | 0,1736 | 0,1736 | 0,0008 | 0,754 | 0,84 | 0 | 5,3 |  |
| XGB01 | 544 | 0,0244 | 3 | 1,25 | 0,819 | 0,407 | 0,1720 | 0,1720 | 0,0002 | 0,744 | 1,11 | 0 | 1,1 |  |
| XGB44 | 577 | 0,0111 | 4 | 98,8 | 0,826 | 0,946 | 0,1716 | 0,1716 | 0,0002 | 0,743 | 1,13 | 0 | 2,0 |  |
| XGB03 | 997 | 0,206 | 10 | 3,66 | 0,872 | 0,414 | 0,1682 | 0,1682 | 0,0009 | 0,749 | 0,80 | 0 | 2,8 |  |

La mejor es XGB21; su error estándar, 0,0004, y el límite, 0,1906. Quedan dentro 1 de 50; se elige la de pendiente más cercana a 1: **XGB21**.

**Random Forest** (20 de 20 combinaciones). En la 3.2: AUPRC 0,1782 y pendiente 0,89.

| Código | Hoja mínima | Columnas por pregunta | Casos por árbol | AUPRC | Promedio de las vueltas | Error estándar | AUROC | Pendiente | Casos en 0 | Minutos |  |
|---|---|---|---|---|---|---|---|---|---|---|---|
| RF04 | 12 | raíz × 3 | todos | 0,1846 | 0,1846 | 0,0003 | 0,760 | 1,03 | 224 | 107,3 | mejor, **elegida** |
| RF13 | 19 | raíz × 3 | todos | 0,1841 | 0,1842 | 0,0003 | 0,760 | 1,05 | 17 | 87,8 |  |
| RF14 | 5 | raíz × 2 | todos | 0,1837 | 0,1838 | 0,0003 | 0,758 | 0,99 | 335 | 79,4 |  |
| RF11 | 4 | raíz × 1 | todos | 0,1836 | 0,1837 | 0,0002 | 0,758 | 1,06 | 0 | 56,3 |  |
| RF12 | 15 | raíz × 2 | 0,5 | 0,1833 | 0,1833 | 0,0003 | 0,759 | 1,08 | 2 | 39,9 |  |
| RF19 | 5 | raíz × 1 | 0,5 | 0,1830 | 0,1831 | 0,0002 | 0,758 | 1,09 | 0 | 23,7 |  |
| RF10 | 3 | raíz × 1 | todos | 0,1830 | 0,1831 | 0,0004 | 0,757 | 1,03 | 1 | 53,0 |  |
| RF08 | 44 | raíz × 2 | todos | 0,1816 | 0,1816 | 0,0002 | 0,759 | 1,12 | 0 | 38,9 |  |
| RF01 | 30 | raíz × 2 | 0,5 | 0,1813 | 0,1813 | 0,0003 | 0,759 | 1,12 | 0 | 32,5 |  |
| RF05 | 23 | raíz × 1 | 0,5 | 0,1802 | 0,1803 | 0,0004 | 0,757 | 1,17 | 0 | 20,5 |  |
| RF17 | 1 | raíz × 1 | 0,5 | 0,1782 | 0,1782 | 0,0002 | 0,751 | 0,91 | 41.299 | 30,9 |  |
| RF16 | 50 | raíz × 1 | 0,5 | 0,1771 | 0,1772 | 0,0004 | 0,755 | 1,20 | 0 | 10,1 |  |
| RF18 | 123 | raíz × 2 | 0,5 | 0,1749 | 0,1750 | 0,0002 | 0,754 | 1,16 | 0 | 14,1 |  |
| RF09 | 174 | raíz × 3 | 0,5 | 0,1740 | 0,1741 | 0,0002 | 0,754 | 1,13 | 0 | 26,3 |  |
| RF03 | 320 | raíz × 3 | todos | 0,1733 | 0,1733 | 0,0002 | 0,753 | 1,14 | 0 | 22,4 |  |
| RF02 | 153 | raíz × 1 | 0,5 | 0,1716 | 0,1718 | 0,0005 | 0,751 | 1,25 | 0 | 6,1 |  |
| RF20 | 159 | raíz × 1 | 0,5 | 0,1713 | 0,1714 | 0,0003 | 0,751 | 1,25 | 0 | 8,8 |  |
| RF15 | 440 | raíz × 2 | 0,5 | 0,1676 | 0,1679 | 0,0004 | 0,748 | 1,20 | 0 | 6,9 |  |
| RF07 | 476 | raíz × 2 | 0,5 | 0,1676 | 0,1677 | 0,0002 | 0,748 | 1,20 | 0 | 6,5 |  |
| RF06 | 332 | raíz × 1 | 0,5 | 0,1672 | 0,1675 | 0,0004 | 0,747 | 1,29 | 0 | 5,4 |  |

La mejor es RF04; su error estándar, 0,0003, y el límite, 0,1843. Quedan dentro 1 de 20; se elige la de pendiente más cercana a 1: **RF04**.

**LASSO** (19 de 19 combinaciones). En la 3.2: AUPRC 0,1687 y pendiente 0,99.

| Código | C | AUPRC | Promedio de las vueltas | Error estándar | AUROC | Pendiente | Candidatas con peso | Pasadas (máximo) | Minutos |  |
|---|---|---|---|---|---|---|---|---|---|---|
| LR01 | 0,000001 | 0,0590 | 0,0590 | 0,0000 | 0,500 | — | 0 a 0 | 7 | 0,4 |  |
| LR02 | 0,00000215 | 0,0590 | 0,0590 | 0,0000 | 0,500 | — | 0 a 0 | 8 | 0,4 |  |
| LR03 | 0,00000464 | 0,0590 | 0,0590 | 0,0000 | 0,500 | — | 0 a 0 | 10 | 0,4 |  |
| LR04 | 0,00001 | 0,0590 | 0,0590 | 0,0000 | 0,500 | — | 0 a 0 | 10 | 0,5 |  |
| LR05 | 0,0000215 | 0,1373 | 0,1365 | 0,0003 | 0,680 | 2,00 | 4 a 4 | 15 | 0,7 |  |
| LR06 | 0,0000464 | 0,1440 | 0,1441 | 0,0002 | 0,703 | 1,39 | 11 a 11 | 33 | 1,6 |  |
| LR07 | 0,0001 | 0,1527 | 0,1527 | 0,0001 | 0,722 | 1,22 | 27 a 30 | 28 | 2,1 |  |
| LR08 | 0,000215 | 0,1596 | 0,1596 | 0,0001 | 0,733 | 1,13 | 82 a 87 | 27 | 4,2 |  |
| LR09 | 0,000464 | 0,1652 | 0,1653 | 0,0002 | 0,742 | 1,09 | 166 a 177 | 21 | 12,1 |  |
| LR10 | 0,001 | 0,1678 | 0,1678 | 0,0002 | 0,747 | 1,05 | 268 a 276 | 24 | 33,4 |  |
| LR11 | 0,00215 | 0,1687 | 0,1687 | 0,0002 | 0,748 | 1,03 | 344 a 355 | 27 | 81,3 | **elegida** |
| LR12 | 0,00464 | 0,1689 | 0,1689 | 0,0003 | 0,749 | 1,01 | 390 a 402 | 31 | 172,9 | mejor |
| LR13 | 0,01 | 0,1688 | 0,1689 | 0,0003 | 0,749 | 1,00 | 418 a 436 | 46 | 392,0 | dentro del límite |
| LR14 | 0,0215 | 0,1688 | 0,1688 | 0,0003 | 0,749 | 1,00 | 435 a 449 | 35 | 359,9 | dentro del límite |
| LR15 | 0,0464 | 0,1688 | 0,1688 | 0,0003 | 0,749 | 0,99 | 444 a 453 | 26 | 160,6 | dentro del límite |
| LR16 | 0,1 | 0,1687 | 0,1688 | 0,0003 | 0,749 | 0,99 | 448 a 455 | 23 | 100,7 | dentro del límite |
| LR17 | 0,215 | 0,1687 | 0,1687 | 0,0003 | 0,749 | 0,99 | 448 a 455 | 19 | 58,7 | dentro del límite |
| LR18 | 0,464 | 0,1687 | 0,1687 | 0,0003 | 0,749 | 0,99 | 448 a 455 | 18 | 8,0 | dentro del límite |
| LR19 | 1 | 0,1687 | 0,1687 | 0,0003 | 0,749 | 0,99 | 448 a 455 | 17 | 5,4 | dentro del límite |

La mejor es LR12; su error estándar, 0,0003, y el límite, 0,1686. Quedan dentro 9 de 19; se elige el C más chico: **LR11**.

### REING_30D_CDM

**XGBoost** (50 de 50 combinaciones). En la 3.2: AUPRC 0,1359 y pendiente 1,00.

| Código | Árboles | Tasa | Profundidad | Peso mínimo | Casos | Columnas | AUPRC | Promedio de las vueltas | Error estándar | AUROC | Pendiente | Casos en 0 | Minutos |  |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| XGB21 | 1.500 | 0,0288 | 10 | 2,32 | 0,838 | 0,481 | 0,1471 | 0,1472 | 0,0007 | 0,788 | 1,02 | 0 | 3,7 | mejor, **elegida** |
| XGB02 | 1.178 | 0,0429 | 7 | 1,02 | 0,773 | 0,783 | 0,1460 | 0,1461 | 0,0008 | 0,785 | 1,02 | 0 | 2,5 |  |
| XGB04 | 656 | 0,058 | 8 | 10,8 | 0,851 | 0,825 | 0,1457 | 0,1458 | 0,0008 | 0,785 | 1,03 | 0 | 2,1 |  |
| XGB20 | 990 | 0,0188 | 9 | 4,14 | 0,629 | 0,667 | 0,1456 | 0,1457 | 0,0007 | 0,784 | 1,06 | 0 | 2,7 |  |
| XGB41 | 787 | 0,0812 | 6 | 5,57 | 0,737 | 0,475 | 0,1454 | 0,1455 | 0,0006 | 0,784 | 1,03 | 0 | 1,6 |  |
| XGB50 | 1.291 | 0,0753 | 6 | 41 | 0,663 | 0,604 | 0,1453 | 0,1454 | 0,0006 | 0,785 | 1,01 | 0 | 3,6 |  |
| XGB07 | 1.369 | 0,0501 | 5 | 8,31 | 0,712 | 0,954 | 0,1453 | 0,1453 | 0,0006 | 0,784 | 1,03 | 0 | 7,6 |  |
| XGB24 | 966 | 0,105 | 5 | 22,6 | 0,862 | 0,644 | 0,1450 | 0,1450 | 0,0006 | 0,785 | 1,02 | 0 | 1,8 |  |
| XGB23 | 894 | 0,0768 | 10 | 27,1 | 0,736 | 0,759 | 0,1441 | 0,1442 | 0,0008 | 0,786 | 0,97 | 0 | 2,2 |  |
| XGB38 | 388 | 0,0546 | 9 | 2,8 | 0,637 | 0,367 | 0,1441 | 0,1442 | 0,0006 | 0,783 | 1,06 | 0 | 2,1 |  |
| XGB10 | 1.215 | 0,0886 | 7 | 36,1 | 0,64 | 0,948 | 0,1439 | 0,1440 | 0,0007 | 0,785 | 0,97 | 0 | 2,6 |  |
| XGB17 | 993 | 0,111 | 4 | 11,5 | 0,869 | 0,404 | 0,1439 | 0,1439 | 0,0006 | 0,782 | 1,03 | 0 | 1,6 |  |
| XGB42 | 1.168 | 0,0109 | 9 | 1,03 | 0,732 | 0,997 | 0,1438 | 0,1439 | 0,0008 | 0,781 | 1,07 | 0 | 3,1 |  |
| XGB32 | 1.104 | 0,0485 | 5 | 1,32 | 0,807 | 0,446 | 0,1437 | 0,1437 | 0,0007 | 0,781 | 1,06 | 0 | 4,0 |  |
| XGB13 | 681 | 0,157 | 6 | 6,06 | 0,941 | 0,575 | 0,1436 | 0,1437 | 0,0004 | 0,785 | 0,99 | 0 | 1,3 |  |
| XGB43 | 1.240 | 0,0785 | 4 | 45,7 | 0,648 | 0,75 | 0,1432 | 0,1433 | 0,0006 | 0,782 | 1,03 | 0 | 6,8 |  |
| XGB06 | 1.473 | 0,011 | 8 | 9,6 | 0,919 | 0,809 | 0,1430 | 0,1430 | 0,0006 | 0,780 | 1,08 | 0 | 3,2 |  |
| XGB39 | 864 | 0,0462 | 7 | 82,1 | 0,833 | 0,974 | 0,1429 | 0,1430 | 0,0006 | 0,782 | 1,03 | 0 | 4,0 |  |
| XGB25 | 1.111 | 0,092 | 8 | 1,34 | 0,935 | 0,576 | 0,1425 | 0,1425 | 0,0008 | 0,785 | 0,96 | 0 | 2,8 |  |
| XGB49 | 198 | 0,123 | 8 | 5,57 | 0,972 | 0,96 | 0,1421 | 0,1422 | 0,0006 | 0,782 | 1,03 | 0 | 0,6 |  |
| XGB05 | 504 | 0,015 | 10 | 9,8 | 0,839 | 0,764 | 0,1419 | 0,1420 | 0,0006 | 0,779 | 1,10 | 0 | 2,5 |  |
| XGB46 | 1.198 | 0,072 | 5 | 97,5 | 0,539 | 0,956 | 0,1416 | 0,1417 | 0,0006 | 0,782 | 1,02 | 0 | 8,7 |  |
| XGB37 | 127 | 0,126 | 10 | 20,2 | 0,658 | 0,472 | 0,1413 | 0,1413 | 0,0006 | 0,781 | 1,04 | 0 | 0,8 |  |
| XGB09 | 525 | 0,142 | 7 | 2,64 | 0,714 | 0,764 | 0,1410 | 0,1411 | 0,0007 | 0,783 | 0,97 | 0 | 1,2 |  |
| XGB48 | 1.000 | 0,208 | 4 | 2,26 | 0,582 | 0,666 | 0,1408 | 0,1409 | 0,0009 | 0,782 | 0,97 | 0 | 2,0 |  |
| XGB08 | 705 | 0,205 | 3 | 60,7 | 0,756 | 0,662 | 0,1407 | 0,1408 | 0,0007 | 0,780 | 1,02 | 0 | 1,7 |  |
| XGB28 | 1.413 | 0,0806 | 8 | 4,88 | 0,709 | 0,909 | 0,1406 | 0,1407 | 0,0007 | 0,784 | 0,93 | 0 | 7,3 |  |
| XGB15 | 620 | 0,0174 | 9 | 31,4 | 0,969 | 0,532 | 0,1405 | 0,1406 | 0,0005 | 0,778 | 1,10 | 0 | 1,7 |  |
| XGB27 | 856 | 0,18 | 6 | 1,88 | 0,86 | 0,766 | 0,1403 | 0,1404 | 0,0005 | 0,783 | 0,94 | 0 | 1,7 |  |
| XGB47 | 855 | 0,0588 | 4 | 20,6 | 0,591 | 0,577 | 0,1402 | 0,1403 | 0,0006 | 0,778 | 1,06 | 0 | 3,0 |  |
| XGB31 | 482 | 0,0763 | 5 | 59,3 | 0,879 | 0,896 | 0,1399 | 0,1400 | 0,0007 | 0,778 | 1,06 | 0 | 1,2 |  |
| XGB26 | 154 | 0,0442 | 9 | 5,68 | 0,871 | 0,906 | 0,1397 | 0,1398 | 0,0007 | 0,776 | 1,11 | 0 | 0,6 |  |
| XGB36 | 1.178 | 0,128 | 8 | 7,41 | 0,905 | 0,523 | 0,1397 | 0,1397 | 0,0008 | 0,783 | 0,92 | 0 | 2,6 |  |
| XGB12 | 992 | 0,151 | 6 | 1,59 | 0,628 | 0,947 | 0,1380 | 0,1381 | 0,0006 | 0,782 | 0,93 | 0 | 6,7 |  |
| XGB35 | 431 | 0,142 | 3 | 1,49 | 0,747 | 0,917 | 0,1373 | 0,1374 | 0,0006 | 0,774 | 1,06 | 0 | 0,8 |  |
| XGB45 | 152 | 0,0289 | 9 | 1,09 | 0,531 | 0,752 | 0,1372 | 0,1373 | 0,0006 | 0,773 | 1,14 | 0 | 1,2 |  |
| XGB14 | 938 | 0,0464 | 4 | 66,3 | 0,554 | 0,854 | 0,1372 | 0,1372 | 0,0007 | 0,776 | 1,06 | 0 | 6,6 |  |
| XGB30 | 1.313 | 0,218 | 6 | 1,7 | 0,966 | 0,497 | 0,1364 | 0,1365 | 0,0009 | 0,780 | 0,89 | 0 | 2,3 |  |
| XGB16 | 622 | 0,0112 | 7 | 15,1 | 0,978 | 0,959 | 0,1356 | 0,1357 | 0,0006 | 0,771 | 1,13 | 0 | 1,4 |  |
| XGB33 | 645 | 0,0244 | 5 | 7,52 | 0,932 | 0,832 | 0,1354 | 0,1354 | 0,0006 | 0,771 | 1,10 | 0 | 1,2 |  |
| XGB11 | 503 | 0,0668 | 3 | 45,2 | 0,637 | 0,777 | 0,1321 | 0,1321 | 0,0006 | 0,768 | 1,08 | 0 | 2,4 |  |
| XGB19 | 567 | 0,0426 | 3 | 22,1 | 0,565 | 0,907 | 0,1308 | 0,1309 | 0,0005 | 0,766 | 1,10 | 0 | 1,2 |  |
| XGB40 | 1.165 | 0,0114 | 4 | 1,12 | 0,898 | 0,311 | 0,1291 | 0,1291 | 0,0006 | 0,762 | 1,13 | 0 | 2,8 |  |
| XGB18 | 164 | 0,0253 | 6 | 33,5 | 0,693 | 0,874 | 0,1287 | 0,1288 | 0,0006 | 0,761 | 1,18 | 0 | 0,5 |  |
| XGB34 | 1.248 | 0,0172 | 3 | 40,4 | 0,9 | 0,627 | 0,1287 | 0,1287 | 0,0005 | 0,762 | 1,11 | 0 | 1,8 |  |
| XGB22 | 1.361 | 0,155 | 10 | 12 | 0,945 | 0,778 | 0,1281 | 0,1282 | 0,0006 | 0,772 | 0,80 | 0 | 3,0 |  |
| XGB29 | 322 | 0,0566 | 3 | 8,65 | 0,501 | 0,52 | 0,1280 | 0,1281 | 0,0007 | 0,761 | 1,11 | 0 | 2,3 |  |
| XGB01 | 544 | 0,0244 | 3 | 1,25 | 0,819 | 0,407 | 0,1247 | 0,1247 | 0,0005 | 0,756 | 1,15 | 0 | 0,9 |  |
| XGB44 | 577 | 0,0111 | 4 | 98,8 | 0,826 | 0,946 | 0,1234 | 0,1235 | 0,0006 | 0,755 | 1,17 | 0 | 1,6 |  |
| XGB03 | 997 | 0,206 | 10 | 3,66 | 0,872 | 0,414 | 0,1230 | 0,1231 | 0,0008 | 0,765 | 0,76 | 0 | 3,8 |  |

La mejor es XGB21; su error estándar, 0,0007, y el límite, 0,1464. Quedan dentro 1 de 50; se elige la de pendiente más cercana a 1: **XGB21**.

**Random Forest** (20 de 20 combinaciones). En la 3.2: AUPRC 0,1333 y pendiente 0,87.

| Código | Hoja mínima | Columnas por pregunta | Casos por árbol | AUPRC | Promedio de las vueltas | Error estándar | AUROC | Pendiente | Casos en 0 | Minutos |  |
|---|---|---|---|---|---|---|---|---|---|---|---|
| RF13 | 19 | raíz × 3 | todos | 0,1409 | 0,1410 | 0,0007 | 0,778 | 1,06 | 8.508 | 42,1 | mejor |
| RF04 | 12 | raíz × 3 | todos | 0,1407 | 0,1408 | 0,0009 | 0,776 | 1,03 | 19.778 | 61,3 | **elegida** |
| RF11 | 4 | raíz × 1 | todos | 0,1394 | 0,1395 | 0,0007 | 0,772 | 1,07 | 423 | 29,9 |  |
| RF12 | 15 | raíz × 2 | 0,5 | 0,1393 | 0,1393 | 0,0006 | 0,776 | 1,10 | 2.231 | 27,6 |  |
| RF14 | 5 | raíz × 2 | todos | 0,1391 | 0,1392 | 0,0008 | 0,771 | 0,98 | 23.106 | 37,9 |  |
| RF19 | 5 | raíz × 1 | 0,5 | 0,1385 | 0,1386 | 0,0009 | 0,772 | 1,10 | 215 | 13,7 |  |
| RF10 | 3 | raíz × 1 | todos | 0,1384 | 0,1384 | 0,0008 | 0,770 | 1,04 | 1.139 | 30,4 |  |
| RF08 | 44 | raíz × 2 | todos | 0,1381 | 0,1382 | 0,0006 | 0,777 | 1,14 | 244 | 31,1 |  |
| RF01 | 30 | raíz × 2 | 0,5 | 0,1374 | 0,1375 | 0,0006 | 0,776 | 1,14 | 289 | 23,0 |  |
| RF05 | 23 | raíz × 1 | 0,5 | 0,1352 | 0,1353 | 0,0007 | 0,773 | 1,20 | 0 | 9,0 |  |
| RF17 | 1 | raíz × 1 | 0,5 | 0,1338 | 0,1339 | 0,0004 | 0,761 | 0,91 | 130.783 | 16,5 |  |
| RF16 | 50 | raíz × 1 | 0,5 | 0,1320 | 0,1321 | 0,0009 | 0,770 | 1,23 | 0 | 6,6 |  |
| RF18 | 123 | raíz × 2 | 0,5 | 0,1301 | 0,1302 | 0,0005 | 0,770 | 1,18 | 0 | 9,9 |  |
| RF09 | 174 | raíz × 3 | 0,5 | 0,1294 | 0,1295 | 0,0005 | 0,771 | 1,16 | 2 | 17,3 |  |
| RF03 | 320 | raíz × 3 | todos | 0,1286 | 0,1288 | 0,0005 | 0,770 | 1,16 | 0 | 13,1 |  |
| RF20 | 159 | raíz × 1 | 0,5 | 0,1245 | 0,1246 | 0,0009 | 0,763 | 1,27 | 0 | 5,0 |  |
| RF02 | 153 | raíz × 1 | 0,5 | 0,1244 | 0,1245 | 0,0007 | 0,764 | 1,27 | 0 | 4,6 |  |
| RF15 | 440 | raíz × 2 | 0,5 | 0,1222 | 0,1224 | 0,0005 | 0,761 | 1,22 | 0 | 4,9 |  |
| RF07 | 476 | raíz × 2 | 0,5 | 0,1213 | 0,1214 | 0,0005 | 0,761 | 1,22 | 0 | 4,5 |  |
| RF06 | 332 | raíz × 1 | 0,5 | 0,1182 | 0,1184 | 0,0010 | 0,758 | 1,30 | 0 | 2,9 |  |

La mejor es RF13; su error estándar, 0,0007, y el límite, 0,1401. Quedan dentro 2 de 20; se elige la de pendiente más cercana a 1: **RF04**.

**LASSO** (19 de 19 combinaciones). En la 3.2: AUPRC 0,1220 y pendiente 0,99.

| Código | C | AUPRC | Promedio de las vueltas | Error estándar | AUROC | Pendiente | Candidatas con peso | Pasadas (máximo) | Minutos |  |
|---|---|---|---|---|---|---|---|---|---|---|
| LR01 | 0,000001 | 0,0355 | 0,0355 | 0,0000 | 0,500 | — | 0 a 0 | 7 | 0,3 |  |
| LR02 | 0,00000215 | 0,0355 | 0,0355 | 0,0000 | 0,500 | — | 0 a 0 | 7 | 0,3 |  |
| LR03 | 0,00000464 | 0,0355 | 0,0355 | 0,0000 | 0,500 | — | 0 a 0 | 7 | 0,3 |  |
| LR04 | 0,00001 | 0,0355 | 0,0355 | 0,0000 | 0,500 | — | 0 a 0 | 9 | 0,3 |  |
| LR05 | 0,0000215 | 0,0708 | 0,0645 | 0,0003 | 0,602 | — | 1 a 1 | 14 | 0,4 |  |
| LR06 | 0,0000464 | 0,0925 | 0,0877 | 0,0006 | 0,681 | 1,77 | 5 a 5 | 20 | 0,6 |  |
| LR07 | 0,0001 | 0,1010 | 0,1007 | 0,0005 | 0,708 | 1,31 | 11 a 12 | 33 | 1,2 |  |
| LR08 | 0,000215 | 0,1092 | 0,1093 | 0,0005 | 0,727 | 1,19 | 47 a 52 | 30 | 2,2 |  |
| LR09 | 0,000464 | 0,1168 | 0,1169 | 0,0005 | 0,746 | 1,13 | 101 a 109 | 25 | 4,6 |  |
| LR10 | 0,001 | 0,1204 | 0,1204 | 0,0005 | 0,754 | 1,08 | 149 a 159 | 25 | 12,8 |  |
| LR11 | 0,00215 | 0,1217 | 0,1218 | 0,0006 | 0,757 | 1,04 | 181 a 187 | 25 | 30,1 | **elegida** |
| LR12 | 0,00464 | 0,1221 | 0,1222 | 0,0006 | 0,758 | 1,02 | 196 a 205 | 28 | 72,7 | dentro del límite |
| LR13 | 0,01 | 0,1222 | 0,1222 | 0,0006 | 0,758 | 1,00 | 209 a 217 | 37 | 154,5 | mejor |
| LR14 | 0,0215 | 0,1221 | 0,1222 | 0,0006 | 0,758 | 1,00 | 211 a 225 | 71 | 276,2 | dentro del límite |
| LR15 | 0,0464 | 0,1221 | 0,1222 | 0,0006 | 0,758 | 0,99 | 216 a 227 | 71 | 205,5 | dentro del límite |
| LR16 | 0,1 | 0,1221 | 0,1221 | 0,0006 | 0,758 | 0,99 | 216 a 227 | 35 | 77,8 | dentro del límite |
| LR17 | 0,215 | 0,1221 | 0,1221 | 0,0006 | 0,758 | 0,99 | 216 a 227 | 30 | 59,7 | dentro del límite |
| LR18 | 0,464 | 0,1220 | 0,1221 | 0,0006 | 0,758 | 0,99 | 217 a 227 | 49 | 37,1 | dentro del límite |
| LR19 | 1 | 0,1220 | 0,1221 | 0,0006 | 0,758 | 0,99 | 218 a 227 | 23 | 8,4 | dentro del límite |

La mejor es LR13; su error estándar, 0,0006, y el límite, 0,1216. Quedan dentro 9 de 19; se elige el C más chico: **LR11**.

## 5. Las elegidas

Entran las combinaciones cuya AUPRC no baja de la mejor menos un error estándar de la mejor. Entre ellas, el LASSO elige el C más chico (D71), y el Random Forest y XGBoost, la de pendiente más cercana a 1 (D72 y D73). Estos valores se revisan y, con el visto bueno de la persona a cargo, se escriben en `reglas/parametros.csv` (la pausa de D80).

| Variable | Modelo | Código | Valores | AUPRC | Error estándar | AUROC | Pendiente | Casos en 0 | AUPRC en la 3.2 | Pendiente en la 3.2 |
|---|---|---|---|---|---|---|---|---|---|---|
| REING_7D | XGBoost | XGB20 | 990 árboles; tasa 0,0188; profundidad 9; peso mínimo 4,14; casos 0,629; columnas 0,667 | 0,0748 | 0,0002 | 0,738 | 1,04 | 0 | 0,0678 | 0,96 |
| REING_7D | Random Forest | RF12 | hoja mínima 15; columnas por pregunta: raíz × 2; casos por árbol: 50 % | 0,0714 | 0,0004 | 0,729 | 1,02 | 423 | 0,0639 | 0,63 |
| REING_7D | LASSO | LR12 | C = 0,00464 | 0,0583 | 0,0001 | 0,712 | 1,03 | 0 | 0,0582 | 0,98 |
| REING_7D_CDM | XGBoost | XGB20 | 990 árboles; tasa 0,0188; profundidad 9; peso mínimo 4,14; casos 0,629; columnas 0,667 | 0,0683 | 0,0005 | 0,776 | 1,04 | 0 | 0,0596 | 0,95 |
| REING_7D_CDM | Random Forest | RF13 | hoja mínima 19; columnas por pregunta: raíz × 3; casos por árbol: todos | 0,0650 | 0,0004 | 0,759 | 0,97 | 48.451 | 0,0571 | 0,63 |
| REING_7D_CDM | LASSO | LR12 | C = 0,00464 | 0,0485 | 0,0008 | 0,739 | 1,04 | 0 | 0,0486 | 0,98 |
| REING_30D | XGBoost | XGB21 | 1.500 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1910 | 0,0004 | 0,766 | 1,02 | 0 | 0,1812 | 1,00 |
| REING_30D | Random Forest | RF04 | hoja mínima 12; columnas por pregunta: raíz × 3; casos por árbol: todos | 0,1846 | 0,0003 | 0,760 | 1,03 | 224 | 0,1782 | 0,89 |
| REING_30D | LASSO | LR11 | C = 0,00215 | 0,1687 | 0,0002 | 0,748 | 1,03 | 0 | 0,1687 | 0,99 |
| REING_30D_CDM | XGBoost | XGB21 | 1.500 árboles; tasa 0,0288; profundidad 10; peso mínimo 2,32; casos 0,838; columnas 0,481 | 0,1471 | 0,0007 | 0,788 | 1,02 | 0 | 0,1359 | 1,00 |
| REING_30D_CDM | Random Forest | RF04 | hoja mínima 12; columnas por pregunta: raíz × 3; casos por árbol: todos | 0,1407 | 0,0009 | 0,776 | 1,03 | 19.778 | 0,1333 | 0,87 |
| REING_30D_CDM | LASSO | LR11 | C = 0,00215 | 0,1217 | 0,0006 | 0,757 | 1,04 | 0 | 0,1220 | 0,99 |

## 6. Lo que falta

Nada: están las 356 combinaciones.

## 7. Valores fijos de cada modelo

Los de la 3.2 (D62 y H36, sin ponderar), escritos en los parámetros de la 3.2; el resto, los de la biblioteca. Las perillas del ajuste cambian en cada combinación.

- **XGBoost:** `device` = cpu, `enable_categorical` = True, `missing` = nan, `n_jobs` = 50, `objective` = binary:logistic, `random_state` = 2026, `scale_pos_weight` = 1.0, `tree_method` = hist
- **Random Forest:** `bootstrap` = True, `ccp_alpha` = 0.0, `criterion` = gini, `min_impurity_decrease` = 0.0, `min_samples_split` = 10, `min_weight_fraction_leaf` = 0.0, `n_estimators` = 100, `n_jobs` = 50, `oob_score` = False, `random_state` = 2026, `verbose` = 0, `warm_start` = False
- **LASSO:** `dual` = False, `fit_intercept` = True, `intercept_scaling` = 100.0, `l1_ratio` = 1.0, `max_iter` = 1000, `penalty` = deprecated, `random_state` = 2026, `solver` = liblinear, `tol` = 0.0001, `verbose` = 0, `warm_start` = False
