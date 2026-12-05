# Bitácora de la actividad 3.3: hiperparámetros y extracción del subconjunto

Registro de los hallazgos y decisiones de la actividad 3.3 de la Carta Gantt («Hiperparámetros y extracción del subconjunto»), que corresponde a la Etapa 5, en la optimización de los hiperparámetros, y a la Etapa 6, la extracción del subconjunto, del procedimiento de la propuesta (D59, bitácora de la 3.2). Continúa la numeración de las bitácoras anteriores (`docs/bitacora.md`, `2.2_depuracion_etiquetado/bitacora.md`, `2.3_validacion_particion/bitacora.md`, `3.1_filtro_dimensionalidad/bitacora.md` y `3.2_entrenamiento_modelos/bitacora.md`): aquí están las decisiones D69 a D81 y el hallazgo H46. Una entrada no se borra: si una decisión cambia, se agrega una nueva entrada que la reemplaza y se indica en el campo **Estado**.

Las decisiones D69 a D80 se tomaron del 1 al 3 de diciembre de 2026, antes de escribir el código, una por una y con el visto bueno de la persona a cargo. Fijan el plan de la actividad (D69), cómo se valida el ajuste de los hiperparámetros (D70), cómo se ajusta cada modelo (D71 el LASSO, D72 el Random Forest y D73 XGBoost), qué valores usan las otras listas de códigos (D74), cómo se comprueba la condición que puso el profesor guía a la lista A (D75), cómo se extrae el subconjunto de la Etapa 6 (D76, cómo ordena cada modelo las variables; D77, qué se hace con las variables casi iguales, y D78, cómo votan los tres modelos) y cómo se comprueba el subconjunto en validación cruzada (D79); D80 fija los scripts que hacen todo eso y cómo se corren en el servidor. D81, del 4 de diciembre, describe el primero de esos scripts, el 19, y precisa dos puntos de D77 y D80 que aparecieron al escribirlo; H46 recoge lo que dejó ese script en el servidor, con todos los casos. Responden a la revisión del profesor guía del 28 de noviembre de 2026, cuyos pendientes están en la bitácora de la 3.2. Las pruebas con muestras que acompañan a D71 a D78 se hicieron en el portátil, en modo solo lectura y solo con el conjunto de desarrollo: ilustran cada decisión, pero no reemplazan los resultados, que se calculan en el servidor con todos los casos. El conjunto de prueba no se abre: se usa una sola vez, en la actividad 4.1.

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
| Cómo ordena cada modelo | D76 | La importancia por permutación, igual en los tres modelos: en cada vuelta se desordenan juntas todas las columnas de una variable, o un código, en el pliegue de validación, cinco veces, y se mide la caída de la AUPRC. En el LASSO, una variable sin pesos cae exactamente 0. |
| Las variables casi iguales | D77 | Grupos fijados antes de ver resultados y sin mirar el reingreso (parecido de 0,7 o más), medidos también enteros. Si un grupo entero queda entre las k primeras y ninguno de sus miembros solo, entra el más importante. |
| La votación | D78 | k = 10, 15, 20, 25 y 30; una variable queda elegida si está entre las k primeras de 2 de los 3 modelos, contando solo las de importancia positiva. El subconjunto estable es el de k = 10, y las limítrofes entran después. Orden de Borda, las cuatro definiciones con Jaccard, núcleo común y ampliado, y todo con y sin hospital. |
| La comprobación | D79 | El subconjunto estable, el núcleo común, el ampliado y el de cada k, entrenados solos en los mismos pliegues y comparados con el modelo completo con la regla de D64 y los márgenes del objetivo específico 3. Es la cifra que la Etapa 7 compara con la del conjunto de prueba. |
| Los scripts y el plan | D80 | Seis scripts, del 19 al 24, que corren en bioserver5 en el orden de D69, con una pausa después del ajuste y otra después de elegir la lista: de 5 a 10 días de servidor. En la votación compiten las 30 variables y los códigos de la lista de todo el desarrollo; si la lista de una vuelta no trae un código, su importancia en esa vuelta es 0. |
| Los insumos | D81 | El script 19 arma, sin mirar el reingreso, las listas de referencia, las candidatas y los grupos de casi iguales. Los parecidos entre familias distintas (una numérica con una categoría, un código con una numérica o con un valor de una categoría) se informan aparte y no forman grupo. Deja dos tablas, fuera de Git, y copias de las listas y los pares en sus reportes. |
| Los insumos con todos los casos | H46 | En bioserver5, el script 19 y su prueba cumplieron todas sus comprobaciones y dejaron lo que anticipó la muestra: las mismas listas al azar, las candidatas de D80 y los mismos grupos (8, 4, 10 y 6 con hospital). El grupo de la diálisis, N18.5 con 39.95, llega al umbral por 0,00001 en `REING_30D_CDM`, y queda. |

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

### D76 · 2026-12-02 · Cómo ordena cada modelo las variables: la importancia por permutación de cada variable original
- **Actividad:** 3.3 (paso 3 de D69, Etapa 6; responde a la decisión 3 de la revisión del profesor guía del 28 de noviembre de 2026)
- **Qué dice la propuesta:** «De cada modelo se obtiene su ordenamiento de variables, los coeficientes no nulos del LASSO y la importancia de Random Forest y XGBoost, esta última por permutación sobre las particiones de validación para evitar el sesgo de las medidas basadas en la impureza» (Etapa 6). El profesor guía pidió además medir la importancia por variable original y no por columna, porque si no «el hospital reparte la suya entre decenas de columnas y parece menos relevante de lo que es»: «Basta permutar juntas todas las columnas de una misma variable».
- **Qué compite:** Cada una de las 30 variables y cada código de la lista, como una candidata: unas 454 en `REING_30D` y unas 87 en `REING_7D_CDM`. Una variable de varias columnas es una sola candidata: `HOSPITAL` compite como una, con sus 72 columnas.
- **Decisión:** Los tres modelos ordenan las candidatas con el mismo método, la importancia por permutación:

  | Paso | Qué se hace |
  |---|---|
  | 1. El modelo de la vuelta | En cada vuelta se entrena una vez el modelo con los valores elegidos en el paso 1 (D71 a D73) y los cuatro pliegues de entrenamiento |
  | 2. La referencia | Ese modelo predice el pliegue de validación tal cual, y se calculan su AUPRC y su AUROC |
  | 3. Desordenar una candidata | Se desordenan juntas, entre los casos del pliegue de validación, todas las columnas de la candidata (a cada caso le toca el hospital de otro, con sus 72 columnas), y el mismo modelo predice de nuevo |
  | 4. La caída | La caída relativa de la AUPRC frente a la referencia; también se calcula la del AUROC |
  | 5. Repeticiones | Cinco por candidata y vuelta, cada una con su semilla: [2026, vuelta, candidata, repetición] |
  | 6. La importancia | El promedio de las 25 caídas (5 repeticiones en 5 vueltas). Se ordena por la de la AUPRC, el criterio principal; la del AUROC se informa |

  No se entrena un modelo por candidata: con el modelo de la vuelta en memoria se recorren todas. Como los modelos de la 3.2 no se guardaron (D63), ese entrenamiento se hace en este paso. Se predice solo en el pliegue de validación de cada vuelta; el conjunto de prueba no se usa.
