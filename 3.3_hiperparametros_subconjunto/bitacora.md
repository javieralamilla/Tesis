# Bitácora de la actividad 3.3: hiperparámetros y extracción del subconjunto

Registro de los hallazgos y decisiones de la actividad 3.3 de la Carta Gantt («Hiperparámetros y extracción del subconjunto»), que corresponde a la Etapa 5, en la optimización de los hiperparámetros, y a la Etapa 6, la extracción del subconjunto, del procedimiento de la propuesta (D59, bitácora de la 3.2). Continúa la numeración de las bitácoras anteriores (`docs/bitacora.md`, `2.2_depuracion_etiquetado/bitacora.md`, `2.3_validacion_particion/bitacora.md`, `3.1_filtro_dimensionalidad/bitacora.md` y `3.2_entrenamiento_modelos/bitacora.md`): aquí están las decisiones D69 a D75. Una entrada no se borra: si una decisión cambia, se agrega una nueva entrada que la reemplaza y se indica en el campo **Estado**.

Las decisiones D69 a D75 se tomaron el 1 y el 2 de diciembre de 2026, antes de escribir el código, una por una y con el visto bueno de la persona a cargo. Fijan el plan de la actividad (D69), cómo se valida el ajuste de los hiperparámetros (D70), cómo se ajusta cada modelo (D71 el LASSO, D72 el Random Forest y D73 XGBoost), qué valores usan las otras listas de códigos (D74) y cómo se comprueba la condición que puso el profesor guía a la lista A (D75). Responden a la revisión del profesor guía del 28 de noviembre de 2026, cuyos pendientes están en la bitácora de la 3.2. Las pruebas con muestras que acompañan a D71 a D75 se hicieron en el portátil, en modo solo lectura y solo con el conjunto de desarrollo: ilustran cada decisión, pero no reemplazan los resultados, que se calculan en el servidor con todos los casos. El conjunto de prueba no se abre: se usa una sola vez, en la actividad 4.1.

**Tipos de entrada:** `H` = hallazgo (algo que se observó en los datos),
`D` = decisión (algo que se resolvió hacer).

**Estados:** *Adoptada* · *Pendiente de validar con profesor guía* · *Reemplazada por …*

---

## Resumen de las definiciones

| Tema | Entrada | Definición |
|---|---|---|
| El plan | D69 | Cuatro pasos, en orden: ajustar los hiperparámetros con la lista A; cerrar la elección de la lista, comparándola con la sin filtro y con listas del mismo tamaño elegidas sin mirar el reingreso; extraer el subconjunto (Etapa 6), con y sin hospital; y comprobarlo en validación cruzada. El conjunto de prueba, la validación temporal, SHAP y el contraste con la evidencia quedan para la 4.1, la 4.2 y la 4.3. |
| Cómo se valida el ajuste | D70 | Con los mismos cinco pliegues por paciente de la 3.2, sin validación anidada. Gana la combinación con mayor AUPRC de las predicciones fuera de pliegue juntas. El optimismo de elegir con los mismos datos se estima entre 0,1 % y 1,2 % de AUPRC y se mide en la 4.1. |
| El LASSO | D71 | Una grilla de 19 valores de C, de 0,000001 a 1, y la regla de un error estándar: la penalización más fuerte cuya AUPRC no baja de la mejor menos un error estándar. |
| El Random Forest | D72 | Búsqueda aleatoria de 20 combinaciones del tamaño mínimo de hoja (de 1 a 1.000), las columnas por pregunta y los casos por árbol. Gana la mejor AUPRC; entre las que quedan a menos de un error estándar, la de pendiente de calibración más cercana a 1. |
| XGBoost | D73 | Búsqueda aleatoria de 50 combinaciones de seis perillas. Se elige igual que en el Random Forest. |
| Las otras listas | D74 | Usan los valores ajustados con la lista A, como pidió el profesor guía. Se repiten con los modelos ajustados solo la comparación con la sin filtro y con las listas de referencia. |
| La condición de la lista A | D75 | La A se compara con las listas más frecuentes, con cinco listas al azar del mismo tamaño y con una lista sin códigos. La A las supera si cada una pierde frente a ella con los márgenes del objetivo específico 3; si no, el aporte del filtro es reducir la dimensión. |

---

