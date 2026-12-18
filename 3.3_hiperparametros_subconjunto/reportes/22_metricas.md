# Métricas y veredictos de la 3.3 (script 22)

Generado el 2026-12-18 09:29 con el commit `bca9593` (cambios sin confirmar en los scripts o las reglas de la 3.2 o la 3.3: NO), en 72,8 minutos. Tablas para los modelos: versión 1 del 2026-11-03. Python 3.14.5, numpy 2.5.3, pandas 3.0.3, scipy 1.18.1, scikit-learn 1.9.0. Semilla 2026; 1.000 remuestreos por paciente, intervalos al 95 %.

Ninguna cifra de este reporte sale del conjunto de prueba: todas son predicciones fuera de pliegue del conjunto de desarrollo. Cada lista se entrenó con los valores elegidos con la lista A (D74), y el modelo completo del paso 4 es la elegida del script 20 (la A con hospital). LASSO es la regresión logística con penalización L1.

## 1. Verificaciones

- ✓ La información de cada tabla de predicciones es la esperada: la elegida, la lista o el subconjunto, con o sin hospital, la semilla, la versión de las tablas y los procesadores (H47) (204 tablas)
- ✓ Cada tabla de predicciones tiene exactamente los casos con dato en su variable, cada uno con su pliegue, y probabilidades entre 0 y 1, sin vacíos (204 tablas)
- ✓ Sin remuestreo, la AUPRC, el AUROC y el Brier coinciden con las funciones de scikit-learn (204 tablas)
- ✓ La calibración (general y por año) llegó a la solución sin remuestreo y en todos los remuestreos (204 tablas)
- ✓ Los remuestreos por paciente son los mismos en todas las tablas y los de la 3.2 (la misma huella de la lista de pacientes y del primer remuestreo, D63)
- ✓ Cada comparación junta dos tablas con los mismos casos

Tablas de métricas, por origen: ajuste, 12 de 12; listas, 96 de 96; subconjuntos, 84 de 84; sin_hospital, 12 de 12. Los subconjuntos, cuando exista la tabla del script 24; la A sin hospital, la deja el script 23.

## 2. Paso 2: la A frente a la lista sin filtro (D64)

Cuánto cae la A desde la sin filtro, con los mismos remuestreos por paciente. Márgenes del objetivo específico 3: 10 % de AUPRC y 0,02 de AUROC. **Pierde** si el intervalo de alguna caída pasa entero su margen; **no pierde** si los dos quedan enteros dentro; si no, **no se puede afirmar**. La lectura dice si el intervalo de la caída de la AUPRC queda entero sobre 0, entero bajo 0 o lo cruza; no es un veredicto. La última columna da la caída de la AUPRC en las cinco vueltas, de la menor a la mayor, sin intervalo.

| Variable | Modelo | AUPRC de la A | AUPRC de la sin filtro | Caída de la AUPRC (% relativo) | Caída del AUROC (puntos) | Veredicto | Lectura | En las vueltas (% relativo) |
|---|---|---|---|---|---|---|---|---|
| `REING_7D` | XGBoost | 0,0748 | 0,0769 | 2,7 % (2,0 % a 3,4 %) | +0,0037 (+0,0031 a +0,0042) | No pierde | la sin filtro es mejor | 1,6 % a 3,4 % |
| `REING_7D` | Random Forest | 0,0714 | 0,0716 | 0,3 % (−0,5 % a 1,1 %) | +0,0064 (+0,0055 a +0,0072) | No pierde | no se distinguen | −0,1 % a 0,9 % |
| `REING_7D` | LASSO | 0,0583 | 0,0619 | 5,9 % (5,1 % a 6,6 %) | +0,0148 (+0,0139 a +0,0157) | No pierde | la sin filtro es mejor | 3,9 % a 7,4 % |
| `REING_7D_CDM` | XGBoost | 0,0683 | 0,0723 | 5,5 % (4,3 % a 6,8 %) | +0,0046 (+0,0037 a +0,0053) | No pierde | la sin filtro es mejor | 3,3 % a 6,7 % |
| `REING_7D_CDM` | Random Forest | 0,0650 | 0,0661 | 1,7 % (0,5 % a 2,7 %) | +0,0111 (+0,0099 a +0,0124) | No pierde | la sin filtro es mejor | −0,7 % a 3,5 % |
| `REING_7D_CDM` | LASSO | 0,0485 | 0,0537 | 9,7 % (8,4 % a 11,0 %) | +0,0203 (+0,0192 a +0,0214) | No se puede afirmar | la sin filtro es mejor | 8,5 % a 12,5 % |
| `REING_30D` | XGBoost | 0,1910 | 0,1931 | 1,1 % (0,8 % a 1,3 %) | +0,0023 (+0,0021 a +0,0026) | No pierde | la sin filtro es mejor | 0,7 % a 1,3 % |
| `REING_30D` | Random Forest | 0,1846 | 0,1856 | 0,6 % (0,3 % a 0,8 %) | +0,0032 (+0,0029 a +0,0035) | No pierde | la sin filtro es mejor | 0,4 % a 0,8 % |
| `REING_30D` | LASSO | 0,1687 | 0,1732 | 2,6 % (2,4 % a 2,8 %) | +0,0084 (+0,0081 a +0,0087) | No pierde | la sin filtro es mejor | 2,1 % a 3,0 % |
| `REING_30D_CDM` | XGBoost | 0,1471 | 0,1496 | 1,7 % (1,1 % a 2,2 %) | +0,0035 (+0,0030 a +0,0039) | No pierde | la sin filtro es mejor | 1,0 % a 2,4 % |
| `REING_30D_CDM` | Random Forest | 0,1407 | 0,1421 | 0,9 % (0,5 % a 1,4 %) | +0,0051 (+0,0046 a +0,0057) | No pierde | la sin filtro es mejor | 0,4 % a 1,5 % |
| `REING_30D_CDM` | LASSO | 0,1217 | 0,1276 | 4,6 % (4,2 % a 5,0 %) | +0,0141 (+0,0136 a +0,0146) | No pierde | la sin filtro es mejor | 4,2 % a 4,9 % |

Veredictos: no pierde, 11; no se puede afirmar, 1.

Ningún veredicto es «Pierde»: no hay que llevar nada al profesor guía antes del paso 3 (D64).

## 3. Paso 2: la condición del profesor guía (D75)

Cuánto cae cada lista de referencia desde la A, como la regla de D64 al revés: la A **la supera** si el intervalo de alguna caída pasa entero el margen; **no la supera** si los dos quedan enteros dentro; si no, **no se puede afirmar**. El aporte del filtro es **demostrado** si la A supera a las más frecuentes y a las cinco al azar; si no, es **reducir la dimensión**. La lista sin códigos solo informa cuánto aportan los códigos de la A. La lectura dice si el intervalo de la caída de la AUPRC queda entero sobre 0, entero bajo 0 o lo cruza; no es un veredicto.

La A tiene a su favor que sus valores se eligieron con ella (D70 y D74): con XGBoost, a lo más 1,2 % de AUPRC en `REING_7D_CDM`, 0,6 % en `REING_7D`, 0,4 % en `REING_30D_CDM` y 0,2 % en `REING_30D`; con los tres modelos, entre 0,1 % y 1,2 %. Una ventaja más chica que eso no muestra que la A sea mejor.

| Variable | Modelo | Listas de referencia que la A supera | Aporte del filtro |
|---|---|---|---|
| `REING_7D` | XGBoost | 0 de 6 | reducir la dimensión |
| `REING_7D` | Random Forest | 0 de 6 | reducir la dimensión |
| `REING_7D` | LASSO | 0 de 6 | reducir la dimensión |
| `REING_7D_CDM` | XGBoost | 0 de 6 | reducir la dimensión |
| `REING_7D_CDM` | Random Forest | 0 de 6 | reducir la dimensión |
| `REING_7D_CDM` | LASSO | 0 de 6 | reducir la dimensión |
| `REING_30D` | XGBoost | 0 de 6 | reducir la dimensión |
| `REING_30D` | Random Forest | 0 de 6 | reducir la dimensión |
| `REING_30D` | LASSO | 0 de 6 | reducir la dimensión |
| `REING_30D_CDM` | XGBoost | 0 de 6 | reducir la dimensión |
| `REING_30D_CDM` | Random Forest | 0 de 6 | reducir la dimensión |
| `REING_30D_CDM` | LASSO | 0 de 6 | reducir la dimensión |