- **El LASSO, con el mismo método:** Si el LASSO dejó en 0 todos los pesos de una candidata, desordenarla no cambia ninguna predicción y su caída es 0 exacto. Así, los coeficientes no nulos de la propuesta deciden qué candidatas usa el LASSO, y entre ellas el orden queda en la misma unidad que el de los otros dos modelos, por variable original. Se descartó ordenarlo por el tamaño de sus pesos, porque no sirve con variables de varias columnas: ninguno de los 72 pesos de `HOSPITAL` representa a la variable entera.
- **Ensayo con los datos:** XGBoost con la mejor combinación de la prueba de D73, en la muestra del 10 % de `REING_7D_CDM`, vuelta 1: 89 candidatas (las 30 variables y los 59 códigos de la lista A del pliegue), AUPRC de referencia 0,0570, cinco repeticiones y 272 segundos:

  | Puesto | Candidata | Columnas | Caída de la AUPRC (desviación típica entre repeticiones) |
  |---|---|---|---|
  | 1 | `TIPO_ALTA` | 5 | 14,5 % (1,5) |
  | 2 | `PESO_GRD` | 1 | 13,2 % (1,9) |
  | 3 | `CDM` | 22 | 12,8 % (1,3) |
  | 4 | `ESPECIALIDAD_INTERVENCION` | 48 | 12,3 % (4,1) |
  | 5 | `DIAS_ULTIMA_HOSP` | 1 | 11,3 % (0,8) |
  | 6 | `ESTADIA` | 1 | 11,1 % (2,4) |
  | 7 | `TIPO_INGRESO` | 4 | 9,7 % (3,1) |
  | 8 | `EDAD` | 1 | 8,0 % (3,2) |
  | 9 | `HOSP_PREVIAS_NO_PLANIF` | 1 | 6,5 % (2,1) |
  | 10 | `HOSPITAL` | 72 | 5,7 % (2,4) |

  Medir por variable original cambia el resultado, como anticipó el profesor guía: `HOSPITAL` entero queda en el puesto 10, y su mejor columna sola hace caer la AUPRC 2,6 %. De las 89 candidatas, 50 tienen caída 0 o negativa: el modelo no las usa. La desviación entre repeticiones, de hasta 4 puntos en la muestra, es la razón de repetir cinco veces; con todos los casos es menor. Las candidatas que dicen casi lo mismo se tapan entre sí: `HOSP_PREVIAS` queda en el puesto 24 (1,1 %), porque `HOSP_PREVIAS_NO_PLANIF` y `DIAS_ULTIMA_HOSP` traen casi la misma información; desordenadas juntas, las tres hacen caer la AUPRC 21,0 %, más que la suma de sus caídas por separado (18,9 %). Ese problema lo resuelve D77.
- **Cuidado al programarlo:** XGBoost trata como dato faltante lo que la matriz dispersa no guarda. Para que el pliegue desordenado, que se arma como matriz densa, le llegue igual que en el entrenamiento, las numéricas se guardan con sus 0 y en la matriz densa va un faltante (NaN) donde la dispersa no guardaba nada. En el primer ensayo, sin ese cuidado, la AUPRC de referencia salió 0,0203 en vez de 0,0570.
- **Costo:** En `REING_30D`, 454 candidatas × 5 repeticiones × 5 vueltas son unas 11.000 predicciones del pliegue de validación por modelo, y menos en las otras tres variables. Se estiman de uno a dos días de servidor; la prueba de tiempos lo medirá.
- **Visto bueno:** La persona a cargo de la tesis lo aprobó el 2 de diciembre de 2026 («Sí, apruébala»), después de pedir que se le aclarara cómo se predice sin volver a entrenar: el modelo de cada vuelta se entrena una vez, y no uno por candidata.
- **Completa a:** D60 (bitácora de la 3.2), en lo que dejó para la 3.3.
- **Evidencia:** exploración de solo lectura del 2 de diciembre de 2026 con XGBoost 3.3.0 en el portátil.
- **Estado:** Adoptada. Pendiente de validar con profesor guía.

### D77 · 2026-12-02 · Las variables casi iguales: grupos fijados antes de ver resultados y medidos también enteros
- **Actividad:** 3.3 (paso 3 de D69, Etapa 6)
- **El problema:** En la permutación, dos candidatas que dicen casi lo mismo se tapan: al desordenar una, el modelo se apoya en la otra, que sigue intacta, y las dos parecen poco importantes aunque la información que comparten sea de las más importantes (D76).
- **Qué se parece, con los datos:** Sin mirar el reingreso. Las variables, con los 3.275.432 casos de desarrollo con dato en `REING_30D`: la correlación de rangos de Spearman entre las numéricas y las sí/no, y la V de Cramér entre las categorías:

  | Grupo | Variables | Cuánto se parecen |
  |---|---|---|
  | Historia | `HOSP_PREVIAS`, `HOSP_PREVIAS_NO_PLANIF` y `DIAS_ULTIMA_HOSP` | −0,99 (`HOSP_PREVIAS` con `DIAS_ULTIMA_HOSP`), 0,90 (`HOSP_PREVIAS` con las no planificadas) y −0,89 (las no planificadas con los días) |
  | Gravedad del GRD | `SEVERIDAD` y `RIESGO_MORTALIDAD` | 0,73 |
  | Lugar | `REGION` y `HOSPITAL` | V = 0,94: casi cada hospital atiende una sola región |
  | Servicio | `SERVICIO_INGRESO` y `SERVICIO_ALTA` | V = 0,76: el mismo servicio en el 82,3 % de los casos |

  Después hay un salto: el par de numéricas que sigue se parece 0,58 (`N_DIAGNOSTICOS` con `SEVERIDAD`) y el de categorías, 0,59 (`TIPO_INGRESO` con `SERVICIO_INGRESO`). Los códigos se midieron en la muestra del 20 % de `REING_30D` de D71, con la correlación phi entre columnas sí/no: de los 448 códigos de la lista A (la unión de los cinco pliegues), 8 pares se parecen 0,7 o más, todos de la diabetes con su complicación o del parto: E11.3 con H36.0 (0,77), E11.4 con G63.2 (0,71), E11.5 con I79.2 (0,73), O70.0 con 75.69 (0,84), O80.0 con 73.59 (0,92) y Z37.0 con 73.59 (0,70), con 75.34 (0,79) y con 99.24 (0,71). Además hay 7 pares de un código con un solo valor de una categoría, como Z37.0 (nacido vivo) con la CDM 14 (0,98) y 75.34 con el ingreso obstétrico (0,81).
- **Decisión:**

  | Regla | Qué dice |
  |---|---|
  | Se ordena por candidata | Las candidatas siguen siendo las de D76: los grupos no reemplazan a sus miembros |
  | Grupos fijados antes de ver resultados | Con todo el desarrollo y sin mirar el reingreso, van juntas dos candidatas que se parecen 0,7 o más: por la correlación de rangos (numéricas y sí/no), la V de Cramér (categorías) o la correlación phi (códigos entre sí). Un grupo son todas las candidatas unidas por esos pares |
  | Código con un valor de una categoría | No forma grupo con la categoría entera, porque la categoría dice mucho más que ese valor (la CDM no distingue solo el parto): esos pares se informan aparte |
  | Cada grupo se mide entero | En cada modelo se desordena además el grupo completo, y su importancia se informa junto a la de sus miembros |
  | Resguardo | Si el grupo entero quedaría entre las k primeras de un modelo y ninguno de sus miembros llega solo, entra el miembro más importante del grupo, con el puesto del grupo |

  Así, la tesis no dice que las hospitalizaciones previas no importan cuando lo que pasa es que esa información ya la traen los días desde la última hospitalización.
- **Ensayo con los datos:** El modelo y la muestra de D76 (XGBoost, 10 % de `REING_7D_CDM`, vuelta 1, 89 candidatas, AUPRC 0,0570):

  | Grupo | Desordenado entero | Puesto si compitiera entero | Sus miembros por separado |
  |---|---|---|---|
  | Historia | 23,4 % | 1.º | `DIAS_ULTIMA_HOSP` 11,3 % (5.º), `HOSP_PREVIAS_NO_PLANIF` 6,5 % (9.º) y `HOSP_PREVIAS` 1,1 % (24.º) |
  | Lugar | 9,8 % | 7.º | `HOSPITAL` 5,7 % (10.º) y `REGION` 3,8 % (11.º) |
  | Servicio | 3,7 % | 12.º | `SERVICIO_INGRESO` 2,7 % (15.º) y `SERVICIO_ALTA` 2,5 % (16.º) |
  | Gravedad del GRD | 0,0 % | 68.º | `SEVERIDAD` 0,1 % (32.º) y `RIESGO_MORTALIDAD` −0,1 % (76.º) |

  La historia de hospitalizaciones es lo que más pesa en este modelo, pero ninguna de sus tres variables llega sola al primer puesto. La gravedad del GRD no aporta ni junta ni separada: el peso GRD y otras variables ya traen esa información. Con otras semillas, la historia entera había dado 21,0 % (D76); la diferencia es el ruido de la muestra. El resguardo, con este ensayo: si se tomaran las 7 primeras, el grupo Lugar quedaría dentro y ninguno de sus miembros, así que entraría `HOSPITAL`, el más importante de los dos, en el puesto 7.