### D69 · 2026-12-01 · El plan de la actividad 3.3: qué se hace, en qué orden y qué queda fuera
- **Actividad:** 3.3 (Etapas 5, en la optimización de los hiperparámetros, y 6 de la propuesta; D59)
- **Qué tiene que dejar fijo:** La Etapa 7 empieza «Fijados el espacio de variables, los hiperparámetros y el subconjunto seleccionado». La 3.3 deja fijas esas tres cosas, solo con el conjunto de desarrollo, antes de abrir el conjunto de prueba en la 4.1.
- **Decisión:** Cuatro pasos, en este orden, más el cierre:

  | Paso | Qué se hace | Con qué | Qué entrega |
  |---|---|---|---|
  | 1. Ajustar los hiperparámetros | Búsqueda por AUPRC en los cinco pliegues (D70 a D73) | Lista A con hospital, las cuatro variables y los tres modelos. Sin hospital se usan los mismos valores, para que la diferencia sea solo el hospital | Los valores de cada modelo y variable, y los casos con 0 del Random Forest contados otra vez (H45) |
  | 2. Cerrar la elección de la lista | La A frente a la lista sin filtro y frente a listas del mismo tamaño elegidas sin mirar el reingreso, con los márgenes de D64 (D74 y D75) | Los modelos ajustados | Los veredictos y el aporte del filtro: demostrado o reducción de la dimensión |
  | 3. Extraer el subconjunto (Etapa 6) | El orden de variables de cada modelo (los pesos distintos de 0 del LASSO; la importancia por permutación en los pliegues de validación, por variable original, en Random Forest y XGBoost), el consenso de 2 de 3 en un rango de k, el rango promedio (Borda) y las cuatro definiciones con el índice de Jaccard, con el núcleo común y el ampliado | Los modelos ajustados y la lista elegida, con y sin hospital | El subconjunto de cada definición, el núcleo común y el ampliado, las variables limítrofes y los códigos que cambian sin hospital |
  | 4. Comprobar el subconjunto | El modelo restringido frente al completo, con los márgenes del objetivo específico 3 | Los mismos pliegues | La cifra de validación cruzada que la Etapa 7 compara con la del conjunto de prueba |
  | Cierre | La bitácora y el informe de avance 7, que además responde lo pendiente de la revisión del 28 de noviembre | | |

- **Por qué en ese orden:** El ajuste va primero porque el profesor guía pidió repetir con los modelos ajustados las comparaciones de listas, y porque con los valores de la 3.2 dos de los tres modelos no sirven para ordenar variables: el LASSO con C = 1 casi no deja pesos en 0 (D62) y el Random Forest empata en 0 a 455.804 casos de `REING_7D_CDM` (H45). La lista se cierra antes de seleccionar porque las variables se eligen dentro de ella. La comprobación va al final porque necesita el subconjunto.
- **Por qué el paso 4 es de la 3.3:** La propuesta pide reportar los criterios de éxito «en paralelo con los de validación cruzada» y, en la Etapa 7, la diferencia respecto de lo estimado en validación cruzada. Esa cifra solo se puede calcular con el conjunto de desarrollo.
- **Qué no se hace en la 3.3 (D59):** El reajuste con todo el desarrollo y la evaluación en el conjunto de prueba, la validación temporal y el ajuste del intercepto que pidió el profesor guía (4.1); SHAP (4.2) y el contraste con la evidencia (4.3).
- **Costo:** Tiempos por vuelta en bioserver5 con la lista A, según el registro del script 17: regresión logística, de 63 s (`REING_30D`) a 864 s (`REING_7D_CDM`), con un procesador; Random Forest, de 238 a 631 s, con 50; XGBoost, de 4 a 5 s. Antes de lanzar va una prueba de tiempos, como H37.
- **Visto bueno:** La persona a cargo de la tesis lo aprobó el 1 de diciembre de 2026 («Sí, apruébala»).
- **Precisa a:** D59 (bitácora de la 3.2), en lo que le toca a la 3.3. Responde a la revisión del profesor guía del 28 de noviembre de 2026 (decisiones 1 y 3 y punto 6).
- **Evidencia:** `3.2_entrenamiento_modelos/reportes/17_registro.csv` (tiempos), leído el 30 de noviembre de 2026.
- **Estado:** Adoptada. Pendiente de validar con profesor guía.