| Variable | Modelo | Lista | AUPRC | Caída desde la A (% relativo) | Caída del AUROC (puntos) | Veredicto | Lectura | En las vueltas (% relativo) |
|---|---|---|---|---|---|---|---|---|
| `REING_7D` | XGBoost | las más frecuentes | 0,0735 | 1,7 % (1,0 % a 2,5 %) | −0,0005 (−0,0009 a −0,0001) | La A no la supera | la A es mejor | 1,0 % a 2,5 % |
| `REING_7D` | XGBoost | al azar 1 | 0,0724 | 3,2 % (2,5 % a 3,8 %) | +0,0041 (+0,0037 a +0,0045) | La A no la supera | la A es mejor | 2,7 % a 3,7 % |
| `REING_7D` | XGBoost | al azar 2 | 0,0715 | 4,4 % (3,6 % a 5,1 %) | +0,0044 (+0,0039 a +0,0048) | La A no la supera | la A es mejor | 3,8 % a 5,0 % |
| `REING_7D` | XGBoost | al azar 3 | 0,0714 | 4,4 % (3,7 % a 5,2 %) | +0,0044 (+0,0039 a +0,0049) | La A no la supera | la A es mejor | 4,0 % a 5,2 % |
| `REING_7D` | XGBoost | al azar 4 | 0,0721 | 3,6 % (2,9 % a 4,3 %) | +0,0044 (+0,0039 a +0,0048) | La A no la supera | la A es mejor | 3,2 % a 4,1 % |
| `REING_7D` | XGBoost | al azar 5 | 0,0717 | 4,1 % (3,4 % a 4,9 %) | +0,0038 (+0,0033 a +0,0042) | La A no la supera | la A es mejor | 3,6 % a 5,0 % |
| `REING_7D` | XGBoost | sin códigos | 0,0715 | 4,4 % (3,7 % a 5,2 %) | +0,0044 (+0,0039 a +0,0049) | La A no la supera (solo informa) | la A es mejor | 3,6 % a 5,0 % |
| `REING_7D` | Random Forest | las más frecuentes | 0,0694 | 2,8 % (2,1 % a 3,4 %) | +0,0028 (+0,0021 a +0,0035) | La A no la supera | la A es mejor | 2,4 % a 3,7 % |
| `REING_7D` | Random Forest | al azar 1 | 0,0690 | 3,3 % (2,6 % a 4,0 %) | +0,0046 (+0,0039 a +0,0054) | La A no la supera | la A es mejor | 2,5 % a 3,9 % |
| `REING_7D` | Random Forest | al azar 2 | 0,0683 | 4,3 % (3,6 % a 5,0 %) | +0,0047 (+0,0040 a +0,0055) | La A no la supera | la A es mejor | 3,5 % a 5,2 % |
| `REING_7D` | Random Forest | al azar 3 | 0,0682 | 4,4 % (3,7 % a 5,1 %) | +0,0050 (+0,0042 a +0,0058) | La A no la supera | la A es mejor | 3,5 % a 5,0 % |
| `REING_7D` | Random Forest | al azar 4 | 0,0687 | 3,7 % (3,2 % a 4,3 %) | +0,0045 (+0,0037 a +0,0052) | La A no la supera | la A es mejor | 3,4 % a 4,5 % |
| `REING_7D` | Random Forest | al azar 5 | 0,0686 | 3,8 % (3,1 % a 4,6 %) | +0,0043 (+0,0035 a +0,0051) | La A no la supera | la A es mejor | 3,0 % a 4,6 % |
| `REING_7D` | Random Forest | sin códigos | 0,0682 | 4,4 % (3,7 % a 5,0 %) | +0,0054 (+0,0046 a +0,0061) | La A no la supera (solo informa) | la A es mejor | 3,0 % a 5,3 % |
| `REING_7D` | LASSO | las más frecuentes | 0,0567 | 2,8 % (2,2 % a 3,4 %) | +0,0017 (+0,0013 a +0,0022) | La A no la supera | la A es mejor | 2,3 % a 4,0 % |
| `REING_7D` | LASSO | al azar 1 | 0,0554 | 4,9 % (4,3 % a 5,6 %) | +0,0094 (+0,0088 a +0,0100) | La A no la supera | la A es mejor | 4,2 % a 5,6 % |
| `REING_7D` | LASSO | al azar 2 | 0,0554 | 5,0 % (4,4 % a 5,6 %) | +0,0095 (+0,0088 a +0,0101) | La A no la supera | la A es mejor | 4,1 % a 6,1 % |
| `REING_7D` | LASSO | al azar 3 | 0,0555 | 4,9 % (4,2 % a 5,5 %) | +0,0093 (+0,0087 a +0,0099) | La A no la supera | la A es mejor | 4,0 % a 5,8 % |
| `REING_7D` | LASSO | al azar 4 | 0,0560 | 4,0 % (3,5 % a 4,6 %) | +0,0092 (+0,0086 a +0,0098) | La A no la supera | la A es mejor | 2,8 % a 5,1 % |
| `REING_7D` | LASSO | al azar 5 | 0,0554 | 5,0 % (4,4 % a 5,6 %) | +0,0091 (+0,0085 a +0,0097) | La A no la supera | la A es mejor | 4,2 % a 5,9 % |
| `REING_7D` | LASSO | sin códigos | 0,0553 | 5,1 % (4,5 % a 5,7 %) | +0,0100 (+0,0094 a +0,0106) | La A no la supera (solo informa) | la A es mejor | 4,2 % a 6,1 % |
| `REING_7D_CDM` | XGBoost | las más frecuentes | 0,0658 | 3,6 % (2,3 % a 4,8 %) | +0,0000 (−0,0005 a +0,0006) | La A no la supera | la A es mejor | 2,5 % a 4,1 % |
| `REING_7D_CDM` | XGBoost | al azar 1 | 0,0640 | 6,2 % (4,9 % a 7,4 %) | +0,0024 (+0,0020 a +0,0029) | La A no la supera | la A es mejor | 5,2 % a 7,3 % |
| `REING_7D_CDM` | XGBoost | al azar 2 | 0,0640 | 6,3 % (5,0 % a 7,5 %) | +0,0023 (+0,0019 a +0,0028) | La A no la supera | la A es mejor | 5,3 % a 7,6 % |
| `REING_7D_CDM` | XGBoost | al azar 3 | 0,0644 | 5,6 % (4,3 % a 6,9 %) | +0,0019 (+0,0014 a +0,0024) | La A no la supera | la A es mejor | 4,8 % a 6,2 % |
| `REING_7D_CDM` | XGBoost | al azar 4 | 0,0640 | 6,3 % (5,0 % a 7,5 %) | +0,0024 (+0,0019 a +0,0029) | La A no la supera | la A es mejor | 5,2 % a 7,5 % |
| `REING_7D_CDM` | XGBoost | al azar 5 | 0,0645 | 5,5 % (4,3 % a 6,6 %) | +0,0024 (+0,0020 a +0,0028) | La A no la supera | la A es mejor | 4,7 % a 6,7 % |
| `REING_7D_CDM` | XGBoost | sin códigos | 0,0641 | 6,0 % (4,9 % a 7,3 %) | +0,0024 (+0,0020 a +0,0029) | La A no la supera (solo informa) | la A es mejor | 5,2 % a 7,3 % |
| `REING_7D_CDM` | Random Forest | las más frecuentes | 0,0625 | 3,9 % (2,6 % a 5,1 %) | +0,0004 (−0,0008 a +0,0014) | La A no la supera | la A es mejor | 2,1 % a 5,1 % |
| `REING_7D_CDM` | Random Forest | al azar 1 | 0,0608 | 6,5 % (5,3 % a 7,6 %) | +0,0012 (+0,0001 a +0,0022) | La A no la supera | la A es mejor | 4,7 % a 7,4 % |
| `REING_7D_CDM` | Random Forest | al azar 2 | 0,0608 | 6,5 % (5,2 % a 7,7 %) | +0,0019 (+0,0008 a +0,0029) | La A no la supera | la A es mejor | 4,6 % a 9,2 % |
| `REING_7D_CDM` | Random Forest | al azar 3 | 0,0613 | 5,7 % (4,6 % a 6,9 %) | +0,0011 (+0,0001 a +0,0022) | La A no la supera | la A es mejor | 3,6 % a 7,6 % |
| `REING_7D_CDM` | Random Forest | al azar 4 | 0,0606 | 6,7 % (5,5 % a 7,9 %) | +0,0020 (+0,0010 a +0,0031) | La A no la supera | la A es mejor | 5,6 % a 8,2 % |
| `REING_7D_CDM` | Random Forest | al azar 5 | 0,0612 | 5,9 % (4,6 % a 7,1 %) | +0,0023 (+0,0013 a +0,0033) | La A no la supera | la A es mejor | 3,8 % a 8,2 % |
| `REING_7D_CDM` | Random Forest | sin códigos | 0,0605 | 6,9 % (5,6 % a 8,0 %) | +0,0023 (+0,0012 a +0,0032) | La A no la supera (solo informa) | la A es mejor | 5,4 % a 8,2 % |
| `REING_7D_CDM` | LASSO | las más frecuentes | 0,0438 | 9,6 % (8,2 % a 10,9 %) | +0,0052 (+0,0046 a +0,0058) | No se puede afirmar | la A es mejor | 8,4 % a 10,7 % |
| `REING_7D_CDM` | LASSO | al azar 1 | 0,0431 | 11,0 % (9,7 % a 12,4 %) | +0,0086 (+0,0079 a +0,0094) | No se puede afirmar | la A es mejor | 9,1 % a 12,7 % |
| `REING_7D_CDM` | LASSO | al azar 2 | 0,0431 | 11,1 % (9,7 % a 12,4 %) | +0,0087 (+0,0080 a +0,0095) | No se puede afirmar | la A es mejor | 9,1 % a 12,7 % |
| `REING_7D_CDM` | LASSO | al azar 3 | 0,0433 | 10,8 % (9,4 % a 12,1 %) | +0,0083 (+0,0076 a +0,0092) | No se puede afirmar | la A es mejor | 9,1 % a 12,5 % |
| `REING_7D_CDM` | LASSO | al azar 4 | 0,0431 | 11,1 % (9,8 % a 12,4 %) | +0,0089 (+0,0082 a +0,0097) | No se puede afirmar | la A es mejor | 9,2 % a 12,7 % |
| `REING_7D_CDM` | LASSO | al azar 5 | 0,0437 | 9,9 % (8,7 % a 11,2 %) | +0,0088 (+0,0081 a +0,0096) | No se puede afirmar | la A es mejor | 8,9 % a 10,9 % |
| `REING_7D_CDM` | LASSO | sin códigos | 0,0431 | 11,1 % (9,8 % a 12,5 %) | +0,0090 (+0,0083 a +0,0098) | No se puede afirmar (solo informa) | la A es mejor | 9,2 % a 12,6 % |
| `REING_30D` | XGBoost | las más frecuentes | 0,1903 | 0,4 % (0,1 % a 0,6 %) | −0,0005 (−0,0007 a −0,0002) | La A no la supera | la A es mejor | 0,0 % a 0,6 % |
| `REING_30D` | XGBoost | al azar 1 | 0,1853 | 3,0 % (2,7 % a 3,3 %) | +0,0041 (+0,0038 a +0,0044) | La A no la supera | la A es mejor | 2,8 % a 3,2 % |
| `REING_30D` | XGBoost | al azar 2 | 0,1857 | 2,8 % (2,5 % a 3,1 %) | +0,0043 (+0,0040 a +0,0046) | La A no la supera | la A es mejor | 2,5 % a 3,0 % |
| `REING_30D` | XGBoost | al azar 3 | 0,1849 | 3,2 % (2,9 % a 3,5 %) | +0,0045 (+0,0042 a +0,0048) | La A no la supera | la A es mejor | 2,9 % a 3,5 % |
| `REING_30D` | XGBoost | al azar 4 | 0,1850 | 3,1 % (2,8 % a 3,4 %) | +0,0047 (+0,0044 a +0,0050) | La A no la supera | la A es mejor | 2,9 % a 3,6 % |
| `REING_30D` | XGBoost | al azar 5 | 0,1849 | 3,2 % (2,9 % a 3,5 %) | +0,0045 (+0,0042 a +0,0048) | La A no la supera | la A es mejor | 3,0 % a 3,5 % |
| `REING_30D` | XGBoost | sin códigos | 0,1843 | 3,5 % (3,2 % a 3,9 %) | +0,0048 (+0,0044 a +0,0051) | La A no la supera (solo informa) | la A es mejor | 3,2 % a 3,9 % |
| `REING_30D` | Random Forest | las más frecuentes | 0,1834 | 0,6 % (0,4 % a 0,8 %) | +0,0005 (+0,0002 a +0,0008) | La A no la supera | la A es mejor | 0,4 % a 0,9 % |
| `REING_30D` | Random Forest | al azar 1 | 0,1797 | 2,7 % (2,4 % a 2,9 %) | +0,0044 (+0,0040 a +0,0047) | La A no la supera | la A es mejor | 2,3 % a 2,8 % |
| `REING_30D` | Random Forest | al azar 2 | 0,1795 | 2,8 % (2,5 % a 3,0 %) | +0,0046 (+0,0042 a +0,0050) | La A no la supera | la A es mejor | 2,3 % a 3,2 % |
| `REING_30D` | Random Forest | al azar 3 | 0,1789 | 3,1 % (2,9 % a 3,3 %) | +0,0052 (+0,0048 a +0,0056) | La A no la supera | la A es mejor | 2,8 % a 3,3 % |
| `REING_30D` | Random Forest | al azar 4 | 0,1790 | 3,1 % (2,8 % a 3,3 %) | +0,0052 (+0,0048 a +0,0055) | La A no la supera | la A es mejor | 2,6 % a 3,5 % |
| `REING_30D` | Random Forest | al azar 5 | 0,1791 | 3,0 % (2,7 % a 3,2 %) | +0,0049 (+0,0045 a +0,0052) | La A no la supera | la A es mejor | 2,5 % a 3,4 % |
| `REING_30D` | Random Forest | sin códigos | 0,1781 | 3,5 % (3,3 % a 3,8 %) | +0,0064 (+0,0060 a +0,0067) | La A no la supera (solo informa) | la A es mejor | 3,2 % a 3,9 % |
| `REING_30D` | LASSO | las más frecuentes | 0,1666 | 1,3 % (1,0 % a 1,5 %) | +0,0006 (+0,0003 a +0,0008) | La A no la supera | la A es mejor | 0,8 % a 1,8 % |
| `REING_30D` | LASSO | al azar 1 | 0,1617 | 4,2 % (3,8 % a 4,5 %) | +0,0079 (+0,0076 a +0,0083) | La A no la supera | la A es mejor | 3,8 % a 4,6 % |
| `REING_30D` | LASSO | al azar 2 | 0,1604 | 4,9 % (4,6 % a 5,3 %) | +0,0107 (+0,0104 a +0,0111) | La A no la supera | la A es mejor | 4,4 % a 5,6 % |
| `REING_30D` | LASSO | al azar 3 | 0,1607 | 4,7 % (4,4 % a 5,1 %) | +0,0103 (+0,0099 a +0,0106) | La A no la supera | la A es mejor | 4,0 % a 5,1 % |
| `REING_30D` | LASSO | al azar 4 | 0,1602 | 5,0 % (4,7 % a 5,4 %) | +0,0114 (+0,0110 a +0,0117) | La A no la supera | la A es mejor | 4,4 % a 5,5 % |
| `REING_30D` | LASSO | al azar 5 | 0,1604 | 4,9 % (4,6 % a 5,3 %) | +0,0105 (+0,0101 a +0,0109) | La A no la supera | la A es mejor | 4,6 % a 5,3 % |
| `REING_30D` | LASSO | sin códigos | 0,1592 | 5,6 % (5,3 % a 6,0 %) | +0,0130 (+0,0126 a +0,0133) | La A no la supera (solo informa) | la A es mejor | 5,1 % a 6,1 % |
| `REING_30D_CDM` | XGBoost | las más frecuentes | 0,1436 | 2,4 % (1,8 % a 3,1 %) | +0,0005 (+0,0001 a +0,0009) | La A no la supera | la A es mejor | 2,0 % a 3,0 % |
| `REING_30D_CDM` | XGBoost | al azar 1 | 0,1390 | 5,5 % (4,9 % a 6,2 %) | +0,0041 (+0,0037 a +0,0044) | La A no la supera | la A es mejor | 4,4 % a 6,2 % |
| `REING_30D_CDM` | XGBoost | al azar 2 | 0,1390 | 5,5 % (4,9 % a 6,2 %) | +0,0042 (+0,0038 a +0,0046) | La A no la supera | la A es mejor | 4,1 % a 6,0 % |
| `REING_30D_CDM` | XGBoost | al azar 3 | 0,1395 | 5,1 % (4,5 % a 5,8 %) | +0,0041 (+0,0037 a +0,0044) | La A no la supera | la A es mejor | 3,8 % a 6,0 % |
| `REING_30D_CDM` | XGBoost | al azar 4 | 0,1397 | 5,1 % (4,5 % a 5,7 %) | +0,0042 (+0,0038 a +0,0046) | La A no la supera | la A es mejor | 3,9 % a 5,9 % |
| `REING_30D_CDM` | XGBoost | al azar 5 | 0,1396 | 5,1 % (4,5 % a 5,8 %) | +0,0036 (+0,0033 a +0,0040) | La A no la supera | la A es mejor | 3,6 % a 6,0 % |
| `REING_30D_CDM` | XGBoost | sin códigos | 0,1386 | 5,8 % (5,2 % a 6,5 %) | +0,0044 (+0,0040 a +0,0047) | La A no la supera (solo informa) | la A es mejor | 4,7 % a 6,7 % |
| `REING_30D_CDM` | Random Forest | las más frecuentes | 0,1366 | 2,9 % (2,5 % a 3,4 %) | +0,0026 (+0,0020 a +0,0031) | La A no la supera | la A es mejor | 2,6 % a 3,6 % |
| `REING_30D_CDM` | Random Forest | al azar 1 | 0,1330 | 5,5 % (5,0 % a 6,0 %) | +0,0052 (+0,0046 a +0,0057) | La A no la supera | la A es mejor | 3,9 % a 6,5 % |
| `REING_30D_CDM` | Random Forest | al azar 2 | 0,1327 | 5,7 % (5,2 % a 6,2 %) | +0,0048 (+0,0042 a +0,0053) | La A no la supera | la A es mejor | 4,9 % a 6,6 % |
| `REING_30D_CDM` | Random Forest | al azar 3 | 0,1335 | 5,1 % (4,6 % a 5,6 %) | +0,0048 (+0,0042 a +0,0053) | La A no la supera | la A es mejor | 4,3 % a 5,9 % |
| `REING_30D_CDM` | Random Forest | al azar 4 | 0,1334 | 5,2 % (4,7 % a 5,6 %) | +0,0050 (+0,0044 a +0,0055) | La A no la supera | la A es mejor | 4,3 % a 5,6 % |
| `REING_30D_CDM` | Random Forest | al azar 5 | 0,1337 | 5,0 % (4,5 % a 5,5 %) | +0,0043 (+0,0037 a +0,0048) | La A no la supera | la A es mejor | 4,5 % a 6,0 % |
| `REING_30D_CDM` | Random Forest | sin códigos | 0,1324 | 5,9 % (5,4 % a 6,4 %) | +0,0057 (+0,0052 a +0,0063) | La A no la supera (solo informa) | la A es mejor | 4,9 % a 7,1 % |
| `REING_30D_CDM` | LASSO | las más frecuentes | 0,1151 | 5,4 % (4,8 % a 6,0 %) | +0,0035 (+0,0031 a +0,0039) | La A no la supera | la A es mejor | 5,0 % a 5,9 % |
| `REING_30D_CDM` | LASSO | al azar 1 | 0,1109 | 8,9 % (8,3 % a 9,5 %) | +0,0146 (+0,0140 a +0,0152) | La A no la supera | la A es mejor | 8,3 % a 9,6 % |
| `REING_30D_CDM` | LASSO | al azar 2 | 0,1107 | 9,0 % (8,4 % a 9,7 %) | +0,0145 (+0,0139 a +0,0151) | La A no la supera | la A es mejor | 8,6 % a 9,6 % |
| `REING_30D_CDM` | LASSO | al azar 3 | 0,1111 | 8,7 % (8,1 % a 9,3 %) | +0,0146 (+0,0140 a +0,0152) | La A no la supera | la A es mejor | 8,1 % a 9,4 % |
| `REING_30D_CDM` | LASSO | al azar 4 | 0,1111 | 8,7 % (8,1 % a 9,3 %) | +0,0141 (+0,0135 a +0,0147) | La A no la supera | la A es mejor | 7,7 % a 9,2 % |
| `REING_30D_CDM` | LASSO | al azar 5 | 0,1113 | 8,6 % (8,0 % a 9,2 %) | +0,0136 (+0,0130 a +0,0142) | La A no la supera | la A es mejor | 8,0 % a 9,1 % |
| `REING_30D_CDM` | LASSO | sin códigos | 0,1104 | 9,3 % (8,7 % a 10,0 %) | +0,0156 (+0,0150 a +0,0162) | La A no la supera (solo informa) | la A es mejor | 8,7 % a 9,9 % |

Ninguna lista de referencia es mejor que la A más allá del margen.

## 4. Paso 4: los subconjuntos frente al modelo completo (D79)

Cuánto cae cada modelo restringido a un subconjunto desde el modelo completo, con la regla de D64. El subconjunto estable es K10 (D78); de K10 a K30 se ve cuántas variables hacen falta. Es una cifra algo optimista, porque los subconjuntos salieron de estos mismos pliegues: la oficial es la del conjunto de prueba en la 4.1.

**`REING_7D`, XGBoost**

| Subconjunto | AUPRC | Caída de la AUPRC (% relativo) | Caída del AUROC (puntos) | Intercepto | Pendiente | Casos en 0 | Veredicto | Lectura | En las vueltas (% relativo) |
|---|---|---|---|---|---|---|---|---|---|
| Modelo completo | 0,0748 | — | — | +0,005 | 1,04 | 0 | — | — | — |
| K10 (el estable) | 0,0686 | 8,2 % (7,2 % a 9,2 %) | +0,0108 (+0,0101 a +0,0116) | +0,003 | 1,02 | 0 | No pierde | el completo es mejor | 6,5 % a 9,1 % |
| K15 | 0,0698 | 6,6 % (5,8 % a 7,5 %) | +0,0086 (+0,0079 a +0,0092) | +0,003 | 1,03 | 0 | No pierde | el completo es mejor | 5,9 % a 7,2 % |
| K20 | 0,0727 | 2,7 % (2,1 % a 3,4 %) | +0,0050 (+0,0044 a +0,0055) | +0,004 | 1,03 | 0 | No pierde | el completo es mejor | 2,0 % a 3,6 % |
| K25 | 0,0731 | 2,2 % (1,6 % a 2,9 %) | +0,0046 (+0,0041 a +0,0051) | +0,004 | 1,03 | 0 | No pierde | el completo es mejor | 1,7 % a 3,2 % |
| K30 | 0,0738 | 1,4 % (0,8 % a 1,9 %) | +0,0037 (+0,0033 a +0,0042) | +0,005 | 1,03 | 0 | No pierde | el completo es mejor | 0,8 % a 2,3 % |
| NUCLEO | 0,0686 | 8,2 % (7,2 % a 9,2 %) | +0,0108 (+0,0101 a +0,0116) | +0,003 | 1,02 | 0 | No pierde | el completo es mejor | 6,5 % a 9,1 % |
| AMPLIADO | 0,0686 | 8,2 % (7,2 % a 9,2 %) | +0,0108 (+0,0101 a +0,0116) | +0,003 | 1,02 | 0 | No pierde | el completo es mejor | 6,5 % a 9,1 % |

**`REING_7D`, Random Forest**

| Subconjunto | AUPRC | Caída de la AUPRC (% relativo) | Caída del AUROC (puntos) | Intercepto | Pendiente | Casos en 0 | Veredicto | Lectura | En las vueltas (% relativo) |
|---|---|---|---|---|---|---|---|---|---|
| Modelo completo | 0,0714 | — | — | −0,002 | 1,02 | 423 | — | — | — |
| K10 (el estable) | 0,0662 | 7,2 % (6,3 % a 8,1 %) | +0,0097 (+0,0086 a +0,0108) | −0,000 | 0,93 | 50 | No pierde | el completo es mejor | 6,0 % a 8,3 % |
| K15 | 0,0679 | 4,8 % (4,0 % a 5,5 %) | +0,0060 (+0,0050 a +0,0069) | −0,000 | 0,99 | 30 | No pierde | el completo es mejor | 4,0 % a 5,7 % |
| K20 | 0,0700 | 1,9 % (1,3 % a 2,5 %) | +0,0034 (+0,0025 a +0,0042) | −0,000 | 1,00 | 92 | No pierde | el completo es mejor | 0,7 % a 3,7 % |
| K25 | 0,0700 | 1,9 % (1,3 % a 2,5 %) | +0,0040 (+0,0033 a +0,0048) | −0,001 | 1,01 | 189 | No pierde | el completo es mejor | 1,4 % a 3,0 % |
| K30 | 0,0702 | 1,7 % (1,1 % a 2,2 %) | +0,0041 (+0,0033 a +0,0049) | −0,001 | 1,01 | 354 | No pierde | el completo es mejor | 1,4 % a 2,8 % |
| NUCLEO | 0,0662 | 7,2 % (6,3 % a 8,1 %) | +0,0097 (+0,0086 a +0,0108) | −0,000 | 0,93 | 50 | No pierde | el completo es mejor | 6,0 % a 8,3 % |
| AMPLIADO | 0,0662 | 7,2 % (6,3 % a 8,1 %) | +0,0097 (+0,0086 a +0,0108) | −0,000 | 0,93 | 50 | No pierde | el completo es mejor | 6,0 % a 8,3 % |

**`REING_7D`, LASSO**

| Subconjunto | AUPRC | Caída de la AUPRC (% relativo) | Caída del AUROC (puntos) | Intercepto | Pendiente | Casos en 0 | Veredicto | Lectura | En las vueltas (% relativo) |
|---|---|---|---|---|---|---|---|---|---|
| Modelo completo | 0,0583 | — | — | +0,000 | 1,03 | 0 | — | — | — |
| K10 (el estable) | 0,0530 | 9,1 % (8,2 % a 10,1 %) | +0,0214 (+0,0205 a +0,0223) | +0,000 | 1,02 | 0 | Pierde | el completo es mejor | 7,7 % a 10,7 % |
| K15 | 0,0539 | 7,5 % (6,8 % a 8,2 %) | +0,0166 (+0,0158 a +0,0175) | +0,000 | 1,02 | 0 | No pierde | el completo es mejor | 6,9 % a 8,6 % |
| K20 | 0,0556 | 4,6 % (4,0 % a 5,2 %) | +0,0118 (+0,0112 a +0,0125) | +0,000 | 1,02 | 0 | No pierde | el completo es mejor | 3,5 % a 5,6 % |
| K25 | 0,0559 | 4,2 % (3,6 % a 4,7 %) | +0,0106 (+0,0099 a +0,0112) | +0,000 | 1,02 | 0 | No pierde | el completo es mejor | 3,2 % a 5,0 % |
| K30 | 0,0564 | 3,3 % (2,8 % a 3,8 %) | +0,0085 (+0,0080 a +0,0091) | +0,000 | 1,02 | 0 | No pierde | el completo es mejor | 2,5 % a 4,2 % |
| NUCLEO | 0,0530 | 9,1 % (8,2 % a 10,1 %) | +0,0214 (+0,0205 a +0,0223) | +0,000 | 1,02 | 0 | Pierde | el completo es mejor | 7,7 % a 10,7 % |
| AMPLIADO | 0,0530 | 9,1 % (8,2 % a 10,1 %) | +0,0214 (+0,0205 a +0,0223) | +0,000 | 1,02 | 0 | Pierde | el completo es mejor | 7,7 % a 10,7 % |