- **Alternativa descartada:** Que los grupos compitan siempre enteros: el subconjunto tendría variables repetidas, como los dos servicios, y dejaría de ser una lista de variables, que es lo que pide la propuesta. El resguardo actúa solo cuando hace falta.
- **Costo:** Unos pocos grupos por variable de reingreso: agregan pocas predicciones a las de D76.
- **Visto bueno:** La persona a cargo de la tesis lo aprobó el 2 de diciembre de 2026 («Sí, apruébala»).
- **Completa a:** D76.
- **Evidencia:** exploración de solo lectura del 2 de diciembre de 2026: las variables con `modelos_casos.parquet`, los códigos con la muestra del 20 % de `REING_30D` y el ensayo con XGBoost 3.3.0 en el portátil.
- **Estado:** Adoptada. Pendiente de validar con profesor guía.

### D78 · 2026-12-02 · La votación de los tres modelos: el rango de k, el subconjunto estable y las cuatro definiciones
- **Actividad:** 3.3 (paso 3 de D69, Etapa 6; responde a la decisión 3 de la revisión del profesor guía del 28 de noviembre de 2026)
- **Lo que fija la propuesta:** Una candidata queda seleccionada «si aparece entre las k primeras en al menos dos de los tres modelos». k «no admite un valor teóricamente óptimo»: se explora un rango, se informa la frecuencia de selección de cada variable, «el subconjunto reportado es el que se mantiene estable en todo el rango» y las que dependen de k son limítrofes. El orden interno es el rango promedio entre modelos (Borda), y las cuatro definiciones se comparan con la frecuencia de selección de 0 a 4 y el índice de Jaccard por pares, con el núcleo común (las cuatro) y el ampliado (al menos tres) (Etapa 6). El profesor guía pidió hacer la selección con y sin hospital, «comparando qué códigos cambian».
- **Decisión:**

  | Punto | Qué se decidió |
  |---|---|
  | El rango de k | 10, 15, 20, 25 y 30, el mismo en las cuatro definiciones, fijado antes de ver resultados |
  | Quién puede entrar | Solo las candidatas con importancia mayor que 0 en ese modelo (D76): una con caída 0 o negativa no entra a sus k primeras aunque k sea grande. En el LASSO quedan solo las que tienen algún peso distinto de 0. Se aplica el resguardo de D77 |
  | La votación | Con cada k, una candidata queda elegida si está entre las k primeras de al menos dos de los tres modelos |
  | El subconjunto estable | Si una candidata está entre las 10 primeras de un modelo, también está entre sus 15, 20, 25 y 30 primeras: al subir k la votación solo suma candidatas. Por eso el subconjunto estable en todo el rango es el elegido con k = 10 |
  | Las limítrofes | Las que entran con k = 15, 20, 25 o 30. Se informa desde qué k entra cada una |
  | La frecuencia | En cuántas de las 15 listas (3 modelos × 5 valores de k) aparece cada candidata |
  | El orden | El rango promedio en los tres modelos (Borda) |
  | Las cuatro definiciones | En cuántas definiciones quedó estable cada candidata (de 0 a 4); el índice de Jaccard de cada par de definiciones, las compartidas divididas por las que están en alguna de las dos (si una elige 10, otra 12 y comparten 8, es 8/14 = 0,57); el núcleo común, estables en las cuatro, y el ampliado, en al menos tres. Un código compite solo en las definiciones cuya lista lo trae |
  | Con y sin hospital | Toda la votación se repite con los modelos sin hospital, y se comparan los dos subconjuntos estables: qué variables y qué códigos entran o salen |

- **Por qué de 10 a 30:** Ensayo con XGBoost en la muestra y la vuelta de D76, entrenado solo con las primeras candidatas de su propio orden:

  | Candidatas | AUPRC | Caída frente a las 89 (0,0570) |
  |---|---|---|
  | Las 5 primeras | 0,0408 | 28,4 % |
  | Las 10 primeras | 0,0541 | 5,0 % |
  | Las 15 primeras | 0,0560 | 1,7 % |
  | Las 20 primeras | 0,0563 | 1,3 % |
  | Las 30 primeras | 0,0583 | −2,4 % (mejor que con las 89) |
  | Las 40 primeras | 0,0590 | −3,5 % |
  | Las 5 de la hipótesis | 0,0342 | 40,0 % |

  Con 5 candidatas la pérdida pasa el margen de 10 %; desde 10 queda dentro, y más allá de 30 no se gana nada. Las 5 de la hipótesis son `HOSP_PREVIAS`, `INDICE_COMORBILIDAD`, `ESTADIA`, `CDM` y `EDAD`.
- **Ensayo de la votación:** La misma muestra y vuelta, con los tres modelos: XGBoost con la mejor combinación de D73 (AUPRC 0,0570; 39 candidatas con importancia positiva), Random Forest con hoja mínima 10 (0,0565; 53) y LASSO con C = 0,001 equivalente (0,0473; 31, de las 52 con algún peso). Con tres repeticiones y sin el resguardo de D77. El subconjunto estable, en el orden de Borda:

  | Candidata | Puesto en XGBoost | En Random Forest | En LASSO | Promedio |
  |---|---|---|---|---|
  | `TIPO_ALTA` | 1 | 1 | 1 | 1,0 |
  | `TIPO_INGRESO` | 7 | 5 | 2 | 4,7 |
  | `HOSP_PREVIAS_NO_PLANIF` | 8 | 4 | 3 | 5,0 |
  | `CDM` | 4 | 7 | 5 | 5,3 |
  | `DIAS_ULTIMA_HOSP` | 6 | 3 | 7 | 5,3 |
  | `ESPECIALIDAD_INTERVENCION` | 5 | 8 | 4 | 5,7 |
  | `HOSPITAL` | 10 | 9 | 11 | 10,0 |
  | `PESO_GRD` | 2 | 2 | 33 | 12,3 |
  | `ESTADIA` | 3 | 6 | 32 | 13,7 |

  El subconjunto crece con k: 9, 13, 19, 28 y 33 candidatas. Con k = 15 entran `TIPO_PROCEDENCIA`, `REGION`, `SERVICIO_ALTA` y el embarazo ectópico (O00.9); con 20, `HOSP_PREVIAS`, `SERVICIO_INGRESO`, `ESPECIALIDAD` y los procedimientos 75.34, 51.23 y 99.28; con 25, `EDAD`, `INDICE_COMORBILIDAD`, `SEXO`, `VENTANA_CORTADA` y cinco códigos; con 30, `N_PROCEDIMIENTOS` y cuatro códigos. La regla de 2 de 3 hace lo esperado: el LASSO pone a `PESO_GRD` y `ESTADIA` en los puestos 33 y 32, quizás porque su efecto no es una línea recta, y los dos modelos de árboles las eligen igual. XGBoost con solo las 9 estables obtuvo 0,0531, una caída de 6,8 %, dentro del margen. En esta definición la edad y la comorbilidad quedan limítrofes, no estables. Es una vuelta, una muestra y una definición, con el orden medido en los mismos casos con que se evalúa: muestra cómo funciona la votación, y el resultado sale del servidor.