### D70 · 2026-12-01 · Cómo se valida el ajuste de los hiperparámetros: los mismos cinco pliegues, sin anidar
- **Actividad:** 3.3 (Etapa 5)
- **Qué dice la propuesta:** «sus hiperparámetros se optimizan mediante validación cruzada interna». En la propuesta, «interna» quiere decir dentro del conjunto de desarrollo, como en la «validación temporal interna al desarrollo» de la Etapa 4.
- **Las dos lecturas:**

  | | Mismos cinco pliegues | Validación cruzada anidada |
  |---|---|---|
  | Cómo se mide cada combinación | Se entrena con cuatro pliegues y se predice el quinto, cinco veces; la AUPRC se calcula con las predicciones juntas | Dentro de cada vuelta, los cuatro pliegues de entrenamiento se vuelven a dividir para elegir la combinación, y recién entonces se predice el pliegue de la vuelta |
  | Entrenamientos por combinación | 5 | Unos 20, más los finales |
  | Random Forest con 20 combinaciones | Unas 45 horas | Unas 135 a 180 horas |
  | Valores al final | Un juego por modelo y variable | Cinco, uno por vuelta; para fijar uno hay que hacer igual la lectura simple |
  | Optimismo de la cifra | Algo, porque los mismos casos eligen y miden | Ninguno |

- **Decisión:** Se ajusta con los mismos cinco pliegues por paciente de la 3.2 (D52), cada vuelta con su lista (D53). Cada combinación se mide con la AUPRC de las predicciones fuera de pliegue juntas (D63), el criterio principal de la propuesta, y gana la más alta. Son 12 ajustes, uno por variable y modelo, con hospital; sin hospital se usan los mismos valores (D69). El conjunto de prueba no se toca. Cómo se desempatan las combinaciones casi iguales se decide con cada modelo (D71 a D73).
- **Cuánto optimismo, con los datos:** La diferencia de AUPRC entre dos versiones medidas con los mismos pacientes se mueve por azar lo que muestran los semianchos de los intervalos pareados de H43 y H44. Si se probaran 20 combinaciones que en realidad rinden igual y se eligiera la mejor, la ganadora quedaría arriba por suerte en unos dos tercios de ese semiancho (el máximo esperado de 20 normales, 1,87, dividido por la raíz de 2 y por 1,96: 0,674). Es el peor caso:

  | Variable | Semiancho con XGBoost (% relativo de AUPRC) | Optimismo máximo (% relativo) |
  |---|---|---|
  | `REING_7D_CDM` | 1,8 % | 1,2 % |
  | `REING_7D` | 0,9 % | 0,6 % |
  | `REING_30D_CDM` | 0,6 % | 0,4 % |
  | `REING_30D` | 0,3 % | 0,2 % |

  Con los tres modelos queda entre 0,1 % y 1,2 %, frente al margen de 10 % del objetivo específico 3. La AUPRC de cada vuelta ya era pareja en la 3.2: la de XGBoost en `REING_30D` fue de 0,180 a 0,182.
- **Por qué no anidar:** Cuesta de tres a cuatro veces más, deja cinco juegos de valores cuando las Etapas 6 y 7 necesitan uno, y su única ganancia, una cifra sin optimismo, ya la da la Etapa 7: el conjunto de prueba en la 4.1, con la diferencia respecto de la validación cruzada informada de forma explícita.
- **Alternativa descartada:** Reservar una parte del desarrollo solo para ajustar: sería otra partición, que la propuesta no tiene, y dejaría menos casos para entrenar.
- **Referencias:** Varma, S. y Simon, R. (2006), *BMC Bioinformatics*, 7, 91; Cawley, G. C. y Talbot, N. L. C. (2010), *Journal of Machine Learning Research*, 11, 2079–2107.
- **Visto bueno:** La persona a cargo de la tesis lo aprobó el 1 de diciembre de 2026 («Sí, apruébala»).
- **Evidencia:** `18_metricas.csv` (AUPRC por vuelta) y `18_comparaciones.csv` (intervalos pareados) de la 3.2, leídos el 1 de diciembre de 2026.
- **Estado:** Adoptada. Pendiente de validar con profesor guía.