**`REING_7D_CDM`, XGBoost**

| Subconjunto | AUPRC | Caída de la AUPRC (% relativo) | Caída del AUROC (puntos) | Intercepto | Pendiente | Casos en 0 | Veredicto | Lectura | En las vueltas (% relativo) |
|---|---|---|---|---|---|---|---|---|---|
| Modelo completo | 0,0683 | — | — | +0,008 | 1,04 | 0 | — | — | — |
| K10 (el estable) | 0,0619 | 9,3 % (7,5 % a 11,1 %) | +0,0051 (+0,0043 a +0,0059) | +0,005 | 1,02 | 0 | No se puede afirmar | el completo es mejor | 8,6 % a 11,5 % |
| K15 | 0,0635 | 7,0 % (5,6 % a 8,4 %) | +0,0032 (+0,0025 a +0,0039) | +0,006 | 1,03 | 0 | No pierde | el completo es mejor | 5,7 % a 8,4 % |
| K20 | 0,0660 | 3,3 % (2,3 % a 4,4 %) | +0,0027 (+0,0021 a +0,0033) | +0,007 | 1,03 | 0 | No pierde | el completo es mejor | 2,4 % a 5,3 % |
| K25 | 0,0669 | 2,0 % (1,0 % a 3,0 %) | +0,0022 (+0,0017 a +0,0027) | +0,007 | 1,04 | 0 | No pierde | el completo es mejor | 1,4 % a 2,5 % |
| K30 | 0,0675 | 1,0 % (−0,0 % a 2,0 %) | +0,0019 (+0,0015 a +0,0024) | +0,007 | 1,04 | 0 | No pierde | no se distinguen | 0,2 % a 1,5 % |
| NUCLEO | 0,0619 | 9,3 % (7,5 % a 11,1 %) | +0,0051 (+0,0043 a +0,0059) | +0,005 | 1,02 | 0 | No se puede afirmar | el completo es mejor | 8,6 % a 11,5 % |
| AMPLIADO | 0,0619 | 9,3 % (7,5 % a 11,1 %) | +0,0051 (+0,0043 a +0,0059) | +0,005 | 1,02 | 0 | No se puede afirmar | el completo es mejor | 8,6 % a 11,5 % |

**`REING_7D_CDM`, Random Forest**

| Subconjunto | AUPRC | Caída de la AUPRC (% relativo) | Caída del AUROC (puntos) | Intercepto | Pendiente | Casos en 0 | Veredicto | Lectura | En las vueltas (% relativo) |
|---|---|---|---|---|---|---|---|---|---|
| Modelo completo | 0,0650 | — | — | −0,003 | 0,97 | 48.451 | — | — | — |
| K10 (el estable) | 0,0580 | 10,8 % (9,1 % a 12,6 %) | +0,0042 (+0,0028 a +0,0056) | +0,000 | 0,85 | 37.750 | No se puede afirmar | el completo es mejor | 8,0 % a 14,4 % |
| K15 | 0,0601 | 7,6 % (6,2 % a 9,0 %) | +0,0010 (−0,0001 a +0,0022) | −0,001 | 0,91 | 24.678 | No pierde | el completo es mejor | 5,9 % a 9,2 % |
| K20 | 0,0628 | 3,4 % (2,3 % a 4,4 %) | +0,0007 (−0,0005 a +0,0018) | −0,001 | 0,94 | 27.827 | No pierde | el completo es mejor | 2,1 % a 5,7 % |
| K25 | 0,0637 | 2,0 % (1,2 % a 2,9 %) | +0,0005 (−0,0005 a +0,0017) | −0,001 | 0,95 | 28.603 | No pierde | el completo es mejor | 0,9 % a 3,6 % |
| K30 | 0,0640 | 1,6 % (0,7 % a 2,4 %) | +0,0012 (+0,0003 a +0,0022) | −0,003 | 0,95 | 44.434 | No pierde | el completo es mejor | 0,6 % a 2,8 % |
| NUCLEO | 0,0580 | 10,8 % (9,1 % a 12,6 %) | +0,0042 (+0,0028 a +0,0056) | +0,000 | 0,85 | 37.750 | No se puede afirmar | el completo es mejor | 8,0 % a 14,4 % |
| AMPLIADO | 0,0580 | 10,8 % (9,1 % a 12,6 %) | +0,0042 (+0,0028 a +0,0056) | +0,000 | 0,85 | 37.750 | No se puede afirmar | el completo es mejor | 8,0 % a 14,4 % |

**`REING_7D_CDM`, LASSO**

| Subconjunto | AUPRC | Caída de la AUPRC (% relativo) | Caída del AUROC (puntos) | Intercepto | Pendiente | Casos en 0 | Veredicto | Lectura | En las vueltas (% relativo) |
|---|---|---|---|---|---|---|---|---|---|
| Modelo completo | 0,0485 | — | — | +0,001 | 1,04 | 0 | — | — | — |
| K10 (el estable) | 0,0422 | 12,9 % (11,5 % a 14,4 %) | +0,0165 (+0,0156 a +0,0175) | +0,000 | 1,04 | 0 | Pierde | el completo es mejor | 10,7 % a 14,2 % |
| K15 | 0,0430 | 11,3 % (9,9 % a 12,7 %) | +0,0118 (+0,0110 a +0,0126) | +0,000 | 1,04 | 0 | No se puede afirmar | el completo es mejor | 9,8 % a 12,5 % |
| K20 | 0,0453 | 6,6 % (5,4 % a 7,6 %) | +0,0100 (+0,0092 a +0,0107) | +0,000 | 1,04 | 0 | No pierde | el completo es mejor | 5,6 % a 7,2 % |
| K25 | 0,0460 | 5,1 % (4,1 % a 6,1 %) | +0,0091 (+0,0084 a +0,0099) | +0,000 | 1,04 | 0 | No pierde | el completo es mejor | 4,0 % a 5,8 % |
| K30 | 0,0461 | 4,9 % (4,0 % a 5,9 %) | +0,0080 (+0,0074 a +0,0087) | +0,000 | 1,04 | 0 | No pierde | el completo es mejor | 3,5 % a 5,5 % |
| NUCLEO | 0,0422 | 12,9 % (11,5 % a 14,4 %) | +0,0165 (+0,0156 a +0,0175) | +0,000 | 1,04 | 0 | Pierde | el completo es mejor | 10,7 % a 14,2 % |
| AMPLIADO | 0,0422 | 12,9 % (11,5 % a 14,4 %) | +0,0165 (+0,0156 a +0,0175) | +0,000 | 1,04 | 0 | Pierde | el completo es mejor | 10,7 % a 14,2 % |

**`REING_30D`, XGBoost**

| Subconjunto | AUPRC | Caída de la AUPRC (% relativo) | Caída del AUROC (puntos) | Intercepto | Pendiente | Casos en 0 | Veredicto | Lectura | En las vueltas (% relativo) |
|---|---|---|---|---|---|---|---|---|---|
| Modelo completo | 0,1910 | — | — | +0,011 | 1,02 | 0 | — | — | — |
| K10 (el estable) | 0,1778 | 6,9 % (6,5 % a 7,3 %) | +0,0113 (+0,0109 a +0,0117) | +0,006 | 1,00 | 0 | No pierde | el completo es mejor | 5,7 % a 7,8 % |
| K15 | 0,1829 | 4,2 % (3,9 % a 4,6 %) | +0,0060 (+0,0057 a +0,0064) | +0,007 | 1,00 | 0 | No pierde | el completo es mejor | 3,8 % a 4,6 % |
| K20 | 0,1840 | 3,7 % (3,4 % a 4,0 %) | +0,0051 (+0,0048 a +0,0054) | +0,008 | 1,00 | 0 | No pierde | el completo es mejor | 3,4 % a 4,1 % |
| K25 | 0,1841 | 3,6 % (3,3 % a 3,9 %) | +0,0048 (+0,0045 a +0,0051) | +0,008 | 1,00 | 0 | No pierde | el completo es mejor | 3,3 % a 4,0 % |
| K30 | 0,1857 | 2,8 % (2,4 % a 3,1 %) | +0,0041 (+0,0038 a +0,0044) | +0,009 | 1,00 | 0 | No pierde | el completo es mejor | 2,6 % a 2,9 % |
| NUCLEO | 0,1779 | 6,9 % (6,4 % a 7,2 %) | +0,0114 (+0,0110 a +0,0118) | +0,006 | 1,00 | 0 | No pierde | el completo es mejor | 6,0 % a 7,9 % |
| AMPLIADO | 0,1779 | 6,9 % (6,4 % a 7,2 %) | +0,0114 (+0,0110 a +0,0118) | +0,006 | 1,00 | 0 | No pierde | el completo es mejor | 6,0 % a 7,9 % |

**`REING_30D`, Random Forest**

| Subconjunto | AUPRC | Caída de la AUPRC (% relativo) | Caída del AUROC (puntos) | Intercepto | Pendiente | Casos en 0 | Veredicto | Lectura | En las vueltas (% relativo) |
|---|---|---|---|---|---|---|---|---|---|
| Modelo completo | 0,1846 | — | — | −0,004 | 1,03 | 224 | — | — | — |
| K10 (el estable) | 0,1715 | 7,1 % (6,8 % a 7,4 %) | +0,0150 (+0,0145 a +0,0155) | −0,002 | 0,91 | 46 | No pierde | el completo es mejor | 6,8 % a 7,8 % |
| K15 | 0,1775 | 3,8 % (3,6 % a 4,1 %) | +0,0071 (+0,0067 a +0,0075) | −0,003 | 0,98 | 150 | No pierde | el completo es mejor | 3,4 % a 4,0 % |
| K20 | 0,1781 | 3,5 % (3,3 % a 3,8 %) | +0,0066 (+0,0062 a +0,0070) | −0,005 | 0,98 | 239 | No pierde | el completo es mejor | 3,0 % a 4,0 % |
| K25 | 0,1788 | 3,1 % (2,9 % a 3,4 %) | +0,0060 (+0,0056 a +0,0063) | −0,005 | 0,98 | 308 | No pierde | el completo es mejor | 2,7 % a 3,3 % |
| K30 | 0,1800 | 2,5 % (2,2 % a 2,7 %) | +0,0049 (+0,0045 a +0,0053) | −0,005 | 0,99 | 331 | No pierde | el completo es mejor | 2,0 % a 2,8 % |
| NUCLEO | 0,1720 | 6,8 % (6,5 % a 7,2 %) | +0,0149 (+0,0143 a +0,0154) | −0,001 | 0,91 | 74 | No pierde | el completo es mejor | 6,3 % a 7,7 % |
| AMPLIADO | 0,1720 | 6,8 % (6,5 % a 7,2 %) | +0,0149 (+0,0143 a +0,0154) | −0,001 | 0,91 | 74 | No pierde | el completo es mejor | 6,3 % a 7,7 % |

**`REING_30D`, LASSO**

| Subconjunto | AUPRC | Caída de la AUPRC (% relativo) | Caída del AUROC (puntos) | Intercepto | Pendiente | Casos en 0 | Veredicto | Lectura | En las vueltas (% relativo) |
|---|---|---|---|---|---|---|---|---|---|
| Modelo completo | 0,1687 | — | — | +0,000 | 1,03 | 0 | — | — | — |
| K10 (el estable) | 0,1526 | 9,6 % (9,0 % a 10,1 %) | +0,0241 (+0,0235 a +0,0246) | +0,000 | 1,02 | 0 | Pierde | el completo es mejor | 8,6 % a 10,6 % |
| K15 | 0,1582 | 6,2 % (5,8 % a 6,6 %) | +0,0148 (+0,0144 a +0,0151) | +0,000 | 1,02 | 0 | No pierde | el completo es mejor | 5,8 % a 6,7 % |
| K20 | 0,1590 | 5,8 % (5,4 % a 6,1 %) | +0,0129 (+0,0125 a +0,0132) | +0,000 | 1,02 | 0 | No pierde | el completo es mejor | 5,2 % a 6,3 % |
| K25 | 0,1598 | 5,3 % (4,9 % a 5,6 %) | +0,0108 (+0,0105 a +0,0112) | +0,000 | 1,02 | 0 | No pierde | el completo es mejor | 4,8 % a 5,8 % |
| K30 | 0,1614 | 4,3 % (4,0 % a 4,7 %) | +0,0094 (+0,0091 a +0,0097) | +0,000 | 1,02 | 0 | No pierde | el completo es mejor | 3,8 % a 4,8 % |
| NUCLEO | 0,1523 | 9,7 % (9,2 % a 10,2 %) | +0,0242 (+0,0237 a +0,0247) | +0,000 | 1,02 | 0 | Pierde | el completo es mejor | 8,7 % a 10,7 % |
| AMPLIADO | 0,1523 | 9,7 % (9,2 % a 10,2 %) | +0,0242 (+0,0237 a +0,0247) | +0,000 | 1,02 | 0 | Pierde | el completo es mejor | 8,7 % a 10,7 % |

**`REING_30D_CDM`, XGBoost**

| Subconjunto | AUPRC | Caída de la AUPRC (% relativo) | Caída del AUROC (puntos) | Intercepto | Pendiente | Casos en 0 | Veredicto | Lectura | En las vueltas (% relativo) |
|---|---|---|---|---|---|---|---|---|---|
| Modelo completo | 0,1471 | — | — | +0,018 | 1,02 | 0 | — | — | — |
| K10 (el estable) | 0,1345 | 8,6 % (7,9 % a 9,3 %) | +0,0080 (+0,0075 a +0,0085) | +0,012 | 1,00 | 0 | No pierde | el completo es mejor | 6,8 % a 9,4 % |
| K15 | 0,1364 | 7,3 % (6,6 % a 8,0 %) | +0,0066 (+0,0060 a +0,0070) | +0,012 | 1,00 | 0 | No pierde | el completo es mejor | 6,1 % a 7,7 % |
| K20 | 0,1384 | 5,9 % (5,3 % a 6,6 %) | +0,0046 (+0,0042 a +0,0050) | +0,015 | 1,00 | 0 | No pierde | el completo es mejor | 4,2 % a 6,9 % |
| K25 | 0,1401 | 4,8 % (4,2 % a 5,4 %) | +0,0039 (+0,0035 a +0,0043) | +0,015 | 1,01 | 0 | No pierde | el completo es mejor | 3,8 % a 5,7 % |
| K30 | 0,1414 | 3,9 % (3,4 % a 4,4 %) | +0,0037 (+0,0033 a +0,0041) | +0,015 | 1,01 | 0 | No pierde | el completo es mejor | 3,3 % a 4,5 % |
| NUCLEO | 0,1351 | 8,2 % (7,5 % a 8,9 %) | +0,0079 (+0,0073 a +0,0084) | +0,012 | 0,99 | 0 | No pierde | el completo es mejor | 6,9 % a 8,8 % |
| AMPLIADO | 0,1351 | 8,2 % (7,5 % a 8,9 %) | +0,0079 (+0,0073 a +0,0084) | +0,012 | 0,99 | 0 | No pierde | el completo es mejor | 6,9 % a 8,8 % |

**`REING_30D_CDM`, Random Forest**

| Subconjunto | AUPRC | Caída de la AUPRC (% relativo) | Caída del AUROC (puntos) | Intercepto | Pendiente | Casos en 0 | Veredicto | Lectura | En las vueltas (% relativo) |
|---|---|---|---|---|---|---|---|---|---|
| Modelo completo | 0,1407 | — | — | −0,005 | 1,03 | 19.778 | — | — | — |
| K10 (el estable) | 0,1283 | 8,8 % (8,2 % a 9,4 %) | +0,0092 (+0,0085 a +0,0100) | −0,001 | 0,90 | 21.377 | No pierde | el completo es mejor | 7,9 % a 9,4 % |
| K15 | 0,1309 | 7,0 % (6,4 % a 7,5 %) | +0,0068 (+0,0061 a +0,0076) | −0,001 | 0,95 | 6.363 | No pierde | el completo es mejor | 5,5 % a 8,1 % |
| K20 | 0,1323 | 6,0 % (5,5 % a 6,5 %) | +0,0059 (+0,0053 a +0,0065) | −0,004 | 0,99 | 18.303 | No pierde | el completo es mejor | 5,0 % a 7,3 % |
| K25 | 0,1347 | 4,3 % (3,8 % a 4,8 %) | +0,0048 (+0,0042 a +0,0054) | −0,004 | 1,00 | 15.764 | No pierde | el completo es mejor | 3,5 % a 4,7 % |
| K30 | 0,1361 | 3,3 % (2,8 % a 3,7 %) | +0,0045 (+0,0039 a +0,0051) | −0,004 | 0,99 | 17.823 | No pierde | el completo es mejor | 2,5 % a 3,8 % |
| NUCLEO | 0,1287 | 8,5 % (7,9 % a 9,1 %) | +0,0090 (+0,0082 a +0,0098) | +0,000 | 0,90 | 20.270 | No pierde | el completo es mejor | 7,4 % a 9,5 % |
| AMPLIADO | 0,1287 | 8,5 % (7,9 % a 9,1 %) | +0,0090 (+0,0082 a +0,0098) | +0,000 | 0,90 | 20.270 | No pierde | el completo es mejor | 7,4 % a 9,5 % |

**`REING_30D_CDM`, LASSO**