- **Costo:** La votación misma solo ordena y cuenta. Repetirla sin hospital exige entrenar y desordenar también los modelos sin hospital: el trabajo de D76 y D77 se hace dos veces.
- **Visto bueno:** La persona a cargo de la tesis lo aprobó el 2 de diciembre de 2026 («Sí, apruébala»).
- **Completa a:** D55 (bitácora de la 3.1), en la comparación con y sin hospital.
- **Evidencia:** exploración de solo lectura del 2 de diciembre de 2026 con scikit-learn 1.9.0 y XGBoost 3.3.0 en el portátil.
- **Estado:** Adoptada. Pendiente de validar con profesor guía.

### D79 · 2026-12-03 · La comprobación del subconjunto en validación cruzada
- **Actividad:** 3.3 (paso 4 de D69; Etapa 7 y objetivo específico 3)
- **Para qué:** El objetivo específico 3 pide verificar «que el modelo restringido a dicho subconjunto conserve la discriminación del modelo completo, sin una caída superior a 0,02 en AUROC ni a un 10 % relativo en AUPRC». La verificación oficial se hace con el conjunto de prueba en la 4.1, pero los criterios de éxito se reportan «en paralelo con los de validación cruzada», y la Etapa 7 pide informar «la diferencia respecto de lo estimado en validación cruzada». Esa cifra se calcula aquí, con el conjunto de desarrollo.
- **Decisión, qué se comprueba:** Con hospital, el análisis principal (D55):

  | Subconjunto | Por qué |
  |---|---|
  | El estable de cada definición, el elegido con k = 10 (D78) | Es el que pide el objetivo específico 3: un subconjunto por definición de reingreso |
  | El núcleo común, en cada una de las cuatro definiciones | Es el subconjunto al que alude la hipótesis |
  | El ampliado, en cada una de las cuatro | Por si el núcleo común queda chico |
  | El elegido con cada k, de 10 a 30 | La curva: cuántas variables hacen falta y cuánto aportan las limítrofes |

- **Decisión, cómo:** En los mismos cinco pliegues, cada modelo se entrena solo con las columnas de las candidatas del subconjunto y con los valores ajustados (D71 a D73). Todo lo demás queda igual, así que si el resultado cambia es por las variables, como en D64 y D74. Se compara con el modelo completo, el que tiene todas las candidatas de la lista elegida, con los mismos 1.000 remuestreos por paciente (D63), y se da un veredicto por definición y modelo con la regla de D64:

  | Resultado | Cuándo |
  |---|---|
  | No pierde | Todo el intervalo de las dos caídas queda dentro de su margen: 0,02 de AUROC y 10 % de AUPRC |
  | No se puede afirmar | El intervalo cruza algún margen |
  | Pierde | Todo el intervalo pasa alguno de los dos márgenes |

  Se informan también la diferencia pareada con su intervalo y la calibración del modelo restringido.
- **Dos cuidados:**

  | Cuidado | Qué se hace |
  |---|---|
  | La cifra es algo optimista | El subconjunto salió de estos mismos pliegues, y al elegir y medir con los mismos casos el resultado sale un poco favorecido (D70). La cifra oficial es la del conjunto de prueba en la 4.1, y la diferencia entre las dos se informa, como pide la Etapa 7 |
  | Si el subconjunto estable pierde | No se cambia por cuenta propia: se informa con la curva, que muestra desde qué k deja de perder, y se lleva al profesor guía antes de la 4.1. Así el subconjunto no se ajusta después de ver los resultados |

- **Adelanto de la muestra:** En el ensayo de D78, XGBoost con solo las 9 candidatas estables perdió 6,8 % de AUPRC, dentro del margen; con las 5 variables de la hipótesis perdía 40,0 %. La comprobación con todos los casos dirá si el núcleo común alcanza o si hacen falta más variables; cualquiera de las dos respuestas es un resultado de la tesis.
- **Costo:** Los subconjuntos tienen de unas 9 a 33 candidatas, así que estos modelos se entrenan rápido: horas de servidor.
- **Visto bueno:** La persona a cargo de la tesis lo aprobó el 3 de diciembre de 2026 («Sí, apruébala»).
- **Precisa a:** D69, en el paso 4.
- **Evidencia:** el ensayo de D78.
- **Estado:** Adoptada. Pendiente de validar con profesor guía.

---

### D80 · 2026-12-03 · Los scripts de la 3.3 y cómo se corren en bioserver5
- **Actividad:** 3.3 (los cuatro pasos de D69)
- **Qué faltaba:** D69 a D79 fijan qué se calcula en la 3.3. Faltaba decidir cómo: qué scripts se escriben, en qué orden corren en el servidor, cuántos procesadores usa cada uno, qué se guarda y cómo se comprueba cada uno. Faltaba también un punto que D76 dejó abierto: qué códigos compiten en la votación, porque la lista A de cada vuelta, calculada sin el pliegue que se valida (D53, bitácora de la 3.1, por la observación O5), no es igual a la de todo el desarrollo.
- **Las listas de cada vuelta:** La lista A, contada en `listas_codigos.parquet`:

  | Variable | Lista de todo el desarrollo | Listas de las cinco vueltas | En las seis listas | De la lista final, faltan en alguna vuelta | Solo en listas de vueltas |
  |---|---|---|---|---|---|
  | `REING_7D` | 108 | 117, 113, 109, 113 y 114 | 99 | 9 | 25 |
  | `REING_7D_CDM` | 57 | 59, 56, 54, 53 y 56 | 47 | 10 | 7 |
  | `REING_30D` | 424 | 423, 425, 422, 419 y 425 | 398 | 26 | 24 |
  | `REING_30D_CDM` | 191 | 194, 197, 189, 188 y 197 | 176 | 15 | 26 |

  Los códigos que cambian están en el borde del filtro (D45, bitácora de la 3.1): con todo el desarrollo, su V va de 0,0083 a 0,0126, junto al corte de 0,01, mientras que la V de los que están en las seis listas tiene una mediana de 0,014 a 0,017 y llega a 0,088; o tienen apenas más de 100 casos. Por ejemplo, O43.0 (síndrome de transfusión placentaria) tiene 102 casos con dato en `REING_7D_CDM`: pasa el mínimo con todo el desarrollo, pero sin un pliegue le quedan de 73 a 88, así que está en la lista final y en ninguna vuelta (lo mismo en `REING_30D_CDM`). Al revés, 99.18 (inyección de electrolitos) tiene 470.607 casos en `REING_7D` y una V de 0,0099 con todo el desarrollo: no está en la lista final, pero sí en las de las vueltas 1 y 2.
- **Decisión, qué códigos compiten:**

  | Punto | Cómo |
  |---|---|
  | Quiénes compiten | Las 30 variables y los códigos de la lista de todo el desarrollo, que es la del modelo final y la del conjunto de prueba en la 4.1 (D53). Los grupos de D77 se arman entre estas candidatas |
  | Un código que falta en la lista de una vuelta | Su importancia en esa vuelta es 0, porque el modelo de esa vuelta no lo tiene: es lo mismo que un código con todos sus pesos en 0 en el LASSO (D76). El promedio se calcula igual con las cinco vueltas. O43.0 queda con importancia 0 y no puede entrar, porque D78 pide importancia positiva |
  | Un código que solo está en listas de vueltas | Sigue en el modelo de su vuelta, porque es parte de su lista (D53), pero no se desordena ni compite: el modelo final no lo tiene |
  | El subconjunto en la comprobación (D79) | Es fijo: sus columnas son las mismas en las cinco vueltas, porque es el modelo que se probará en la 4.1 |