### D71 · 2026-12-01 · El ajuste del LASSO: una grilla de C y la regla de un error estándar
- **Actividad:** 3.3 (Etapa 5)
- **Qué es C:** El LASSO elige los pesos que hacen más chica la suma del error, sumado sobre todos los casos de entrenamiento, más un precio por cada unidad de peso, sin su signo. Ese precio es 1/C (en scikit-learn la cuenta se escribe «suma de los pesos + C × error», que es lo mismo dividido por C). Al partir, una columna entra al modelo solo si su empuje, lo que bajaría el error si su peso dejara de ser 0, supera el precio. Con la preparación de D60, el empuje es el número de casos de entrenamiento por la desviación típica del reingreso por la correlación de la columna con el reingreso; en una columna sí/no, esa correlación es la V de Cramér del filtro de la 3.1. En `REING_30D` son 2,62 millones × 0,2356 = 617.272 veces la correlación:

  | C | Precio por unidad de peso | Correlación mínima para entrar | Columnas que la superan (de 871) |
  |---|---|---|---|
  | 1 (la 3.2) | 1 | 0,0000016 | 871 |
  | 0,001 | 1.000 | 0,0016 | 749 |
  | 0,0001 | 10.000 | 0,016 | 292 |
  | 0,000022 | 45.455 | 0,074 | 11 |
  | 0,000001 | 1.000.000 | 1,62 | 0 |

  Por eso con C = 1 casi ningún peso quedaba en 0 (D62). Cuando una columna entra, el empuje de las que dicen casi lo mismo baja: `HOSP_PREVIAS` tiene la segunda correlación (0,135), pero repite a `HOSP_PREVIAS_NO_PLANIF` (0,143; correlación de rangos 0,90, D59) y entra después.
- **Decisión:** Se prueba una grilla de 19 valores de C, de 0,000001 a 1, tres por cada factor de 10, la misma en las cuatro variables. Lo demás queda como en la 3.2: liblinear, `intercept_scaling` = 100, tolerancia 0,0001, hasta 1.000 pasadas y sin ponderar (D61, D62 y H36). Se elige con la regla de un error estándar: la penalización más fuerte, el C más chico, cuya AUPRC no baja de la mejor menos un error estándar, que es la desviación típica de la AUPRC de las cinco vueltas dividida por la raíz de 5. Sin hospital se usa el mismo C (D69).
- **Por qué una grilla:** Hay una sola perilla, y la grilla recorre todo el rango en orden. La búsqueda aleatoria se usa en los modelos con varias perillas (D72 y D73).
- **Por qué la regla de un error estándar:** El objetivo es un subconjunto reducido: si dos penalizaciones predicen igual dentro del margen de error, corresponde la que deja menos variables. Además evita elegir por suerte (D70). Es la regla estándar del LASSO (Hastie, Tibshirani y Friedman, 2009) y la de glmnet.
- **Ejemplo con los datos:** Muestra del 20 % de los pacientes de `REING_30D` (655.399 casos y 38.691 reingresos), lista A de cada pliegue y las cinco vueltas. Los valores de C son los equivalentes con todos los casos:

  | C | AUPRC promedio de las cinco vueltas | Variables con peso (de unas 453) |
  |---|---|---|
  | 0,0000048 | 0,059, igual a la prevalencia | 0 |
  | 0,000022 | 0,136 | 4 |
  | 0,000047 | 0,143 | 11 |
  | 0,00010 | 0,153 | 30 |
  | 0,00022 | 0,160 | 87 |
  | 0,00047 | 0,165 (la regla de un error estándar) | 190 |
  | 0,0010 | 0,167 (la mejor) | 283 |
  | 0,0022 | 0,167 | 360 |

  Las cuatro primeras en entrar, iguales en las cinco vueltas, son `ESPECIALIDAD_INTERVENCION`, `HOSP_PREVIAS_NO_PLANIF`, `INDICE_COMORBILIDAD` y `RIESGO_MORTALIDAD`; después entran `CDM`, `ESTADIA`, `HOSP_PREVIAS`, `N_DIAGNOSTICOS`, `TIPO_ALTA`, `SEVERIDAD` y la transfusión de glóbulos rojos (99.04). En la mejor, la AUPRC de las vueltas fue 0,163, 0,174, 0,170, 0,161 y 0,168: el error estándar es 0,0023 y el límite, 0,1648. Con todos los casos el error estándar es mucho más chico (en la 3.2, unos 0,0003 en `REING_30D` y 0,0007 en `REING_7D_CDM`), así que la regla queda más cerca de la mejor. Es una ilustración: el C de cada variable se elige en el servidor.