| Subconjunto | AUPRC | Caída de la AUPRC (% relativo) | Caída del AUROC (puntos) | Intercepto | Pendiente | Casos en 0 | Veredicto | Lectura | En las vueltas (% relativo) |
|---|---|---|---|---|---|---|---|---|---|
| Modelo completo | 0,1217 | — | — | +0,000 | 1,04 | 0 | — | — | — |
| K10 (el estable) | 0,1082 | 11,1 % (10,4 % a 11,9 %) | +0,0225 (+0,0217 a +0,0232) | +0,000 | 1,03 | 0 | Pierde | el completo es mejor | 9,9 % a 12,0 % |
| K15 | 0,1094 | 10,1 % (9,4 % a 10,8 %) | +0,0190 (+0,0183 a +0,0197) | +0,000 | 1,04 | 0 | No se puede afirmar | el completo es mejor | 9,2 % a 10,9 % |
| K20 | 0,1109 | 8,9 % (8,3 % a 9,6 %) | +0,0136 (+0,0131 a +0,0141) | +0,000 | 1,04 | 0 | No pierde | el completo es mejor | 8,4 % a 9,5 % |
| K25 | 0,1120 | 8,0 % (7,4 % a 8,6 %) | +0,0113 (+0,0108 a +0,0118) | +0,000 | 1,04 | 0 | No pierde | el completo es mejor | 7,3 % a 9,1 % |
| K30 | 0,1138 | 6,5 % (6,0 % a 7,1 %) | +0,0109 (+0,0105 a +0,0114) | +0,000 | 1,04 | 0 | No pierde | el completo es mejor | 5,9 % a 7,6 % |
| NUCLEO | 0,1081 | 11,2 % (10,6 % a 12,0 %) | +0,0227 (+0,0219 a +0,0234) | +0,000 | 1,03 | 0 | Pierde | el completo es mejor | 9,9 % a 12,0 % |
| AMPLIADO | 0,1081 | 11,2 % (10,6 % a 12,0 %) | +0,0227 (+0,0219 a +0,0234) | +0,000 | 1,03 | 0 | Pierde | el completo es mejor | 9,9 % a 12,0 % |

**El subconjunto estable pierde, y se lleva al profesor guía antes de la 4.1 (D79):** `REING_7D` con LASSO; `REING_7D_CDM` con LASSO; `REING_30D` con LASSO; `REING_30D_CDM` con LASSO.

## 5. La A sin hospital (solo informa, como H44)

Cuánto cae la A sin el hospital desde la A con hospital, con los valores ajustados, y la misma caída de la 3.2.

| Variable | Modelo | Caída de la AUPRC (% relativo) | En la 3.2 (% relativo) | Caída del AUROC (puntos) | En la 3.2 (puntos) | Veredicto | Lectura |
|---|---|---|---|---|---|---|---|
| `REING_7D` | XGBoost | 1,7 % (1,2 % a 2,2 %) | 1,5 % (0,6 % a 2,3 %) | +0,0024 (+0,0020 a +0,0027) | +0,0024 (+0,0017 a +0,0030) | No pierde (solo informa) | con hospital es mejor |
| `REING_7D` | Random Forest | 2,2 % (1,7 % a 2,7 %) | 0,8 % (−0,1 % a 1,6 %) | +0,0029 (+0,0022 a +0,0036) | +0,0018 (+0,0006 a +0,0030) | No pierde (solo informa) | con hospital es mejor |
| `REING_7D` | LASSO | 1,5 % (1,2 % a 1,9 %) | 1,3 % (1,0 % a 1,7 %) | +0,0024 (+0,0021 a +0,0027) | +0,0024 (+0,0021 a +0,0028) | No pierde (solo informa) | con hospital es mejor |
| `REING_7D_CDM` | XGBoost | 1,7 % (0,9 % a 2,6 %) | 1,6 % (−0,3 % a 3,4 %) | +0,0017 (+0,0012 a +0,0021) | +0,0026 (+0,0017 a +0,0034) | No pierde (solo informa) | con hospital es mejor |
| `REING_7D_CDM` | Random Forest | 1,5 % (0,8 % a 2,3 %) | 3,5 % (2,1 % a 4,7 %) | +0,0012 (+0,0001 a +0,0021) | +0,0032 (+0,0014 a +0,0049) | No pierde (solo informa) | con hospital es mejor |
| `REING_7D_CDM` | LASSO | 1,4 % (1,0 % a 1,8 %) | 1,4 % (1,0 % a 1,8 %) | +0,0019 (+0,0016 a +0,0023) | +0,0022 (+0,0017 a +0,0027) | No pierde (solo informa) | con hospital es mejor |
| `REING_30D` | XGBoost | 0,8 % (0,6 % a 1,0 %) | 0,8 % (0,6 % a 1,1 %) | +0,0013 (+0,0011 a +0,0014) | +0,0007 (+0,0005 a +0,0009) | No pierde (solo informa) | con hospital es mejor |
| `REING_30D` | Random Forest | 0,6 % (0,4 % a 0,8 %) | 0,7 % (0,3 % a 1,0 %) | +0,0011 (+0,0008 a +0,0014) | +0,0008 (+0,0004 a +0,0013) | No pierde (solo informa) | con hospital es mejor |
| `REING_30D` | LASSO | 0,9 % (0,8 % a 1,0 %) | 0,9 % (0,8 % a 1,1 %) | +0,0011 (+0,0010 a +0,0013) | +0,0012 (+0,0010 a +0,0013) | No pierde (solo informa) | con hospital es mejor |
| `REING_30D_CDM` | XGBoost | 1,0 % (0,7 % a 1,4 %) | 0,5 % (−0,0 % a 1,0 %) | +0,0011 (+0,0008 a +0,0013) | +0,0003 (−0,0001 a +0,0007) | No pierde (solo informa) | con hospital es mejor |
| `REING_30D_CDM` | Random Forest | 0,7 % (0,4 % a 1,0 %) | 0,6 % (0,0 % a 1,2 %) | +0,0006 (+0,0002 a +0,0011) | +0,0003 (−0,0005 a +0,0010) | No pierde (solo informa) | con hospital es mejor |
| `REING_30D_CDM` | LASSO | 0,6 % (0,5 % a 0,7 %) | 0,8 % (0,6 % a 0,9 %) | +0,0008 (+0,0007 a +0,0009) | +0,0010 (+0,0008 a +0,0011) | No pierde (solo informa) | con hospital es mejor |

## 6. La A ajustada frente a la A de la 3.2 (solo informa)

La mejora de ajustar los hiperparámetros, de a pares con los mismos remuestreos por paciente. La A ajustada tiene a su favor que sus valores se eligieron con estos mismos pliegues (D70 y D74): con XGBoost, a lo más 1,2 % de AUPRC en `REING_7D_CDM`, 0,6 % en `REING_7D`, 0,4 % en `REING_30D_CDM` y 0,2 % en `REING_30D`; con los tres modelos, entre 0,1 % y 1,2 %. Una ventaja más chica que eso no muestra que ajustar haya servido.

| Variable | Modelo | AUPRC en la 3.2 | AUPRC ajustada | Mejora de la AUPRC (% relativo) | Mejora del AUROC (puntos) | Lectura | Pendiente en la 3.2 y ajustada | Casos en 0 en la 3.2 y ajustada |
|---|---|---|---|---|---|---|---|---|
| `REING_7D` | XGBoost | 0,0678 | 0,0748 | 10,3 % (9,2 % a 11,4 %) | +0,0084 (+0,0078 a +0,0089) | la ajustada es mejor | 0,96 y 1,04 | 0 y 0 |
| `REING_7D` | Random Forest | 0,0639 | 0,0714 | 11,7 % (10,5 % a 13,0 %) | +0,0235 (+0,0225 a +0,0247) | la ajustada es mejor | 0,63 y 1,02 | 251.693 y 423 |
| `REING_7D` | LASSO | 0,0582 | 0,0583 | 0,2 % (0,0 % a 0,5 %) | −0,0002 (−0,0005 a +0,0001) | la ajustada es mejor | 0,98 y 1,03 | 0 y 0 |
| `REING_7D_CDM` | XGBoost | 0,0596 | 0,0683 | 14,6 % (12,6 % a 16,7 %) | +0,0092 (+0,0084 a +0,0100) | la ajustada es mejor | 0,95 y 1,04 | 0 y 0 |
| `REING_7D_CDM` | Random Forest | 0,0571 | 0,0650 | 13,8 % (11,8 % a 15,8 %) | +0,0272 (+0,0257 a +0,0288) | la ajustada es mejor | 0,63 y 0,97 | 455.804 y 48.451 |
| `REING_7D_CDM` | LASSO | 0,0486 | 0,0485 | −0,1 % (−0,7 % a 0,5 %) | −0,0007 (−0,0012 a −0,0002) | no se distinguen | 0,98 y 1,04 | 0 y 0 |
| `REING_30D` | XGBoost | 0,1812 | 0,1910 | 5,4 % (5,0 % a 5,8 %) | +0,0085 (+0,0082 a +0,0087) | la ajustada es mejor | 1,00 y 1,02 | 0 y 0 |
| `REING_30D` | Random Forest | 0,1782 | 0,1846 | 3,6 % (3,2 % a 4,0 %) | +0,0096 (+0,0091 a +0,0100) | la ajustada es mejor | 0,89 y 1,03 | 56.622 y 224 |
| `REING_30D` | LASSO | 0,1687 | 0,1687 | −0,0 % (−0,1 % a 0,1 %) | −0,0004 (−0,0006 a −0,0003) | no se distinguen | 0,99 y 1,03 | 0 y 0 |
| `REING_30D_CDM` | XGBoost | 0,1359 | 0,1471 | 8,2 % (7,5 % a 9,0 %) | +0,0105 (+0,0100 a +0,0109) | la ajustada es mejor | 1,00 y 1,02 | 0 y 0 |
| `REING_30D_CDM` | Random Forest | 0,1333 | 0,1407 | 5,6 % (5,0 % a 6,2 %) | +0,0149 (+0,0142 a +0,0156) | la ajustada es mejor | 0,87 y 1,03 | 156.822 y 19.778 |
| `REING_30D_CDM` | LASSO | 0,1220 | 0,1217 | −0,3 % (−0,5 % a −0,1 %) | −0,0011 (−0,0013 a −0,0009) | la de la 3.2 es mejor | 0,99 y 1,04 | 0 y 0 |

## 7. Las métricas de cada tabla

Entre paréntesis, el intervalo de los remuestreos por paciente. El cociente es la AUPRC dividida por la prevalencia. Intercepto con el logit como offset (ideal 0) y pendiente (ideal 1) (D43). La última columna, los casos con probabilidad 0 y, entre paréntesis, cuántos reingresaron (D67).