- **Por qué así:** Un código que no está en la lista final no se podría usar en la 4.1 aunque ganara la votación, como pasaría con 99.18 en `REING_7D`. El 0 castiga a los códigos inestables: uno que está en 2 de las 5 listas recibe a lo más dos quintos de su importancia. Y la importancia no se contamina: en cada vuelta la mide un modelo que no vio ese pliegue, y la lista de todo el desarrollo solo dice quién puede competir. En la práctica cambia poco: en el ensayo de D78, los 13 códigos que entraron a algún subconjunto están en las seis listas.
- **Descartado:** Usar en todas las vueltas la lista de todo el desarrollo, porque se calculó mirando el reingreso del pliegue que se valida, que es lo que la observación O5 pidió evitar; y promediar solo en las vueltas donde el código está, porque un código que entra en una sola vuelta, por azar, valdría lo mismo que uno estable.
- **Decisión, los scripts:** Seis, del 19 al 24. Todos leen las tres tablas de la 3.2 (D57, bitácora de la 3.1), con su hash comprobado, usan los cinco pliegues por paciente (D52, bitácora de la 2.3) y nunca abren el conjunto de prueba:

  | Script | Paso de D69 | Qué hace | Qué deja |
  |---|---|---|---|
  | 19, insumos | Antes de entrenar | Las listas de referencia de D75 (las más frecuentes, cinco al azar y sin códigos, por variable y vuelta), los grupos de variables casi iguales de D77 y las candidatas de esta decisión. No lee el reingreso | Una tabla con las listas, los grupos y las candidatas, y su reporte |
  | 20, ajuste | 1 | Las búsquedas de D71 a D73 con la lista A de cada vuelta y con hospital: 19 valores de C, 20 combinaciones del Random Forest y 50 de XGBoost, en las cuatro variables (356 en total). Elige con la regla de cada modelo | Las predicciones fuera de pliegue de las 356 combinaciones; una tabla con la AUPRC, el error estándar entre vueltas, la pendiente, los casos con probabilidad 0 y las variables con peso de cada una, y las elegidas |
  | 21, entrenamiento | 2 y 4 | Entrena con los valores elegidos. En la etapa de listas, la sin filtro y las siete de referencia (96 combinaciones); en la de subconjuntos, los de D79 (hasta 84). Usa las funciones del script 17 | Las predicciones fuera de pliegue, su registro y su reporte |
  | 22, métricas | 2 y 4 | Los 1.000 remuestreos por paciente, los mismos de la 3.2 (D63), y los veredictos: la A frente a la sin filtro (D64) y frente a las referencias (D75), y cada subconjunto frente al modelo completo (D79). Usa las funciones del script 18 | Las métricas, las comparaciones y su reporte |
  | 23, importancia | 3 | En cada vuelta entrena la combinación elegida, con y sin hospital, y desordena cada candidata y cada grupo (D76 y D77) | Cada caída, por modelo, vuelta, repetición y candidata; su resumen, y las predicciones sin hospital |
  | 24, votación | 3 | La votación de D78, con y sin hospital: k de 10 a 30, 2 de 3 modelos, el resguardo de D77, el orden de Borda, la frecuencia en las cuatro definiciones, Jaccard, el núcleo común y el ampliado | Los subconjuntos, que lee el script 21, y su reporte |

  Las predicciones de la lista A con los valores elegidos son las de la combinación ganadora del script 20: en el paso 2, la A no se vuelve a entrenar. Las predicciones sin hospital del script 23 permiten repetir con los modelos ajustados la comparación sin hospital de H44 (bitácora de la 3.2), que solo se informa.
- **Decisión, la pausa después del ajuste:** Cuando termina el script 20, los valores elegidos se revisan, se anotan en esta bitácora y, con el visto bueno de la persona a cargo, se escriben en `reglas/parametros.csv` de la 3.3, con un commit y `git pull` en el servidor. Los scripts 21 a 24 no corren sin esos valores, igual que el script 17 no corría antes de resolver el ensayo de la ponderación (D61).
- **Decisión, el orden y los tiempos:** Estimados en rangos, que la prueba de tiempos precisa:

  | Paso | Qué corre | Tiempo estimado |
  |---|---|---|
  | Antes | El script 19 y la prueba de tiempos del 20: la vuelta 1 de `REING_30D` y de `REING_7D_CDM` con la combinación más cara de cada modelo, y lo que tarda una permutación | Minutos y cerca de una hora |
  | 1, el ajuste | El script 20. En una sesión, primero XGBoost, que tarda horas, para ver antes si algo sale raro, y después el Random Forest; el LASSO, en otra sesión | De 1,5 a 3 días |
  | Pausa | Los valores elegidos: bitácora, parámetros, commit y `git pull` | — |
  | 2, la lista | El script 21 en su etapa de listas y el 22 | De 1 a 2 días |
  | Pausa | Se leen los veredictos de la lista. Si la A pierde frente a la sin filtro, se lleva al profesor guía antes de seguir (D64) | — |
  | 3, el subconjunto | Los scripts 23 y 24 | De 2 a 4 días |
  | 4, la comprobación | El script 21 en su etapa de subconjuntos y el 22 | Horas |

  En total, de 5 a 10 días de servidor, más las pausas. Cada paso corre dentro de tmux y termina con la prueba de su script; después se copian al portátil los reportes y las predicciones que se usan más adelante (D68, bitácora de la 3.2).
- **Decisión, los procesadores:** Como en la 3.2 (D68): una sesión con 50 procesadores para el Random Forest, XGBoost, las métricas y las permutaciones, y otra con uno para el LASSO, que usa un solo procesador pero mucha memoria; a la vez, como máximo 51. El LASSO del paso 1 son 380 ajustes (19 valores de C, cinco vueltas y cuatro variables): con lo que tardó C = 1 en la 3.2, 2,2 horas en las cuatro variables, son a lo más unas 41 horas, menos que el Random Forest, que corre al mismo tiempo.
- **Qué se guarda:** Las predicciones fuera de pliegue de todo lo que se entrena, también las 356 del ajuste, para poder rehacer la elección sin volver a entrenar (unos 13 GB: en la 3.2, cada tabla de predicciones pesa unos 36 MB); cada caída de las permutaciones, y los 1.000 valores de cada métrica. Van a `data/processed/`, en las carpetas `predicciones_3.3`, `metricas_3.3` e `importancias_3.3`, fuera de Git; los reportes, a `reportes/` de la 3.3. Los modelos no se guardan (D63). Cada script guarda por combinación y, si se corta, el mismo comando sigue con lo que falta: el servidor tiene un reinicio pendiente (D68).
- **Cómo se comprueba cada script:** Cada uno deja su reporte con sus verificaciones y tiene una prueba independiente en `pruebas/`, probada antes con errores puestos a propósito:

  | Script | Lo principal que revisa su prueba |
  |---|---|
  | 19 | Que cada lista tenga el tamaño de la A de su vuelta y salga de la sin filtro; las más frecuentes, recontadas por otro camino; las al azar, repetidas con su semilla; los grupos, recalculados; y que todo salga igual con el reingreso desordenado, lo que prueba que no lo mira |
  | 20 | Que una vuelta repetida dé las mismas probabilidades; que la elección, recalculada desde las predicciones guardadas, sea la misma, y que las combinaciones sean las sorteadas con la semilla 2026 |
  | 21 | Como la del script 17: la matriz rearmada por otro camino, la lista de cada vuelta, y que las predicciones no cambien al desordenar las respuestas de validación |
  | 22 | Como la del script 18: las métricas y los veredictos recalculados por otro camino, con los mismos remuestreos |
  | 23 | Que el modelo elegido, entrenado otra vez, dé las mismas predicciones que en el paso 1; que un código que falta en la lista de la vuelta y una variable con todos sus pesos en 0 caigan 0 exacto, y que una importancia recalculada por otro camino coincida |
  | 24 | Que la votación recalculada por otro camino dé lo mismo y que cada subconjunto contenga al del k anterior |