- **Costo:** Cada valor de C tarda a lo más lo que tardó C = 1 en la 3.2, de 1 a 14 minutos por vuelta, y los valores chicos, segundos. La regresión logística usa un procesador, así que varias corren a la vez, con el límite de la memoria (de 12 a 25 GB cada una).
- **Referencias:** Hastie, T., Tibshirani, R. y Friedman, J. (2009), *The Elements of Statistical Learning*, 2.ª ed., Springer, sección 7.10; Friedman, J., Hastie, T. y Tibshirani, R. (2010), *Journal of Statistical Software*, 33(1), 1–22.
- **Visto bueno:** La persona a cargo de la tesis lo aprobó el 1 de diciembre de 2026 («si apruebala») y pidió que se le explicara mejor qué es C; se le explicó el mismo día con las correlaciones de la tabla.
- **Precisa a:** D62 (bitácora de la 3.2), en el valor de C.
- **Evidencia:** exploración de solo lectura del 1 de diciembre de 2026: la muestra del 20 % con scikit-learn 1.9.0 en el portátil y las correlaciones con todo el conjunto de desarrollo.
- **Estado:** Adoptada. Pendiente de validar con profesor guía.

### D72 · 2026-12-01 · El ajuste del Random Forest: búsqueda aleatoria con el tamaño mínimo de hoja
- **Actividad:** 3.3 (Etapa 5; responde al punto 6 de la revisión del profesor guía del 28 de noviembre de 2026 y a H45)
- **El problema:** En la 3.2 una hoja podía quedar con un solo paciente. Los árboles seguían preguntando hasta formar grupos chiquitos, casi siempre sin reingresos, y el árbol les asignaba 0 %; si un paciente caía en un grupo así en los 100 árboles, su probabilidad quedaba en 0 exacto (H45).
- **Decisión:** Búsqueda aleatoria de 20 combinaciones, sorteadas con semilla 2026:

  | Perilla | Qué controla | En la 3.2 | Rango |
  |---|---|---|---|
  | Tamaño mínimo de hoja | Cuántos pacientes, como mínimo, tiene cada grupo final | 1 | De 1 a 1.000, en escala logarítmica |
  | Columnas por pregunta | Entre cuántas columnas sorteadas elige cada pregunta | La raíz del total | La raíz, el doble o el triple |
  | Casos por árbol | Con cuántos casos de entrenamiento se arma cada árbol, sorteados con reemplazo | Todos | Todos o la mitad |

  Quedan fijos los 100 árboles, el mínimo de 10 casos para dividir, la profundidad sin límite (la pone el tamaño de hoja) y sin ponderar (D61). Gana la mejor AUPRC (D70); entre las combinaciones que quedan a menos de un error estándar de la mejor, se elige la de pendiente de calibración más cercana a 1. Se informan, en cada variable, los casos con 0 y la pendiente del Random Forest elegido. Sin hospital se usan los mismos valores (D69).
- **La pendiente de calibración:** Menor que 1, las probabilidades son demasiado extremas, como los 0 exactos; mayor que 1, demasiado tímidas, cerca del promedio; cerca de 1, bien calibradas.
- **Ejemplo con los datos:** Muestra del 10 % de los pacientes de `REING_7D_CDM` (286.072 casos y 3.685 reingresos), vuelta 1 (229.283 casos de entrenamiento y 56.789 de validación, con 704 reingresos), 506 columnas y 100 árboles:

  | Hoja mínima | Casos con 0 | AUPRC | AUROC | Pendiente | Tiempo |
  |---|---|---|---|---|---|
  | 1 (la 3.2) | 7.805 (13,7 %) | 0,0538 | 0,726 | 0,64 | 89 s |
  | 10 | 3 | 0,0565 | 0,738 | 1,07 | 70 s |
  | 50 | 0 | 0,0558 | 0,742 | 1,25 | 42 s |
  | 200 | 0 | 0,0494 | 0,733 | 1,37 | 23 s |
  | 1.000 | 0 | 0,0404 | 0,711 | 1,52 | 10 s |
  | 200, con 66 columnas por pregunta | 0 | 0,0512 | 0,740 | 1,16 | 62 s |
  | 200, con la mitad de los casos por árbol | 0 | 0,0494 | 0,726 | 1,39 | 13 s |

  La hoja 1 reproduce H45 (con todos los casos, 16 % en 0 y pendiente 0,63). Con hojas de al menos 10 casos los ceros desaparecen y la AUPRC y el AUROC suben; con hojas muy grandes el modelo se vuelve tosco y tímido. Más columnas por pregunta ayudaron con hoja 200, con 2,7 veces más tiempo; la mitad de los casos dio la misma AUPRC en 40 % menos tiempo. Con 704 reingresos para medir, diferencias de milésimas pueden ser azar; el mejor punto con todos los casos se busca en el servidor. En la muestra, la regla de desempate elegiría la hoja 10 (AUPRC 0,0565 y pendiente 1,07) sobre la 50 (0,0558 y 1,25).