| Variable | Modelo | Lista o subconjunto | Casos | AUPRC | Cociente | AUROC | Brier | Intercepto | Pendiente | Casos en 0 (reingresan) |
|---|---|---|---|---|---|---|---|---|---|---|
| `REING_7D` | XGBoost | A | 3.347.652 | 0,0748 (0,0729 a 0,0768) | 3,62 | 0,738 (0,736 a 0,740) | 0,0197 (0,0196 a 0,0199) | +0,005 (−0,002 a +0,013) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D` | Random Forest | A | 3.347.652 | 0,0714 (0,0695 a 0,0737) | 3,45 | 0,729 (0,728 a 0,731) | 0,0198 (0,0196 a 0,0199) | −0,002 (−0,009 a +0,006) | 1,02 (1,01 a 1,04) | 423 (0) |
| `REING_7D` | LASSO | A | 3.347.652 | 0,0583 (0,0570 a 0,0598) | 2,82 | 0,712 (0,711 a 0,715) | 0,0199 (0,0198 a 0,0201) | +0,000 (−0,007 a +0,009) | 1,03 (1,02 a 1,04) | 0 (0) |
| `REING_7D_CDM` | XGBoost | A | 2.855.319 | 0,0683 (0,0652 a 0,0716) | 5,39 | 0,776 (0,774 a 0,779) | 0,0121 (0,0120 a 0,0123) | +0,008 (−0,003 a +0,019) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D_CDM` | Random Forest | A | 2.855.319 | 0,0650 (0,0620 a 0,0683) | 5,13 | 0,759 (0,756 a 0,762) | 0,0122 (0,0121 a 0,0123) | −0,003 (−0,014 a +0,007) | 0,97 (0,95 a 0,98) | 48.451 (29) |
| `REING_7D_CDM` | LASSO | A | 2.855.319 | 0,0485 (0,0466 a 0,0507) | 3,83 | 0,739 (0,736 a 0,742) | 0,0123 (0,0122 a 0,0124) | +0,001 (−0,010 a +0,012) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_30D` | XGBoost | A | 3.275.432 | 0,1910 (0,1885 a 0,1937) | 3,24 | 0,766 (0,765 a 0,767) | 0,0517 (0,0514 a 0,0519) | +0,011 (+0,007 a +0,016) | 1,02 (1,01 a 1,02) | 0 (0) |
| `REING_30D` | Random Forest | A | 3.275.432 | 0,1846 (0,1820 a 0,1873) | 3,13 | 0,760 (0,758 a 0,761) | 0,0519 (0,0517 a 0,0521) | −0,004 (−0,009 a +0,001) | 1,03 (1,02 a 1,03) | 224 (3) |
| `REING_30D` | LASSO | A | 3.275.432 | 0,1687 (0,1667 a 0,1709) | 2,86 | 0,748 (0,747 a 0,750) | 0,0524 (0,0522 a 0,0526) | +0,000 (−0,005 a +0,005) | 1,03 (1,02 a 1,03) | 0 (0) |
| `REING_30D_CDM` | XGBoost | A | 2.792.482 | 0,1471 (0,1441 a 0,1506) | 4,14 | 0,788 (0,786 a 0,789) | 0,0322 (0,0320 a 0,0325) | +0,018 (+0,011 a +0,025) | 1,02 (1,01 a 1,02) | 0 (0) |
| `REING_30D_CDM` | Random Forest | A | 2.792.482 | 0,1407 (0,1376 a 0,1443) | 3,96 | 0,776 (0,774 a 0,778) | 0,0324 (0,0322 a 0,0326) | −0,005 (−0,012 a +0,002) | 1,03 (1,02 a 1,03) | 19.778 (21) |
| `REING_30D_CDM` | LASSO | A | 2.792.482 | 0,1217 (0,1194 a 0,1241) | 3,43 | 0,757 (0,755 a 0,758) | 0,0328 (0,0326 a 0,0330) | +0,000 (−0,007 a +0,007) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D` | XGBoost | sin filtro | 3.347.652 | 0,0769 (0,0748 a 0,0790) | 3,72 | 0,742 (0,740 a 0,744) | 0,0197 (0,0196 a 0,0199) | +0,004 (−0,003 a +0,012) | 1,08 (1,07 a 1,09) | 0 (0) |
| `REING_7D` | XGBoost | las más frecuentes | 3.347.652 | 0,0735 (0,0716 a 0,0756) | 3,56 | 0,739 (0,737 a 0,741) | 0,0197 (0,0196 a 0,0199) | +0,005 (−0,002 a +0,013) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D` | XGBoost | al azar 1 | 3.347.652 | 0,0724 (0,0706 a 0,0745) | 3,50 | 0,734 (0,732 a 0,736) | 0,0197 (0,0196 a 0,0199) | +0,004 (−0,003 a +0,013) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D` | XGBoost | al azar 2 | 3.347.652 | 0,0715 (0,0696 a 0,0736) | 3,46 | 0,734 (0,732 a 0,736) | 0,0198 (0,0196 a 0,0199) | +0,004 (−0,003 a +0,013) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D` | XGBoost | al azar 3 | 3.347.652 | 0,0714 (0,0696 a 0,0735) | 3,46 | 0,734 (0,732 a 0,736) | 0,0198 (0,0196 a 0,0199) | +0,004 (−0,003 a +0,013) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D` | XGBoost | al azar 4 | 3.347.652 | 0,0721 (0,0702 a 0,0742) | 3,49 | 0,734 (0,732 a 0,736) | 0,0197 (0,0196 a 0,0199) | +0,004 (−0,003 a +0,012) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D` | XGBoost | al azar 5 | 3.347.652 | 0,0717 (0,0698 a 0,0737) | 3,47 | 0,735 (0,733 a 0,737) | 0,0198 (0,0196 a 0,0199) | +0,004 (−0,003 a +0,013) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D` | XGBoost | sin códigos | 3.347.652 | 0,0715 (0,0696 a 0,0736) | 3,46 | 0,734 (0,732 a 0,736) | 0,0198 (0,0196 a 0,0199) | +0,005 (−0,002 a +0,013) | 1,03 (1,02 a 1,04) | 0 (0) |
| `REING_7D` | Random Forest | sin filtro | 3.347.652 | 0,0716 (0,0698 a 0,0736) | 3,46 | 0,736 (0,734 a 0,738) | 0,0198 (0,0197 a 0,0200) | +0,003 (−0,004 a +0,011) | 1,20 (1,19 a 1,21) | 0 (0) |
| `REING_7D` | Random Forest | las más frecuentes | 3.347.652 | 0,0694 (0,0676 a 0,0715) | 3,36 | 0,727 (0,725 a 0,729) | 0,0198 (0,0197 a 0,0200) | −0,003 (−0,010 a +0,005) | 1,02 (1,01 a 1,03) | 1.302 (1) |
| `REING_7D` | Random Forest | al azar 1 | 3.347.652 | 0,0690 (0,0672 a 0,0712) | 3,34 | 0,725 (0,723 a 0,727) | 0,0198 (0,0197 a 0,0200) | −0,001 (−0,008 a +0,007) | 1,03 (1,02 a 1,04) | 191 (0) |
| `REING_7D` | Random Forest | al azar 2 | 3.347.652 | 0,0683 (0,0665 a 0,0705) | 3,31 | 0,725 (0,723 a 0,727) | 0,0198 (0,0197 a 0,0200) | −0,001 (−0,008 a +0,007) | 1,03 (1,02 a 1,04) | 107 (0) |
| `REING_7D` | Random Forest | al azar 3 | 3.347.652 | 0,0682 (0,0664 a 0,0705) | 3,30 | 0,724 (0,722 a 0,726) | 0,0198 (0,0197 a 0,0200) | −0,001 (−0,008 a +0,008) | 1,03 (1,02 a 1,04) | 117 (0) |
| `REING_7D` | Random Forest | al azar 4 | 3.347.652 | 0,0687 (0,0670 a 0,0709) | 3,32 | 0,725 (0,723 a 0,727) | 0,0198 (0,0197 a 0,0200) | −0,001 (−0,008 a +0,007) | 1,03 (1,02 a 1,04) | 153 (0) |
| `REING_7D` | Random Forest | al azar 5 | 3.347.652 | 0,0686 (0,0668 a 0,0708) | 3,32 | 0,725 (0,723 a 0,727) | 0,0198 (0,0197 a 0,0200) | −0,001 (−0,008 a +0,007) | 1,03 (1,02 a 1,04) | 211 (0) |
| `REING_7D` | Random Forest | sin códigos | 3.347.652 | 0,0682 (0,0665 a 0,0705) | 3,30 | 0,724 (0,722 a 0,726) | 0,0198 (0,0197 a 0,0200) | −0,001 (−0,009 a +0,007) | 1,01 (1,00 a 1,02) | 402 (0) |
| `REING_7D` | LASSO | sin filtro | 3.347.652 | 0,0619 (0,0606 a 0,0635) | 3,00 | 0,727 (0,725 a 0,729) | 0,0199 (0,0197 a 0,0200) | +0,001 (−0,006 a +0,010) | 1,00 (0,99 a 1,01) | 0 (0) |
| `REING_7D` | LASSO | las más frecuentes | 3.347.652 | 0,0567 (0,0554 a 0,0581) | 2,74 | 0,711 (0,709 a 0,713) | 0,0199 (0,0198 a 0,0201) | +0,000 (−0,007 a +0,009) | 1,03 (1,02 a 1,04) | 0 (0) |
| `REING_7D` | LASSO | al azar 1 | 3.347.652 | 0,0554 (0,0542 a 0,0569) | 2,68 | 0,703 (0,701 a 0,705) | 0,0199 (0,0198 a 0,0201) | +0,000 (−0,007 a +0,009) | 1,02 (1,01 a 1,04) | 0 (0) |
| `REING_7D` | LASSO | al azar 2 | 3.347.652 | 0,0554 (0,0541 a 0,0568) | 2,68 | 0,703 (0,701 a 0,705) | 0,0199 (0,0198 a 0,0201) | +0,000 (−0,007 a +0,009) | 1,02 (1,01 a 1,04) | 0 (0) |
| `REING_7D` | LASSO | al azar 3 | 3.347.652 | 0,0555 (0,0542 a 0,0569) | 2,68 | 0,703 (0,701 a 0,705) | 0,0199 (0,0198 a 0,0201) | +0,000 (−0,007 a +0,009) | 1,02 (1,01 a 1,04) | 0 (0) |
| `REING_7D` | LASSO | al azar 4 | 3.347.652 | 0,0560 (0,0547 a 0,0574) | 2,71 | 0,703 (0,701 a 0,705) | 0,0199 (0,0198 a 0,0201) | +0,000 (−0,007 a +0,009) | 1,03 (1,01 a 1,04) | 0 (0) |
| `REING_7D` | LASSO | al azar 5 | 3.347.652 | 0,0554 (0,0542 a 0,0569) | 2,68 | 0,703 (0,701 a 0,706) | 0,0199 (0,0198 a 0,0201) | +0,000 (−0,007 a +0,009) | 1,02 (1,01 a 1,04) | 0 (0) |
| `REING_7D` | LASSO | sin códigos | 3.347.652 | 0,0553 (0,0541 a 0,0567) | 2,68 | 0,702 (0,701 a 0,705) | 0,0199 (0,0198 a 0,0201) | +0,000 (−0,007 a +0,009) | 1,03 (1,01 a 1,04) | 0 (0) |
| `REING_7D_CDM` | XGBoost | sin filtro | 2.855.319 | 0,0723 (0,0691 a 0,0758) | 5,71 | 0,781 (0,778 a 0,784) | 0,0121 (0,0120 a 0,0122) | +0,007 (−0,004 a +0,017) | 1,09 (1,08 a 1,10) | 0 (0) |
| `REING_7D_CDM` | XGBoost | las más frecuentes | 2.855.319 | 0,0658 (0,0629 a 0,0690) | 5,20 | 0,776 (0,774 a 0,779) | 0,0122 (0,0120 a 0,0123) | +0,009 (−0,002 a +0,019) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D_CDM` | XGBoost | al azar 1 | 2.855.319 | 0,0640 (0,0612 a 0,0671) | 5,06 | 0,774 (0,771 a 0,777) | 0,0122 (0,0121 a 0,0123) | +0,007 (−0,003 a +0,018) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D_CDM` | XGBoost | al azar 2 | 2.855.319 | 0,0640 (0,0612 a 0,0670) | 5,05 | 0,774 (0,771 a 0,777) | 0,0122 (0,0121 a 0,0123) | +0,007 (−0,003 a +0,018) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D_CDM` | XGBoost | al azar 3 | 2.855.319 | 0,0644 (0,0616 a 0,0676) | 5,09 | 0,775 (0,772 a 0,777) | 0,0122 (0,0120 a 0,0123) | +0,007 (−0,003 a +0,018) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D_CDM` | XGBoost | al azar 4 | 2.855.319 | 0,0640 (0,0612 a 0,0671) | 5,05 | 0,774 (0,771 a 0,777) | 0,0122 (0,0121 a 0,0123) | +0,007 (−0,003 a +0,018) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D_CDM` | XGBoost | al azar 5 | 2.855.319 | 0,0645 (0,0617 a 0,0677) | 5,10 | 0,774 (0,771 a 0,777) | 0,0122 (0,0120 a 0,0123) | +0,007 (−0,003 a +0,018) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D_CDM` | XGBoost | sin códigos | 2.855.319 | 0,0641 (0,0614 a 0,0672) | 5,07 | 0,774 (0,771 a 0,777) | 0,0122 (0,0120 a 0,0123) | +0,008 (−0,003 a +0,018) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D_CDM` | Random Forest | sin filtro | 2.855.319 | 0,0661 (0,0633 a 0,0692) | 5,22 | 0,770 (0,767 a 0,773) | 0,0122 (0,0121 a 0,0123) | +0,003 (−0,008 a +0,013) | 1,15 (1,13 a 1,16) | 2.568 (1) |
| `REING_7D_CDM` | Random Forest | las más frecuentes | 2.855.319 | 0,0625 (0,0595 a 0,0658) | 4,94 | 0,758 (0,756 a 0,761) | 0,0122 (0,0121 a 0,0123) | −0,006 (−0,016 a +0,005) | 0,98 (0,97 a 0,99) | 59.992 (42) |
| `REING_7D_CDM` | Random Forest | al azar 1 | 2.855.319 | 0,0608 (0,0580 a 0,0640) | 4,80 | 0,758 (0,755 a 0,760) | 0,0122 (0,0121 a 0,0123) | −0,003 (−0,013 a +0,008) | 0,96 (0,95 a 0,97) | 38.912 (26) |
| `REING_7D_CDM` | Random Forest | al azar 2 | 2.855.319 | 0,0608 (0,0578 a 0,0641) | 4,80 | 0,757 (0,754 a 0,760) | 0,0122 (0,0121 a 0,0123) | −0,003 (−0,013 a +0,008) | 0,96 (0,94 a 0,97) | 41.592 (36) |
| `REING_7D_CDM` | Random Forest | al azar 3 | 2.855.319 | 0,0613 (0,0584 a 0,0644) | 4,84 | 0,758 (0,755 a 0,760) | 0,0122 (0,0121 a 0,0123) | −0,003 (−0,013 a +0,008) | 0,96 (0,95 a 0,97) | 40.729 (22) |
| `REING_7D_CDM` | Random Forest | al azar 4 | 2.855.319 | 0,0606 (0,0578 a 0,0638) | 4,79 | 0,757 (0,754 a 0,759) | 0,0122 (0,0121 a 0,0123) | −0,003 (−0,013 a +0,008) | 0,96 (0,94 a 0,97) | 41.057 (27) |
| `REING_7D_CDM` | Random Forest | al azar 5 | 2.855.319 | 0,0612 (0,0583 a 0,0645) | 4,83 | 0,756 (0,754 a 0,759) | 0,0122 (0,0121 a 0,0123) | −0,002 (−0,013 a +0,008) | 0,96 (0,94 a 0,97) | 38.823 (21) |
| `REING_7D_CDM` | Random Forest | sin códigos | 2.855.319 | 0,0605 (0,0578 a 0,0637) | 4,78 | 0,756 (0,754 a 0,759) | 0,0122 (0,0121 a 0,0123) | −0,003 (−0,014 a +0,007) | 0,95 (0,94 a 0,96) | 47.941 (34) |
| `REING_7D_CDM` | LASSO | sin filtro | 2.855.319 | 0,0537 (0,0518 a 0,0560) | 4,24 | 0,760 (0,757 a 0,762) | 0,0123 (0,0121 a 0,0124) | +0,002 (−0,010 a +0,012) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D_CDM` | LASSO | las más frecuentes | 2.855.319 | 0,0438 (0,0422 a 0,0457) | 3,46 | 0,734 (0,731 a 0,737) | 0,0123 (0,0122 a 0,0125) | +0,000 (−0,011 a +0,011) | 1,04 (1,03 a 1,06) | 0 (0) |
| `REING_7D_CDM` | LASSO | al azar 1 | 2.855.319 | 0,0431 (0,0416 a 0,0451) | 3,41 | 0,731 (0,728 a 0,734) | 0,0123 (0,0122 a 0,0125) | +0,000 (−0,011 a +0,011) | 1,04 (1,03 a 1,06) | 0 (0) |
| `REING_7D_CDM` | LASSO | al azar 2 | 2.855.319 | 0,0431 (0,0415 a 0,0451) | 3,41 | 0,731 (0,728 a 0,733) | 0,0123 (0,0122 a 0,0125) | +0,000 (−0,010 a +0,011) | 1,04 (1,03 a 1,06) | 0 (0) |
| `REING_7D_CDM` | LASSO | al azar 3 | 2.855.319 | 0,0433 (0,0417 a 0,0452) | 3,42 | 0,731 (0,728 a 0,734) | 0,0123 (0,0122 a 0,0125) | +0,000 (−0,010 a +0,011) | 1,04 (1,03 a 1,06) | 0 (0) |
| `REING_7D_CDM` | LASSO | al azar 4 | 2.855.319 | 0,0431 (0,0415 a 0,0451) | 3,41 | 0,730 (0,727 a 0,733) | 0,0123 (0,0122 a 0,0125) | +0,000 (−0,010 a +0,011) | 1,04 (1,03 a 1,06) | 0 (0) |
| `REING_7D_CDM` | LASSO | al azar 5 | 2.855.319 | 0,0437 (0,0421 a 0,0457) | 3,45 | 0,731 (0,728 a 0,733) | 0,0123 (0,0122 a 0,0125) | +0,000 (−0,011 a +0,011) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D_CDM` | LASSO | sin códigos | 2.855.319 | 0,0431 (0,0415 a 0,0450) | 3,41 | 0,730 (0,727 a 0,733) | 0,0123 (0,0122 a 0,0125) | +0,000 (−0,010 a +0,011) | 1,04 (1,03 a 1,06) | 0 (0) |
| `REING_30D` | XGBoost | sin filtro | 3.275.432 | 0,1931 (0,1905 a 0,1958) | 3,27 | 0,768 (0,767 a 0,769) | 0,0516 (0,0514 a 0,0518) | +0,007 (+0,002 a +0,012) | 1,05 (1,04 a 1,05) | 0 (0) |
| `REING_30D` | XGBoost | las más frecuentes | 3.275.432 | 0,1903 (0,1878 a 0,1931) | 3,23 | 0,766 (0,765 a 0,768) | 0,0517 (0,0514 a 0,0519) | +0,011 (+0,007 a +0,016) | 1,02 (1,01 a 1,02) | 0 (0) |
| `REING_30D` | XGBoost | al azar 1 | 3.275.432 | 0,1853 (0,1828 a 0,1879) | 3,14 | 0,762 (0,761 a 0,763) | 0,0518 (0,0516 a 0,0521) | +0,007 (+0,003 a +0,012) | 1,02 (1,01 a 1,03) | 0 (0) |
| `REING_30D` | XGBoost | al azar 2 | 3.275.432 | 0,1857 (0,1831 a 0,1884) | 3,15 | 0,762 (0,760 a 0,763) | 0,0518 (0,0516 a 0,0521) | +0,007 (+0,003 a +0,012) | 1,02 (1,02 a 1,03) | 0 (0) |
| `REING_30D` | XGBoost | al azar 3 | 3.275.432 | 0,1849 (0,1822 a 0,1875) | 3,13 | 0,761 (0,760 a 0,763) | 0,0519 (0,0516 a 0,0521) | +0,007 (+0,002 a +0,012) | 1,02 (1,02 a 1,03) | 0 (0) |
| `REING_30D` | XGBoost | al azar 4 | 3.275.432 | 0,1850 (0,1824 a 0,1877) | 3,14 | 0,761 (0,760 a 0,762) | 0,0519 (0,0516 a 0,0521) | +0,007 (+0,002 a +0,012) | 1,02 (1,02 a 1,03) | 0 (0) |
| `REING_30D` | XGBoost | al azar 5 | 3.275.432 | 0,1849 (0,1823 a 0,1876) | 3,14 | 0,761 (0,760 a 0,763) | 0,0519 (0,0516 a 0,0521) | +0,007 (+0,002 a +0,012) | 1,02 (1,02 a 1,03) | 0 (0) |
| `REING_30D` | XGBoost | sin códigos | 3.275.432 | 0,1843 (0,1816 a 0,1869) | 3,12 | 0,761 (0,760 a 0,762) | 0,0519 (0,0517 a 0,0521) | +0,009 (+0,005 a +0,014) | 1,01 (1,00 a 1,01) | 0 (0) |
| `REING_30D` | Random Forest | sin filtro | 3.275.432 | 0,1856 (0,1832 a 0,1883) | 3,15 | 0,763 (0,762 a 0,764) | 0,0519 (0,0517 a 0,0522) | +0,002 (−0,003 a +0,007) | 1,12 (1,11 a 1,13) | 0 (0) |
| `REING_30D` | Random Forest | las más frecuentes | 3.275.432 | 0,1834 (0,1809 a 0,1861) | 3,11 | 0,759 (0,758 a 0,760) | 0,0519 (0,0517 a 0,0522) | −0,005 (−0,010 a +0,000) | 1,03 (1,02 a 1,03) | 416 (1) |
| `REING_30D` | Random Forest | al azar 1 | 3.275.432 | 0,1797 (0,1772 a 0,1824) | 3,05 | 0,755 (0,754 a 0,756) | 0,0521 (0,0518 a 0,0523) | −0,003 (−0,008 a +0,002) | 1,03 (1,02 a 1,03) | 22 (0) |
| `REING_30D` | Random Forest | al azar 2 | 3.275.432 | 0,1795 (0,1769 a 0,1821) | 3,04 | 0,755 (0,754 a 0,756) | 0,0521 (0,0519 a 0,0523) | −0,003 (−0,008 a +0,002) | 1,03 (1,02 a 1,04) | 43 (0) |
| `REING_30D` | Random Forest | al azar 3 | 3.275.432 | 0,1789 (0,1764 a 0,1816) | 3,03 | 0,754 (0,753 a 0,756) | 0,0521 (0,0519 a 0,0523) | −0,003 (−0,008 a +0,002) | 1,03 (1,02 a 1,03) | 21 (0) |
| `REING_30D` | Random Forest | al azar 4 | 3.275.432 | 0,1790 (0,1764 a 0,1817) | 3,03 | 0,754 (0,753 a 0,756) | 0,0521 (0,0519 a 0,0523) | −0,003 (−0,008 a +0,002) | 1,03 (1,02 a 1,03) | 26 (0) |
| `REING_30D` | Random Forest | al azar 5 | 3.275.432 | 0,1791 (0,1765 a 0,1818) | 3,04 | 0,755 (0,754 a 0,756) | 0,0521 (0,0519 a 0,0523) | −0,003 (−0,008 a +0,002) | 1,03 (1,02 a 1,03) | 20 (0) |
| `REING_30D` | Random Forest | sin códigos | 3.275.432 | 0,1781 (0,1756 a 0,1808) | 3,02 | 0,753 (0,752 a 0,755) | 0,0521 (0,0519 a 0,0524) | −0,005 (−0,010 a −0,000) | 1,00 (0,99 a 1,00) | 290 (1) |
| `REING_30D` | LASSO | sin filtro | 3.275.432 | 0,1732 (0,1712 a 0,1754) | 2,94 | 0,757 (0,756 a 0,758) | 0,0522 (0,0520 a 0,0524) | +0,001 (−0,004 a +0,006) | 1,03 (1,02 a 1,03) | 0 (0) |
| `REING_30D` | LASSO | las más frecuentes | 3.275.432 | 0,1666 (0,1646 a 0,1688) | 2,82 | 0,748 (0,747 a 0,749) | 0,0525 (0,0522 a 0,0527) | +0,000 (−0,005 a +0,005) | 1,03 (1,02 a 1,03) | 0 (0) |
| `REING_30D` | LASSO | al azar 1 | 3.275.432 | 0,1617 (0,1597 a 0,1639) | 2,74 | 0,740 (0,739 a 0,742) | 0,0526 (0,0524 a 0,0529) | +0,000 (−0,005 a +0,005) | 1,02 (1,02 a 1,03) | 0 (0) |
| `REING_30D` | LASSO | al azar 2 | 3.275.432 | 0,1604 (0,1583 a 0,1626) | 2,72 | 0,738 (0,736 a 0,739) | 0,0527 (0,0525 a 0,0529) | +0,000 (−0,005 a +0,005) | 1,02 (1,02 a 1,03) | 0 (0) |
| `REING_30D` | LASSO | al azar 3 | 3.275.432 | 0,1607 (0,1587 a 0,1629) | 2,73 | 0,738 (0,737 a 0,739) | 0,0527 (0,0525 a 0,0529) | +0,000 (−0,005 a +0,005) | 1,02 (1,02 a 1,03) | 0 (0) |
| `REING_30D` | LASSO | al azar 4 | 3.275.432 | 0,1602 (0,1582 a 0,1624) | 2,72 | 0,737 (0,736 a 0,738) | 0,0527 (0,0525 a 0,0530) | +0,000 (−0,005 a +0,005) | 1,02 (1,02 a 1,03) | 0 (0) |
| `REING_30D` | LASSO | al azar 5 | 3.275.432 | 0,1604 (0,1583 a 0,1626) | 2,72 | 0,738 (0,737 a 0,739) | 0,0527 (0,0525 a 0,0529) | +0,000 (−0,005 a +0,005) | 1,02 (1,02 a 1,03) | 0 (0) |
| `REING_30D` | LASSO | sin códigos | 3.275.432 | 0,1592 (0,1572 a 0,1614) | 2,70 | 0,735 (0,734 a 0,737) | 0,0527 (0,0525 a 0,0530) | +0,000 (−0,005 a +0,005) | 1,02 (1,02 a 1,03) | 0 (0) |
| `REING_30D_CDM` | XGBoost | sin filtro | 2.792.482 | 0,1496 (0,1466 a 0,1532) | 4,21 | 0,791 (0,789 a 0,792) | 0,0322 (0,0320 a 0,0324) | +0,012 (+0,005 a +0,018) | 1,06 (1,05 a 1,07) | 0 (0) |
| `REING_30D_CDM` | XGBoost | las más frecuentes | 2.792.482 | 0,1436 (0,1405 a 0,1470) | 4,04 | 0,787 (0,785 a 0,789) | 0,0323 (0,0321 a 0,0325) | +0,021 (+0,014 a +0,028) | 1,01 (1,01 a 1,02) | 0 (0) |
| `REING_30D_CDM` | XGBoost | al azar 1 | 2.792.482 | 0,1390 (0,1359 a 0,1421) | 3,91 | 0,783 (0,782 a 0,785) | 0,0324 (0,0322 a 0,0326) | +0,015 (+0,008 a +0,021) | 1,02 (1,01 a 1,03) | 0 (0) |
| `REING_30D_CDM` | XGBoost | al azar 2 | 2.792.482 | 0,1390 (0,1359 a 0,1423) | 3,91 | 0,783 (0,782 a 0,785) | 0,0324 (0,0322 a 0,0326) | +0,014 (+0,007 a +0,021) | 1,02 (1,01 a 1,03) | 0 (0) |
| `REING_30D_CDM` | XGBoost | al azar 3 | 2.792.482 | 0,1395 (0,1365 a 0,1429) | 3,93 | 0,783 (0,782 a 0,785) | 0,0324 (0,0322 a 0,0326) | +0,014 (+0,007 a +0,021) | 1,02 (1,01 a 1,03) | 0 (0) |
| `REING_30D_CDM` | XGBoost | al azar 4 | 2.792.482 | 0,1397 (0,1367 a 0,1430) | 3,93 | 0,783 (0,782 a 0,785) | 0,0324 (0,0322 a 0,0326) | +0,014 (+0,007 a +0,021) | 1,02 (1,01 a 1,03) | 0 (0) |
| `REING_30D_CDM` | XGBoost | al azar 5 | 2.792.482 | 0,1396 (0,1365 a 0,1428) | 3,93 | 0,784 (0,782 a 0,785) | 0,0324 (0,0322 a 0,0326) | +0,015 (+0,007 a +0,021) | 1,02 (1,01 a 1,03) | 0 (0) |
| `REING_30D_CDM` | XGBoost | sin códigos | 2.792.482 | 0,1386 (0,1355 a 0,1419) | 3,90 | 0,783 (0,782 a 0,785) | 0,0324 (0,0322 a 0,0326) | +0,016 (+0,009 a +0,023) | 1,01 (1,00 a 1,02) | 0 (0) |
| `REING_30D_CDM` | Random Forest | sin filtro | 2.792.482 | 0,1421 (0,1389 a 0,1456) | 4,00 | 0,781 (0,779 a 0,783) | 0,0324 (0,0322 a 0,0327) | +0,003 (−0,004 a +0,010) | 1,15 (1,14 a 1,16) | 839 (0) |
| `REING_30D_CDM` | Random Forest | las más frecuentes | 2.792.482 | 0,1366 (0,1334 a 0,1402) | 3,84 | 0,773 (0,772 a 0,775) | 0,0325 (0,0323 a 0,0327) | −0,006 (−0,013 a +0,001) | 1,03 (1,02 a 1,04) | 23.054 (37) |
| `REING_30D_CDM` | Random Forest | al azar 1 | 2.792.482 | 0,1330 (0,1299 a 0,1363) | 3,74 | 0,771 (0,769 a 0,772) | 0,0326 (0,0324 a 0,0328) | −0,003 (−0,010 a +0,004) | 1,02 (1,01 a 1,03) | 12.504 (13) |
| `REING_30D_CDM` | Random Forest | al azar 2 | 2.792.482 | 0,1327 (0,1296 a 0,1360) | 3,74 | 0,771 (0,769 a 0,773) | 0,0326 (0,0324 a 0,0328) | −0,003 (−0,010 a +0,004) | 1,02 (1,01 a 1,03) | 11.551 (8) |
| `REING_30D_CDM` | Random Forest | al azar 3 | 2.792.482 | 0,1335 (0,1304 a 0,1369) | 3,76 | 0,771 (0,769 a 0,773) | 0,0325 (0,0323 a 0,0328) | −0,003 (−0,010 a +0,004) | 1,02 (1,01 a 1,03) | 12.314 (6) |
| `REING_30D_CDM` | Random Forest | al azar 4 | 2.792.482 | 0,1334 (0,1304 a 0,1368) | 3,76 | 0,771 (0,769 a 0,773) | 0,0325 (0,0323 a 0,0328) | −0,003 (−0,010 a +0,004) | 1,02 (1,01 a 1,03) | 12.663 (11) |
| `REING_30D_CDM` | Random Forest | al azar 5 | 2.792.482 | 0,1337 (0,1306 a 0,1372) | 3,76 | 0,772 (0,770 a 0,773) | 0,0325 (0,0323 a 0,0328) | −0,003 (−0,010 a +0,004) | 1,02 (1,01 a 1,03) | 11.937 (7) |
| `REING_30D_CDM` | Random Forest | sin códigos | 2.792.482 | 0,1324 (0,1293 a 0,1358) | 3,73 | 0,770 (0,768 a 0,772) | 0,0326 (0,0324 a 0,0328) | −0,005 (−0,011 a +0,002) | 1,00 (0,99 a 1,01) | 20.233 (23) |
| `REING_30D_CDM` | LASSO | sin filtro | 2.792.482 | 0,1276 (0,1251 a 0,1301) | 3,59 | 0,771 (0,769 a 0,772) | 0,0326 (0,0324 a 0,0328) | +0,001 (−0,006 a +0,008) | 1,06 (1,05 a 1,06) | 0 (0) |
| `REING_30D_CDM` | LASSO | las más frecuentes | 2.792.482 | 0,1151 (0,1128 a 0,1175) | 3,24 | 0,753 (0,752 a 0,755) | 0,0329 (0,0327 a 0,0331) | +0,000 (−0,007 a +0,007) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_30D_CDM` | LASSO | al azar 1 | 2.792.482 | 0,1109 (0,1086 a 0,1133) | 3,12 | 0,742 (0,741 a 0,744) | 0,0330 (0,0328 a 0,0332) | +0,000 (−0,007 a +0,007) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_30D_CDM` | LASSO | al azar 2 | 2.792.482 | 0,1107 (0,1085 a 0,1131) | 3,12 | 0,742 (0,741 a 0,744) | 0,0330 (0,0328 a 0,0332) | +0,000 (−0,007 a +0,007) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_30D_CDM` | LASSO | al azar 3 | 2.792.482 | 0,1111 (0,1088 a 0,1135) | 3,13 | 0,742 (0,740 a 0,744) | 0,0330 (0,0328 a 0,0332) | +0,000 (−0,007 a +0,007) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_30D_CDM` | LASSO | al azar 4 | 2.792.482 | 0,1111 (0,1089 a 0,1134) | 3,13 | 0,743 (0,741 a 0,744) | 0,0330 (0,0328 a 0,0332) | +0,000 (−0,007 a +0,007) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_30D_CDM` | LASSO | al azar 5 | 2.792.482 | 0,1113 (0,1090 a 0,1137) | 3,13 | 0,743 (0,742 a 0,745) | 0,0330 (0,0328 a 0,0332) | +0,000 (−0,007 a +0,007) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_30D_CDM` | LASSO | sin códigos | 2.792.482 | 0,1104 (0,1081 a 0,1128) | 3,11 | 0,741 (0,739 a 0,743) | 0,0330 (0,0328 a 0,0332) | +0,000 (−0,007 a +0,007) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D` | XGBoost | K10 (el estable) | 3.347.652 | 0,0686 (0,0667 a 0,0709) | 3,32 | 0,728 (0,726 a 0,730) | 0,0198 (0,0196 a 0,0199) | +0,003 (−0,004 a +0,011) | 1,02 (1,01 a 1,03) | 0 (0) |
| `REING_7D` | XGBoost | K15 | 3.347.652 | 0,0698 (0,0679 a 0,0719) | 3,38 | 0,730 (0,728 a 0,732) | 0,0198 (0,0196 a 0,0199) | +0,003 (−0,004 a +0,012) | 1,03 (1,02 a 1,04) | 0 (0) |
| `REING_7D` | XGBoost | K20 | 3.347.652 | 0,0727 (0,0709 a 0,0748) | 3,52 | 0,733 (0,731 a 0,735) | 0,0197 (0,0196 a 0,0199) | +0,004 (−0,003 a +0,012) | 1,03 (1,02 a 1,04) | 0 (0) |
| `REING_7D` | XGBoost | K25 | 3.347.652 | 0,0731 (0,0713 a 0,0752) | 3,54 | 0,734 (0,732 a 0,736) | 0,0197 (0,0196 a 0,0199) | +0,004 (−0,003 a +0,012) | 1,03 (1,02 a 1,04) | 0 (0) |
| `REING_7D` | XGBoost | K30 | 3.347.652 | 0,0738 (0,0719 a 0,0758) | 3,57 | 0,735 (0,733 a 0,737) | 0,0197 (0,0196 a 0,0199) | +0,005 (−0,003 a +0,013) | 1,03 (1,02 a 1,04) | 0 (0) |
| `REING_7D` | XGBoost | NUCLEO | 3.347.652 | 0,0686 (0,0667 a 0,0709) | 3,32 | 0,728 (0,726 a 0,730) | 0,0198 (0,0196 a 0,0199) | +0,003 (−0,004 a +0,011) | 1,02 (1,01 a 1,03) | 0 (0) |
| `REING_7D` | XGBoost | AMPLIADO | 3.347.652 | 0,0686 (0,0667 a 0,0709) | 3,32 | 0,728 (0,726 a 0,730) | 0,0198 (0,0196 a 0,0199) | +0,003 (−0,004 a +0,011) | 1,02 (1,01 a 1,03) | 0 (0) |
| `REING_7D` | Random Forest | K10 (el estable) | 3.347.652 | 0,0662 (0,0644 a 0,0683) | 3,20 | 0,720 (0,718 a 0,722) | 0,0198 (0,0197 a 0,0200) | −0,000 (−0,008 a +0,008) | 0,93 (0,92 a 0,94) | 50 (0) |
| `REING_7D` | Random Forest | K15 | 3.347.652 | 0,0679 (0,0662 a 0,0700) | 3,29 | 0,723 (0,722 a 0,726) | 0,0198 (0,0197 a 0,0200) | −0,000 (−0,008 a +0,008) | 0,99 (0,98 a 1,00) | 30 (0) |
| `REING_7D` | Random Forest | K20 | 3.347.652 | 0,0700 (0,0683 a 0,0723) | 3,39 | 0,726 (0,724 a 0,728) | 0,0198 (0,0196 a 0,0199) | −0,000 (−0,008 a +0,008) | 1,00 (0,99 a 1,01) | 92 (0) |
| `REING_7D` | Random Forest | K25 | 3.347.652 | 0,0700 (0,0682 a 0,0722) | 3,39 | 0,725 (0,724 a 0,727) | 0,0198 (0,0196 a 0,0199) | −0,001 (−0,008 a +0,008) | 1,01 (1,00 a 1,02) | 189 (0) |
| `REING_7D` | Random Forest | K30 | 3.347.652 | 0,0702 (0,0684 a 0,0723) | 3,39 | 0,725 (0,723 a 0,727) | 0,0198 (0,0196 a 0,0199) | −0,001 (−0,008 a +0,007) | 1,01 (1,00 a 1,02) | 354 (1) |
| `REING_7D` | Random Forest | NUCLEO | 3.347.652 | 0,0662 (0,0644 a 0,0683) | 3,20 | 0,720 (0,718 a 0,722) | 0,0198 (0,0197 a 0,0200) | −0,000 (−0,008 a +0,008) | 0,93 (0,92 a 0,94) | 50 (0) |
| `REING_7D` | Random Forest | AMPLIADO | 3.347.652 | 0,0662 (0,0644 a 0,0683) | 3,20 | 0,720 (0,718 a 0,722) | 0,0198 (0,0197 a 0,0200) | −0,000 (−0,008 a +0,008) | 0,93 (0,92 a 0,94) | 50 (0) |
| `REING_7D` | LASSO | K10 (el estable) | 3.347.652 | 0,0530 (0,0517 a 0,0545) | 2,56 | 0,691 (0,689 a 0,693) | 0,0200 (0,0198 a 0,0201) | +0,000 (−0,007 a +0,008) | 1,02 (1,01 a 1,03) | 0 (0) |
| `REING_7D` | LASSO | K15 | 3.347.652 | 0,0539 (0,0527 a 0,0554) | 2,61 | 0,696 (0,694 a 0,698) | 0,0200 (0,0198 a 0,0201) | +0,000 (−0,007 a +0,009) | 1,02 (1,01 a 1,04) | 0 (0) |
| `REING_7D` | LASSO | K20 | 3.347.652 | 0,0556 (0,0544 a 0,0572) | 2,69 | 0,701 (0,699 a 0,703) | 0,0199 (0,0198 a 0,0201) | +0,000 (−0,007 a +0,008) | 1,02 (1,01 a 1,04) | 0 (0) |
| `REING_7D` | LASSO | K25 | 3.347.652 | 0,0559 (0,0546 a 0,0574) | 2,70 | 0,702 (0,700 a 0,704) | 0,0199 (0,0198 a 0,0201) | +0,000 (−0,007 a +0,009) | 1,02 (1,01 a 1,03) | 0 (0) |
| `REING_7D` | LASSO | K30 | 3.347.652 | 0,0564 (0,0551 a 0,0579) | 2,73 | 0,704 (0,702 a 0,706) | 0,0199 (0,0198 a 0,0201) | +0,000 (−0,007 a +0,008) | 1,02 (1,01 a 1,04) | 0 (0) |
| `REING_7D` | LASSO | NUCLEO | 3.347.652 | 0,0530 (0,0517 a 0,0545) | 2,56 | 0,691 (0,689 a 0,693) | 0,0200 (0,0198 a 0,0201) | +0,000 (−0,007 a +0,008) | 1,02 (1,01 a 1,03) | 0 (0) |
| `REING_7D` | LASSO | AMPLIADO | 3.347.652 | 0,0530 (0,0517 a 0,0545) | 2,56 | 0,691 (0,689 a 0,693) | 0,0200 (0,0198 a 0,0201) | +0,000 (−0,007 a +0,008) | 1,02 (1,01 a 1,03) | 0 (0) |
| `REING_7D_CDM` | XGBoost | K10 (el estable) | 2.855.319 | 0,0619 (0,0590 a 0,0652) | 4,89 | 0,771 (0,769 a 0,774) | 0,0122 (0,0121 a 0,0123) | +0,005 (−0,005 a +0,016) | 1,02 (1,01 a 1,03) | 0 (0) |
| `REING_7D_CDM` | XGBoost | K15 | 2.855.319 | 0,0635 (0,0607 a 0,0666) | 5,01 | 0,773 (0,771 a 0,776) | 0,0122 (0,0121 a 0,0123) | +0,006 (−0,005 a +0,017) | 1,03 (1,02 a 1,04) | 0 (0) |
| `REING_7D_CDM` | XGBoost | K20 | 2.855.319 | 0,0660 (0,0632 a 0,0692) | 5,21 | 0,774 (0,771 a 0,776) | 0,0122 (0,0120 a 0,0123) | +0,007 (−0,004 a +0,017) | 1,03 (1,02 a 1,04) | 0 (0) |
| `REING_7D_CDM` | XGBoost | K25 | 2.855.319 | 0,0669 (0,0640 a 0,0702) | 5,28 | 0,774 (0,772 a 0,777) | 0,0122 (0,0120 a 0,0123) | +0,007 (−0,004 a +0,017) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D_CDM` | XGBoost | K30 | 2.855.319 | 0,0675 (0,0646 a 0,0709) | 5,34 | 0,775 (0,772 a 0,777) | 0,0122 (0,0120 a 0,0123) | +0,007 (−0,004 a +0,018) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D_CDM` | XGBoost | NUCLEO | 2.855.319 | 0,0619 (0,0590 a 0,0652) | 4,89 | 0,771 (0,769 a 0,774) | 0,0122 (0,0121 a 0,0123) | +0,005 (−0,005 a +0,016) | 1,02 (1,01 a 1,03) | 0 (0) |
| `REING_7D_CDM` | XGBoost | AMPLIADO | 2.855.319 | 0,0619 (0,0590 a 0,0652) | 4,89 | 0,771 (0,769 a 0,774) | 0,0122 (0,0121 a 0,0123) | +0,005 (−0,005 a +0,016) | 1,02 (1,01 a 1,03) | 0 (0) |
| `REING_7D_CDM` | Random Forest | K10 (el estable) | 2.855.319 | 0,0580 (0,0550 a 0,0612) | 4,58 | 0,755 (0,752 a 0,757) | 0,0122 (0,0121 a 0,0124) | +0,000 (−0,010 a +0,011) | 0,85 (0,83 a 0,86) | 37.750 (20) |
| `REING_7D_CDM` | Random Forest | K15 | 2.855.319 | 0,0601 (0,0572 a 0,0633) | 4,74 | 0,758 (0,755 a 0,760) | 0,0122 (0,0121 a 0,0123) | −0,001 (−0,011 a +0,010) | 0,91 (0,90 a 0,93) | 24.678 (16) |
| `REING_7D_CDM` | Random Forest | K20 | 2.855.319 | 0,0628 (0,0599 a 0,0661) | 4,96 | 0,758 (0,755 a 0,761) | 0,0122 (0,0121 a 0,0123) | −0,001 (−0,012 a +0,009) | 0,94 (0,92 a 0,95) | 27.827 (12) |
| `REING_7D_CDM` | Random Forest | K25 | 2.855.319 | 0,0637 (0,0608 a 0,0670) | 5,03 | 0,758 (0,756 a 0,761) | 0,0122 (0,0121 a 0,0123) | −0,001 (−0,012 a +0,009) | 0,95 (0,94 a 0,96) | 28.603 (14) |
| `REING_7D_CDM` | Random Forest | K30 | 2.855.319 | 0,0640 (0,0610 a 0,0674) | 5,05 | 0,758 (0,755 a 0,760) | 0,0122 (0,0121 a 0,0123) | −0,003 (−0,013 a +0,008) | 0,95 (0,94 a 0,97) | 44.434 (25) |
| `REING_7D_CDM` | Random Forest | NUCLEO | 2.855.319 | 0,0580 (0,0550 a 0,0612) | 4,58 | 0,755 (0,752 a 0,757) | 0,0122 (0,0121 a 0,0124) | +0,000 (−0,010 a +0,011) | 0,85 (0,83 a 0,86) | 37.750 (20) |
| `REING_7D_CDM` | Random Forest | AMPLIADO | 2.855.319 | 0,0580 (0,0550 a 0,0612) | 4,58 | 0,755 (0,752 a 0,757) | 0,0122 (0,0121 a 0,0124) | +0,000 (−0,010 a +0,011) | 0,85 (0,83 a 0,86) | 37.750 (20) |
| `REING_7D_CDM` | LASSO | K10 (el estable) | 2.855.319 | 0,0422 (0,0406 a 0,0441) | 3,34 | 0,723 (0,720 a 0,726) | 0,0123 (0,0122 a 0,0125) | +0,000 (−0,011 a +0,011) | 1,04 (1,02 a 1,05) | 0 (0) |
| `REING_7D_CDM` | LASSO | K15 | 2.855.319 | 0,0430 (0,0414 a 0,0450) | 3,40 | 0,728 (0,725 a 0,730) | 0,0123 (0,0122 a 0,0125) | +0,000 (−0,011 a +0,011) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D_CDM` | LASSO | K20 | 2.855.319 | 0,0453 (0,0436 a 0,0474) | 3,58 | 0,729 (0,726 a 0,732) | 0,0123 (0,0122 a 0,0124) | +0,000 (−0,011 a +0,011) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D_CDM` | LASSO | K25 | 2.855.319 | 0,0460 (0,0442 a 0,0482) | 3,63 | 0,730 (0,727 a 0,733) | 0,0123 (0,0122 a 0,0124) | +0,000 (−0,011 a +0,011) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D_CDM` | LASSO | K30 | 2.855.319 | 0,0461 (0,0444 a 0,0483) | 3,64 | 0,731 (0,728 a 0,734) | 0,0123 (0,0122 a 0,0124) | +0,000 (−0,011 a +0,011) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_7D_CDM` | LASSO | NUCLEO | 2.855.319 | 0,0422 (0,0406 a 0,0441) | 3,34 | 0,723 (0,720 a 0,726) | 0,0123 (0,0122 a 0,0125) | +0,000 (−0,011 a +0,011) | 1,04 (1,02 a 1,05) | 0 (0) |
| `REING_7D_CDM` | LASSO | AMPLIADO | 2.855.319 | 0,0422 (0,0406 a 0,0441) | 3,34 | 0,723 (0,720 a 0,726) | 0,0123 (0,0122 a 0,0125) | +0,000 (−0,011 a +0,011) | 1,04 (1,02 a 1,05) | 0 (0) |
| `REING_30D` | XGBoost | K10 (el estable) | 3.275.432 | 0,1778 (0,1753 a 0,1803) | 3,02 | 0,755 (0,753 a 0,756) | 0,0521 (0,0519 a 0,0523) | +0,006 (+0,002 a +0,011) | 1,00 (0,99 a 1,00) | 0 (0) |
| `REING_30D` | XGBoost | K15 | 3.275.432 | 0,1829 (0,1803 a 0,1856) | 3,10 | 0,760 (0,759 a 0,761) | 0,0519 (0,0517 a 0,0522) | +0,007 (+0,003 a +0,012) | 1,00 (1,00 a 1,01) | 0 (0) |
| `REING_30D` | XGBoost | K20 | 3.275.432 | 0,1840 (0,1814 a 0,1866) | 3,12 | 0,761 (0,760 a 0,762) | 0,0519 (0,0517 a 0,0521) | +0,008 (+0,004 a +0,013) | 1,00 (1,00 a 1,01) | 0 (0) |
| `REING_30D` | XGBoost | K25 | 3.275.432 | 0,1841 (0,1815 a 0,1867) | 3,12 | 0,761 (0,760 a 0,762) | 0,0519 (0,0517 a 0,0521) | +0,008 (+0,004 a +0,013) | 1,00 (1,00 a 1,01) | 0 (0) |
| `REING_30D` | XGBoost | K30 | 3.275.432 | 0,1857 (0,1831 a 0,1884) | 3,15 | 0,762 (0,761 a 0,763) | 0,0518 (0,0516 a 0,0521) | +0,009 (+0,004 a +0,013) | 1,00 (1,00 a 1,01) | 0 (0) |
| `REING_30D` | XGBoost | NUCLEO | 3.275.432 | 0,1779 (0,1753 a 0,1804) | 3,02 | 0,754 (0,753 a 0,756) | 0,0521 (0,0519 a 0,0523) | +0,006 (+0,001 a +0,011) | 1,00 (0,99 a 1,00) | 0 (0) |
| `REING_30D` | XGBoost | AMPLIADO | 3.275.432 | 0,1779 (0,1753 a 0,1804) | 3,02 | 0,754 (0,753 a 0,756) | 0,0521 (0,0519 a 0,0523) | +0,006 (+0,001 a +0,011) | 1,00 (0,99 a 1,00) | 0 (0) |
| `REING_30D` | Random Forest | K10 (el estable) | 3.275.432 | 0,1715 (0,1688 a 0,1741) | 2,91 | 0,745 (0,743 a 0,746) | 0,0524 (0,0521 a 0,0526) | −0,002 (−0,007 a +0,003) | 0,91 (0,90 a 0,91) | 46 (0) |
| `REING_30D` | Random Forest | K15 | 3.275.432 | 0,1775 (0,1750 a 0,1803) | 3,01 | 0,753 (0,751 a 0,754) | 0,0521 (0,0519 a 0,0524) | −0,003 (−0,008 a +0,002) | 0,98 (0,97 a 0,98) | 150 (1) |
| `REING_30D` | Random Forest | K20 | 3.275.432 | 0,1781 (0,1755 a 0,1808) | 3,02 | 0,753 (0,752 a 0,754) | 0,0521 (0,0519 a 0,0524) | −0,005 (−0,010 a +0,000) | 0,98 (0,98 a 0,99) | 239 (1) |
| `REING_30D` | Random Forest | K25 | 3.275.432 | 0,1788 (0,1763 a 0,1815) | 3,03 | 0,754 (0,752 a 0,755) | 0,0521 (0,0519 a 0,0523) | −0,005 (−0,009 a +0,000) | 0,98 (0,98 a 0,99) | 308 (2) |
| `REING_30D` | Random Forest | K30 | 3.275.432 | 0,1800 (0,1775 a 0,1828) | 3,05 | 0,755 (0,753 a 0,756) | 0,0521 (0,0518 a 0,0523) | −0,005 (−0,009 a +0,000) | 0,99 (0,99 a 1,00) | 331 (2) |
| `REING_30D` | Random Forest | NUCLEO | 3.275.432 | 0,1720 (0,1694 a 0,1747) | 2,92 | 0,745 (0,743 a 0,746) | 0,0524 (0,0521 a 0,0526) | −0,001 (−0,006 a +0,004) | 0,91 (0,90 a 0,92) | 74 (0) |
| `REING_30D` | Random Forest | AMPLIADO | 3.275.432 | 0,1720 (0,1694 a 0,1747) | 2,92 | 0,745 (0,743 a 0,746) | 0,0524 (0,0521 a 0,0526) | −0,001 (−0,006 a +0,004) | 0,91 (0,90 a 0,92) | 74 (0) |
| `REING_30D` | LASSO | K10 (el estable) | 3.275.432 | 0,1526 (0,1504 a 0,1549) | 2,59 | 0,724 (0,723 a 0,726) | 0,0530 (0,0528 a 0,0533) | +0,000 (−0,005 a +0,005) | 1,02 (1,01 a 1,02) | 0 (0) |
| `REING_30D` | LASSO | K15 | 3.275.432 | 0,1582 (0,1562 a 0,1604) | 2,68 | 0,734 (0,732 a 0,735) | 0,0528 (0,0526 a 0,0530) | +0,000 (−0,005 a +0,005) | 1,02 (1,01 a 1,03) | 0 (0) |
| `REING_30D` | LASSO | K20 | 3.275.432 | 0,1590 (0,1569 a 0,1611) | 2,70 | 0,735 (0,734 a 0,737) | 0,0528 (0,0525 a 0,0530) | +0,000 (−0,005 a +0,005) | 1,02 (1,01 a 1,03) | 0 (0) |
| `REING_30D` | LASSO | K25 | 3.275.432 | 0,1598 (0,1578 a 0,1619) | 2,71 | 0,737 (0,736 a 0,739) | 0,0527 (0,0525 a 0,0530) | +0,000 (−0,005 a +0,005) | 1,02 (1,02 a 1,03) | 0 (0) |
| `REING_30D` | LASSO | K30 | 3.275.432 | 0,1614 (0,1593 a 0,1636) | 2,74 | 0,739 (0,738 a 0,740) | 0,0527 (0,0524 a 0,0529) | +0,000 (−0,005 a +0,005) | 1,02 (1,02 a 1,03) | 0 (0) |
| `REING_30D` | LASSO | NUCLEO | 3.275.432 | 0,1523 (0,1502 a 0,1546) | 2,58 | 0,724 (0,723 a 0,725) | 0,0530 (0,0528 a 0,0533) | +0,000 (−0,005 a +0,005) | 1,02 (1,01 a 1,02) | 0 (0) |
| `REING_30D` | LASSO | AMPLIADO | 3.275.432 | 0,1523 (0,1502 a 0,1546) | 2,58 | 0,724 (0,723 a 0,725) | 0,0530 (0,0528 a 0,0533) | +0,000 (−0,005 a +0,005) | 1,02 (1,01 a 1,02) | 0 (0) |
| `REING_30D_CDM` | XGBoost | K10 (el estable) | 2.792.482 | 0,1345 (0,1316 a 0,1377) | 3,79 | 0,779 (0,778 a 0,781) | 0,0325 (0,0323 a 0,0327) | +0,012 (+0,004 a +0,018) | 1,00 (0,99 a 1,00) | 0 (0) |
| `REING_30D_CDM` | XGBoost | K15 | 2.792.482 | 0,1364 (0,1334 a 0,1397) | 3,84 | 0,781 (0,779 a 0,783) | 0,0324 (0,0322 a 0,0327) | +0,012 (+0,005 a +0,019) | 1,00 (1,00 a 1,01) | 0 (0) |
| `REING_30D_CDM` | XGBoost | K20 | 2.792.482 | 0,1384 (0,1354 a 0,1417) | 3,90 | 0,783 (0,781 a 0,784) | 0,0324 (0,0322 a 0,0326) | +0,015 (+0,008 a +0,022) | 1,00 (1,00 a 1,01) | 0 (0) |
| `REING_30D_CDM` | XGBoost | K25 | 2.792.482 | 0,1401 (0,1371 a 0,1435) | 3,94 | 0,784 (0,782 a 0,785) | 0,0324 (0,0322 a 0,0326) | +0,015 (+0,008 a +0,022) | 1,01 (1,00 a 1,01) | 0 (0) |
| `REING_30D_CDM` | XGBoost | K30 | 2.792.482 | 0,1414 (0,1384 a 0,1448) | 3,98 | 0,784 (0,782 a 0,785) | 0,0324 (0,0322 a 0,0326) | +0,015 (+0,008 a +0,022) | 1,01 (1,00 a 1,01) | 0 (0) |
| `REING_30D_CDM` | XGBoost | NUCLEO | 2.792.482 | 0,1351 (0,1320 a 0,1385) | 3,80 | 0,780 (0,778 a 0,781) | 0,0325 (0,0323 a 0,0327) | +0,012 (+0,004 a +0,018) | 0,99 (0,99 a 1,00) | 0 (0) |
| `REING_30D_CDM` | XGBoost | AMPLIADO | 2.792.482 | 0,1351 (0,1320 a 0,1385) | 3,80 | 0,780 (0,778 a 0,781) | 0,0325 (0,0323 a 0,0327) | +0,012 (+0,004 a +0,018) | 0,99 (0,99 a 1,00) | 0 (0) |
| `REING_30D_CDM` | Random Forest | K10 (el estable) | 2.792.482 | 0,1283 (0,1253 a 0,1316) | 3,61 | 0,767 (0,765 a 0,768) | 0,0326 (0,0324 a 0,0329) | −0,001 (−0,008 a +0,006) | 0,90 (0,89 a 0,90) | 21.377 (16) |
| `REING_30D_CDM` | Random Forest | K15 | 2.792.482 | 0,1309 (0,1279 a 0,1344) | 3,68 | 0,769 (0,767 a 0,771) | 0,0326 (0,0324 a 0,0328) | −0,001 (−0,008 a +0,006) | 0,95 (0,94 a 0,95) | 6.363 (7) |
| `REING_30D_CDM` | Random Forest | K20 | 2.792.482 | 0,1323 (0,1293 a 0,1357) | 3,72 | 0,770 (0,768 a 0,772) | 0,0326 (0,0324 a 0,0328) | −0,004 (−0,011 a +0,003) | 0,99 (0,98 a 0,99) | 18.303 (23) |
| `REING_30D_CDM` | Random Forest | K25 | 2.792.482 | 0,1347 (0,1317 a 0,1380) | 3,79 | 0,771 (0,769 a 0,773) | 0,0325 (0,0323 a 0,0327) | −0,004 (−0,011 a +0,003) | 1,00 (0,99 a 1,01) | 15.764 (13) |
| `REING_30D_CDM` | Random Forest | K30 | 2.792.482 | 0,1361 (0,1330 a 0,1396) | 3,83 | 0,771 (0,770 a 0,773) | 0,0325 (0,0323 a 0,0327) | −0,004 (−0,011 a +0,003) | 0,99 (0,99 a 1,00) | 17.823 (24) |
| `REING_30D_CDM` | Random Forest | NUCLEO | 2.792.482 | 0,1287 (0,1258 a 0,1320) | 3,62 | 0,767 (0,765 a 0,769) | 0,0326 (0,0324 a 0,0329) | +0,000 (−0,007 a +0,007) | 0,90 (0,89 a 0,91) | 20.270 (14) |
| `REING_30D_CDM` | Random Forest | AMPLIADO | 2.792.482 | 0,1287 (0,1258 a 0,1320) | 3,62 | 0,767 (0,765 a 0,769) | 0,0326 (0,0324 a 0,0329) | +0,000 (−0,007 a +0,007) | 0,90 (0,89 a 0,91) | 20.270 (14) |
| `REING_30D_CDM` | LASSO | K10 (el estable) | 2.792.482 | 0,1082 (0,1058 a 0,1107) | 3,04 | 0,734 (0,733 a 0,736) | 0,0331 (0,0329 a 0,0333) | +0,000 (−0,007 a +0,007) | 1,03 (1,02 a 1,04) | 0 (0) |
| `REING_30D_CDM` | LASSO | K15 | 2.792.482 | 0,1094 (0,1071 a 0,1119) | 3,08 | 0,738 (0,736 a 0,740) | 0,0330 (0,0328 a 0,0332) | +0,000 (−0,007 a +0,007) | 1,04 (1,03 a 1,04) | 0 (0) |
| `REING_30D_CDM` | LASSO | K20 | 2.792.482 | 0,1109 (0,1086 a 0,1133) | 3,12 | 0,743 (0,742 a 0,745) | 0,0330 (0,0328 a 0,0332) | +0,000 (−0,007 a +0,007) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_30D_CDM` | LASSO | K25 | 2.792.482 | 0,1120 (0,1097 a 0,1143) | 3,15 | 0,746 (0,744 a 0,747) | 0,0330 (0,0328 a 0,0332) | +0,000 (−0,007 a +0,007) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_30D_CDM` | LASSO | K30 | 2.792.482 | 0,1138 (0,1114 a 0,1162) | 3,20 | 0,746 (0,744 a 0,748) | 0,0329 (0,0327 a 0,0332) | +0,000 (−0,007 a +0,007) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_30D_CDM` | LASSO | NUCLEO | 2.792.482 | 0,1081 (0,1057 a 0,1105) | 3,04 | 0,734 (0,732 a 0,736) | 0,0331 (0,0329 a 0,0333) | +0,000 (−0,007 a +0,007) | 1,03 (1,02 a 1,04) | 0 (0) |
| `REING_30D_CDM` | LASSO | AMPLIADO | 2.792.482 | 0,1081 (0,1057 a 0,1105) | 3,04 | 0,734 (0,732 a 0,736) | 0,0331 (0,0329 a 0,0333) | +0,000 (−0,007 a +0,007) | 1,03 (1,02 a 1,04) | 0 (0) |
| `REING_7D` | XGBoost | A sin hospital | 3.347.652 | 0,0735 (0,0716 a 0,0756) | 3,56 | 0,736 (0,734 a 0,738) | 0,0197 (0,0196 a 0,0199) | +0,005 (−0,002 a +0,013) | 1,03 (1,02 a 1,04) | 0 (0) |
| `REING_7D` | Random Forest | A sin hospital | 3.347.652 | 0,0698 (0,0680 a 0,0719) | 3,38 | 0,726 (0,724 a 0,729) | 0,0198 (0,0196 a 0,0199) | −0,003 (−0,010 a +0,005) | 1,01 (1,00 a 1,02) | 364 (0) |
| `REING_7D` | LASSO | A sin hospital | 3.347.652 | 0,0574 (0,0562 a 0,0589) | 2,78 | 0,710 (0,708 a 0,712) | 0,0199 (0,0198 a 0,0201) | +0,000 (−0,007 a +0,009) | 1,02 (1,01 a 1,03) | 0 (0) |
| `REING_7D_CDM` | XGBoost | A sin hospital | 2.855.319 | 0,0671 (0,0642 a 0,0703) | 5,30 | 0,775 (0,772 a 0,777) | 0,0122 (0,0120 a 0,0123) | +0,008 (−0,003 a +0,018) | 1,03 (1,02 a 1,04) | 0 (0) |
| `REING_7D_CDM` | Random Forest | A sin hospital | 2.855.319 | 0,0640 (0,0610 a 0,0674) | 5,06 | 0,758 (0,755 a 0,760) | 0,0122 (0,0121 a 0,0123) | −0,005 (−0,015 a +0,006) | 0,96 (0,95 a 0,98) | 40.407 (29) |
| `REING_7D_CDM` | LASSO | A sin hospital | 2.855.319 | 0,0478 (0,0460 a 0,0499) | 3,78 | 0,737 (0,734 a 0,740) | 0,0123 (0,0122 a 0,0124) | +0,001 (−0,010 a +0,012) | 1,04 (1,03 a 1,05) | 0 (0) |
| `REING_30D` | XGBoost | A sin hospital | 3.275.432 | 0,1894 (0,1870 a 0,1921) | 3,21 | 0,765 (0,763 a 0,766) | 0,0517 (0,0515 a 0,0519) | +0,011 (+0,006 a +0,016) | 1,01 (1,01 a 1,02) | 0 (0) |
| `REING_30D` | Random Forest | A sin hospital | 3.275.432 | 0,1835 (0,1809 a 0,1862) | 3,11 | 0,759 (0,757 a 0,760) | 0,0519 (0,0517 a 0,0522) | −0,005 (−0,010 a −0,000) | 1,02 (1,01 a 1,03) | 100 (1) |
| `REING_30D` | LASSO | A sin hospital | 3.275.432 | 0,1672 (0,1651 a 0,1694) | 2,83 | 0,747 (0,746 a 0,748) | 0,0525 (0,0522 a 0,0527) | +0,000 (−0,005 a +0,005) | 1,02 (1,02 a 1,03) | 0 (0) |
| `REING_30D_CDM` | XGBoost | A sin hospital | 2.792.482 | 0,1456 (0,1425 a 0,1491) | 4,10 | 0,786 (0,785 a 0,788) | 0,0323 (0,0321 a 0,0325) | +0,018 (+0,011 a +0,025) | 1,01 (1,01 a 1,02) | 0 (0) |
| `REING_30D_CDM` | Random Forest | A sin hospital | 2.792.482 | 0,1397 (0,1366 a 0,1431) | 3,93 | 0,775 (0,774 a 0,777) | 0,0324 (0,0322 a 0,0326) | −0,006 (−0,013 a +0,001) | 1,02 (1,01 a 1,03) | 16.667 (12) |
| `REING_30D_CDM` | LASSO | A sin hospital | 2.792.482 | 0,1210 (0,1186 a 0,1233) | 3,40 | 0,756 (0,754 a 0,758) | 0,0328 (0,0326 a 0,0330) | +0,000 (−0,007 a +0,008) | 1,04 (1,03 a 1,05) | 0 (0) |

## 8. La calibración por año del alta de la A ajustada (D56)

| Variable | Modelo | Año | Casos | Observado | Predicho | Intercepto | Pendiente |
|---|---|---|---|---|---|---|---|
| `REING_7D` | XGBoost | 2019 | 644.415 | 2,04 % | 1,94 % | +0,055 (+0,038 a +0,073) | 1,02 (1,00 a 1,04) |
| `REING_7D` | XGBoost | 2020 | 446.923 | 2,10 % | 2,01 % | +0,042 (+0,022 a +0,064) | 1,02 (0,99 a 1,04) |
| `REING_7D` | XGBoost | 2021 | 508.698 | 1,94 % | 2,03 % | −0,051 (−0,072 a −0,029) | 1,07 (1,05 a 1,09) |
| `REING_7D` | XGBoost | 2022 | 564.053 | 1,94 % | 2,07 % | −0,067 (−0,087 a −0,049) | 1,06 (1,04 a 1,08) |
| `REING_7D` | XGBoost | 2023 | 615.867 | 2,13 % | 2,11 % | +0,009 (−0,008 a +0,026) | 1,03 (1,01 a 1,05) |
| `REING_7D` | XGBoost | 2024 | 567.696 | 2,25 % | 2,18 % | +0,033 (+0,016 a +0,050) | 1,03 (1,01 a 1,05) |
| `REING_7D` | Random Forest | 2019 | 644.415 | 2,04 % | 1,93 % | +0,062 (+0,044 a +0,079) | 1,00 (0,98 a 1,03) |
| `REING_7D` | Random Forest | 2020 | 446.923 | 2,10 % | 2,03 % | +0,033 (+0,013 a +0,054) | 1,00 (0,97 a 1,03) |
| `REING_7D` | Random Forest | 2021 | 508.698 | 1,94 % | 2,02 % | −0,044 (−0,065 a −0,023) | 1,07 (1,04 a 1,09) |
| `REING_7D` | Random Forest | 2022 | 564.053 | 1,94 % | 2,10 % | −0,082 (−0,101 a −0,064) | 1,04 (1,01 a 1,07) |
| `REING_7D` | Random Forest | 2023 | 615.867 | 2,13 % | 2,14 % | −0,007 (−0,024 a +0,010) | 1,01 (0,99 a 1,04) |
| `REING_7D` | Random Forest | 2024 | 567.696 | 2,25 % | 2,21 % | +0,019 (+0,002 a +0,037) | 1,03 (1,01 a 1,06) |
| `REING_7D` | LASSO | 2019 | 644.415 | 2,04 % | 1,92 % | +0,064 (+0,047 a +0,082) | 1,06 (1,04 a 1,09) |
| `REING_7D` | LASSO | 2020 | 446.923 | 2,10 % | 2,00 % | +0,048 (+0,027 a +0,070) | 1,01 (0,98 a 1,03) |
| `REING_7D` | LASSO | 2021 | 508.698 | 1,94 % | 2,07 % | −0,068 (−0,090 a −0,046) | 1,08 (1,05 a 1,10) |
| `REING_7D` | LASSO | 2022 | 564.053 | 1,94 % | 2,08 % | −0,074 (−0,094 a −0,055) | 1,04 (1,01 a 1,06) |
| `REING_7D` | LASSO | 2023 | 615.867 | 2,13 % | 2,12 % | +0,001 (−0,016 a +0,019) | 1,01 (0,98 a 1,03) |
| `REING_7D` | LASSO | 2024 | 567.696 | 2,25 % | 2,21 % | +0,021 (+0,003 a +0,040) | 0,99 (0,97 a 1,01) |
| `REING_7D_CDM` | XGBoost | 2019 | 544.868 | 1,25 % | 1,20 % | +0,045 (+0,023 a +0,069) | 1,05 (1,03 a 1,08) |
| `REING_7D_CDM` | XGBoost | 2020 | 369.956 | 1,27 % | 1,26 % | +0,012 (−0,017 a +0,043) | 1,01 (0,99 a 1,04) |
| `REING_7D_CDM` | XGBoost | 2021 | 433.203 | 1,20 % | 1,24 % | −0,033 (−0,061 a −0,005) | 1,04 (1,02 a 1,07) |
| `REING_7D_CDM` | XGBoost | 2022 | 477.527 | 1,22 % | 1,26 % | −0,041 (−0,069 a −0,015) | 1,04 (1,01 a 1,06) |
| `REING_7D_CDM` | XGBoost | 2023 | 531.434 | 1,30 % | 1,28 % | +0,016 (−0,010 a +0,041) | 1,05 (1,02 a 1,07) |
| `REING_7D_CDM` | XGBoost | 2024 | 498.331 | 1,35 % | 1,30 % | +0,037 (+0,012 a +0,062) | 1,04 (1,01 a 1,06) |
| `REING_7D_CDM` | Random Forest | 2019 | 544.868 | 1,25 % | 1,21 % | +0,034 (+0,011 a +0,059) | 0,98 (0,95 a 1,01) |
| `REING_7D_CDM` | Random Forest | 2020 | 369.956 | 1,27 % | 1,28 % | −0,002 (−0,032 a +0,028) | 0,93 (0,90 a 0,96) |
| `REING_7D_CDM` | Random Forest | 2021 | 433.203 | 1,20 % | 1,23 % | −0,030 (−0,058 a −0,002) | 0,96 (0,93 a 1,00) |
| `REING_7D_CDM` | Random Forest | 2022 | 477.527 | 1,22 % | 1,29 % | −0,058 (−0,085 a −0,032) | 0,96 (0,93 a 1,00) |
| `REING_7D_CDM` | Random Forest | 2023 | 531.434 | 1,30 % | 1,30 % | +0,002 (−0,024 a +0,028) | 0,97 (0,94 a 1,00) |
| `REING_7D_CDM` | Random Forest | 2024 | 498.331 | 1,35 % | 1,32 % | +0,023 (−0,002 a +0,048) | 0,99 (0,95 a 1,02) |
| `REING_7D_CDM` | LASSO | 2019 | 544.868 | 1,25 % | 1,18 % | +0,057 (+0,034 a +0,082) | 1,10 (1,07 a 1,13) |
| `REING_7D_CDM` | LASSO | 2020 | 369.956 | 1,27 % | 1,26 % | +0,013 (−0,016 a +0,043) | 1,00 (0,97 a 1,03) |
| `REING_7D_CDM` | LASSO | 2021 | 433.203 | 1,20 % | 1,25 % | −0,046 (−0,075 a −0,019) | 1,02 (0,99 a 1,05) |
| `REING_7D_CDM` | LASSO | 2022 | 477.527 | 1,22 % | 1,28 % | −0,055 (−0,083 a −0,028) | 1,02 (1,00 a 1,05) |
| `REING_7D_CDM` | LASSO | 2023 | 531.434 | 1,30 % | 1,30 % | +0,003 (−0,023 a +0,029) | 1,05 (1,02 a 1,07) |
| `REING_7D_CDM` | LASSO | 2024 | 498.331 | 1,35 % | 1,32 % | +0,022 (−0,004 a +0,048) | 1,03 (1,00 a 1,06) |
| `REING_30D` | XGBoost | 2019 | 644.415 | 5,70 % | 5,53 % | +0,034 (+0,023 a +0,045) | 1,02 (1,01 a 1,03) |
| `REING_30D` | XGBoost | 2020 | 413.202 | 5,66 % | 5,66 % | +0,001 (−0,012 a +0,016) | 1,01 (1,00 a 1,03) |
| `REING_30D` | XGBoost | 2021 | 508.698 | 5,62 % | 5,71 % | −0,018 (−0,030 a −0,005) | 1,03 (1,02 a 1,05) |
| `REING_30D` | XGBoost | 2022 | 564.053 | 5,76 % | 5,82 % | −0,011 (−0,023 a +0,001) | 1,02 (1,01 a 1,04) |
| `REING_30D` | XGBoost | 2023 | 615.867 | 6,14 % | 6,02 % | +0,023 (+0,012 a +0,033) | 1,01 (1,00 a 1,02) |
| `REING_30D` | XGBoost | 2024 | 529.197 | 6,45 % | 6,29 % | +0,028 (+0,017 a +0,039) | 1,01 (0,99 a 1,02) |
| `REING_30D` | Random Forest | 2019 | 644.415 | 5,70 % | 5,42 % | +0,056 (+0,045 a +0,067) | 1,03 (1,02 a 1,05) |
| `REING_30D` | Random Forest | 2020 | 413.202 | 5,66 % | 5,75 % | −0,016 (−0,029 a −0,002) | 1,02 (1,00 a 1,03) |
| `REING_30D` | Random Forest | 2021 | 508.698 | 5,62 % | 5,73 % | −0,022 (−0,034 a −0,009) | 1,06 (1,04 a 1,07) |
| `REING_30D` | Random Forest | 2022 | 564.053 | 5,76 % | 6,01 % | −0,047 (−0,059 a −0,035) | 1,03 (1,01 a 1,04) |
| `REING_30D` | Random Forest | 2023 | 615.867 | 6,14 % | 6,18 % | −0,007 (−0,018 a +0,003) | 1,01 (1,00 a 1,03) |
| `REING_30D` | Random Forest | 2024 | 529.197 | 6,45 % | 6,44 % | +0,001 (−0,011 a +0,012) | 1,02 (1,01 a 1,04) |
| `REING_30D` | LASSO | 2019 | 644.415 | 5,70 % | 5,48 % | +0,044 (+0,033 a +0,055) | 1,08 (1,07 a 1,10) |
| `REING_30D` | LASSO | 2020 | 413.202 | 5,66 % | 5,72 % | −0,011 (−0,025 a +0,004) | 1,02 (1,00 a 1,03) |
| `REING_30D` | LASSO | 2021 | 508.698 | 5,62 % | 5,82 % | −0,040 (−0,052 a −0,027) | 1,07 (1,06 a 1,09) |
| `REING_30D` | LASSO | 2022 | 564.053 | 5,76 % | 5,91 % | −0,028 (−0,041 a −0,016) | 1,01 (1,00 a 1,03) |
| `REING_30D` | LASSO | 2023 | 615.867 | 6,14 % | 6,10 % | +0,008 (−0,003 a +0,018) | 1,00 (0,99 a 1,01) |
| `REING_30D` | LASSO | 2024 | 529.197 | 6,45 % | 6,36 % | +0,015 (+0,003 a +0,027) | 0,99 (0,97 a 1,00) |
| `REING_30D_CDM` | XGBoost | 2019 | 544.868 | 3,49 % | 3,38 % | +0,036 (+0,021 a +0,051) | 1,03 (1,02 a 1,05) |
| `REING_30D_CDM` | XGBoost | 2020 | 341.220 | 3,40 % | 3,44 % | −0,011 (−0,031 a +0,008) | 1,02 (1,00 a 1,04) |
| `REING_30D_CDM` | XGBoost | 2021 | 433.203 | 3,37 % | 3,38 % | −0,006 (−0,024 a +0,011) | 1,00 (0,99 a 1,02) |
| `REING_30D_CDM` | XGBoost | 2022 | 477.527 | 3,52 % | 3,50 % | +0,005 (−0,013 a +0,021) | 1,02 (1,00 a 1,03) |
| `REING_30D_CDM` | XGBoost | 2023 | 531.434 | 3,69 % | 3,60 % | +0,029 (+0,013 a +0,044) | 1,01 (1,00 a 1,03) |
| `REING_30D_CDM` | XGBoost | 2024 | 464.230 | 3,79 % | 3,66 % | +0,041 (+0,024 a +0,056) | 1,00 (0,99 a 1,02) |
| `REING_30D_CDM` | Random Forest | 2019 | 544.868 | 3,49 % | 3,36 % | +0,041 (+0,026 a +0,056) | 1,05 (1,03 a 1,07) |
| `REING_30D_CDM` | Random Forest | 2020 | 341.220 | 3,40 % | 3,53 % | −0,041 (−0,060 a −0,022) | 1,02 (1,00 a 1,05) |
| `REING_30D_CDM` | Random Forest | 2021 | 433.203 | 3,37 % | 3,42 % | −0,018 (−0,037 a −0,001) | 1,02 (1,00 a 1,04) |
| `REING_30D_CDM` | Random Forest | 2022 | 477.527 | 3,52 % | 3,64 % | −0,038 (−0,054 a −0,021) | 1,03 (1,01 a 1,05) |
| `REING_30D_CDM` | Random Forest | 2023 | 531.434 | 3,69 % | 3,70 % | −0,002 (−0,017 a +0,014) | 1,01 (1,00 a 1,03) |
| `REING_30D_CDM` | Random Forest | 2024 | 464.230 | 3,79 % | 3,76 % | +0,010 (−0,006 a +0,026) | 1,02 (1,00 a 1,04) |
| `REING_30D_CDM` | LASSO | 2019 | 544.868 | 3,49 % | 3,34 % | +0,048 (+0,032 a +0,064) | 1,12 (1,10 a 1,13) |
| `REING_30D_CDM` | LASSO | 2020 | 341.220 | 3,40 % | 3,51 % | −0,034 (−0,054 a −0,015) | 1,04 (1,02 a 1,06) |
| `REING_30D_CDM` | LASSO | 2021 | 433.203 | 3,37 % | 3,48 % | −0,036 (−0,056 a −0,019) | 1,03 (1,01 a 1,05) |
| `REING_30D_CDM` | LASSO | 2022 | 477.527 | 3,52 % | 3,58 % | −0,019 (−0,036 a −0,002) | 1,03 (1,01 a 1,05) |
| `REING_30D_CDM` | LASSO | 2023 | 531.434 | 3,69 % | 3,67 % | +0,007 (−0,008 a +0,024) | 1,02 (1,01 a 1,04) |
| `REING_30D_CDM` | LASSO | 2024 | 464.230 | 3,79 % | 3,74 % | +0,016 (−0,000 a +0,032) | 1,01 (0,99 a 1,03) |