- **Cómo se escriben:** Como los scripts 17 y 18: cada uno primero como borrador en la carpeta temporal, probado con una muestra de pacientes; después su prueba independiente, también con errores puestos a propósito, y una explicación bloque por bloque. Con el visto bueno de la persona a cargo se crean en el proyecto, y ella los ejecuta en el servidor. Primero se escriben el 19 y el 20, que bastan para lanzar el paso 1; del 21 al 24 se escriben mientras corre el ajuste.
- **Visto bueno:** La persona a cargo de la tesis lo aprobó el 3 de diciembre de 2026 («Sí, apruébala»).
- **Precisa a:** D69, en cómo se ejecutan sus cuatro pasos; D76, en qué códigos compiten, y D79, en que el subconjunto es fijo en las cinco vueltas.
- **Evidencia:** exploración de solo lectura del 3 de diciembre de 2026 en el portátil, con `listas_codigos.parquet`, `filtro_codigos.parquet` y `modelos_codigos.parquet`; el tamaño de las predicciones de la 3.2, en la copia del 27 de noviembre de 2026, y los tiempos del LASSO en `reportes/17_registro.csv` de la 3.2.
- **Estado:** Adoptada. Pendiente de validar con profesor guía.

---

### D81 · 2026-12-04 · El script 19, los insumos de la 3.3, con dos precisiones de D77 y D80
- **Actividad:** 3.3 (antes del paso 1 de D69, según D80)
- **Qué hace:** `scripts/19_insumos.py` prepara lo que leen los scripts 20 a 24 y que queda fijo antes de ver cualquier resultado. No mira el reingreso: de cada variable de reingreso usa solo qué casos tienen dato.

  | Parte | Cómo |
  |---|---|
  | Entradas | Comprueba el hash de las tres tablas de la 3.2 (D57, bitácora de la 3.1) y las lee con las funciones del script 17, así que cada código y cada categoría quedan numerados igual que en los modelos |
  | Las listas de referencia (D75) | El universo es la lista sin filtro de todo el desarrollo. Las más frecuentes ordenan sus códigos por los casos con dato en la variable, y los empates van en orden alfabético. Cada lista al azar es un solo sorteo del universo en orden alfabético, con la semilla [2026, r]. En la vuelta k, cada lista toma sus primeros códigos, tantos como la A de esa vuelta, así que la lista de una vuelta más chica está dentro de la de una más grande. La lista sin códigos no necesita tabla: es la vacía |
  | Las candidatas (D80) | Las 30 variables, con su clase (numérica, sí/no o categoría) y sus columnas, y los códigos de la lista A de todo el desarrollo, con las vueltas cuya lista trae cada uno; con hospital y sin él |
  | Los parecidos y los grupos (D77) | Con los casos con dato en cada variable: la correlación de rangos de Spearman entre las numéricas y las sí/no (si a una le falta un dato, con los casos que tienen los dos), la V de Cramér entre las categorías, sin corrección de Yates y sin los valores que no tienen casos, y phi entre los códigos. Un grupo son las candidatas unidas por pares que se parecen 0,7 o más, en valor absoluto |
  | Verificaciones | Seis, entre ellas los casos de cada código recontados por otro camino y que cada grupo esté unido por sus pares. Si una falla, no escribe ninguna tabla, solo el reporte |
  | Parámetros | Seis, en `reglas/parametros.csv` de la 3.3: `lista_comparada` = A, `lista_elegida` = A, `lista_universo` = SIN_FILTRO, `listas_azar` = 5, `umbral_casi_iguales` = 0,7 y `carpeta_insumos` = `data/processed/insumos_3.3` |

- **Precisión de D77, los parecidos entre familias:** D77 dijo que un código parecido a un valor de una categoría no forma grupo con la categoría entera y se informa aparte. El script mide además dos cruces que D77 no midió y les aplica la misma regla: una numérica o sí/no con una categoría, con la razón de correlación eta sobre los rangos de la numérica, y un código con una numérica, con la correlación de rangos. Se informan aparte y no forman grupo, por dos razones. Ese parecido va en un solo sentido: saber que el servicio es neonatología dice la edad, pero saber la edad no dice el servicio. Y si formaran grupo, los pares se encadenarían en un grupo de cinco variables muy distintas (`EDAD`, `UCI_UTI`, `ESPECIALIDAD` y los dos servicios), que el resguardo de D77 trataría como una sola información.
- **Precisión de D80, lo que deja:** D80 decía «una tabla con las listas, los grupos y las candidatas». Son dos tablas, porque tienen forma distinta y juntas dejarían la mitad de las columnas vacías, y además dos copias en `reportes/`, para que las listas y los pares, fijados antes de ver resultados, queden en Git con su fecha:

  | Archivo | Qué tiene | En Git |
  |---|---|---|
  | `data/processed/insumos_3.3/listas_referencia.parquet` | Una fila por variable, lista, vuelta y código, con su orden y sus casos (23.538 filas) | No |
  | `data/processed/insumos_3.3/candidatas.parquet` | Una fila por variable, versión (con o sin hospital) y candidata, con su clase, sus columnas, sus casos, las vueltas de cada código y su grupo (1.796 filas) | No |
  | `reportes/19_listas_referencia.csv` | Las mismas listas, una fila por código con las vueltas en que entra | Sí |
  | `reportes/19_pares.csv` | Los pares que llegan a 0,7, con su familia, su medida y si forman grupo | Sí |
  | `reportes/19_insumos.md` | El reporte, con las verificaciones y, de cada familia, el par más parecido que no llega al umbral | Sí |

- **Ensayo con una muestra:** El 10 % de los pacientes de desarrollo (250.908 pacientes y 335.099 casos), en el portátil: unos 20 segundos, las seis verificaciones bien y, en dos corridas, los mismos archivos (el mismo SHA-256). Las candidatas son las de D80 (108, 57, 424 y 191 códigos). La primera lista al azar de `REING_7D_CDM` es la del ensayo de D75 (F84.2, M23.23, O08.8…), y las más frecuentes parten con 99.29, 90.59, 99.21, I10 y 99.19. En cada vuelta, las más frecuentes comparten con la A de 7 a 9 códigos en `REING_7D_CDM` y de 242 a 245 en `REING_30D`; las al azar, de 0 a 1 y de 20 a 33. Los grupos, con hospital:

  | Grupo | En qué variables de reingreso | Cuánto se parecen |
  |---|---|---|
  | Historia: `HOSP_PREVIAS`, `HOSP_PREVIAS_NO_PLANIF` y `DIAS_ULTIMA_HOSP` | Las cuatro | −0,99, 0,90 y −0,89 |
  | Lugar: `REGION` y `HOSPITAL` | Las cuatro; sin hospital no existe | V = 0,94 |
  | Servicio: `SERVICIO_INGRESO` y `SERVICIO_ALTA` | Las cuatro | V = 0,75 a 0,76 |
  | Gravedad del GRD: `SEVERIDAD` y `RIESGO_MORTALIDAD` | Las cuatro | 0,73 a 0,75 |
  | Diabetes con su complicación: E11.5 con I79.2, y en `REING_30D` también E11.3 con H36.0 y E11.4 con G63.2 | `REING_7D`, `REING_30D` y `REING_30D_CDM` | 0,72 a 0,76 |
  | Diálisis: N18.5 con 39.95 | `REING_7D`, `REING_30D` y `REING_30D_CDM` | 0,70 |
  | Parto: O70.0 con 75.69, y O80.0, Z37.0, 73.59, 75.34 y 99.24 | `REING_7D` y `REING_30D` | 0,70 a 0,92 |

  `REING_7D_CDM` no tiene grupos de códigos, porque los partos no tienen dato en esa variable. Se informan aparte, entre otros, `UCI_UTI` con `SERVICIO_INGRESO` (0,83), `EDAD` con `SERVICIO_INGRESO`, `SERVICIO_ALTA` y `ESPECIALIDAD` (0,73 a 0,77) y los 7 pares de un código de parto con un valor de una categoría que ya vio D77, como Z37.0 con la CDM 14 (0,98). Ningún código llega a 0,7 con una numérica (el más alto, I10 con `EDAD`, 0,62). Tres pares quedan justo en el umbral: N18.5 con 39.95 y Z37.0 con 73.59, en 0,70, y 03.91 con 73.59, apenas bajo él. El primero no estaba en D77, que midió los códigos en otra muestra. Con todos los casos pueden caer a cualquier lado: los grupos los fija la corrida en el servidor, no esta muestra.