- **Costo:** En la 3.2 el Random Forest tardó de 4 a 11 minutos por vuelta. Las hojas grandes y la mitad de los casos lo aceleran; más columnas lo hacen más lento. Se estiman de uno a dos días de servidor con 50 procesadores.
- **Visto bueno:** La persona a cargo de la tesis lo aprobó el 1 de diciembre de 2026 («Sí, apruébala»).
- **Precisa a:** D62 (bitácora de la 3.2), en los valores del Random Forest. Responde a H45.
- **Evidencia:** exploración de solo lectura del 1 de diciembre de 2026 con scikit-learn 1.9.0 en el portátil.
- **Estado:** Adoptada. Pendiente de validar con profesor guía.

### D73 · 2026-12-01 · El ajuste de XGBoost: búsqueda aleatoria de 50 combinaciones
- **Actividad:** 3.3 (Etapa 5)
- **Decisión:** Búsqueda aleatoria de 50 combinaciones, sorteadas con semilla 2026:

  | Perilla | Qué controla | En la 3.2 | Rango |
  |---|---|---|---|
  | Número de árboles | Cuántas correcciones se hacen | 100 | De 100 a 1.500 |
  | Tasa de aprendizaje | Qué parte de cada corrección se aplica | 0,3 | De 0,01 a 0,3, en escala logarítmica |
  | Profundidad máxima | Cuántas preguntas en cadena hace cada árbol | 6 | De 3 a 10 |
  | Peso mínimo por hoja | Como la hoja mínima del Random Forest, medida en información | 1 | De 1 a 100, en escala logarítmica |
  | Fracción de casos por árbol | Qué parte de los casos ve cada árbol | 1 | De 0,5 a 1 |
  | Fracción de columnas por árbol | Qué parte de las columnas ve cada árbol | 1 | De 0,3 a 1 |

  Quedan fijos sin ponderar (D61), las penalizaciones internas de XGBoost en sus valores por defecto y el cálculo `hist` en el procesador (H37). Se elige igual que en el Random Forest (D72): la mejor AUPRC y, entre las que quedan a menos de un error estándar, la de pendiente más cercana a 1. Sin hospital se usan los mismos valores (D69).
- **El peso mínimo por hoja:** Cada paciente aporta p(1 − p), con p su riesgo. En `REING_7D_CDM`, uno de riesgo promedio aporta 0,0125, así que un peso de 1 son unos 80 pacientes y uno de 100, unos 8.000; en `REING_30D`, unos 18 y 1.800.
- **Por qué 50 combinaciones:** XGBoost tiene seis perillas y cada vuelta tarda segundos. Con 50 sorteos hay más de 90 % de probabilidad de que alguna combinación caiga en el 5 % mejor de todas las posibles (Bergstra y Bengio, 2012).
- **Ejemplo con los datos:** La misma muestra y vuelta de D72, con la configuración de la 3.2 y 11 combinaciones sorteadas:

  | Combinación | Tasa | Árboles | Profundidad | AUPRC | Pendiente |
  |---|---|---|---|---|---|
  | La de la 3.2 | 0,30 | 100 | 6 | 0,043 | 0,77 |
  | Sorteada n.º 6, la mejor | 0,034 | 992 | 5 | 0,057 | 0,97 |
  | Sorteada n.º 9 | 0,047 | 467 | 8 | 0,055 | 0,94 |
  | Sorteada n.º 11 | 0,055 | 506 | 7 | 0,054 | 0,91 |
  | Sorteada n.º 3 | 0,24 | 249 | 10 | 0,040 | 0,63 |
  | Sorteada n.º 2, la peor | 0,23 | 848 | 9 | 0,027 | No se pudo calcular |

  En la muestra ganan los pasos chicos con muchos árboles, y los pasos grandes con árboles hondos se aprenden de memoria los casos de entrenamiento. La configuración de la 3.2 se sobreajusta en la muestra, pero no con todos los casos (AUPRC 0,060 y pendiente 0,95 en `REING_7D_CDM`), porque con diez veces más datos eso cuesta más: el mejor punto se busca en el servidor. La pendiente fue de 0,63 a 0,97 según la combinación, así que el desempate por calibración sirve.
- **Costo:** De 10 a 40 segundos por vuelta; unas 4 a 8 horas de servidor para las 50 combinaciones en las cuatro variables.
- **Referencia:** Bergstra, J. y Bengio, Y. (2012), *Journal of Machine Learning Research*, 13, 281–305.
- **Visto bueno:** La persona a cargo de la tesis lo aprobó el 1 de diciembre de 2026 («Sí, apruébala»).
- **Precisa a:** D62 (bitácora de la 3.2), en los valores de XGBoost.
- **Evidencia:** exploración de solo lectura del 1 de diciembre de 2026 con XGBoost 3.3.0 en el portátil.
- **Estado:** Adoptada. Pendiente de validar con profesor guía.

### D74 · 2026-12-01 · Las otras listas usan los valores ajustados con la lista A
- **Actividad:** 3.3 (paso 2 de D69; responde al punto 6 de la revisión del profesor guía del 28 de noviembre de 2026)
- **Decisión:** En el paso 2, la lista sin filtro y las listas de referencia (D75) usan, en cada variable y modelo, los valores elegidos con la lista A (D71 a D73). Se repiten con los modelos ajustados solo esas comparaciones, que son las que pidió el profesor guía; las de la agrupada y la C quedan como en la 3.2 (H43).
- **Por qué:** Es lo que pidió el profesor guía («con los modelos ajustados, basta repetir la comparación de la lista A con la lista sin filtro y con las referencias») y la misma lógica de D64: todo igual salvo la lista, así que si el resultado cambia es por la lista. En los modelos de árboles las perillas se definen en proporción al número de columnas, así que se adaptan solas: el Random Forest de `REING_7D_CDM` mira 22 columnas por pregunta con la A (la raíz de 503) y 86 con la sin filtro (la raíz de 7.422). En el LASSO el precio por unidad de peso es el mismo, y el modelo hace su propia selección dentro de la lista grande: en `REING_30D` con C = 0,001, al partir tienen empuje para entrar 3.382 de los 7.116 códigos de la sin filtro, y de la A, sus 424; en `REING_7D_CDM`, 321 de 6.975 y los 57 de la A.
- **Lo que cuesta:** La A sale con una ventaja chica, porque sus valores se eligieron con ella. Su tamaño es el optimismo de D70, de 0,1 % a 1,2 % de AUPRC, frente a márgenes de 10 %, y se informa.
- **Alternativas descartadas:** (1) Ajustar cada lista por separado: el Random Forest solo toma uno a dos días por lista, y serían varias semanas. (2) Ajustar de nuevo solo el C del LASSO para la sin filtro: unas 5 horas para un cambio chico, porque la AUPRC es casi plana cerca del mejor valor (D71), y el profesor guía dijo que basta repetir.
- **Visto bueno:** La persona a cargo de la tesis lo aprobó el 1 de diciembre de 2026 («Sí, apruébala»).
- **Completa a:** D64 (bitácora de la 3.2).
- **Evidencia:** `filtro_codigos.parquet`, `listas_codigos.parquet` y `17_registro.csv`, leídos el 1 de diciembre de 2026.
- **Estado:** Adoptada. Pendiente de validar con profesor guía.

### D75 · 2026-12-02 · Las listas de referencia y cómo se juzga la condición del profesor guía
- **Actividad:** 3.3 (paso 2 de D69; responde a la decisión 1 de la revisión del profesor guía del 28 de noviembre de 2026)
- **Qué pidió el profesor guía:** Comprobar que el filtro «elige mejor que una regla simple», comparando la lista A con listas del mismo tamaño elegidas sin mirar el reingreso, en cada variable y pliegue y con los mismos márgenes. Si la A las supera, el filtro tiene un aporte demostrado; si no, su aporte es reducir la dimensión, «que también es un resultado».
- **Decisión, las listas:** En cada variable y vuelta, del mismo tamaño que la lista A de esa vuelta y del universo de la lista sin filtro (los códigos con al menos 100 casos). Como no miran el reingreso, se calculan una sola vez con todo el desarrollo, igual que la sin filtro (D64):

  | Lista | Cómo se arma | Ejemplo en `REING_7D_CDM` |
  |---|---|---|
  | Las más frecuentes | Los códigos con más casos | Casi todos procedimientos de rutina: 99.29, 90.59, 99.21, I10, 99.19, 89.52… |
  | Cinco al azar | Un sorteo por lista, con semilla [2026, r]; en la vuelta k se toman los primeros códigos del sorteo hasta el tamaño de la A, así que la lista casi no cambia entre vueltas | Códigos raros, con una mediana de unos 500 casos: F84.2, T87.5, Q64.4… |
  | Sin códigos (ancla) | Solo las 30 variables. No la pidió el profesor guía: muestra cuánto aportan los códigos en total | — |

  Se comparan con los tres modelos, con los valores ajustados con la A (D74).