- **La prueba:** `pruebas/verificar_19_insumos.py` rehace lo del script sin sus funciones, con pandas, pyarrow y scipy, y deja `reportes/pruebas_insumos.md`. Tiene 13 comprobaciones: la versión de las tablas y los parámetros, contra una segunda transcripción escrita en la prueba; los tamaños y el universo; las más frecuentes, recontadas y ordenadas otra vez; las al azar, sorteadas otra vez; las candidatas; los parecidos, calculados de otra manera (Spearman con pandas, la V de Cramér con scipy y phi con la tabla de dos por dos), y los grupos, con las componentes conexas de scipy; que el script, con el reingreso desordenado entre los casos con dato, deje exactamente lo mismo, y que eso sea lo que guardó, y que la prueba corra entera, sin errores. Con la muestra pasó las 13 en unos 100 segundos; al desordenar cambiaron 76.870 respuestas y el resultado fue idéntico. Detectó los 10 errores puestos a propósito:

  | Error puesto | Comprobaciones que fallaron |
  |---|---|
  | Los casos de cada código, contados con todos los casos y no solo con los que tienen dato | Las más frecuentes, las al azar (por sus casos) y las candidatas |
  | Los casos, contados solo entre los que reingresaron | Las mismas, y la del reingreso desordenado |
  | Otra semilla en las listas al azar | Las al azar |
  | Un sorteo distinto en cada vuelta | Las al azar |
  | Los empates de las más frecuentes, al revés | Las más frecuentes |
  | El tamaño de la A de todo el desarrollo en todas las vueltas | Los tamaños, las más frecuentes y las al azar |
  | Las candidatas, sacadas de la lista de la vuelta 1 | Las candidatas |
  | Los parecidos sin valor absoluto (`DIAS_ULTIMA_HOSP` salía de la historia) | Los pares y los grupos |
  | La V de Cramér dividida por el mayor número de valores | Los pares y los grupos |
  | `listas_azar` = 4 en los parámetros | Los parámetros, los tamaños y las al azar |

  En 6 de los 10, las verificaciones del propio script no avisaban, porque no recalculan los parecidos ni repiten los sorteos: por eso la prueba va aparte. Para ponerla a prueba, el script guardaba sus tablas aunque fallaran sus verificaciones; al terminar se repusieron los archivos originales, con el mismo SHA-256, y la prueba volvió a pasar con los mismos archivos.
- **Visto bueno:** La persona a cargo de la tesis lo aprobó el 4 de diciembre de 2026 («Sí, créalo así»).
- **Precisa a:** D77, en los parecidos entre familias que no midió, y D80, en lo que deja el script 19.
- **Evidencia:** el borrador, probado en la carpeta temporal con la muestra del 10 % de los pacientes de desarrollo; el script, sus parámetros y su prueba se copiaron al proyecto idénticos por SHA-256 (`03f48fca…1350`, `1f53dff1…e681` y `6925145a…6061`).
- **Estado:** Adoptada. Pendiente de validar con profesor guía.

---

### H46 · 2026-12-04 · Los insumos de la 3.3 con todos los casos: el script 19 en bioserver5
- **Actividad:** 3.3 (antes del paso 1 de D69, según D80)
- **La corrida:** El script 19 (D81) y su prueba se ejecutaron en bioserver5 el 4 de diciembre de 2026, con todos los casos de desarrollo:

  | Qué | Resultado |
  |---|---|
  | El script | Commit `ba933d3`, sin cambios sin confirmar. Tardó 2,1 minutos, de los que 24 segundos fueron para leer las tablas (3.347.652 casos y 59.214.795 pares caso–código). Python 3.14.5, numpy 2.5.3, pandas 3.0.3 y scipy 1.18.1, las versiones del entorno del servidor (D65 y D68, bitácora de la 3.2) |
  | Sus verificaciones | Las seis bien. Los tres conteos de control del reporte valen 0 en las cuatro variables, como deben con todos los casos: ningún código del universo tiene menos de 100 casos, ningún código con 100 o más queda fuera del universo y ningún código de las listas falta en la tabla. Con la muestra del 10 % de D81 el primero no era 0 (de 4.487 a 4.583 códigos), porque la muestra tiene la décima parte de los casos |
  | Su prueba | Las 13 comprobaciones, en 652 segundos. Al desordenar el reingreso entre los casos con dato cambiaron 761.872 respuestas, y el script dejó exactamente las mismas listas, candidatas y pares: no mira el reingreso |
  | La copia | Los cuatro reportes, las dos salidas y las dos tablas se trajeron al portátil en un archivo comprimido con el mismo SHA-256 en el servidor y en el portátil (`f3d683c1…6134`), en `Resultados_servidor/2026-12-04_insumos_19/`, fuera de Git. Las dos tablas tienen el SHA-256 que anota el reporte |

- **Las listas de referencia (D75):** Una por variable y vuelta, del tamaño de la A de esa vuelta: 3.923 filas por lista y 23.538 en total.

  | Variable | Casos con dato | Universo (códigos) | Tamaño de la A en las vueltas 1 a 5 | Las más frecuentes: en común con la A | Las al azar: en común con la A | Mediana de casos de sus códigos: frecuentes / al azar |
  |---|---|---|---|---|---|---|
  | `REING_7D` | 3.347.652 | 7.184 | 117, 113, 109, 113 y 114 | 50 a 52 | 1 a 5 | 137.194 / 513 |
  | `REING_7D_CDM` | 2.855.319 | 6.975 | 59, 56, 54, 53 y 56 | 7 a 9 | 0 a 1 | 249.205 / 474 |
  | `REING_30D` | 3.275.432 | 7.116 | 423, 425, 422, 419 y 425 | 242 a 244 | 20 a 33 | 30.135 / 549 |
  | `REING_30D_CDM` | 2.792.482 | 6.913 | 194, 197, 189, 188 y 197 | 61 a 63 | 2 a 7 | 57.153 / 542 |

  En las cuatro variables, las más frecuentes parten con 99.29, 90.59, 99.21, I10 y 99.19 (en `REING_7D`, 99.29 lo tienen 2.347.251 casos). El código con menos casos de todas las listas tiene 100, el mínimo de la lista sin filtro.
- **Las candidatas (D80):** Son las de D80: las 30 variables y los códigos de la lista A de todo el desarrollo.

  | Variable | Códigos candidatos | En la lista de las cinco vueltas | Faltan en alguna vuelta | Solo en listas de vueltas (no compiten) |
  |---|---|---|---|---|
  | `REING_7D` | 108 | 99 | 9 | 25 |
  | `REING_7D_CDM` | 57 | 47 | 10 | 7 |
  | `REING_30D` | 424 | 398 | 26 | 24 |
  | `REING_30D_CDM` | 191 | 176 | 15 | 26 |

  O43.0 está en la lista de todo el desarrollo de `REING_7D_CDM` y de `REING_30D_CDM`, con 102 casos (el candidato con menos), y en ninguna lista de vuelta, porque en el entrenamiento de cada vuelta no llega a 100 (D80): su importancia será 0 en las cinco vueltas.
- **Los grupos de casi iguales (D77):** Los mismos que en la muestra: 8, 4, 10 y 6 grupos con hospital (`REING_7D`, `REING_7D_CDM`, `REING_30D` y `REING_30D_CDM`), y uno menos sin hospital, porque desaparece el de `REGION` y `HOSPITAL`.

  | Grupo | En qué variables de reingreso | Cuánto se parecen |
  |---|---|---|
  | Historia: `HOSP_PREVIAS`, `HOSP_PREVIAS_NO_PLANIF` y `DIAS_ULTIMA_HOSP` | Las cuatro | 0,89 a 0,90, −0,99 y −0,87 a −0,89 (Spearman) |
  | Lugar: `REGION` y `HOSPITAL` | Las cuatro; sin hospital no existe | V = 0,94 |
  | Servicio: `SERVICIO_INGRESO` y `SERVICIO_ALTA` | Las cuatro | V = 0,76 |
  | Gravedad del GRD: `SEVERIDAD` y `RIESGO_MORTALIDAD` | Las cuatro | 0,73 a 0,75 (Spearman) |
  | Diabetes con su complicación circulatoria: E11.5 con I79.2 | `REING_7D`, `REING_30D` y `REING_30D_CDM` | phi = 0,73 |
  | Diabetes con su complicación del ojo: E11.3 con H36.0 | `REING_30D` | phi = 0,78 |
  | Diabetes con su complicación neurológica: E11.4 con G63.2 | `REING_30D` | phi = 0,71 |
  | Diálisis: N18.5 con 39.95 | `REING_7D`, `REING_30D` y `REING_30D_CDM` | phi = 0,70 |
  | Desgarro en el parto y su reparación: O70.0 con 75.69 | `REING_7D` y `REING_30D` | phi = 0,84 |
  | Parto: O80.0, Z37.0, 73.59, 75.34 y 99.24 | `REING_7D` y `REING_30D` | phi de 0,70 a 0,92 |

  Los tres pares de la diabetes son pares daga y asterisco de la CIE-10: el código de la complicación (I79.2, H36.0 o G63.2) se registra junto con el de la diabetes que la causa. `REING_7D_CDM` sigue sin grupos de códigos: su lista A no trae los dos códigos de ninguno de esos pares.
- **Los pares del borde:** D81 dejó tres pares de códigos en el borde del umbral, que la muestra no podía decidir. Con todos los casos caen al mismo lado que en ella. Como el reporte redondea a dos decimales, el phi de esos tres pares y de los otros dos más cercanos al umbral se recalculó en el portátil con los conteos exactos de las tablas completas, y coincide con `19_pares.csv`:

  | Par | `REING_7D` | `REING_30D` | `REING_30D_CDM` | Forma grupo |
  |---|---|---|---|---|
  | N18.5 con 39.95 | 0,70068 | 0,70071 | 0,70001 | Sí, en las tres; en `REING_30D_CDM`, por 0,00001 |
  | Z37.0 con 73.59 | 0,70260 | 0,70270 | — | Sí: une el grupo del parto |
  | E11.4 con G63.2 | — | 0,70712 | — | Sí |
  | 03.91 con 73.59 | 0,69585 | 0,69568 | — | No, aunque el reporte lo muestra como 0,70 |
  | N18.5 con Z99.2 | — | — | 0,68085 | No |

  Una raya indica que en esa variable los dos códigos no son candidatos.
- **Lo que se informa aparte (D81):** Los mismos parecidos entre familias que en la muestra: `EDAD` con `ESPECIALIDAD` y con los dos servicios (eta de 0,73 a 0,77), `UCI_UTI` con `SERVICIO_INGRESO` (0,83) y, en `REING_7D` y `REING_30D`, los 7 pares de un código del parto con un valor de una categoría, como Z37.0 con la CDM 14 (0,98). Ningún código llega a 0,7 con una numérica: el más alto es I10 con `EDAD`, 0,61. En las familias que forman grupo, los pares más parecidos que no llegan son, además de los dos de la tabla anterior, `N_DIAGNOSTICOS` con `SEVERIDAD` (0,58 a 0,63) entre las numéricas y `TIPO_INGRESO` con `SERVICIO_INGRESO` (0,55 a 0,59) entre las categorías: fuera de esos dos pares de códigos, el umbral no corta ningún grupo por poco.
- **El contraste con la muestra:** Lo que no depende de cuántos casos tiene cada código salió idéntico a la muestra del 10 % de D81, y lo que depende cambió poco:

  | Qué | Con todos los casos frente a la muestra |
  |---|---|
  | Las cinco listas al azar | Idénticas: dependen solo del universo y de los tamaños de la A, que salen de `listas_codigos.parquet`, la misma tabla en los dos casos |
  | Las más frecuentes | Coinciden en 3.888 de sus 3.923 filas: se ordenan por casos, y con la décima parte de los casos cambian de lugar algunos códigos de frecuencia parecida, al final de cada lista |
  | Las candidatas | Las mismas, con sus clases y sus vueltas. Cambian sus casos y las columnas de dos categorías con un valor que la muestra no traía: OTRO de `TIPO_PROCEDENCIA` (4 casos; 18 columnas en vez de 17) y SIN DATO de `PUEBLO_ORIGINARIO` (3 casos; 3 columnas en vez de 2), los valores más raros de H36 (bitácora de la 3.2) |
  | Los pares y los grupos | Los mismos 72 pares, y en todos el mismo veredicto (forma grupo o no). El valor que más cambió es el de E11.3 con H36.0 en `REING_30D`: 0,76 en la muestra y 0,78 con todos los casos |

- **Lectura:** Con todos los casos, los insumos son los que anticipó la muestra: las listas al azar no cambian, las candidatas son las de D80 y los grupos son los mismos. Las listas de referencia son lo que pidió el profesor guía (D75): del mismo tamaño que la A en cada vuelta y elegidas sin mirar el reingreso. Las más frecuentes son códigos muy comunes, sobre todo procedimientos, y en `REING_30D` comparten con la A más de la mitad de sus códigos, porque la V de Cramér deja pasar códigos comunes (H30, bitácora de la 3.1); las al azar son códigos raros y comparten con la A lo que se espera por azar (en `REING_30D`, unos 25 de 424). En la diálisis, el phi depende también del total de casos: `REING_30D_CDM` no tiene los partos (D38, bitácora de la 2.2) y, con casi los mismos pacientes en diálisis entre menos casos, N18.5 y 39.95 quedan justo en el umbral. La regla de D77 se fijó antes de ver resultados y no se cambia: el grupo queda.
- **Consecuencia:** Las listas de referencia, las candidatas y los grupos quedan fijos antes de entrenar, en dos tablas con su SHA-256 y en dos reportes en Git. Los usan el script 21 (las listas), el 23 (las candidatas y los grupos que se desordenan) y el 24 (la votación y el resguardo de D77). Al informar la votación se dirá si el resguardo actuó sobre el grupo de la diálisis o sobre el del parto, que une Z37.0 con 73.59 por 0,003 sobre el umbral; 03.91 queda fuera del grupo del parto por 0,004.
- **Evidencia:** los reportes `19_insumos.md`, `19_listas_referencia.csv`, `19_pares.csv` y `pruebas_insumos.md`, copiados a `reportes/` idénticos por SHA-256 a la copia del servidor; las salidas `salida_19.txt` y `salida_pruebas_19.txt` y las dos tablas, en `Resultados_servidor/2026-12-04_insumos_19/` (`listas_referencia.parquet`, SHA-256 `14b5dc75…e4f6`, y `candidatas.parquet`, `7610ff48…6232`). El phi exacto y el contraste con la muestra salen de programas de solo lectura en la carpeta temporal, sobre las tablas completas del portátil, la copia del servidor y las tablas del ensayo de D81.
- **Visto bueno:** La persona a cargo de la tesis aprobó pasar estos resultados a la bitácora el 5 de diciembre de 2026 («Sí, hazlo»).
- **Completa a:** D81.

---

## Pendientes

- Los scripts, en el orden de D80. El 19 ya corrió en bioserver5, con su prueba, y sus reportes están en el proyecto (H46). Sigue el 20, con su borrador probado con una muestra, su prueba independiente probada con errores puestos a propósito y el visto bueno de la persona a cargo; después, la prueba de tiempos en bioserver5 y el paso 1. Los scripts 21 a 24 se escriben mientras corre el ajuste.
- Al informar la votación (script 24), decir si el resguardo de D77 actuó sobre el grupo de la diálisis, que en `REING_30D_CDM` llega al umbral por 0,00001, o sobre el del parto (H46).
- Lo que pidió el profesor guía para el informe de avance 7 y para la 4.1 está en los pendientes de la bitácora de la 3.2.