- **Decisión, el veredicto:** La regla de D64 al revés, en cada variable y modelo, con el intervalo pareado de los 1.000 remuestreos por paciente (D63):

  | Resultado | Cuándo |
  |---|---|
  | La A la supera | La referencia queda por debajo de la A más allá del margen en todo el intervalo: más de 10 % de AUPRC o más de 0,02 de AUROC |
  | La A no la supera | Todo el intervalo de las dos caídas queda dentro de los márgenes |
  | No se puede afirmar | El intervalo cruza algún margen |

  Si la A supera a la de frecuentes y a las cinco al azar, el filtro tiene un aporte demostrado; si no, su aporte es reducir la dimensión, de unos 7.000 códigos a entre 57 y 424. Además del veredicto se informa la diferencia pareada con su intervalo, porque el margen es ancho y puede haber diferencias chicas pero reales.
- **Ensayo con los datos:** XGBoost con la mejor combinación de la prueba de D73, cambiando solo la lista de códigos. Caída de la AUPRC de cada lista frente a la A (% relativo), con 200 remuestreos por paciente:

  | Lista | `REING_7D_CDM`: muestra del 10 %, cinco vueltas, A 0,0565 | `REING_30D`: muestra del 20 %, vuelta 1, A 0,1750 |
  |---|---|---|
  | Sin códigos | 1,5 % (−0,7 % a 3,9 %) | 2,7 % (1,4 % a 4,1 %) |
  | Las más frecuentes | 3,0 % (−0,3 % a 5,5 %) | 0,9 % (−0,2 % a 1,8 %) |
  | Al azar | De 0,2 % a 1,9 % (cinco listas) | De 2,4 % a 2,9 % (tres listas) |

  Ninguna referencia se acerca al margen de 10 %: sin ningún código la AUPRC baja apenas de 1,5 % a 2,7 %, así que las 30 variables explican casi todo. En `REING_30D` la A le gana al azar por poco pero con el intervalo sobre cero, y la de frecuentes queda casi igual que la A porque comparten 243 de sus 424 códigos. Lo más probable es que la conclusión sea la segunda que planteó el profesor guía: el aporte del filtro es reducir la dimensión sin perder capacidad predictiva. Son muestras: las cifras finales salen del servidor, con las cinco vueltas y los tres modelos.
- **Costo:** Siete listas, cada una con los tres modelos en las cuatro variables: unas siete etapas como las de la 3.2, alrededor de un día de servidor, más el script 18 para sus métricas.
- **Visto bueno:** La persona a cargo de la tesis lo aprobó el 2 de diciembre de 2026 («Sí, apruébala»).
- **Completa a:** D64 (bitácora de la 3.2).
- **Evidencia:** exploración de solo lectura del 1 de diciembre de 2026 con XGBoost 3.3.0 en el portátil, con `filtro_codigos.parquet` y `listas_codigos.parquet`.
- **Estado:** Adoptada. Pendiente de validar con profesor guía.

---

## Pendientes

- Decisiones que faltan antes de escribir el código: cómo ordena cada modelo las variables (la permutación por variable original, cuántas repeticiones y con qué métrica, y el orden del LASSO cuando una variable tiene varias columnas); el rango de k, el consenso de 2 de 3, las variables limítrofes, el rango promedio y las cuatro definiciones; las variables casi iguales, como `HOSP_PREVIAS` y `DIAS_ULTIMA_HOSP` (correlación de rangos −0,99, D59); la comparación con y sin hospital, y la comprobación del subconjunto (paso 4 de D69).
- Los scripts, desde el 19, cada uno con borrador probado, prueba independiente y el visto bueno de la persona a cargo, y una prueba de tiempos en bioserver5 antes de lanzar.
- Lo que pidió el profesor guía para el informe de avance 7 y para la 4.1 está en los pendientes de la bitácora de la 3.2.
