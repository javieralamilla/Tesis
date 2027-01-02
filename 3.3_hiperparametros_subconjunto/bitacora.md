# Bitácora de la actividad 3.3: hiperparámetros y extracción del subconjunto

Registro de los hallazgos y decisiones de la actividad 3.3 de la Carta Gantt («Hiperparámetros y extracción del subconjunto»), que corresponde a la Etapa 5, en la optimización de los hiperparámetros, y a la Etapa 6, la extracción del subconjunto, del procedimiento de la propuesta (D59, bitácora de la 3.2). Continúa la numeración de las bitácoras anteriores (`docs/bitacora.md`, `2.2_depuracion_etiquetado/bitacora.md`, `2.3_validacion_particion/bitacora.md`, `3.1_filtro_dimensionalidad/bitacora.md` y `3.2_entrenamiento_modelos/bitacora.md`): aquí están las decisiones D69 a D97 y los hallazgos H46 a H59. Una entrada no se borra: si una decisión cambia, se agrega una nueva entrada que la reemplaza y se indica en el campo **Estado**.

Las decisiones D69 a D80 se tomaron del 1 al 3 de diciembre de 2026, antes de escribir el código, una por una y con el visto bueno de la persona a cargo. Fijan el plan de la actividad (D69), cómo se valida el ajuste de los hiperparámetros (D70), cómo se ajusta cada modelo (D71 el LASSO, D72 el Random Forest y D73 XGBoost), qué valores usan las otras listas de códigos (D74), cómo se comprueba la condición que puso el profesor guía a la lista A (D75), cómo se extrae el subconjunto de la Etapa 6 (D76, cómo ordena cada modelo las variables; D77, qué se hace con las variables casi iguales, y D78, cómo votan los tres modelos) y cómo se comprueba el subconjunto en validación cruzada (D79); D80 fija los scripts que hacen todo eso y cómo se corren en el servidor. D81, del 4 de diciembre, describe el primero de esos scripts, el 19, y precisa dos puntos de D77 y D80 que aparecieron al escribirlo; H46 recoge lo que dejó ese script en el servidor, con todos los casos. D82, del 6 de diciembre, describe el segundo, el 20, que ajusta los hiperparámetros, con las precisiones de D71 a D73 y D80 que aparecieron al escribirlo, y H47 recoge su prueba en el servidor: los tiempos con todos los casos, el efecto del número de procesadores y sus comprobaciones. D83, del 9 de diciembre, describe el tercero, el 21, que entrena con los valores elegidos las listas del paso 2 y los subconjuntos del paso 4, con las precisiones de D74, D75, D79 y D80 que aparecieron al escribirlo y su prueba en el servidor. H48, del 10 de diciembre, recoge la corrida del script 20 con todos los casos y las combinaciones que eligió para cada variable y modelo, que quedan escritas en `reglas/parametros.csv` (la pausa de D80). D84, del 12 de diciembre, describe el cuarto, el 22, que calcula con los mismos remuestreos por paciente de la 3.2 las métricas y los veredictos de los pasos 2 y 4, con las precisiones de D64, D75, D79 y D80 que aparecieron al escribirlo y su prueba en el servidor. H49, del mismo día, recoge el paso 2 con todos los casos: la corrida de los scripts 21 y 22 y los veredictos con que se cierra la elección de la lista. D85, del 13 de diciembre, describe el quinto script, el 23, que mide cuánto pesa cada candidata en cada modelo elegido, con y sin hospital (paso 3), con las precisiones de D76, D77 y D80 que aparecieron al escribirlo y su prueba en el servidor. H50, del 16 de diciembre, recoge su primera corrida con todos los casos: su prueba falló porque el atajo rompía empates del Random Forest, y el 23 se corrigió para sumar los árboles en un orden fijo y se corre otra vez. D86, del mismo día, describe el sexto script, el 24, que cuenta los votos de los tres modelos y deja los subconjuntos del paso 4, con las precisiones de D77, D78 y D80 que aparecieron al escribirlo y su prueba en el servidor. H51, del 17 de diciembre, recoge la segunda corrida del 23, que repite a la primera salvo el ruido que H50 explicó, cuánto pesa cada candidata en cada modelo y la A sin hospital; H52, del mismo día, recoge la votación con todos los casos: el subconjunto estable de cada definición, el núcleo común y los subconjuntos del paso 4. H53, del 18 de diciembre, recoge el paso 4: los subconjuntos frente al modelo completo, en validación cruzada; con el LASSO, el subconjunto estable pierde en las cuatro definiciones, y eso se lleva al profesor guía antes de la 4.1 (D79). H54, del 20 de diciembre, recoge la revisión que hizo el profesor guía del informe de avance 7 el 19 de diciembre de 2026, que pidió comprobaciones en el conjunto de desarrollo antes de decidir qué subconjunto va al conjunto de prueba, y lo que ya se podía responder con las tablas de la actividad. D87, del 21 de diciembre, describe el séptimo script, el 25, que ajusta cada conjunto con el mismo protocolo que la lista A, también con las numéricas del LASSO en tramos, y repite las comparaciones, con su prueba en el servidor. D88, del mismo día, deja escrita, antes de mirar los resultados del script 25, la regla con que se juzga la hipótesis en el conjunto de prueba. D89 y D90, también del 21, declaran que los códigos siguen compitiendo uno a uno y mantienen las 20 combinaciones del Random Forest, con una revisión de los bordes de los rangos, y H55, del mismo día, mide si los códigos que entran solo sin hospital distinguen hospitales. D91, del 22 de diciembre, describe el script 27, que hace el XGBoost del script 25 con un procesador por ajuste, para que la carga de otros usuarios del servidor no lo frene. D92, del 23 de diciembre, describe el script 26, que prueba combinaciones más allá de los bordes de los rangos en que quedaron las elegidas y las juzga con la regla que fijó D90. H56, del 24 de diciembre, explica por qué la prueba del script 25 falló en una de sus comprobaciones con los subconjuntos, por combinaciones del LASSO sin pendiente, y cómo se corrigió; ningún resultado cambia. H57, del 27 de diciembre, recoge la corrida de los scripts 25 y 27 con todos los casos: con cada conjunto ajustado por su cuenta ningún veredicto cambia, el LASSO pierde con el subconjunto estable también con las numéricas en tramos, y las cinco variables de la hipótesis no bastan en ningún modelo. H58, del 30 de diciembre, recoge la corrida del script 26 con todos los casos: más allá de los bordes ninguna combinación pasa la vara de D90 con la lista A ni con el subconjunto estable; sí en siete casos, seis de la lista sin filtro y uno de las cinco variables de la hipótesis, que se llevan al profesor guía antes de cambiar nada. H59, del 1 de enero de 2027, responde los dos puntos de los datos que el profesor guía pidió confirmar en su revisión del informe de avance 8, del 30 de diciembre de 2026: las hospitalizaciones previas ya se cuentan con una ventana fija de 365 días, y entre los casos de estudio no hay fallecidos. D93, del mismo día, describe el script 28, que prueba en el LASSO con tramos los conteos de la historia con cortes fijos, y deja escrito, antes de su corrida oficial, qué cuenta como mejora. D94, del mismo día, describe el script 29, que mide la importancia de cada variable por separado en las altas de 2019 a 2020 y en las de 2021 a 2024 y repite la votación en cada período, y deja escrito, antes de su corrida oficial, cuándo una variable es estable entre los dos. D95, del mismo día, deja escrito, antes de abrir el conjunto de prueba, cómo se informa ahí un «no se puede afirmar» y qué no se hace después de ver el resultado. D96, del mismo día, deja escrito que las métricas del conjunto de prueba se informan también por período, 2019 a 2020 y 2021 a 2024, por el identificador que cambia en 2021, y cómo se comparan los dos períodos. D97, del mismo día, deja escrito en qué orden se concluye según lo que salga en el conjunto de prueba, y sobre todo si la hipótesis se rechaza. Las entradas hasta H53 responden a la revisión del profesor guía del 28 de noviembre de 2026, cuyos pendientes están en la bitácora de la 3.2. Las pruebas con muestras que acompañan a D71 a D78 se hicieron en el portátil, en modo solo lectura y solo con el conjunto de desarrollo: ilustran cada decisión, pero no reemplazan los resultados, que se calculan en el servidor con todos los casos. El conjunto de prueba no se abre: se usa una sola vez, en la actividad 4.1.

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
| El ajuste de los hiperparámetros | D82 | El script 20 prueba las 356 combinaciones de D71 a D73 con la lista A de cada vuelta y con hospital, y elige una por variable y modelo con la AUPRC de las predicciones juntas y el error estándar de la mejor combinación. Las combinaciones salen solo de los parámetros, con un generador por modelo, y cada tabla de predicciones guarda con cuántos procesadores se hizo. |
| La prueba del ajuste en bioserver5 | H47 | Con todos los casos, la combinación más cara de cada modelo anticipa a lo más unos 2,4 días para XGBoost y el Random Forest y 1,4 para el LASSO, que corren a la vez. En el servidor, el número de procesadores no cambió las probabilidades de XGBoost con fracciones de casos y de columnas, aunque en el portátil sí. Con una muestra, el script 20 reproduce al 17 y su prueba detecta los 16 errores puestos. |
| El entrenamiento con los valores elegidos | D83 | El script 21 entrena, con la combinación elegida de cada variable y modelo, la lista sin filtro, las de referencia y una sin códigos (paso 2) y los subconjuntos de la votación (paso 4); la A no se vuelve a entrenar. El LASSO entrena todas sus vueltas a la vez, cada una en su propio proceso, y da lo mismo que uno tras otro. Probado en bioserver5 con una muestra: reproduce al script 20 y su prueba detecta los 16 errores puestos. |
| Las combinaciones elegidas | H48 | Con todos los casos, el ajuste eligió XGB20 y XGB21 en XGBoost; RF12, RF13 y RF04 en el Random Forest, y C = 0,00464 y 0,00215 en el LASSO. XGBoost y el Random Forest suben su AUPRC de 3,6 % a 14,6 % sobre la 3.2, con pendientes de 0,97 a 1,04, y los casos con probabilidad 0 del Random Forest casi desaparecen; el LASSO queda igual, con menos columnas. Quedan en `reglas/parametros.csv`. |
| Las métricas y los veredictos | D84 | El script 22 calcula, con los mismos 1.000 remuestreos por paciente de la 3.2, las métricas de la A ajustada, de las listas del paso 2 y de los subconjuntos, y da los veredictos: la A frente a la sin filtro (D64), el aporte del filtro en cada variable y modelo (D75) y cada subconjunto frente al modelo completo (D79). Calcula solo lo que falta. Probado en bioserver5 con una muestra: cumple todas sus verificaciones y su prueba detecta los 16 errores puestos. |
| La elección de la lista, con todos los casos | H49 | Con los modelos ajustados, la lista A no pierde frente a la sin filtro en once de las doce comparaciones; en el LASSO de `REING_7D_CDM` no se puede afirmar, porque sus dos caídas están pegadas a los márgenes (9,7 % de AUPRC y 0,0203 de AUROC). Frente a las más frecuentes y a las cinco al azar, la A queda por encima en las 72 comparaciones, pero por menos que el margen: el aporte del filtro es reducir la dimensión. La A queda elegida para el paso 3. |
| La importancia de cada candidata | D85 | El script 23 entrena otra vez las doce combinaciones elegidas, con y sin hospital, y desordena en el pliegue de validación cada candidata, cada grupo de casi iguales y todos los códigos juntos, con el mismo desorden en los tres modelos. La importancia es el promedio de 25 caídas de la AUPRC. No elige nada: deja las importancias para la votación (script 24) y las predicciones sin hospital para el 22. Probado en bioserver5 con una muestra, y con todos los casos en una vuelta. |
| La primera corrida del script 23 | H50 | La prueba del script 23 falló en dos caídas del Random Forest, por 5 a 8 × 10⁻⁵: el atajo juntaba dos llamadas al bosque, que suma sus árboles en un orden que cambia de una llamada a otra, y eso rompía empates. Alcanzaba para cambiar algunos subconjuntos de la votación. El 23 ahora suma los árboles en un orden fijo y se corre otra vez; redondear las probabilidades se descartó porque cambiaba la AUPRC. |
| El script de la votación | D86 | El script 24 cuenta los votos de los tres modelos con las importancias del script 23: cada candidata queda elegida con el menor k en que junta dos votos. El resguardo de D77 suma sin quitarle el lugar a nadie, y si un grupo junta dos votos repartidos entre sus miembros, entra el que estaba más cerca. Deja los subconjuntos de cada k, el núcleo y el ampliado para el paso 4, e informa el acuerdo entre los modelos, por vuelta y con y sin hospital. Probado en bioserver5. |
| La importancia con todos los casos | H51 | La segunda corrida del script 23 repite a la primera: XGBoost y el LASSO dan exactamente lo mismo, y el bosque cambia a lo más 4,5 × 10⁻⁵ en la importancia, sin mover ningún puesto entre los 31 primeros. La historia de hospitalizaciones, desordenada entera, es lo que más pesa en los tres modelos y las cuatro definiciones (de 19 % a 30 % de la AUPRC); los códigos, todos juntos, de 13 % a 26 %, pero ninguno pesa mucho solo. Sin hospital, la A pierde de 0,6 % a 2,2 % de AUPRC, como en la 3.2 (H44). |
| Los subconjuntos, con todos los casos | H52 | Las cuatro definiciones comparten las mismas diez variables estables, que son el núcleo común: CDM, HOSP_PREVIAS_NO_PLANIF, ESPECIALIDAD_INTERVENCION, TIPO_ALTA, TIPO_INGRESO, HOSPITAL, DIAS_ULTIMA_HOSP, ESTADIA, PESO_GRD y EDAD; las de 30 días suman HOSP_PREVIAS. Ningún código es estable. Los dos árboles coinciden casi por completo, y el LASSO elige distinto. Sin hospital, el núcleo son las mismas nueve. |
| Los subconjuntos frente al modelo completo | H53 | Con las variables estables (el K10), XGBoost y el Random Forest no pierden en tres definiciones, y en `REING_7D_CDM` no se puede afirmar: la AUPRC cae de 6,9 % a 10,8 %. El LASSO pierde en las cuatro (de 9,1 % a 12,9 % de AUPRC, o más de 0,02 de AUROC). Con unas 20 candidatas (K20), los tres modelos no pierden en ninguna. Se lleva al profesor guía antes de la 4.1, sin cambiar el subconjunto (D79). |
| La revisión del informe 7 | H54 | El profesor guía pidió, antes de decidir qué subconjunto va al conjunto de prueba, ajustar cada conjunto con el mismo protocolo, comparar las cinco variables de la hipótesis y repetir el LASSO con las numéricas en tramos. Con las tablas que ya había: el corte de k = 10 es firme salvo HOSP_PREVIAS y ESTADIA en `REING_30D`; el optimismo medido va de 0 a 0,34 %, y el peor caso de XGBoost era 1,5 % y no 1,2 %. |
| El ajuste de cada conjunto | D87 | El script 25 ajusta con el protocolo de la lista A el K10, el núcleo, las cinco de la hipótesis, la sin filtro y las más frecuentes, y en el LASSO también con las numéricas en tramos, y repite las Tablas 3 y 5 con los mismos remuestreos. Probado en bioserver5 con una muestra: su prueba cumple sus 24 comprobaciones y detecta los 23 errores puestos. |
| La regla de la hipótesis | D88 | En el conjunto de prueba se juzgan el subconjunto estable (el principal), el núcleo común y las cinco variables de la hipótesis, cada uno frente al modelo completo y en cada definición por separado, con la regla de D64. La hipótesis se respalda solo si no pierde en los tres modelos, con el LASSO de tramos, y se rechaza si pierde en alguno. Escrita antes de los resultados del script 25. |
| Los códigos, uno a uno | D89 | Los códigos siguen compitiendo cada uno solo, y la diferencia con las variables, que compiten enteras, queda declarada como decisión de diseño: la propuesta trata cada código como una variable, la pregunta es cuál importa y un bloque devolvería cientos de columnas. Juntos, los códigos quedarían primeros en 10 de las 12 tablas; entrenar sin ellos cuesta de 3,5 % a 6,9 % en los árboles. |
| El Random Forest y los bordes | D90 | El Random Forest sigue con 20 combinaciones: tiene tres perillas, la cima es plana y lo que falta mirar está más allá del borde del rango, no en más sorteos. Cuando termine el script 25 se prueban 26 combinaciones más allá de los bordes que tocan las elegidas; si ninguna supera a la elegida por más de un error estándar, nada cambia. |
| Los códigos sin hospital | H55 | De los 11 códigos que entran solo sin hospital, tres (Z35.8, C91.0 y 99.26) se concentran en pocos hospitales y pesan más sin él: lo reemplazan en parte. Los otros ocho se reparten como los que entran con hospital y casi no cambian de importancia: entran porque el hospital deja libre un lugar en el corte de k = 30. |
| XGBoost con un procesador por ajuste | D91 | El script 27 entrena las combinaciones de XGBoost que le faltan al 25, cada una con un solo procesador y hasta 50 a la vez, para que no se frene cuando otros usuarios llenan el servidor. Antes comprueba, en las 20 vueltas de las elegidas del script 20, que da las mismas probabilidades que con 50 procesadores. Lo demás no cambia. |
| Más allá de los bordes | D92 | El script 26 prueba, con la lista A, las 27 combinaciones que dan los bordes en que quedaron las elegidas: más columnas por pregunta y menos casos por árbol en el Random Forest, y más árboles y más profundidad en XGBoost. Después hace lo mismo con las elegidas del script 25. Juzga con la regla de D90: solo si alguna supera a la elegida por más de un error estándar se lleva al profesor guía. Probado en bioserver5 con una muestra: su prueba cumple sus 23 comprobaciones y detecta los 29 errores puestos. |
| La prueba de los subconjuntos del script 25 | H56 | Con las penalizaciones más fuertes el LASSO no usa ninguna variable, o casi ninguna, y el script deja la pendiente en blanco; la prueba calculaba un número y no calzaban. Era una regla de la prueba del script 20 que no se copió a la del 25. Ahora se acepta el blanco solo en el LASSO y solo fuera del límite de D71, donde no puede ser la elegida. Las otras 23 comprobaciones se cumplieron, y ningún resultado cambia. |
| Cada conjunto con su propio ajuste | H57 | Los scripts 25 y 27, con todos los casos: de las 42 comparaciones que ya había, ninguna cambia de veredicto. Con el subconjunto estable, los árboles no pierden en tres definiciones y en `REING_7D_CDM` no se puede afirmar, y el LASSO pierde en las cuatro, también con las numéricas en tramos. Las cinco variables de la hipótesis pierden en todos los modelos y definiciones (de 19,2 % a 46,5 % de AUPRC). La lista A no pierde frente a la sin filtro en 11 de 12, y supera a las más frecuentes en las 12, en once por menos que el margen. |
| Más allá de los bordes, con todos los casos | H58 | El script 26 probó 110 combinaciones en los 35 casos (un conjunto, una definición y un modelo) que tenían alguna perilla en un borde que se podía ampliar. Con la lista A, el K10, el núcleo y las más frecuentes ninguna pasa la vara de D90. Pasan siete casos, seis de la lista sin filtro y uno de las cinco variables de la hipótesis, con mejoras de 0,4 % a 1,4 % de AUPRC; en una cuenta aproximada, ningún veredicto cambiaría. Nada se cambia antes de lo que diga el profesor guía. |
| La ventana de la historia y el tipo de alta | H59 | Los dos puntos de los datos que el profesor guía pidió confirmar ya estaban bien. Las hospitalizaciones previas se cuentan en los 365 días anteriores al ingreso índice, y una marca señala el 35,0 % de los casos que no tiene la ventana completa. Entre los casos de estudio no hay fallecidos ni derivados a otro hospital. Se calcularon otra vez sin las funciones del proyecto, sin diferencias en los 3.347.652 casos de desarrollo. Quién fallece después del alta no se sabe, y se declara. |
| Los conteos del LASSO, con cortes fijos | D93 | El script 28 prueba en el LASSO con tramos los cuatro conteos de la historia en 0, 1, 2 y 3 o más, en vez de deciles, en el completo, el K10, el núcleo y las cinco de la hipótesis. Se quedan si, en el completo y el K10 de las cuatro definiciones, la AUPRC mejora en al menos 4 de las 8 comparaciones y no empeora en ninguna; si no, siguen los deciles. Escrito antes de la corrida oficial; después de abrir el conjunto de prueba no se prueba otra forma. Probado en bioserver5 con una muestra: su prueba cumple sus 25 comprobaciones y detecta los 28 errores puestos. |
| La importancia en cada período | D94 | El script 29 mide la importancia de cada candidata, con los mismos modelos de la votación, por separado en las altas de 2019 a 2020 y en las de 2021 a 2024, y vota en cada período con la regla de D78. Una variable es estable entre períodos si la votación la elige en los dos. El subconjunto no cambia por el resultado. Escrito antes de la corrida oficial. Probado en bioserver5 con una muestra: su prueba cumple sus 24 comprobaciones y detecta los 31 errores puestos. |
| Si sale «no se puede afirmar» | D95 | En el conjunto de prueba se informa la caída con su intervalo y se dice, siempre con la misma frase, que el conjunto de prueba no tiene la precisión para decidir con ese margen: no se puede afirmar que el subconjunto conserve la capacidad, ni que la pierda. Después de ver el resultado no se agrega ningún análisis que no estuviera escrito, no se cambian los márgenes, los intervalos, los subconjuntos ni los modelos, y no se juntan definiciones. La regla de D88 no cambia. |
| Las métricas por período | D96 | En el conjunto de prueba, el AUROC y la AUPRC de cada modelo se informan también por separado en las altas de 2019 a 2020 y en las de 2021 a 2024, porque el identificador cambia en 2021 y se estima que cerca del 11 % de las personas del conjunto de prueba estaría en el de desarrollo con otro. Los dos períodos se comparan con el AUROC y el margen de 0,02. La hipótesis no se juzga por período. Lo mismo se calcula antes en la validación cruzada. |
| Qué se concluye si se rechaza | D97 | La conclusión sigue siempre el mismo orden: el resultado de la hipótesis en las cuatro definiciones, sin suavizarlo; lo que sí se obtuvo, con la frase del profesor guía ajustada a lo que salga en el conjunto de prueba; qué pasó con las cinco variables de la hipótesis, y, como dato exploratorio, el K20. Si se repitiera la validación cruzada, la hipótesis se rechazaría en las cuatro por el LASSO, y el subconjunto se sostendría con los árboles en tres. La regla de D88 no cambia. |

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
- **Estado:** Adoptada. Aprobada por el profesor guía el 19 de diciembre de 2026, en su revisión del informe de avance 7 (decisión 4): el conjunto de prueba dará la cifra sin optimismo, y las mejoras de los árboles (3,6 % a 14,6 %) superan de lejos el optimismo estimado. Pidió explicar en el informe cómo se obtuvo el rango de 0,1 % a 1,2 %; H54 lo explica y corrige el peor caso de XGBoost a 1,5 %, porque probó 50 combinaciones y no 20.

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
- **Estado:** Adoptada. Pendiente de validar con profesor guía. En su revisión del informe de avance 7, del 19 de diciembre de 2026 (observación 1), el profesor guía pidió elegir con este mismo protocolo el C de cada subconjunto y de cada lista de referencia, en vez de usar el de la A: lo hace D87.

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
- **Estado:** Adoptada. Pendiente de validar con profesor guía. En su revisión del informe de avance 7, del 19 de diciembre de 2026 (observación 5), el profesor guía pidió darle al Random Forest tantas combinaciones como a XGBoost (50) o justificar la diferencia, mostrar los rangos y ampliarlos si la elegida queda en un borde; la mejor de cada definición mira el triple de la raíz, el extremo del rango (H54). Se decidió en D90: siguen las 20 combinaciones, con la diferencia justificada, y el borde se revisa después del script 25.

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
- **Estado:** Adoptada. Pendiente de validar con profesor guía. En su revisión del informe de avance 7, del 19 de diciembre de 2026 (observación 5), el profesor guía pidió mostrar los rangos y ampliarlos si la elegida queda en un borde, como los 1.500 árboles y la profundidad 10 de XGB21 (H48 y H54). Se decidió en D90: los bordes se revisan después del script 25, con la regla escrita en esa entrada.

### D74 · 2026-12-01 · Las otras listas usan los valores ajustados con la lista A
- **Actividad:** 3.3 (paso 2 de D69; responde al punto 6 de la revisión del profesor guía del 28 de noviembre de 2026)
- **Decisión:** En el paso 2, la lista sin filtro y las listas de referencia (D75) usan, en cada variable y modelo, los valores elegidos con la lista A (D71 a D73). Se repiten con los modelos ajustados solo esas comparaciones, que son las que pidió el profesor guía; las de la agrupada y la C quedan como en la 3.2 (H43).
- **Por qué:** Es lo que pidió el profesor guía («con los modelos ajustados, basta repetir la comparación de la lista A con la lista sin filtro y con las referencias») y la misma lógica de D64: todo igual salvo la lista, así que si el resultado cambia es por la lista. En los modelos de árboles las perillas se definen en proporción al número de columnas, así que se adaptan solas: el Random Forest de `REING_7D_CDM` mira 22 columnas por pregunta con la A (la raíz de 503) y 86 con la sin filtro (la raíz de 7.422). En el LASSO el precio por unidad de peso es el mismo, y el modelo hace su propia selección dentro de la lista grande: en `REING_30D` con C = 0,001, al partir tienen empuje para entrar 3.382 de los 7.116 códigos de la sin filtro, y de la A, sus 424; en `REING_7D_CDM`, 321 de 6.975 y los 57 de la A.
- **Lo que cuesta:** La A sale con una ventaja chica, porque sus valores se eligieron con ella. Su tamaño es el optimismo de D70, de 0,1 % a 1,2 % de AUPRC, frente a márgenes de 10 %, y se informa.
- **Alternativas descartadas:** (1) Ajustar cada lista por separado: el Random Forest solo toma uno a dos días por lista, y serían varias semanas. (2) Ajustar de nuevo solo el C del LASSO para la sin filtro: unas 5 horas para un cambio chico, porque la AUPRC es casi plana cerca del mejor valor (D71), y el profesor guía dijo que basta repetir.
- **Visto bueno:** La persona a cargo de la tesis lo aprobó el 1 de diciembre de 2026 («Sí, apruébala»).
- **Completa a:** D64 (bitácora de la 3.2).
- **Evidencia:** `filtro_codigos.parquet`, `listas_codigos.parquet` y `17_registro.csv`, leídos el 1 de diciembre de 2026.
- **Estado:** Adoptada. Reemplazada en parte por D87: la lista sin filtro y la de los más frecuentes se ajustan con su propio protocolo, como pidió el profesor guía en su revisión del informe de avance 7, del 19 de diciembre de 2026 (observación 1). Esta entrada había seguido su revisión del 28 de noviembre («con los modelos ajustados, basta repetir la comparación de la lista A con la lista sin filtro y con las referencias»). Las cinco listas al azar siguen con los valores de la A. Pendiente de validar con profesor guía.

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
- **Estado:** Adoptada. Aprobada por el profesor guía el 19 de diciembre de 2026, en su revisión del informe de avance 7 (decisión 3), sujeta a la observación 1: la lista A queda como definitiva, con su aporte presentado como reducción de la dimensión, mientras la sin filtro y las más frecuentes ajustadas con su propio protocolo (D87) no digan otra cosa. No la dijeron (H57), y el 30 de diciembre de 2026, en su revisión del informe de avance 8 (decisión 2), la aprobó como definitiva.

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
- **Estado:** Adoptada. Pendiente de validar con profesor guía. En su revisión del informe de avance 7, del 19 de diciembre de 2026 (observación 3), el profesor guía pidió declarar y justificar que las variables compiten en bloque y los códigos uno a uno, o evaluar los códigos de diagnóstico y de procedimiento como bloques: la conclusión de que ningún código es estable depende de esa unidad. Se decidió en D89: los códigos siguen compitiendo uno a uno, con la diferencia declarada y justificada.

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
- **Estado:** Adoptada. Pendiente de validar con profesor guía. En su revisión del informe de avance 7, del 19 de diciembre de 2026 (observación 3), el profesor guía pidió aclarar cómo se reparte la importancia de un grupo entre sus miembros, cuántos lugares ocupa entre las k primeras y si REGION y HOSPITAL fueron grupo. El informe dio a entender que sus miembros solo se desordenan juntos; en realidad cada miembro compite solo, el grupo entero no ocupa un lugar entre las k primeras y solo sirve para el resguardo, y REGION con HOSPITAL fue grupo en las cuatro definiciones (H54). Va en el informe de avance 8.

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
- **Estado:** Adoptada. Pendiente de validar con profesor guía. En su revisión del informe de avance 7, del 19 de diciembre de 2026 (observación 2), el profesor guía señaló que con dos de tres deciden los dos árboles, que coinciden casi por completo, y pidió informar el puesto de cada variable en cada modelo, en cuántas vueltas queda entre las diez primeras y si el corte de k = 10 queda en el ruido: H54 lo mide, y es firme salvo HOSP_PREVIAS y ESTADIA en `REING_30D`.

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
- **Estado:** Adoptada. Aprobada por el profesor guía el 30 de diciembre de 2026, en su revisión del informe de avance 8 (decisión 1): en el conjunto de prueba se evalúa el subconjunto estable tal como se definió, con el núcleo común y las cinco variables de la hipótesis al lado, en los tres modelos. Antes, en su revisión del informe de avance 7, del 19 de diciembre de 2026 (decisión 1), el profesor guía respondió la consulta de esta entrada: en el conjunto de prueba se evalúa el subconjunto estable tal como se definió, en los tres modelos y con el veredicto de cada modelo por separado, con la regla de la hipótesis escrita antes de abrir el conjunto de prueba; el de k = 20, a lo más como análisis secundario declarado exploratorio. La decisión definitiva esperaba las comprobaciones de las observaciones 1 a 3, que empezó D87.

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

### D82 · 2026-12-06 · El script 20, el ajuste de los hiperparámetros, con precisiones de D71 a D73 y D80
- **Actividad:** 3.3 (paso 1 de D69)
- **Qué hace:** `scripts/20_ajuste.py` hace el paso 1 de D69. En las cuatro variables de reingreso, con la lista A de cada vuelta y con el hospital (D70), prueba las combinaciones de D71 (19 valores de C del LASSO), D72 (20 del Random Forest) y D73 (50 de XGBoost), cada una con los mismos cinco pliegues por paciente de la 3.2 (D52, bitácora de la 2.3), y elige una por variable y modelo: 89 combinaciones por variable y 356 en total. Lo que no se ajusta queda con los valores de la 3.2 (D62 y H36, bitácora de la 3.2), sin ponderar (D61).

  | Parte | Cómo |
  |---|---|
  | Entradas | Como el script 19: comprueba el hash de las tres tablas de la 3.2 (D57, bitácora de la 3.1) y arma las matrices con las funciones del script 17 (D60), una vez por variable y modelo, con sus verificaciones en cada vuelta. Las matrices de una variable sirven para todas las combinaciones de ese modelo: solo cambian las perillas |
  | Las medidas | Con las predicciones fuera de pliegue juntas (D63): la AUPRC como precisión promedio, el AUROC, el Brier, el intercepto y la pendiente de calibración (D43, con la regla de los 0 de D67) y los casos con probabilidad 0 (H45). Además, la AUPRC de cada vuelta, de la que sale el error estándar, y en el LASSO cuántas columnas y cuántas candidatas (variables y códigos) quedan con peso |
  | La elección | Cuando una variable tiene guardadas todas las combinaciones de un modelo, entran las que no bajan de la mejor AUPRC menos un error estándar de la mejor. Entre ellas, el LASSO elige el C más chico (D71), y el Random Forest y XGBoost, la de pendiente más cercana a 1 (D72 y D73) |
  | Etapas | `tiempos`, la prueba de tiempos de D80: la vuelta 1 de `REING_30D` y de `REING_7D_CDM` con la combinación más cara de cada modelo, y lo que tarda una permutación del script 23; no guarda predicciones. `ajuste`, con `--modelos XGB,RF` y `--modelos LR` en dos procesos a la vez (D80). `reporte`, que solo rehace los reportes desde las tablas guardadas |
  | Si se corta | El mismo comando sigue con las combinaciones que faltan. Una tabla hecha con otros valores, otra lista, otra semilla, otra versión de las tablas u otro número de procesadores detiene la ejecución: hay que sacarla de la carpeta antes de seguir |
  | Verificaciones | Las 8 del script 17 sobre las matrices y las predicciones, en cada vuelta de cada variable, y 3 propias: que las combinaciones sean las de los parámetros, distintas entre sí y dentro de sus rangos; que cada modelo se haya entrenado con los valores de su combinación, leídos de vuelta desde el modelo, y que la AUPRC y el AUROC coincidan con las funciones de scikit-learn. Una combinación se guarda solo si pasa todas |
  | Parámetros | 16 nuevos en `reglas/parametros.csv` de la 3.3, que queda con 22: los rangos y tamaños de D71 a D73, `ajuste_errores_estandar` = 1, las dos variables de la prueba de tiempos y la carpeta de las predicciones. La lista sale de `lista_comparada` = A (D81), y los valores fijos de cada modelo, la semilla del proyecto y los procesadores se leen como en el script 17 |

- **Precisiones de D71 a D73 y D80:** Puntos que esas decisiones no fijaban y que aparecieron al escribir el script:

  | Punto | Cómo quedó | Por qué |
  |---|---|---|
  | Los nombres de las combinaciones | LR01 a LR19 (los valores de C, de menor a mayor), RF01 a RF20 y XGB01 a XGB50 | «C01» se confundiría con la lista C |
  | El sorteo | Un generador por modelo, hecho con la semilla del proyecto y el número del modelo: [2026, 1] el Random Forest y [2026, 2] XGBoost. Cada combinación se sortea perilla por perilla, en un orden fijo. Los valores con decimales, también los de la grilla de C, quedan con 3 cifras significativas | Las combinaciones salen solo de los parámetros y son las mismas en cualquier equipo; cambiar los rangos de un modelo no mueve las del otro, y pedir más combinaciones no cambia las primeras. Con 3 cifras se escriben completas en el CSV y se leen de vuelta sin perder nada |
  | Una combinación repetida | Se sortea de nuevo | Con [2026, 1], los sorteos 13 y 20 repetían a RF06 y a RF10: hicieron falta 22 sorteos para tener 20 distintas. Sin volver a sortear, el 40,5 % de 20.000 semillas de prueba habría tenido alguna repetida, y se entrenaría dos veces el mismo modelo |
  | El error estándar | El de la mejor combinación: la desviación típica de sus cinco AUPRC por vuelta, dividiendo por 5 − 1, dividida por la raíz de 5 | Es la regla de un error estándar de Hastie, Tibshirani y Friedman (2009, sección 7.10) y la cuenta de `lambda.1se` de glmnet. Las vueltas comparten casos de entrenamiento, así que es la aproximación de costumbre, no una cifra exacta |
  | Qué AUPRC decide | La de las predicciones fuera de pliegue juntas, como fija D70; el promedio de las cinco vueltas se muestra al lado | La tabla de D71 mostraba el promedio. En las 12 combinaciones de la 3.2, con todos los casos, las dos difieren de 0,01 % a 0,37 %, y en 11 de ellas menos que el error estándar |
  | El desempate | En el Random Forest y XGBoost, si dos quedan igual de cerca de una pendiente de 1, gana la de mayor AUPRC; si ninguna de las que entran tiene pendiente, la mejor | D72 y D73 no lo decían |
  | La combinación más cara, para la prueba de tiempos | Cada perilla en su lado caro: el LASSO con C = 1; el Random Forest con hoja 1, el triple de la raíz de columnas por pregunta y todos los casos; XGBoost con 1.500 árboles, profundidad 10, peso mínimo 1, todos los casos, todas las columnas y tasa 0,01 | Sin probarlas no se sabe cuáles tardan más: se mide la peor, y el reporte da las horas como máximo |
  | Las tablas de predicciones | `data/processed/predicciones_3.3/ajuste/<variable>__<código>.parquet`, fuera de Git, con las tres columnas de la 3.2 (`ID_EGRESO`, `PLIEGUE` y `PROBABILIDAD`). En su información guardan los valores de la combinación, el número de procesadores, las medidas, el registro de cada vuelta, las verificaciones, el commit, la huella SHA-256 de los scripts 20 y 17 y las versiones de las bibliotecas | Se puede rehacer la elección sin volver a entrenar (D80). Son 356 tablas de unos 36 MB: unos 13 GB |
  | Los reportes | `reportes/20_combinaciones.csv`, `20_ajuste.csv` (una fila por variable y combinación, con la elegida), `20_registro.csv` (una fila por vuelta), `20_ajuste.md` y, con la etapa de tiempos, `20_tiempos.csv`. Se rehacen desde las tablas guardadas al terminar cada variable, se escriben con otro nombre y se renombran al final, con el fin de línea de Linux | Así dos procesos pueden correr a la vez sin pisarse, nadie lee un archivo a medias y la copia del servidor queda idéntica a la de Git |
  | Los procesadores | Cada tabla guarda con cuántos procesadores se hizo, y el script se detiene si encuentra una hecha con otro número. `procesadores` (50, en los parámetros de la 3.2) no cambia mientras dure la 3.3: la prueba y el script 23, que vuelven a entrenar las elegidas, lo leen del mismo parámetro | En el portátil, XGBoost con fracciones de casos y de columnas dio otras probabilidades con otro número de procesadores (H47) |

- **Las combinaciones:** Los 19 valores de C son 0,000001; 0,00000215; 0,00000464; 0,00001; 0,0000215; 0,0000464; 0,0001; 0,000215; 0,000464; 0,001; 0,00215; 0,00464; 0,01; 0,0215; 0,0464; 0,1; 0,215; 0,464 y 1. Las 20 del Random Forest (las columnas por pregunta, como múltiplo de la raíz del número de columnas de la vuelta):

  | Código | Hoja mínima | Columnas | Casos por árbol | Código | Hoja mínima | Columnas | Casos por árbol |
  |---|---|---|---|---|---|---|---|
  | RF01 | 30 | raíz × 2 | la mitad | RF11 | 4 | raíz × 1 | todos |
  | RF02 | 153 | raíz × 1 | la mitad | RF12 | 15 | raíz × 2 | la mitad |
  | RF03 | 320 | raíz × 3 | todos | RF13 | 19 | raíz × 3 | todos |
  | RF04 | 12 | raíz × 3 | todos | RF14 | 5 | raíz × 2 | todos |
  | RF05 | 23 | raíz × 1 | la mitad | RF15 | 440 | raíz × 2 | la mitad |
  | RF06 | 332 | raíz × 1 | la mitad | RF16 | 50 | raíz × 1 | la mitad |
  | RF07 | 476 | raíz × 2 | la mitad | RF17 | 1 | raíz × 1 | la mitad |
  | RF08 | 44 | raíz × 2 | todos | RF18 | 123 | raíz × 2 | la mitad |
  | RF09 | 174 | raíz × 3 | la mitad | RF19 | 5 | raíz × 1 | la mitad |
  | RF10 | 3 | raíz × 1 | todos | RF20 | 159 | raíz × 1 | la mitad |

  Las 50 de XGBoost van de 127 a 1.500 árboles, de tasa 0,0109 a 0,218, de profundidad 3 a 10, de peso mínimo 1,02 a 98,8, de fracción de casos 0,501 a 0,978 y de fracción de columnas 0,311 a 0,997; la primera, XGB01, tiene 544 árboles, tasa 0,0244, profundidad 3, peso mínimo 1,25 y fracciones 0,819 y 0,407. Todas están en `reportes/20_combinaciones.csv`, que se escribe antes de entrenar, y salieron idénticas en el portátil y en el servidor (H47).
- **Ensayo con una muestra:** En el portátil, con el 2 % de los pacientes de desarrollo (50.182 pacientes y 66.993 casos) y una grilla reducida: 5 valores de C, uno por factor de 10, y RF01 a RF03 y XGB01 a XGB04, las primeras de los sorteos completos. El script 20 con los valores de la 3.2 dio las predicciones del script 17: idénticas en XGBoost y en el LASSO, y con diferencias de 5,55 × 10⁻¹⁷ en el Random Forest, por el orden en que suma los votos (H37, bitácora de la 3.2). El ajuste corrió en dos procesos a la vez, en 15,7 y 39,9 minutos, y los reportes quedaron completos con lo de los dos. En las cuatro variables se eligieron LR03, RF01 y XGB01. XGB02 a XGB04, con 656 a 1.178 árboles de profundidad 7 a 10, se sobreajustan con tan pocos casos (pendientes de 0,17 a 0,76); RF02 y RF03, con hojas de 153 y 320, quedan demasiado tímidos (pendientes de 1,22 a 1,60), y RF01, con hoja 30, deja en 0 a 7 de los 57.153 casos de `REING_7D_CDM` (la hoja 1 de la 3.2 dejaba el 16 %, H45). Con los dos C más chicos de la grilla reducida, el LASSO no deja ninguna variable en `REING_7D` ni en `REING_7D_CDM`. Son cifras de una muestra: lo que vale es la corrida con todos los casos. La versión final del script repitió este ensayo en bioserver5 (H47).
- **La prueba:** `pruebas/verificar_20_ajuste.py` revisa por otro camino lo que dejó el script. Rehace las combinaciones, las medidas y la elección con numpy, pandas, pyarrow, scipy y scikit-learn, sin las funciones del script; para volver a entrenar usa del script solo las matrices, que son las funciones del 17 que su propia prueba ya revisó, y los modelos los arma ella. Deja `reportes/pruebas_ajuste_<modelos>.md` y termina con código 0 solo si todo se cumple.

  | Parte | Qué revisa |
  |---|---|
  | 1. Versión y parámetros | Las tablas son la versión registrada, y los parámetros del ajuste y los fijos de la 3.2 coinciden con una segunda transcripción escrita en la prueba |
  | 2. Combinaciones | Rehace la grilla de C y los sorteos: deben ser los de `20_combinaciones.csv` y los guardados en cada tabla |
  | 3. Tablas | Están todas las de los modelos revisados, en las cuatro variables, y ninguna más. Su información coincide con su nombre, con el número de procesadores de los parámetros de la 3.2; se hicieron con los scripts 20 y 17 de ahora y las versiones de D65, y tienen exactamente los casos con dato, cada uno con su pliegue, con probabilidades entre 0 y 1 |
  | 4. Medidas | Recalcula desde las predicciones la AUPRC y el AUROC, juntas y por vuelta, el error estándar, el intercepto (resolviendo su ecuación) y la pendiente (por otro método), con la regla de los 0: deben ser las de `20_ajuste.csv` y `20_registro.csv` |
  | 5. Elección | La rehace con esas medidas y la regla de D71 a D73: deben salir la misma mejor, las mismas que entran y la misma elegida |
  | 6. Repetición | Entrena otra vez la vuelta 1 de la elegida de cada modelo en `REING_7D`, con un modelo armado en la prueba y las respuestas del pliegue de validación desordenadas: debe dar las probabilidades guardadas. Muestra que el cálculo se repite, que se usaron los valores sorteados y que el modelo no miró lo que predice |
  | 7. La 3.2 | XGBoost y el Random Forest armados en la prueba con los valores de la 3.2 dan, en la vuelta 1 de `REING_7D_CDM`, las predicciones de la 3.2, y el LASSO con C = 1 guardado por el script da las de la 3.2 en las cuatro variables |

  Son 14 comprobaciones con `--modelos XGB,RF` y 12 con `--modelos LR`, cada grupo después de su proceso. La prueba se puso a prueba con 16 errores puestos a propósito, en bioserver5 y con la muestra (H47), y los detectó todos:

  | Error puesto | Comprobaciones que fallaron |
  |---|---|
  | Otra combinación en `20_combinaciones.csv`, como si se hubiera sorteado con otra semilla | Las combinaciones |
  | Un rango cambiado en los parámetros (hoja mínima de 1 a 500) | Los parámetros |
  | Falta la tabla de una combinación | Las tablas y la elección |
  | Una tabla de más, de una combinación que no se sorteó | Las tablas, su información y las medidas |
  | 2.000 probabilidades cambiadas en una tabla, sin rehacer los reportes | Las medidas |
  | Un caso de menos en una tabla | Los casos de cada tabla y la elección |
  | El pliegue cambiado en 10 casos de una tabla | Los casos de cada tabla y la elección |
  | Una tabla con los valores de otra combinación en su información | La información de cada tabla |
  | La marca de elegida en otra combinación | La elección |
  | La AUPRC de una combinación 1 % más alta en `20_ajuste.csv` | Las medidas |
  | El AUROC de una vuelta 0,001 más alto en `20_registro.csv` | Las medidas |
  | Fuga: la vuelta 1 de XGBoost en `REING_7D` entrenada también con su pliegue de validación, con las medidas y los reportes rehechos y coherentes | La repetición de XGBoost |
  | El script arma las matrices sin el hospital | La huella del script, la repetición de XGBoost y la 3.2 con XGBoost |
  | El script usa en cada vuelta la lista de todo el desarrollo (`PLIEGUE` 0) | La huella del script y la repetición del LASSO |
  | El LASSO con C = 1 guardado con las predicciones de otro C | Las medidas, la elección y el LASSO con C = 1 |
  | Una tabla que dice haberse hecho con 8 procesadores | La información de cada tabla |

  El más importante es la fuga: con las medidas y los reportes rehechos, todo cuadra por dentro, y solo la repetición con las respuestas desordenadas puede verla.
- **Visto bueno:** La persona a cargo de la tesis lo aprobó el 6 de diciembre de 2026 («Sí, por favor, hazlo»), después de la prueba en bioserver5.
- **Precisa a:** D71, D72 y D73, en cómo se sortean, se miden y se eligen las combinaciones, y D80, en lo que deja el script 20 y en la prueba de tiempos.
- **Resultados:** H47.
- **Evidencia:** el borrador, probado en la carpeta temporal con la muestra del 2 %, y la prueba en bioserver5 (H47). El script, sus parámetros y su prueba se copiaron al proyecto idénticos por SHA-256 a los que corrieron en el servidor (`780e1136…f1be`, `96f4ac44…e8fd` y `6407d73a…f3dd`).
- **Estado:** Adoptada. Pendiente de validar con profesor guía.

---

### H47 · 2026-12-05 · La prueba del script 20 en bioserver5: tiempos, número de procesadores y comprobaciones
- **Actividad:** 3.3 (antes del paso 1 de D69, según D80)
- **La corrida:** Desde el 5 de diciembre de 2026, por pedido de la persona a cargo, las pruebas pesadas no se hacen en su portátil sino en el servidor. El script 20 (D82) se probó en bioserver5 ese día, de 17:38 a 19:05, con un kit armado en el portátil:

  | Qué | Resultado |
  |---|---|
  | El kit | El script 20, su prueba y sus parámetros, idénticos por SHA-256 a los que después se copiaron al proyecto, y los programas que comparan con lo que dio el portátil. Corrió en una carpeta aparte, `~/Tesis_Javiera/prueba_20`, y del clon del proyecto solo leyó los scripts 17 y 18, sus parámetros y las tres tablas. Con todos los casos, la prueba de tiempos y la de los procesadores; con la muestra del 2 % de los pacientes de D82, sorteada igual que en el portátil, lo demás |
  | Los pasos | Los diez terminaron bien (código 0): la prueba de tiempos, 40,1 minutos; los procesadores, 7,1; el script 20 con los valores de la 3.2 frente al 17, 23,6; el ajuste con la grilla reducida de D82, 3,4 (XGBoost y el Random Forest) y 13,7 (el LASSO, a la vez); las dos pruebas, 0,1 cada una, y los errores puestos, 1,5 |
  | La copia | Las salidas y los reportes se trajeron al portátil en un archivo comprimido con el mismo SHA-256 en el servidor y en el portátil (`9714eb2b…43fa`), en `Resultados_servidor/2026-12-05_prueba_20/`, fuera de Git |

- **La prueba de tiempos, con todos los casos:** La vuelta 1 de `REING_30D` y de `REING_7D_CDM`, con la lista A, el hospital y la combinación más cara de cada modelo (D82); XGBoost y el Random Forest con 50 procesadores y el LASSO con uno:

  | Modelo | Variable | Casos de entrenamiento | Columnas | Minutos | Memoria (GB) | Pasadas del LASSO |
  |---|---|---|---|---|---|---|
  | XGBoost | `REING_30D` | 2.620.256 | 870 | 1,4 | 11,1 | — |
  | XGBoost | `REING_7D_CDM` | 2.284.061 | 506 | 0,7 | 11,1 | — |
  | Random Forest | `REING_30D` | 2.620.256 | 870 | 22,3 | 19,8 | — |
  | Random Forest | `REING_7D_CDM` | 2.284.061 | 506 | 6,8 | 19,8 | — |
  | LASSO | `REING_30D` | 2.620.256 | 870 | 1,0 | 19,8 | 15, llegó a la solución |
  | LASSO | `REING_7D_CDM` | 2.284.061 | 506 | 6,6 | 19,8 | 24, llegó a la solución |

  La memoria es el máximo del proceso hasta ese momento, como en H37 (bitácora de la 3.2): la del LASSO repite la del Random Forest, que corrió antes. Desordenar las 72 columnas del hospital y predecir tardó 1,3 segundos con XGBoost, 1,4 con el Random Forest y 0,4 con el LASSO. Con esas cifras, el reporte estima:

  | Modelo | Combinaciones | Horas como máximo, todas como la más cara | Horas como máximo, según las perillas sorteadas | Horas de las permutaciones del script 23 |
  |---|---|---|---|---|
  | XGBoost | 50 | 20,6 | 6,3 | 16,2 |
  | Random Forest | 20 | 123,1 | 51,3 | 17,5 |
  | LASSO | 19 | 32,7 | — | 5,0 |

  Las dos variables que no se midieron, `REING_7D` y `REING_30D_CDM`, cuentan como la más lenta de las medidas. La segunda cifra escala el tiempo con las perillas que lo mueven casi en proporción (en el Random Forest, las columnas por pregunta y los casos por árbol; en XGBoost, los árboles y las fracciones de casos y de columnas) y deja las demás en su lado caro, como la hoja 1 del Random Forest. Las permutaciones son las 44.900 por modelo del script 23: las 1.796 candidatas con y sin hospital del script 19 (H46), por 5 repeticiones y 5 vueltas.
- **El número de procesadores:** En el portátil, con la muestra del 2 % y la vuelta 1 de `REING_7D_CDM` (11.223 casos de validación), se entrenó varias veces una misma combinación cambiando solo el número de procesadores. En el servidor se repitió con todos los casos (571.258 casos de validación, con 7.210 reingresos) y las mismas dos combinaciones: XGBoost con 300 árboles, tasa 0,05, profundidad 6, peso mínimo 5 y el 70 % de los casos y el 50 % de las columnas en cada árbol, y el Random Forest con hoja 20, el doble de la raíz de columnas por pregunta y la mitad de los casos. La tabla da la mayor diferencia entre las probabilidades de un mismo caso:

  | Equipo | Modelo | Con cuántos procesadores, frente a cuántos | Mayor diferencia | Casos que cambian |
  |---|---|---|---|---|
  | Portátil | XGBoost | 8 frente a 8, repetido | 0 | — |
  | Portátil | XGBoost | 1 frente a 8 | 0,069 | — |
  | Portátil | XGBoost | 3 frente a 8 | 0,095 | — |
  | Portátil | Random Forest | 1 frente a 8 | 2,78 × 10⁻¹⁷ | — |
  | Servidor | XGBoost | 50 frente a 50, repetido | 0 | 0 de 571.258 |
  | Servidor | XGBoost | 40 frente a 50 | 0 | 0 |
  | Servidor | XGBoost | 1 frente a 50 | 0 | 0 |
  | Servidor | Random Forest | 40 frente a 50 | 1,39 × 10⁻¹⁶ | 226.918, ninguno en más de 0,001 |

  En el servidor, XGBoost dio la misma AUPRC (0,064250) y el mismo AUROC (0,766517) con los cuatro números, y tardó de 9,1 a 9,4 segundos con 40 o 50 procesadores y 60,0 con uno; el Random Forest dio 0,062425 y 0,759326 con 50 y con 40, en 139,6 y 167,8 segundos.
- **Las comprobaciones con la muestra:**

  | Qué | Resultado |
  |---|---|
  | La muestra y las combinaciones | Idénticas a las del portátil: 50.182 pacientes, 66.993 casos y 1.181.647 pares caso–código, con los mismos SHA-256, y las 89 combinaciones de cada variable y las 12 de la grilla reducida, sorteadas igual con numpy 2.5.3 que con la 2.4.6 del portátil |
  | El script 20 con los valores de la 3.2 frente al 17 | En las cinco vueltas, las mismas probabilidades en XGBoost y el LASSO de `REING_7D_CDM` y en el LASSO de las otras tres variables; en el Random Forest, diferencias de 8,33 × 10⁻¹⁷. Las verificaciones de los dos scripts, bien |
  | El ajuste con la grilla reducida | Las 48 combinaciones guardadas y las 11 verificaciones del reporte, bien. El LASSO (20 combinaciones) y el Random Forest (12) dieron la misma AUPRC y la misma pendiente que en el portátil, a seis cifras. XGBoost (16) dio otras, con la AUPRC hasta 0,0033 distinta: el portátil usó 8 procesadores, y ahí XGBoost con fracciones de casos y de columnas cambia con el número de procesadores. Las elegidas, las mismas: LR03, RF01 y XGB01 en las cuatro variables |
  | La prueba independiente | Las 14 comprobaciones con `--modelos XGB,RF` y las 12 con `--modelos LR`. Al repetir la vuelta 1 con 568 respuestas de validación desordenadas, XGB01 y LR03 dieron las mismas probabilidades, y RF01, diferencias de 5,6 × 10⁻¹⁷. Con los valores de la 3.2, XGBoost dio las predicciones de la 3.2 sin diferencias y el Random Forest, con 2,8 × 10⁻¹⁷; el LASSO con C = 1 dio las de la 3.2 en las cuatro variables, sin diferencias |
  | Los errores puestos | Detectó los 16 de D82, en 1,5 minutos. La prueba sin cambios pasó antes y después, y cada archivo cambiado se repuso con el mismo SHA-256 |

- **Lectura:** Los tiempos caben en lo que estimó D80. La sesión de XGBoost y el Random Forest tardaría, como máximo según las perillas sorteadas, unas 58 horas (6,3 más 51,3, unos 2,4 días), y la del LASSO, que corre al mismo tiempo, a lo más 32,7: el ajuste entero, unos 2,4 días, dentro de los 1,5 a 3 de D80. El que pesa es el Random Forest: con hoja 1 y el triple de columnas por pregunta, una vuelta de `REING_30D` tardó 22,3 minutos. Son máximos en las perillas, no en las vueltas ni en la carga del servidor: en la 3.2, con C = 1, la regresión logística de `REING_7D_CDM` tardó 669 segundos en la vuelta 1 y 1.469 en la vuelta 2, y en esta prueba la vuelta 1 tardó 396. A cambio, los valores de C más chicos tardan mucho menos que C = 1, y la mitad de las hojas sorteadas del Random Forest pasa de 30 (en el ensayo de D72, la hoja 50 tardaba la mitad que la hoja 1). La memoria no limita: a lo más unos 20 GB por proceso, de los 1.007 GB del servidor. En cuanto a los procesadores, en el servidor y con todos los casos, su número no cambió las probabilidades de XGBoost con fracciones de casos y de columnas: con 50, 40 y 1 dio exactamente lo mismo, y lo que dijo H37 sigue valiendo ahí. En el portátil sí cambiaron, y no se separó por qué: puede ser la muestra chica, Windows o cómo reparte XGBoost el trabajo entre los procesadores. Como no se sabe, el resguardo de D82 se mantiene: no cuesta nada y protege al script 23 y a la 4.1, que deben repetir las predicciones de las elegidas. El script 20 está listo para la corrida oficial: sortea en el servidor las mismas combinaciones que en el portátil, con los valores de la 3.2 reproduce al 17, se repite a sí mismo sin mirar lo que predice y su prueba detecta los 16 errores puestos.
- **Consecuencia:** La corrida oficial del paso 1 (D80) se hace en el clon del proyecto: la prueba de tiempos otra vez (unos 40 minutos, para que el reporte que queda en Git la traiga con su commit); el ajuste en dos procesos a la vez, `--modelos XGB,RF` con 50 procesadores y `--modelos LR` con uno; el reporte, y la prueba de cada grupo de modelos. `procesadores` queda en 50 hasta que termine la 3.3. Cuando termine el ajuste viene la pausa de D80: los valores elegidos se anotan en un hallazgo nuevo y, con el visto bueno de la persona a cargo, en `reglas/parametros.csv`.
- **Evidencia:** `salidas/resumen.txt` y las demás salidas y reportes de la prueba, en `Resultados_servidor/2026-12-05_prueba_20/`; los tiempos de la regresión logística de la 3.2, en `reportes/17_registro.csv` de la copia del 26 de noviembre de 2026; la medición de los procesadores en el portátil, con un programa de solo lectura en la carpeta temporal.
- **Visto bueno:** La persona a cargo de la tesis aprobó pasar estos resultados a la bitácora el 6 de diciembre de 2026 («Sí, por favor, hazlo»).
- **Precisa a:** H37 (bitácora de la 3.2), en XGBoost con fracciones de casos o de columnas.
- **Completa a:** D82.

---

### D83 · 2026-12-09 · El script 21, el entrenamiento con los valores elegidos, con precisiones de D74, D75, D79 y D80
- **Actividad:** 3.3 (pasos 2 y 4 de D69)
- **Qué hace:** `scripts/21_entrenamiento.py` entrena los tres modelos con la combinación que eligió el script 20 en cada variable y modelo (D74), con los mismos cinco pliegues por paciente de la 3.2 (D52, bitácora de la 2.3) y con el hospital. Tiene dos etapas: `listas`, el paso 2 de D69, que entrena la lista sin filtro, las listas de referencia del script 19 y una lista sin códigos (D75), y `subconjuntos`, el paso 4, que entrena cada subconjunto que deje el script 24 (D79). No da veredictos: las comparaciones, con los 1.000 remuestreos por paciente, las hace el script 22 (D80).

  | Parte | Cómo |
  |---|---|
  | Entradas | Como los scripts 19 y 20: comprueba el hash de las tres tablas de la 3.2 (D57, bitácora de la 3.1) y arma las matrices con las funciones del script 20, que usa las del 17 (D60), una vez por variable, modelo y lista, con sus verificaciones en cada vuelta. Las listas de referencia salen de `listas_referencia.parquet` del script 19, y los subconjuntos, de `subconjuntos.parquet`, que dejará el script 24 |
  | Las elegidas | Lee de `reglas/parametros.csv` la combinación elegida de cada variable y modelo, rehace sus valores con las funciones del script 20 y comprueba que sea la que el 20 marcó como elegida en `20_ajuste.csv` y que su tabla esté guardada. Si falta alguna o no coincide, no entrena |
  | El entrenamiento | Primero XGBoost, para ver antes si algo sale raro (D80); después el LASSO, y al final el Random Forest, el más largo. XGBoost y el Random Forest, una combinación tras otra, con los 50 procesadores de la 3.2; el LASSO, con todas las vueltas de todas las listas de una variable a la vez, cada ajuste en su propio proceso de un procesador |
  | Las medidas | Las del script 20 (D63, D43, D67 y H45), solo para mirar. El reporte muestra al lado de cada lista la AUPRC de la A |
  | Etapas | `listas` (96 combinaciones: 8 listas por variable y modelo), `subconjuntos` (las que deje el script 24) y `reporte`, que solo rehace los reportes desde las tablas guardadas. Con `--modelos` y `--variables` se corre una parte |
  | Si se corta | El mismo comando sigue con lo que falta. Una tabla hecha con otra combinación, otra lista, otra semilla, otra versión de las tablas u otro número de procesadores (H47) detiene la ejecución: hay que sacarla de la carpeta antes de seguir |
  | Verificaciones | Las del script 17 sobre las matrices y las predicciones, en cada vuelta, y las propias: las elegidas, las listas (D75), las columnas de cada subconjunto, los valores leídos de vuelta desde cada modelo y la AUPRC y el AUROC frente a las funciones de scikit-learn. Una combinación se guarda solo si pasa todas |
  | Parámetros | 5 nuevos en `reglas/parametros.csv` de la 3.3, que queda con 27: `listas_paso_2`, `procesos_lasso` = 40 y las carpetas de las predicciones de cada etapa y de los subconjuntos. Las 12 elegidas, `elegida_<variable>_<modelo>`, se agregan en la pausa de D80 |

- **Precisiones de D74, D75, D79 y D80:** Puntos que esas decisiones no fijaban y que aparecieron al escribir el script:

  | Punto | Cómo quedó | Por qué |
  |---|---|---|
  | Cómo sabe el script cuál es la elegida | 12 parámetros, `elegida_<variable>_<modelo>`, con el código de la combinación (por ejemplo, XGB20). Se escriben en la pausa de D80, con el hallazgo de la pausa y el visto bueno de la persona a cargo | La elección queda a la vista y aprobada antes de seguir. Si el script 20 se volviera a correr y eligiera otra, el 21 se niega |
  | La lista A | No se vuelve a entrenar: sus predicciones son las de la elegida del script 20, con la misma lista, los mismos valores y los mismos pliegues | Serían 12 entrenamientos repetidos. La prueba comprueba que el 21 daría lo mismo (su parte 7) |
  | Las listas del paso 2 | `listas_paso_2` = SIN_FILTRO, FRECUENTES, AZAR_1 a AZAR_5 y SIN_CODIGOS: 8 por variable y modelo. La sin filtro es la de todo el desarrollo en las cinco vueltas, como en la 3.2 (D53 y D64); las de referencia, las de cada vuelta del script 19, del tamaño de la A de esa vuelta (D75); la sin códigos no tiene ninguno | Es lo que fijan D74 y D75. Las listas del script 19 se agregan a las del script 14, con su vuelta, para que las matrices salgan de las mismas funciones |
  | La firma de cada lista | Cada tabla guarda la firma de su lista: el SHA-256 de los códigos de cada vuelta | Si la tabla del script 19 cambia, la tabla de predicciones deja de corresponder, y la prueba lo detecta |
  | Cómo entra un subconjunto | Como una lista fija, `SUB_<nombre>`, con sus códigos, la misma en las cinco vueltas, y de la matriz quedan solo las columnas de sus candidatas, que se cuentan con la tabla de candidatas del script 19. Las predicciones quedan en `<variable>__<modelo>__<nombre>.parquet` | D79 y D80: el subconjunto es fijo en las cinco vueltas. Como cada columna se prepara por sí sola (D60), da lo mismo recortar antes o después de prepararla |
  | El LASSO en paralelo | Todas las vueltas de todas las listas de una variable a la vez (40 ajustes en la etapa `listas`), hasta `procesos_lasso` = 40, cada ajuste en su propio proceso de un procesador. Las matrices pasan a los procesos por memoria compartida, sin copiarse en el disco | liblinear usa un generador de números al azar común a todo el proceso. En el portátil, con datos inventados, cuatro hilos fueron 2,55 veces más rápidos que uno tras otro, pero dieron otras probabilidades; en procesos aparte, las mismas (6 de 6). Uno tras otro, el LASSO de la etapa `listas` tardaría días |
  | Los procesadores | XGBoost y el Random Forest usan los 50 de la 3.2; el LASSO, hasta 40 procesos de un procesador. Nunca corren a la vez | Así no se pasa de los 50 de D68. D80 daba al LASSO un procesador porque corría al lado del Random Forest |
  | Las tablas y los reportes | `data/processed/predicciones_3.3/listas/<variable>__<modelo>__<lista>.parquet` y `predicciones_3.3/subconjuntos/`, fuera de Git, con las tres columnas de la 3.2 y, en su información, los valores, la firma, el número de procesadores, las medidas, el registro de cada vuelta, las verificaciones, el commit y la huella SHA-256 de los scripts 21, 20 y 17. `reportes/21_resultados.csv`, `21_registro.csv` y `21_entrenamiento.md`, rehechos desde las tablas guardadas | Como en el script 20: se puede rehacer todo sin volver a entrenar, y los reportes de Git quedan iguales a los del servidor |

- **La prueba:** `pruebas/verificar_21_entrenamiento.py` revisa por otro camino lo que dejó el script. Rehace las listas, las medidas y las elegidas con numpy, pandas, pyarrow, scipy y scikit-learn, sin las funciones del script; para volver a entrenar usa del script solo las matrices, que son las funciones de los scripts 17 y 20 que sus pruebas ya revisaron, y los modelos los arma ella. Deja `reportes/pruebas_entrenamiento_<etapa>.md` y termina con código 0 solo si todo se cumple.

  | Parte | Qué revisa |
  |---|---|
  | 1. Versión y parámetros | Las tablas son la versión registrada, y los parámetros del 21 y los fijos de la 3.2 coinciden con una segunda transcripción escrita en la prueba |
  | 2. Elegidas | Cada elegida de los parámetros es la combinación que el script 20 marcó en `20_ajuste.csv`, con los valores de `20_combinaciones.csv` |
  | 3. Listas | Arma cada lista otra vez desde las tablas de los scripts 14 y 19: la sin filtro, la de todo el desarrollo en las cinco vueltas; las de referencia, del tamaño de la A en cada vuelta y dentro de la sin filtro; la sin códigos, vacía. Su firma debe ser la de cada tabla. En los subconjuntos, cuenta otra vez sus columnas con la tabla de candidatas |
  | 4. Tablas | Están todas las de los modelos revisados, y ninguna más. Su información coincide con su nombre, con la elegida y con el número de procesadores de la 3.2; se hicieron con los scripts 21, 20 y 17 de ahora y las versiones de D65, y tienen exactamente los casos con dato, cada uno con su pliegue, con probabilidades entre 0 y 1 |
  | 5. Medidas | Las recalcula desde las predicciones: deben ser las de `21_resultados.csv` y `21_registro.csv` |
  | 6. Repetición | Entrena otra vez, uno tras otro, la vuelta 1 de una lista (o un subconjunto) de cada modelo en `REING_7D_CDM`, con un modelo armado en la prueba y las respuestas de validación desordenadas: debe dar las probabilidades guardadas. En el LASSO muestra además que los procesos aparte dan lo mismo que uno tras otro |
  | 7. La A | Con la lista A y los valores de la elegida, la vuelta 1 de `REING_7D_CDM` da las predicciones de la elegida del script 20: el 21 entrena igual que el 20 |

  Son 18 comprobaciones en cada etapa con los tres modelos. La prueba se puso a prueba con 16 errores puestos a propósito, en bioserver5 y con la muestra, y detectó todos; en cada uno falló la comprobación que debía fallar:

  | Error puesto | Comprobación que debía fallar |
  |---|---|
  | Un código de las más frecuentes cambiado en la tabla del script 19 (`REING_7D`, vuelta 1; la lista conserva su tamaño) | La lista de cada tabla |
  | `listas_paso_2` sin AZAR_5 | Los parámetros |
  | Otra combinación en la elegida de XGBoost de `REING_7D` | Las elegidas |
  | Falta una tabla | Están las tablas |
  | Una tabla de más, de una lista que no existe | Están las tablas |
  | 2.000 probabilidades cambiadas en una tabla, sin rehacer los reportes | Las medidas |
  | Un caso de menos en una tabla | Los casos de cada tabla |
  | El pliegue cambiado en 10 casos de una tabla | Los casos de cada tabla |
  | Una tabla que dice haberse hecho con 8 procesadores | La información de cada tabla |
  | Una tabla con la firma de otra lista | La lista de cada tabla |
  | La AUPRC de una tabla 1 % más alta en `21_resultados.csv` | Las medidas |
  | Los códigos de una vuelta cambiados en `21_registro.csv` | El registro de cada vuelta |
  | Fuga: la vuelta 1 de FRECUENTES con XGBoost en `REING_7D_CDM` entrenada también con su pliegue de validación, con las medidas y los reportes rehechos y coherentes | La repetición de XGBoost |
  | El LASSO en hilos en vez de procesos (`REING_7D_CDM` entrenada otra vez) | La repetición del LASSO |
  | El script entrena XGBoost con otra profundidad que la elegida (`REING_7D_CDM` entrenada otra vez) | La información de cada tabla y la repetición de XGBoost |
  | Una candidata de más en un subconjunto de la tabla del script 24 | El subconjunto de cada tabla |

  Los más importantes son la fuga, que solo la repetición con las respuestas desordenadas puede ver, y el LASSO en hilos, que da otras probabilidades aunque todo lo demás cuadre.
- **La prueba en bioserver5:** Como el script 20 (H47), el 21 se probó en el servidor con un kit armado en el portátil, en una carpeta aparte, `~/Tesis_Javiera/prueba_21`, que del clon del proyecto solo leyó los scripts 17 a 20, los parámetros de la 2.3, la 3.1 y la 3.2 y las tres tablas. Usó la muestra del 2 % de los pacientes de D82, sorteada igual, y el script 20 con su grilla reducida, en una copia con 40 procesadores en vez de 50, para no pasar de 51 mientras seguía el LASSO del ajuste oficial. Hizo falta correrlo tres veces:

  | Intento | Qué pasó |
  |---|---|
  | 8 de diciembre de 2026, el primero | Se detuvo en el script 19, en un segundo: el programa que arma la copia no copiaba los parámetros de la 3.1, que el 19 lee. Era un error del kit, no del script 21, y se corrigió en el kit |
  | 8 de diciembre, el segundo (19:56 a 20:13) | Todo bien hasta la etapa `listas`: XGBoost guardó sus 32 tablas, y el LASSO se detuvo al empezar, con el error «WRITEBACKIFCOPY base is read-only» |
  | 9 de diciembre, el tercero (09:41 a 10:03) | Los doce pasos terminaron bien (código 0), en una copia nueva |

  La escala de las columnas sí/no del LASSO (D60) multiplica la matriz por una diagonal, y eso deja desordenados los índices de columna dentro de cada fila. Al ajustar, scikit-learn los ordena sobre la misma matriz. En el script 20 no se notaba, porque cada ajuste corría en el proceso principal; en el 21, cada proceso recibe la matriz de solo lectura, para no copiarla 40 veces, y no puede ordenarla. Ahora el 21 la ordena una vez, antes de repartirla (`sum_duplicates` de scipy): es la misma matriz con que ajusta el script 20, y la de validación no se toca. Con datos inventados en el portátil, sin el cambio sale el mismo error, y con él, las mismas probabilidades que uno tras otro, sin diferencias. Las comprobaciones livianas del portátil no lo habían visto porque usaban matrices ya ordenadas. Fue el único cambio del script entre el segundo intento y el tercero. Lo que dejó el tercero:

  | Qué | Resultado |
  |---|---|
  | La muestra y las elegidas | 50.182 pacientes, 66.993 casos y 1.181.647 pares caso–código, como en H47. El script 20 eligió LR03, RF01 y XGB01 en las cuatro variables, como en H47 |
  | La etapa `listas` | Las 96 tablas guardadas y las 13 verificaciones del reporte, bien, en 4,7 minutos: 160 vueltas de cada modelo, con 2,6 minutos de ajuste en XGBoost, 1,7 en el LASSO y 1,2 en el Random Forest, y a lo más 1,9 GB por proceso |
  | La etapa `subconjuntos` | Con dos subconjuntos inventados por variable, K10 (las 9 variables estables del ensayo de D78 y un código) y NUCLEO (las 5 variables de la hipótesis de la propuesta), las 24 tablas y las 13 verificaciones, bien, en 0,9 minutos, con 156 y 26 columnas, las mismas en las cinco vueltas |
  | La prueba | Las 18 comprobaciones de cada etapa. Al repetir uno tras otro la vuelta 1 de `REING_7D_CDM` con 304 respuestas de validación desordenadas, los tres modelos dieron las probabilidades guardadas. Con la lista A y la elegida, el 21 dio las predicciones del script 20: sin diferencias en el LASSO y en XGBoost, y con 2,8 × 10⁻¹⁷ en el Random Forest, por el orden en que suma los votos (H37, bitácora de la 3.2) |
  | Los errores puestos | Detectó los 16, en 2,9 minutos. La prueba sin cambios pasó antes y después, en las dos etapas, y cada archivo cambiado se repuso |

  En la muestra, las ocho listas quedan cerca de la A; el LASSO con la sin filtro queda bajo la A en las cuatro variables (por ejemplo, 0,0482 frente a 0,0556 en `REING_7D`). Son cifras de una muestra del 2 % y de la grilla reducida: lo que vale es la corrida con todos los casos. Con todos los casos, la etapa `listas` tardaría de 1 a 3 días, sobre todo por el Random Forest de la sin filtro, y el LASSO ocuparía unos 200 GB en el punto más alto, de los 1.007 del servidor; se estima otra vez en la pausa, con las elegidas.
- **Visto bueno:** La persona a cargo de la tesis pidió el script el 7 de diciembre de 2026, mientras corría el ajuste, y aprobó crearlo en el proyecto el 9 de diciembre («Sí, créalo»), después de la prueba en bioserver5.
- **Precisa a:** D74, en cómo se fijan las elegidas; D75, en cómo se arman las listas de cada vuelta; D79, en cómo entra un subconjunto, y D80, en lo que deja el script 21 y en cómo corre el LASSO.
- **Evidencia:** el borrador, con comprobaciones livianas en el portátil (los parámetros, las listas con las tablas reales y el LASSO en procesos con datos inventados), y la prueba en bioserver5, cuyo resumen (`salidas/resumen.txt` en `~/Tesis_Javiera/prueba_21/`) pegó la persona a cargo el 9 de diciembre de 2026. El script, sus parámetros y su prueba se copiaron al proyecto idénticos por SHA-256 a los del tercer intento (`f2a4d82b…879e`, `8d3c8232…997e` y `8856834f…4b56`).
- **Estado:** Adoptada. Pendiente de validar con profesor guía.

---

### H48 · 2026-12-10 · El ajuste con todos los casos: las combinaciones elegidas por el script 20 en bioserver5
- **Actividad:** 3.3 (paso 1 de D69 y la pausa de D80)
- **La corrida:** El script 20 (D82) y sus dos pruebas corrieron en bioserver5, en el clon del proyecto, con el commit `3328783` y sin cambios sin confirmar, en una sola cadena de tmux (D80), del 6 al 10 de diciembre de 2026:

  | Paso | Cuándo | Resultado |
  |---|---|---|
  | La prueba de tiempos | 6 de diciembre, de 16:26 a 17:05 | Bien, en 38,8 minutos |
  | XGBoost y el Random Forest, con 50 procesadores | Del 6 de diciembre a las 17:05 al 8 a las 09:51 | Bien, en 2.445 minutos (40,8 horas): las 200 combinaciones de XGBoost y las 80 del Random Forest |
  | El LASSO, con un procesador, al mismo tiempo | Del 6 de diciembre a las 17:05 al 10 a las 04:26 | Bien, en 5.001 minutos (83,4 horas): sus 76 combinaciones |
  | Un segundo LASSO, solo para `REING_30D_CDM` | Del 9 de diciembre a las 11:59 al 10 a las 03:41 | Bien, en 941,9 minutos (15,7 horas): las 19 combinaciones de esa variable |
  | El reporte | 10 de diciembre, a las 04:26 | Bien: las 356 combinaciones guardadas, con sus 11 verificaciones |
  | Las dos pruebas | 10 de diciembre, de 04:26 a 05:09 | Las 14 comprobaciones con `--modelos XGB,RF`, en 1.626 segundos, y las 12 con `--modelos LR`, en 979, sin fallas |

  Las 1.780 vueltas del registro tienen ese commit y ningún aviso, y las 380 del LASSO llegaron a la solución, con 6 a 94 pasadas. Al entrenar otra vez la vuelta 1 de las elegidas de `REING_7D` con 27.100 respuestas de validación desordenadas, la prueba obtuvo las mismas probabilidades con XGB20 y LR12, y diferencias de 1,7 × 10⁻¹⁶ con RF12 (H37, bitácora de la 3.2). Con los valores de la 3.2, XGBoost y el Random Forest dieron las predicciones de la 3.2 (sin diferencias y con 2,8 × 10⁻¹⁶), y el LASSO con C = 1 (LR19), las de la regresión logística de la 3.2 en las cuatro variables, sin diferencias. Las salidas, los reportes y los tres lanzadores se trajeron al portátil en un archivo comprimido con el mismo SHA-256 en el servidor y en el portátil (`f6a3db72…6f01`), en `Resultados_servidor/2026-12-10_ajuste_20/`, fuera de Git.
- **Los dos procesos del LASSO:** El 7 de diciembre se vio que el LASSO iba mucho más lento que lo estimado en H47 (ver «Los tiempos»). Un LASSO aparte para las dos variables de 30 días, que debía lanzarse al terminar el Random Forest, no se lanzó: su lanzador no hacía nada si el oficial ya había empezado LR14 de `REING_7D_CDM`, y el 8 de diciembre, a las 19:48, ya era así. El 9 de diciembre, con el visto bueno de la persona a cargo, se lanzó otro solo para `REING_30D_CDM`, la última variable del oficial, con dos procesadores en total entre los dos. El oficial llegó a esa variable cuando el aparte ya había guardado LR01 a LR14 y volvió a entrenar las otras cinco, LR15 a LR19: en las dos salidas, esas cinco tienen las mismas pasadas y candidatas con peso en cada vuelta y la misma AUPRC, AUROC y pendiente, porque el cálculo es determinista. El aparte iba adelante, así que las tablas que quedaron de esas cinco son las del oficial, escritas después (la última, 45 minutos más tarde), y las pruebas las leyeron todas. El aparte ahorró las otras catorce combinaciones: 556 minutos, unas 9 horas.
- **Las elegidas:** Con la regla de D71 a D73 y las precisiones de D82:

  | Variable | XGBoost | Random Forest | LASSO |
  |---|---|---|---|
  | `REING_7D` | XGB20 | RF12 | LR12 (C = 0,00464) |
  | `REING_7D_CDM` | XGB20 | RF13 | LR12 (C = 0,00464) |
  | `REING_30D` | XGB21 | RF04 | LR11 (C = 0,00215) |
  | `REING_30D_CDM` | XGB21 | RF04 | LR11 (C = 0,00215) |

  XGB20 tiene 990 árboles, tasa 0,0188, profundidad 9, peso mínimo 4,14 y fracciones de casos y de columnas de 0,629 y 0,667; XGB21, 1.500 árboles, tasa 0,0288, profundidad 10, peso mínimo 2,32 y fracciones de 0,838 y 0,481. RF12 tiene hoja mínima 15, el doble de la raíz de las columnas por pregunta y la mitad de los casos por árbol; RF13, hoja 19, el triple de la raíz y todos los casos, y RF04, hoja 12, el triple de la raíz y todos los casos. Lo que dan, con las predicciones fuera de pliegue juntas, frente a la lista A de la 3.2, con los valores por defecto (H39, bitácora de la 3.2):

  | Variable | Modelo | AUPRC (error estándar) | AUROC | Pendiente | AUPRC en la 3.2 | Cambio de la AUPRC |
  |---|---|---|---|---|---|---|
  | `REING_7D` | XGBoost | 0,0748 (0,0002) | 0,738 | 1,04 | 0,0678 | +10,3 % |
  | `REING_7D` | Random Forest | 0,0714 (0,0004) | 0,729 | 1,02 | 0,0639 | +11,7 % |
  | `REING_7D` | LASSO | 0,0583 (0,0001) | 0,712 | 1,03 | 0,0582 | +0,2 % |
  | `REING_7D_CDM` | XGBoost | 0,0683 (0,0005) | 0,776 | 1,04 | 0,0596 | +14,6 % |
  | `REING_7D_CDM` | Random Forest | 0,0650 (0,0004) | 0,759 | 0,97 | 0,0571 | +13,8 % |
  | `REING_7D_CDM` | LASSO | 0,0485 (0,0008) | 0,739 | 1,04 | 0,0486 | −0,1 % |
  | `REING_30D` | XGBoost | 0,1910 (0,0004) | 0,766 | 1,02 | 0,1812 | +5,4 % |
  | `REING_30D` | Random Forest | 0,1846 (0,0003) | 0,760 | 1,03 | 0,1782 | +3,6 % |
  | `REING_30D` | LASSO | 0,1687 (0,0002) | 0,748 | 1,03 | 0,1687 | 0,0 % |
  | `REING_30D_CDM` | XGBoost | 0,1471 (0,0007) | 0,788 | 1,02 | 0,1359 | +8,2 % |
  | `REING_30D_CDM` | Random Forest | 0,1407 (0,0009) | 0,776 | 1,03 | 0,1333 | +5,6 % |
  | `REING_30D_CDM` | LASSO | 0,1217 (0,0006) | 0,757 | 1,04 | 0,1220 | −0,3 % |

  El cambio es sin parear y con los mismos pliegues con que se eligió. Los interceptos de calibración de las doce van de −0,005 a +0,018.
- **Cómo se eligió:** Entran las combinaciones cuya AUPRC no baja de la mejor menos un error estándar de la mejor (D82):

  | Modelo | Combinaciones que entran en `REING_7D`, `REING_7D_CDM`, `REING_30D` y `REING_30D_CDM` | Qué decidió |
  |---|---|---|
  | XGBoost | 1, 1, 1 y 1 | Solo entra la mejor, con errores estándar de 0,0002 a 0,0007: el desempate por la pendiente no actuó |
  | Random Forest | 2, 2, 1 y 2 | El desempate por la pendiente actuó en dos variables: en `REING_7D` se eligió RF12 y no RF13, la mejor (AUPRC 0,0717 y pendiente 0,97), y en `REING_30D_CDM`, RF04 y no RF13 (0,1409 y 1,06). En `REING_7D_CDM` la mejor, RF13, es también la de pendiente más cercana a 1 |
  | LASSO | 4, 8, 9 y 9 | El C más chico de las que entran: LR12 en las de 7 días y LR11 en las de 30. La mejor fue LR13 (C = 0,01), salvo en `REING_30D`, donde fue LR12 |

  Con los C más chicos de la grilla (hasta 0,00001 en las de 30 días, 0,0000215 en `REING_7D` y 0,0000464 en `REING_7D_CDM`), el LASSO no deja ninguna candidata con peso: predice la tasa de reingreso, su AUPRC es la prevalencia y su pendiente no tiene sentido (D82). Ninguna de esas entra.
- **XGBoost, una meseta ancha:** XGB21 quedó en el borde de los rangos de D73 en dos perillas: 1.500 árboles, el máximo, y profundidad 10, la máxima. Las ocho mejores combinaciones de cada variable muestran una meseta ancha, no un amontonamiento en el borde: la segunda queda de 0,5 % a 0,9 % bajo la mejor y la octava, de 1,1 % a 2,1 %; entre ellas hay de 388 a 1.500 árboles, profundidades de 5 a 10 y tasas de 0,0109 a 0,105 (el producto de la tasa y los árboles va de 8 a 108), con pendientes de 0,98 a 1,09. Arriba se repiten las mismas: XGB20, XGB42 y XGB06 en las de 7 días, y XGB21, XGB02, XGB04, XGB20 y XGB50 en las de 30. Lo que XGB21 le saca a la segunda en `REING_30D`, 0,5 %, es del tamaño del optimismo de elegir la mejor de 50 (D70). No hace falta ampliar los rangos de D73.
- **El LASSO, la misma AUPRC con menos columnas:** Las candidatas y las columnas con peso son el promedio de las cinco vueltas. LR19, con C = 1, es la regresión logística de la 3.2: la prueba obtuvo con ella sus mismas predicciones.

  | Variable | Elegida | AUPRC | AUPRC con C = 1 (LR19) | Candidatas con peso: elegida / C = 1 | Columnas con peso: elegida / C = 1 |
  |---|---|---|---|---|---|
  | `REING_7D` | LR12 | 0,0583 | 0,0582 | 117 / 143 | 354 / 557 |
  | `REING_7D_CDM` | LR12 | 0,0485 | 0,0486 | 77 / 86 | 246 / 497 |
  | `REING_30D` | LR11 | 0,1687 | 0,1687 | 351 / 452 | 582 / 869 |
  | `REING_30D_CDM` | LR11 | 0,1217 | 0,1220 | 185 / 223 | 350 / 638 |

  Con la regla de un error estándar (D71), el LASSO llega a la misma AUPRC que con C = 1 con entre 10 % y 22 % menos candidatas con peso y entre 33 % y 50 % menos columnas.
- **El Random Forest y los casos con probabilidad 0 (H45, bitácora de la 3.2):**

  | Variable | En la 3.2, con hoja 1: casos en 0 (reingresan) | Pendiente en la 3.2 | La elegida: casos en 0 (reingresan) | Pendiente |
  |---|---|---|---|---|
  | `REING_7D` | 251.693 (1.159) | 0,63 | RF12: 423 (0) | 1,02 |
  | `REING_7D_CDM` | 455.804 (1.221) | 0,63 | RF13: 48.451 (29) | 0,97 |
  | `REING_30D` | 56.622 (401) | 0,89 | RF04: 224 (3) | 1,03 |
  | `REING_30D_CDM` | 156.822 (532) | 0,87 | RF04: 19.778 (21) | 1,03 |

  Los casos con probabilidad 0 pasan de ser entre el 1,7 % y el 16,0 % de los casos a entre el 0,01 % y el 1,7 %, y la pendiente queda cerca de 1, como esperaba D72 al subir la hoja mínima.
- **Los tiempos, frente a H47:**

  | Modelo | Horas de ajuste (suma de las combinaciones) | Máximo estimado en H47 | Máximo de la prueba de tiempos de esta corrida |
  |---|---|---|---|
  | XGBoost | 8,3 | 6,3, según las perillas | 4,3 según las perillas y 14,1 con todas como la más cara |
  | Random Forest | 32,1 | 51,3, según las perillas | 50,1 según las perillas y 120,4 con todas como la más cara |
  | LASSO | 92,5 | 32,7 | 32,5 |

  Son horas de ajuste y predicción, una combinación tras otra; las de reloj fueron 40,8 en la sesión de XGBoost y el Random Forest y 83,4 en la del LASSO, que corrieron a la vez. El LASSO tardó casi tres veces su máximo: H47 lo calculó con C = 1, que se suponía el más caro, y con todos los casos no lo es. Los C de 0,01 a 0,1 (LR13 a LR16) tomaron 66,2 de las 92,5 horas, con más pasadas y pasadas más largas: en `REING_7D`, LR14 (C = 0,0215) necesitó 305 pasadas en las cinco vueltas, de 95 segundos en promedio, y tardó 8,1 horas, la combinación más cara del ajuste, mientras que con C = 1 fueron 98 pasadas de 40 segundos, 1,1 horas. En las cuatro variables, C = 1 tomó 2,2 horas. XGBoost pasó su máximo según las perillas, porque su tiempo no baja en proporción a las fracciones de casos y de columnas, como suponía esa cuenta, pero quedó bajo el de todas como la más cara; el Random Forest quedó dentro. La memoria llegó a 39,0 GB en el proceso de XGBoost y el Random Forest y a 17,8 GB en el del LASSO, de los 1.007 GB del servidor.
- **Lectura:** Ajustar sirvió en los dos modelos de árboles. Con los mismos pliegues, XGBoost sube la AUPRC de 5,4 % a 14,6 % sobre los valores por defecto de la 3.2 y el Random Forest, de 3,6 % a 13,8 %, mucho más que el optimismo de elegir con esos pliegues, que D70 estimó entre 0,1 % y 1,2 %. Las doce elegidas quedan calibradas, con pendientes de 0,97 a 1,04. En el Random Forest, la hoja mínima resolvió lo de H45, como esperaba D72. El LASSO no gana AUPRC, pero llega a la misma que con C = 1 con menos columnas: en el paso 3, más candidatas tendrán todos sus pesos en 0 y, con ello, una importancia exactamente 0 (D76). En XGBoost, la mejor combinación está arriba de una meseta ancha, así que los rangos de D73 alcanzan. El tiempo del LASSO de H47 quedó corto porque supuso que C = 1 era el más caro.
- **Consecuencia:** Las 12 elegidas quedan en `reglas/parametros.csv` de la 3.3, como `elegida_<variable>_<modelo>` con el código de su combinación: es la pausa de D80. El script 21 las lee, rehace sus valores con las combinaciones del script 20 y se niega si no son las marcadas en `20_ajuste.csv` (D83). Los siete reportes del 20 quedan en `reportes/`, idénticos por SHA-256 a la copia del servidor; antes del siguiente `git pull` en el servidor, sus copias de allá se mueven a `reportes_respaldo/3.3/`, como se hizo con los del 19. Sigue la etapa `listas` del 21, con su prueba (D80): su LASSO usa los C elegidos y entrena todas las vueltas a la vez (D83). Para estimar el script 23 se usan los tiempos de las elegidas, no los de C = 1. `procesadores` sigue en 50 (D82).
- **Evidencia:** los reportes `20_ajuste.md`, `20_ajuste.csv`, `20_registro.csv`, `20_combinaciones.csv`, `20_tiempos.csv`, `pruebas_ajuste_XGB_RF.md` y `pruebas_ajuste_LR.md`, copiados a `reportes/` idénticos por SHA-256 a la copia del servidor; las salidas de la cadena, de cada paso y de los dos LASSO, y los tres lanzadores, en `Resultados_servidor/2026-12-10_ajuste_20/`. Las cifras por combinación (horas, pasadas, candidatas con peso y casos con probabilidad 0) salen de `20_ajuste.csv` y `20_registro.csv`, y las de la 3.2, de `reportes/18_metricas.csv` de la 3.2, con programas de solo lectura en la carpeta temporal.
- **Visto bueno:** La persona a cargo de la tesis aprobó pasar estos resultados a la bitácora y escribir las elegidas en los parámetros el 10 de diciembre de 2026 («puedes seguir tu con esto»).
- **Corrige a:** H47, en las horas que estimó para el LASSO.
- **Completa a:** D82.

---

### D84 · 2026-12-12 · El script 22, las métricas y los veredictos de la 3.3, con precisiones de D64, D75, D79 y D80
- **Actividad:** 3.3 (pasos 2 y 4 de D69)
- **Qué hace:** `scripts/22_metricas.py` lee las predicciones fuera de pliegue de los scripts 20 y 21 (y, cuando exista, del 23) y calcula, con los mismos 1.000 remuestreos por paciente de la 3.2 (D63, bitácora de la 3.2), las métricas de cada tabla y los veredictos de los pasos 2 y 4: la A frente a la lista sin filtro (D64), la condición del profesor guía (D75) y cada subconjunto frente al modelo completo (D79). No entrena nada.

  | Parte | Cómo |
  |---|---|
  | Entradas | La combinación elegida de cada variable y modelo del script 20 (12 tablas: la A con hospital, el modelo completo), las 96 tablas de la etapa `listas` del 21, las de la etapa `subconjuntos` y las de la A sin hospital del 23, cuando existan. Si en las carpetas del 21 o del 23 hay una tabla que no corresponde, se detiene antes de calcular |
  | Métricas | Las funciones del script 18: la AUPRC como precisión promedio, el AUROC, el Brier, la prevalencia, el intercepto con el logit como offset y la pendiente, en general y por año del alta (D41, D43, D56 y D67), sin remuestreo y en cada uno de los 1.000. El intervalo va del percentil 2,5 al 97,5 |
  | Comparaciones | De a pares, remuestreo por remuestreo. La caída se divide siempre por el valor desde el que se cae (D67): la AUPRC, en proporción, y el AUROC, en puntos. Cada una lleva su intervalo, su veredicto, una lectura aparte y la caída en cada una de las cinco vueltas, sin intervalo |
  | Salidas | Una tabla de métricas por cada tabla de predicciones, con el mismo nombre, en `data/processed/metricas_3.3/<origen>/` (fuera de Git), con el valor sin remuestreo y los 1.000. En Git, `reportes/22_metricas.csv`, `22_comparaciones.csv` y `22_metricas.md` |
  | Si se corta, o si hay tablas nuevas | El mismo comando calcula solo lo que falta: una tabla de métricas sirve si salió de las mismas predicciones, de los mismos scripts 22 y 18 y de los mismos parámetros. Hasta 50 tablas a la vez, una por procesador |
  | Verificaciones | Seis: la información de cada tabla (la elegida, la lista o el subconjunto, la semilla, la versión y los procesadores, H47); los casos, cada uno con su pliegue; las áreas y el Brier frente a scikit-learn; que la calibración llegue a la solución en todos los remuestreos; que los remuestreos sean los de la 3.2, y que cada comparación junte los mismos casos. Una tabla que no pasa no se guarda, y el script lo dice. Es lo que haría con un LASSO sin ninguna variable: predice lo mismo para todos y su pendiente no existe. En las 108 tablas del paso 2 no pasa (el LASSO usa entre 25 y 3.170 candidatas, en promedio de las cinco vueltas) |
  | Parámetros | 2 nuevos en `reglas/parametros.csv` de la 3.3, que queda con 41: `carpeta_metricas_33` y `carpeta_predicciones_sin_hospital`. Los remuestreos, la confianza, la regla de los 0 y los márgenes son los de la 3.2 |

- **Precisiones de D64, D75, D79 y D80:** Puntos que esas decisiones no fijaban:

  | Punto | Cómo quedó | Por qué |
  |---|---|---|
  | Qué tablas del 20 se miden | Solo las 12 elegidas, no las 356 | Las otras ya cumplieron su papel, que era elegir |
  | Los mismos remuestreos | La huella de la lista de pacientes y la del primer remuestreo deben ser las de las tablas de métricas de la 3.2 | Así las cifras de la 3.3 se pueden comparar con las de la 3.2 |
  | Los nombres de los veredictos de D75 | «La A la supera», «La A no la supera» y «No se puede afirmar». Si una referencia fuera mejor que la A más allá del margen, «La A pierde frente a ella (D64)» | Es la regla de D64 al revés, dicha con palabras que no se confunden con «pierde» y «no pierde» |
  | El aporte del filtro | Se da por variable y modelo (demostrado, o reducir la dimensión), sin una regla que junte los 12 | D75 no fijó cómo juntarlos, y una regla escrita después de ver los resultados no valdría |
  | La lista sin códigos | Lleva su veredicto con la nota «solo informa» | D75: es un ancla; no la pidió el profesor guía |
  | La lectura | Aparte del veredicto, dice si el intervalo de la caída de la AUPRC queda entero sobre 0, entero bajo 0 o lo cruza, con el optimismo de D70 al lado | D75 pide informar la diferencia pareada. Una diferencia puede ser real y más chica que el margen |
  | La A ajustada frente a la A de la 3.2 | Se informa la mejora, de a pares y con los mismos remuestreos, sin veredicto | H48 la daba sin parear |
  | Los subconjuntos | Se llaman K10 (el estable de D78), K15, K20, K25, K30, NUCLEO y AMPLIADO | El script 24 tiene que escribir estos nombres |
  | La A sin hospital | El script 23 la dejará en `predicciones_3.3/sin_hospital/<variable>__<modelo>.parquet`, con la combinación elegida y `hospital` = SIN en su información. El 22 la compara con la A con hospital y pone al lado la caída de la 3.2 (H44) | D71 a D73: sin hospital, los mismos valores |
  | Los decimales del AUROC | Las caídas del AUROC van con 4 decimales | Con 3, una caída de 0,0203 no se distingue del margen de 0,02 |
  | Las palabras | «Remuestreos por paciente», la unidad en los encabezados («% relativo», «puntos») y «penalización L1» | Lo pidió el profesor guía en la revisión de la 3.2 |

- **La prueba:** `pruebas/verificar_22_metricas.py` revisa por otro camino lo que dejó el script, sin usar sus funciones. Deja `reportes/pruebas_metricas.md` y termina con código 0 solo si todo se cumple.

  | Parte | Qué revisa |
  |---|---|
  | 1. Versión y parámetros | Las tablas son la versión registrada; los parámetros coinciden con una segunda transcripción, y las elegidas son las que marcó el script 20 |
  | 2. Tablas | Hay una tabla de métricas por cada tabla de predicciones y ninguna de más; cada tabla de predicciones dice lo que debe decir, y cada tabla de métricas se hizo con esas predicciones y con los scripts de ahora |
  | 3. Remuestreos | La lista de pacientes y el primer remuestreo, rehechos con la receta de D63, son los de todas las tablas de la 3.3 y de la 3.2 |
  | 4. Sin remuestreo | Las áreas, el Brier y la prevalencia, con scikit-learn; los casos, los reingresos y los casos con 0, recontados; el intercepto y la pendiente, en general y por año, con scipy |
  | 5. Con remuestreo | El primer y el último remuestreo de cada tabla, rehechos desde cero; en una tabla de cada modelo, también la calibración de cada año |
  | 6. CSV de métricas | Cada valor e intervalo, recalculado |
  | 7. Comparaciones | Están todas las posibles, y sus valores, intervalos, veredictos, lecturas y caídas por vuelta son los recalculados con las reglas de D64, D75 y D79 escritas otra vez en la prueba |

  Son 19 comprobaciones. La prueba se puso a prueba con 16 errores puestos a propósito, en bioserver5 y con la muestra, y detectó todos; en cada uno falló la comprobación que debía fallar:

  | Error puesto | Comprobación que debía fallar |
  |---|---|
  | La caída dividida por la lista que cae, y no por el valor desde el que se cae | Los valores de las comparaciones |
  | El veredicto de D75, al revés | Los veredictos |
  | Un subconjunto comparado con el modelo completo de otro modelo | Los valores de las comparaciones |
  | Una elegida de los parámetros que no es la que marcó el script 20 | Las elegidas |
  | Los remuestreos de una tabla con otra semilla, sin anotarlo | El primer y el último remuestreo |
  | Los intervalos con los percentiles 5 y 95 | El CSV de métricas |
  | Una tabla de predicciones con un caso de menos | Los casos de cada tabla |
  | 2.000 probabilidades cambiadas después de calcular las métricas | Las huellas |
  | Una tabla de métricas de la 3.2 con otros remuestreos | Los remuestreos |
  | Falta una fila en `22_comparaciones.csv` | Las filas de las comparaciones |
  | El aporte del filtro de un modelo, cambiado | Los veredictos |
  | Las lecturas, al revés | Los veredictos y las lecturas |
  | El intercepto de 2021 de una tabla, cambiado en 0,01 | La calibración |
  | El margen del AUROC en 0,03 | Los parámetros |
  | Falta la tabla de métricas de una lista | Las tablas de métricas |
  | Una tabla de la A sin hospital que dice tenerlo | La información de cada tabla |

- **La prueba en bioserver5:** Como los scripts 20 y 21, el 22 se probó en el servidor con un kit armado en el portátil, en una carpeta aparte, `~/Tesis_Javiera/prueba_22`, que del clon del proyecto solo leyó los scripts 17 a 21, los parámetros de la 2.3, la 3.1 y la 3.2, el CSV de comparaciones de la 3.2 y las tres tablas con su registro de versión. Con la muestra del 2 % de los pacientes de D82 y la grilla reducida del script 20 armó la A de la 3.2, las 96 listas, siete subconjuntos inventados por variable y la A sin hospital, y corrió el 22 dos veces, su prueba y los errores puestos. Corrió el 12 de diciembre de 2026, de 19:05 a 19:49, y sus 17 pasos terminaron con código 0:

  | Qué | Resultado |
  |---|---|
  | La muestra y las elegidas | 50.182 pacientes, 66.993 casos y 1.181.647 pares caso–código, como en H47 y D83. El script 20 eligió LR03, RF01 y XGB01 en las cuatro variables, como en H47 y D83 |
  | El script 22 | Las 204 tablas de métricas (12 de la A, 96 de las listas, 84 de los subconjuntos y 12 sin hospital) y las 6 verificaciones del reporte, bien, en 2,4 minutos, con 50 a la vez: de 25,6 a 33,5 segundos por tabla |
  | La segunda corrida | 0 tablas por calcular, y los dos CSV idénticos a los de la primera |
  | La prueba | Las 19 comprobaciones, en 18 segundos |
  | Los errores puestos | Detectó los 16, en 6,4 minutos. La prueba sin cambios pasó antes y después |

  En la muestra, la A no pierde frente a la sin filtro en ninguna de las doce, y en las doce el aporte sale «reducir la dimensión», sin superar a ninguna de las seis referencias. En el LASSO la A queda incluso sobre la sin filtro, con entre 9,4 % y 15,2 % más de AUPRC, al revés que con todos los casos, donde la sin filtro tiene la AUPRC más alta en las doce (`reportes/21_resultados.csv`). Lo más probable es que 50.182 pacientes no alcancen para aprender miles de códigos, mientras que la lista A viene calculada con todos. Son cifras de una muestra del 2 % y de la grilla reducida: muestran que el programa hace lo que dice, no lo que va a salir.

  El aporte «demostrado» no salió en la muestra. Para no depender de una rama sin probar, las reglas del script se revisaron en el portátil con seis casos de números inventados: dan todos los veredictos, también ese, cuando la A supera a las seis referencias por la AUPRC o solo por el AUROC.
- **Lo que falta:** La corrida oficial del paso 2, con las 108 tablas de todos los casos y con su prueba. Por lo que tardó la muestra, cada tabla tomaría unos 24 minutos, con 50 a la vez; en la 3.2, el script 18 tardó de 22 a 62 minutos por etapa (H41, bitácora de la 3.2). Se estima de 1 a 3 horas.
- **Visto bueno:** La persona a cargo de la tesis aprobó los ocho puntos del diseño y pidió escribir el script el 12 de diciembre de 2026 («Sí, escríbelo»), y aprobó crearlo en el proyecto ese mismo día («sí»), después de la prueba en bioserver5.
- **Precisa a:** D64 (bitácora de la 3.2), en cómo se informa; D75, en los nombres de los veredictos y en el aporte del filtro; D79, en los nombres de los subconjuntos, y D80, en lo que leen y dejan los scripts 22 y 23.
- **Evidencia:** el borrador, con comprobaciones livianas en el portátil y datos inventados, y la prueba en bioserver5, cuyo resumen (`salidas/resumen.txt` en `~/Tesis_Javiera/prueba_22/`) pegó la persona a cargo el 12 de diciembre de 2026. El script, sus parámetros y su prueba se copiaron al proyecto idénticos por SHA-256 a los del kit (`66ae079a…e6ea`, `2b410b0c…a081` y `b2f08d25…dfc0`).
- **Estado:** Adoptada. Pendiente de validar con profesor guía.

---

### H49 · 2026-12-12 · El paso 2 con todos los casos: la lista A frente a la sin filtro y a las listas de referencia, con los modelos ajustados
- **Actividad:** 3.3 (paso 2 de D69 y segunda pausa de D80; responde a la decisión 1 y al punto 6 de la revisión del profesor guía del 28 de noviembre de 2026)
- **La corrida:** Los scripts 21, en su etapa `listas` (D83), y 22 (D84), cada uno con su prueba, corrieron en bioserver5, en el clon del proyecto, dentro de tmux y sin cambios sin confirmar:

  | Paso | Cuándo | Resultado |
  |---|---|---|
  | El script 21, etapa `listas`, con el commit `5fabb43` | Del 10 de diciembre a las 19:44 al 12 a las 06:00 | Bien, en 2.055,8 minutos (34,3 horas): las 96 combinaciones, con sus 480 vueltas, y las 12 verificaciones del reporte |
  | Su prueba | 12 de diciembre, de 06:00 a 06:46 | Las 18 comprobaciones, sin fallas, en 2.754 segundos |
  | El script 22, con el commit `7a39f48` | 12 de diciembre, de 20:20 a 21:51 | Bien, en 91,1 minutos: las 108 tablas de métricas (las 12 de la A y las 96 de las listas) y las 6 verificaciones del reporte |
  | Su prueba | 12 de diciembre, de 21:51 a 21:52 | Las 19 comprobaciones, sin fallas, en 54 segundos |

  El registro del 21 no tiene avisos, y las 160 vueltas del LASSO llegaron a la solución, con 18 a 38 pasadas. De las 34,3 horas, XGBoost tomó 4,8, el LASSO 3,4 (con hasta 40 ajustes a la vez) y el Random Forest 26,1. Las 216 comparaciones del 22 (108 pares, en AUPRC y en AUROC) se rehicieron en el portátil desde las tablas de los remuestreos, sin usar el script: los mismos valores, intervalos y veredictos.
- **La A frente a la lista sin filtro (D64):** Cuánto cae la A desde la sin filtro, con los mismos 1.000 remuestreos por paciente. Los márgenes del objetivo específico 3 son 10 % de AUPRC y 0,02 de AUROC:

  | Variable | Modelo | AUPRC de la A | AUPRC de la sin filtro | Caída de la AUPRC (% relativo) | Caída del AUROC (puntos) | Veredicto |
  |---|---|---|---|---|---|---|
  | `REING_7D` | XGBoost | 0,0748 | 0,0769 | 2,7 % (2,0 % a 3,4 %) | +0,0037 (+0,0031 a +0,0042) | No pierde |
  | `REING_7D` | Random Forest | 0,0714 | 0,0716 | 0,3 % (−0,5 % a 1,1 %) | +0,0064 (+0,0055 a +0,0072) | No pierde |
  | `REING_7D` | LASSO | 0,0583 | 0,0619 | 5,9 % (5,1 % a 6,6 %) | +0,0148 (+0,0139 a +0,0157) | No pierde |
  | `REING_7D_CDM` | XGBoost | 0,0683 | 0,0723 | 5,5 % (4,3 % a 6,8 %) | +0,0046 (+0,0037 a +0,0053) | No pierde |
  | `REING_7D_CDM` | Random Forest | 0,0650 | 0,0661 | 1,7 % (0,5 % a 2,7 %) | +0,0111 (+0,0099 a +0,0124) | No pierde |
  | `REING_7D_CDM` | LASSO | 0,0485 | 0,0537 | 9,7 % (8,4 % a 11,0 %) | +0,0203 (+0,0192 a +0,0214) | No se puede afirmar |
  | `REING_30D` | XGBoost | 0,1910 | 0,1931 | 1,1 % (0,8 % a 1,3 %) | +0,0023 (+0,0021 a +0,0026) | No pierde |
  | `REING_30D` | Random Forest | 0,1846 | 0,1856 | 0,6 % (0,3 % a 0,8 %) | +0,0032 (+0,0029 a +0,0035) | No pierde |
  | `REING_30D` | LASSO | 0,1687 | 0,1732 | 2,6 % (2,4 % a 2,8 %) | +0,0084 (+0,0081 a +0,0087) | No pierde |
  | `REING_30D_CDM` | XGBoost | 0,1471 | 0,1496 | 1,7 % (1,1 % a 2,2 %) | +0,0035 (+0,0030 a +0,0039) | No pierde |
  | `REING_30D_CDM` | Random Forest | 0,1407 | 0,1421 | 0,9 % (0,5 % a 1,4 %) | +0,0051 (+0,0046 a +0,0057) | No pierde |
  | `REING_30D_CDM` | LASSO | 0,1217 | 0,1276 | 4,6 % (4,2 % a 5,0 %) | +0,0141 (+0,0136 a +0,0146) | No pierde |

  Son once «no pierde» y un «no se puede afirmar»; ningún «pierde».
- **El LASSO de la variable a 7 días con la misma CDM:** Es el único caso dudoso. Las dos caídas están pegadas a su margen: 9,7 % de AUPRC y 0,0203 de AUROC. De los 1.000 remuestreos, en 764 la A pasa al menos un margen (334 el de la AUPRC, 703 el del AUROC y 273 los dos), y en 236, ninguno. La regla de D64 pide que pase entero el intervalo de alguna de las dos caídas, y no pasa; pero el resultado está más cerca de «pierde» que de «no pierde», y así hay que informarlo. Además, los valores de los modelos se eligieron con la A, lo que la favorece un poco (D74).

  | Qué | Con la A | Con la sin filtro |
  |---|---|---|
  | Códigos en la lista | 53 a 59, según la vuelta | 6.975 |
  | Candidatas con peso en el LASSO, promedio de las vueltas | 77 | 1.673 |
  | AUPRC ajustada | 0,0485 | 0,0537 |
  | AUPRC en la 3.2, con C = 1 (H40, bitácora de la 3.2) | 0,0486 | Cerca de 0,049 (la A caía 0,7 %) |

  El ajuste del C mejoró a la sin filtro y dejó igual a la A (H48). Lo más probable es que, con C = 1, los miles de códigos raros metieran ruido, y que la penalización más fuerte deje los útiles, que juntos suman información que los códigos de la A no tienen. Los árboles caen menos en esa variable (5,5 % XGBoost y 1,7 % el Random Forest), seguramente porque recuperan parte de esa información combinando otras variables. El LASSO es también el modelo que menos predice ahí: XGBoost con la A llega a 0,0683.
- **La condición del profesor guía (D75):** Cuánto cae la AUPRC de cada lista de referencia desde la A. Las de las cinco listas al azar van de la menor a la mayor; la lista sin códigos solo informa:

  | Variable | Modelo | Las más frecuentes (% relativo) | Las cinco al azar (% relativo) | Sin códigos (% relativo) | Veredicto de las seis |
  |---|---|---|---|---|---|
  | `REING_7D` | XGBoost | 1,7 % (1,0 % a 2,5 %) | 3,2 a 4,4 % | 4,4 % (3,7 % a 5,2 %) | La A no las supera |
  | `REING_7D` | Random Forest | 2,8 % (2,1 % a 3,4 %) | 3,3 a 4,4 % | 4,4 % (3,7 % a 5,0 %) | La A no las supera |
  | `REING_7D` | LASSO | 2,8 % (2,2 % a 3,4 %) | 4,0 a 5,0 % | 5,1 % (4,5 % a 5,7 %) | La A no las supera |
  | `REING_7D_CDM` | XGBoost | 3,6 % (2,3 % a 4,8 %) | 5,5 a 6,3 % | 6,0 % (4,9 % a 7,3 %) | La A no las supera |
  | `REING_7D_CDM` | Random Forest | 3,9 % (2,6 % a 5,1 %) | 5,7 a 6,7 % | 6,9 % (5,6 % a 8,0 %) | La A no las supera |
  | `REING_7D_CDM` | LASSO | 9,6 % (8,2 % a 10,9 %) | 9,9 a 11,1 % | 11,1 % (9,8 % a 12,5 %) | No se puede afirmar |
  | `REING_30D` | XGBoost | 0,4 % (0,1 % a 0,6 %) | 2,8 a 3,2 % | 3,5 % (3,2 % a 3,9 %) | La A no las supera |
  | `REING_30D` | Random Forest | 0,6 % (0,4 % a 0,8 %) | 2,7 a 3,1 % | 3,5 % (3,3 % a 3,8 %) | La A no las supera |
  | `REING_30D` | LASSO | 1,3 % (1,0 % a 1,5 %) | 4,2 a 5,0 % | 5,6 % (5,3 % a 6,0 %) | La A no las supera |
  | `REING_30D_CDM` | XGBoost | 2,4 % (1,8 % a 3,1 %) | 5,1 a 5,5 % | 5,8 % (5,2 % a 6,5 %) | La A no las supera |
  | `REING_30D_CDM` | Random Forest | 2,9 % (2,5 % a 3,4 %) | 5,0 a 5,7 % | 5,9 % (5,4 % a 6,4 %) | La A no las supera |
  | `REING_30D_CDM` | LASSO | 5,4 % (4,8 % a 6,0 %) | 8,6 a 9,0 % | 9,3 % (8,7 % a 10,0 %) | La A no las supera |

  La A no supera a ninguna por más que el margen, así que el aporte del filtro es «reducir la dimensión» en las doce. Pero sí queda por encima de todas: en las 72 comparaciones, el intervalo de la caída de la AUPRC está entero sobre cero, y la A gana en las cinco vueltas de cada una (360 de 360), que es lo que pidió mirar el profesor guía («en cada variable y pliegue»). Solo en una la ventaja es del tamaño del optimismo de haber elegido los valores con la A (D70): XGBoost en `REING_30D` frente a las más frecuentes, 0,4 % (0,1 % a 0,6 %), con un optimismo de hasta 0,2 %. En AUROC la A es mejor en 68 de las 72; con XGBoost, las más frecuentes quedan 0,0005 por encima en `REING_7D` y en `REING_30D`, y en `REING_7D_CDM` no se distinguen en los dos modelos de árboles.
- **Dónde está la ventaja de la A:** Frente a las más frecuentes, es mayor donde las dos listas se parecen menos (H46), en los tres modelos:

  | Variable | Códigos que comparten la A y las más frecuentes | Caída de la AUPRC de las más frecuentes desde la A (% relativo) |
  |---|---|---|
  | `REING_30D` | 242 a 244 de unos 423 (57 %) | 0,4 a 1,3 % |
  | `REING_7D` | 50 a 52 de unos 113 (45 %) | 1,7 a 2,8 % |
  | `REING_30D_CDM` | 61 a 63 de unos 193 (32 %) | 2,4 a 5,4 % |
  | `REING_7D_CDM` | 7 a 9 de unos 56 (14 %) | 3,6 a 9,6 % |

  Los códigos suman poco sobre las 30 variables: sin ninguno, la AUPRC cae de 3,5 % a 11,1 % desde la A. Las listas al azar casi no agregan nada: quitarles todos los códigos baja la AUPRC a lo más 1,5 %; a la de las más frecuentes, de 1,7 % a 4,4 %.
- **La calibración con cada lista:** Con las más frecuentes, las al azar y la sin códigos, la pendiente queda entre 0,95 y 1,04, como con la A (0,97 a 1,04). Con la sin filtro, los árboles dan probabilidades más tímidas (una pendiente sobre 1, D72): de 1,05 a 1,09 en XGBoost y de 1,12 a 1,20 en el Random Forest; lo más probable es que se deba a que sus valores se eligieron con la A (D74). El LASSO queda entre 1,00 y 1,06.
- **La A ajustada frente a la A de la 3.2:** La mejora de la AUPRC (% relativo), ahora de a pares y con su intervalo; H48 la daba sin parear:

  | Variable | XGBoost | Random Forest | LASSO |
  |---|---|---|---|
  | `REING_7D` | 10,3 % (9,2 % a 11,4 %) | 11,7 % (10,5 % a 13,0 %) | 0,2 % (0,0 % a 0,5 %) |
  | `REING_7D_CDM` | 14,6 % (12,6 % a 16,7 %) | 13,8 % (11,8 % a 15,8 %) | −0,1 % (−0,7 % a 0,5 %) |
  | `REING_30D` | 5,4 % (5,0 % a 5,8 %) | 3,6 % (3,2 % a 4,0 %) | 0,0 % (−0,1 % a 0,1 %) |
  | `REING_30D_CDM` | 8,2 % (7,5 % a 9,0 %) | 5,6 % (5,0 % a 6,2 %) | −0,3 % (−0,5 % a −0,1 %) |

  En AUROC, XGBoost sube de 0,0084 a 0,0105 puntos, el Random Forest de 0,0096 a 0,0272, y el LASSO baja de 0,0002 a 0,0011. El optimismo de elegir con los mismos pliegues es de 1,2 % a lo más (D70): no explica lo que ganan los árboles. El LASSO queda prácticamente igual; en `REING_30D_CDM` pierde 0,3 %, que es el costo de la regla de un error estándar: prefiere una penalización más fuerte que la de la mejor AUPRC (D71).
- **La calibración por año del alta (D56):** La pendiente de cada año, en la 3.2 (H42, bitácora de la 3.2) y con los modelos ajustados:

  | Modelo | 7 días, en la 3.2 | 7 días, ajustados | 30 días, en la 3.2 | 30 días, ajustados |
  |---|---|---|---|---|
  | XGBoost | 0,94 a 0,99 | 1,01 a 1,07 | 0,98 a 1,04 | 1,00 a 1,03 |
  | Random Forest | 0,59 a 0,66 | 0,93 a 1,07 | 0,85 a 0,91 | 1,01 a 1,06 |
  | LASSO | 0,94 a 1,03 | 0,99 a 1,10 | 0,96 a 1,05 | 0,99 a 1,12 |

  El ajuste corrigió las predicciones demasiado extremas del Random Forest en los seis años. El intercepto va de −0,08 a +0,06, con el patrón de H42: los tres modelos se quedan cortos en 2019, se pasan en 2021 y casi siempre en 2022, y en 2024 quedan levemente cortos. La mayor distancia entre la tasa predicha y la observada es de 0,28 puntos (Random Forest, `REING_30D`, 2019: 5,42 % frente a 5,70 %). La 4.1 lo mira con la validación temporal y el ajuste del intercepto que pidió el profesor guía.
- **Lectura:** El filtro baja de unos 7.000 códigos a entre 57 y 424 con una caída menor que el margen en once de doce; en la otra, no se puede descartar que deje fuera información útil para el LASSO. Esa reducción tiene un costo real, que con los valores por defecto casi no se veía (H40): la caída está entera sobre cero en once de los doce intervalos de la AUPRC y en los doce del AUROC, y en el LASSO llega de 2,6 % a 9,7 %. Y el filtro elige mejor que una regla simple en todas las comparaciones, pero por menos que el margen: el profesor guía ya había advertido que, con uno de 10 %, ninguna comparación puede separar listas tan parecidas. Por la regla fijada antes de ver los resultados (D75), su aporte se presenta como reducir la dimensión, que para el profesor guía «también es un resultado».
- **Una precisión del reporte:** La frase automática de la sección 2 de `22_metricas.md`, «La A no pierde en ninguna», quiere decir que ningún veredicto es «pierde»: uno de los doce es «no se puede afirmar», como dice su tabla. Se corrige en el script 22 la próxima vez que corra, después del 23, porque cambiar el script obliga a recalcular las 108 tablas (una hora y media de servidor).
- **Consecuencia:** Se cierra la elección de la lista, el paso 2 de D69: queda la A, y `lista_elegida` sigue igual en los parámetros. Como ningún veredicto es «pierde», no hay que llevar nada al profesor guía antes del paso 3 (D64 y D80). El informe de avance 7 debe decir el caso del LASSO tal cual, con sus 764 de 1.000 remuestreos, y presentar el aporte del filtro como reducción de la dimensión, con la ventaja chica pero constante sobre las listas de referencia. Sigue el paso 3, la extracción del subconjunto, con los scripts 23 y 24. Los cuatro reportes del 22 quedan en `reportes/`; antes del siguiente `git pull` en el servidor, sus copias de allá se mueven a `reportes_respaldo/3.3/`.
- **Evidencia:** los reportes `21_entrenamiento.md`, `21_registro.csv`, `21_resultados.csv`, `pruebas_entrenamiento_listas.md`, `22_metricas.md`, `22_metricas.csv`, `22_comparaciones.csv` y `pruebas_metricas.md`, copiados a `reportes/` idénticos por SHA-256 a los de las copias del servidor (`Resultados_servidor/2026-12-12_listas_21/` y `Resultados_servidor/2026-12-12_metricas_22/`, fuera de Git); las 108 tablas con los 1.000 remuestreos, en la segunda. El conteo de remuestreos del LASSO, las vueltas y el recálculo salen de esas tablas, con programas de solo lectura en la carpeta temporal.
- **Visto bueno:** La persona a cargo de la tesis aprobó pasar estos resultados a la bitácora el 13 de diciembre de 2026 («Sí, pásala»).
- **Completa a:** D64 (bitácora de la 3.2), D75, D83 y D84.
- **Precisa a:** H48, en cuánto mejoró la A con el ajuste.

---

### D85 · 2026-12-13 · El script 23, la importancia por permutación, con precisiones de D76, D77 y D80
- **Actividad:** 3.3 (paso 3 de D69)
- **Qué hace:** `scripts/23_importancia.py` mide en qué se apoya cada modelo elegido, con el hospital y sin él. En cada vuelta entrena la combinación elegida, desordena una candidata entre los casos del pliegue de validación, predice de nuevo y mira cuánto cae la AUPRC. No elige nada: la votación la hará el script 24 (D78).

  | Parte | Cómo |
  |---|---|
  | Entradas | La combinación elegida de cada variable y modelo (H48), la lista A de cada vuelta, las candidatas y los grupos del script 19 (H46) y las predicciones de las elegidas que guardó el script 20, para comprobar. Nunca el conjunto de prueba |
  | Modelos | 24 combinaciones: cuatro variables, tres modelos, con y sin hospital. Son 120 entrenamientos, porque los modelos no se guardan (D63). Sin hospital se quitan sus 72 columnas y nada más cambia: cada columna se prepara sola (D60) |
  | Qué se desordena | Cada candidata, con todas sus columnas juntas; cada grupo de casi iguales, entero, y todos los códigos a la vez. Son 1.856 por modelo, contando las cuatro variables y las dos versiones: 1.848 candidatas y grupos, y ocho veces los códigos juntos |
  | La caída | Cinco repeticiones en cada una de las cinco vueltas: 25 caídas. La de la AUPRC va como proporción de la del pliegue sin desordenar (D67), y la del AUROC, en puntos. La importancia es el promedio de las 25 (D76) |
  | Salidas | Una tabla `<variable>__<modelo>__<CON o SIN>.parquet` con cada caída, en `data/processed/importancias_3.3/`, y las predicciones sin hospital, en `data/processed/predicciones_3.3/sin_hospital/`, como las pide el script 22 (D84). En Git, `reportes/23_importancias.csv`, `23_registro.csv` y `23_importancia.md` |
  | Orden y cortes | Primero XGBoost, después el LASSO, con sus ajustes en procesos aparte como en D83, y al final el Random Forest. Si se corta, el mismo comando sigue con lo que falta, por variable, modelo y versión |
  | Verificaciones | 19. Si alguna falla, se detiene y no guarda esa tabla. La más importante: con hospital, cada modelo entrenado otra vez debe dar las predicciones que guardó el script 20 |
  | Parámetros | 2 nuevos en `reglas/parametros.csv` de la 3.3, que queda con 43: `repeticiones_permutacion` (5) y `carpeta_importancias` |

- **Precisiones de D76, D77 y D80:** Puntos que esas decisiones no fijaban:

  | Punto | Cómo quedó | Por qué |
  |---|---|---|
  | El número de cada candidata en la semilla | D76 fijó la semilla [2026, vuelta, variable, repetición]. El tercer número es el orden de la candidata en la tabla del script 19 con hospital: EDAD es el 1, HOSPITAL el 30 y los códigos van desde el 31. La repetición va de 1 a 5 | El desorden es el mismo en los tres modelos y con y sin hospital, así que una diferencia entre ellos no se debe al azar del desorden |
  | El número de los grupos | 1000 más el menor número de sus miembros. Todos los miembros se mueven con el mismo desorden | D77: se desordenan juntos, como si fueran una sola variable |
  | El atajo | Al desordenar una candidata, solo se vuelve a predecir a los casos que cambian. En cada vuelta se comprueba, con tres desórdenes, que da lo mismo que predecir a todos | Desordenar O14.0 en la vuelta 1 de `REING_7D_CDM` cambia 846 de 571.258 casos: a los demás el modelo les daría lo mismo |
  | Un código que no está en la lista de la vuelta | Cae 0 en esa vuelta y no se predice nada. Pasa 106 veces en las cuatro variables. En un grupo se desordenan los miembros que estén | D80: el modelo de esa vuelta no tiene el código |
  | Todos los códigos juntos | Se miden también, con el número 2000. Solo informa: no entra a la votación | Muchos códigos se parecen entre sí y cada uno por separado puede pesar casi 0; juntos dicen cuánto aportan al modelo ya entrenado |
  | Qué acompaña a la importancia | Su error estándar entre vueltas, cuánto varía entre repeticiones, en cuántas vueltas es positiva y el puesto. Un grupo lleva el puesto que tendría si compitiera entero | Dice cuánto creerle a cada número. No cambia la regla de D78 |
  | Las caídas del LASSO | Una candidata con todos sus pesos en 0 cae 0 exacto | Así entran a la votación los «coeficientes no nulos» de la propuesta (D76) |
  | Las predicciones sin hospital | Se guardan con el formato que pide el script 22 | Con ellas el 22 repite H44 (bitácora de la 3.2) con los valores ajustados |

- **Limitación que se declara:** Al desordenar una variable quedan pacientes que no existen (por ejemplo, 80 años con un código de parto), y el modelo tiene que responder sobre casos que nunca vio. Cuando las variables dependen entre sí, eso puede inflar o esconder la importancia de algunas (Hooker, Mentch y Zhou, 2021, *Statistics and Computing* 31:82, doi 10.1007/s11222-021-10057-z). Aquí la atenúan los grupos de D77, que mueven juntas a las casi iguales, y el paso 4 (D79), que vuelve a entrenar solo con el subconjunto. La importancia dice cuánto usa el modelo una variable, no que cause el reingreso.
- **La prueba:** `pruebas/verificar_23_importancia.py` revisa por otro camino lo que dejó el script, sin usar sus funciones. Deja `reportes/pruebas_importancia.md` y termina con código 0 solo si todo se cumple.

  | Parte | Qué revisa |
  |---|---|
  | 1. Versión, parámetros y elegidas | Las tablas son la versión registrada, los parámetros coinciden con una segunda transcripción y las elegidas son las que marcó el script 20 |
  | 2. Tablas | Están las 24 de importancias y las 12 de predicciones sin hospital, y ninguna más, y cada una dice lo que debe decir |
  | 3. Qué se desordenó | Las candidatas, los grupos y sus números, armados otra vez desde las tablas de los scripts 14 y 19; las 25 caídas de cada una, y 0 donde el código no está en la lista de la vuelta |
  | 4. El mismo desorden | Al desordenar una candidata cambian los mismos casos en los tres modelos y con y sin hospital |
  | 5. Predicciones sin hospital | Los casos de cada tabla, cada uno con su pliegue |
  | 6. Medidas | La AUPRC y el AUROC de cada vuelta, con scikit-learn, y cada columna de los dos CSV, recalculada desde las tablas |
  | 7. Repetición | La vuelta 1 de `REING_7D_CDM`, con los tres modelos, con y sin hospital: se entrena otra vez con las respuestas de validación desordenadas y debe dar las probabilidades guardadas. Con esos modelos se calculan otra vez las caídas de una numérica, una categoría, dos códigos, los grupos y todos los códigos juntos, moviendo los valores en toda la matriz y prediciendo a todos |

  Son 27 comprobaciones. La prueba se puso a prueba con 22 errores puestos a propósito, en bioserver5 y con la muestra, y detectó todos; en cada uno falló la comprobación que debía fallar:

  | Error puesto | Comprobación que debía fallar |
  |---|---|
  | Una caída cambiada en una tabla, sin rehacer el CSV | Los promedios y los errores estándar |
  | La caída dividida por la AUPRC ya desordenada, y no por la del pliegue sin desordenar | Las caídas, calculadas otra vez |
  | Una elegida de los parámetros que no es la que marcó el script 20 | Las elegidas |
  | Cuatro repeticiones en los parámetros | Los parámetros |
  | Falta una tabla de importancias | Las tablas |
  | Una tabla de más | Las tablas |
  | Una predicción sin hospital con un caso de menos | Los casos de cada tabla |
  | Una tabla sin hospital que dice tenerlo | La información de cada tabla |
  | Una tabla hecha con 8 procesadores (H47) | La información de cada tabla |
  | Un código con caída en una vuelta cuya lista no lo trae | Qué se desordenó |
  | En el LASSO, una candidata sin peso con una caída mínima | Las candidatas sin peso |
  | La AUPRC sin desordenar de una vuelta, cambiada en 0,1 % | Las medidas de cada vuelta |
  | Cinco desórdenes de más en el registro | El registro |
  | El error estándar con n y no con n − 1 | Los promedios y los errores estándar |
  | Los puestos, contando también los grupos | Los puestos |
  | A los grupos les falta un miembro al desordenar | Las caídas, calculadas otra vez |
  | La semilla con la repetición y el número al revés | El mismo desorden |
  | De una categoría se desordena solo su primera columna | Las caídas, calculadas otra vez |
  | Cada miembro de un grupo, con un desorden distinto | Las caídas, calculadas otra vez |
  | Vuelve a predecir solo a la mitad de los casos que cambian | Las caídas, calculadas otra vez |
  | Sin hospital, el modelo se entrena también con su pliegue de validación | Las probabilidades, entrenando otra vez |
  | «Sin hospital» que en realidad lo tiene | Las probabilidades, entrenando otra vez |

- **La prueba en bioserver5:** Como los scripts 20 a 22, el 23 se probó en el servidor con un kit armado en el portátil, en una carpeta aparte, `~/Tesis_Javiera/prueba_23`, que del clon del proyecto solo leyó scripts, parámetros, unos CSV, las tres tablas con su registro de versión, las candidatas del script 19 y las predicciones de las doce elegidas. Corrió el 13 de diciembre de 2026, de 12:56 a 14:26, y sus 17 pasos terminaron con código 0. Con la muestra del 2 % de los pacientes de D82 y la grilla reducida del script 20:

  | Qué | Resultado |
  |---|---|
  | La muestra y las elegidas | 50.182 pacientes, 66.993 casos y 1.181.647 pares caso–código, y LR03, RF01 y XGB01 en las cuatro variables, como en H47, D83 y D84 |
  | El script 23 | Las 24 combinaciones, en 120 vueltas, y las 19 verificaciones del reporte, bien, en 7,3 minutos. Con hospital, la mayor diferencia frente a las predicciones que guardó el script 20 es de 1,4 × 10⁻¹⁶ |
  | La segunda corrida | No midió nada: las 12 variables y modelos ya estaban guardados, y los dos CSV quedaron idénticos |
  | La prueba | Las 27 comprobaciones, en 11 segundos |
  | Los errores puestos | Detectó los 22, en 7,5 minutos. La prueba sin cambios pasó antes y después |
  | El script 22 corregido | Midió las 120 tablas, también las 12 sin hospital que dejó el 23, con sus 6 verificaciones y las 19 comprobaciones de su prueba, bien |

  Con la muestra se hicieron 135.870 desórdenes, 150 menos que los 136.020 que tocan con los grupos de todos los casos (H46). Es un grupo menos, en neto: con tan pocos pacientes, N18.5 con 39.95 no llega al umbral de 0,7 en tres variables (0,69), y T85.0 con Y75.3, que tienen 44 y 33 casos, lo pasa en dos.

  Con todos los casos se midió la vuelta 1 de `REING_30D`, la variable con más candidatas, con hospital y los tres modelos elegidos. En cada uno se hicieron 2.295 desórdenes que, con el atajo, equivalen a predecir 185 veces el pliegue completo:

  | Modelo | Entrenar | Desordenar y medir | Diferencia frente al script 20 | Corrida oficial, estimado grueso |
  |---|---|---|---|---|
  | XGBoost (XGB21) | 0,9 minutos | 2,6 minutos | 0 | 0,6 horas de entrenar y 2,0 de desordenar |
  | LASSO (LR11) | 15,2 minutos | 0,8 minutos | 0 | 0,9 y 0,6 horas |
  | Random Forest (RF04) | 19,4 minutos | 2,6 minutos | 3,3 × 10⁻¹⁶ | 7,5 y 2,0 horas |

  Las verificaciones de esa vuelta se cumplieron, las tres AUPRC son las del script 20 (0,1912, 0,1681 y 0,1852) y la memoria llegó a 25,1 GB. No se miraron las importancias: una sola vuelta no alcanza para leerlas, y la corrida oficial las da todas.
- **El script 22:** Se corrigieron dos frases de su reporte. «La A no pierde en ninguna» y «El subconjunto estable no pierde en ninguna variable y modelo» salían aunque hubiera un «no se puede afirmar», como en la corrida del paso 2 (H49). Ahora dicen que ningún veredicto es «Pierde». Los cálculos y los veredictos no cambian, pero el 22 vuelve a calcular sus tablas porque cambió su huella.
- **Lo que falta:** La corrida oficial, con todos los casos: el 23 y su prueba, y después el 22 con la A sin hospital y la suya. Con las velocidades medidas, el 23 tomaría unas 14 horas, y la cadena completa, alrededor de 17.
- **Visto bueno:** La persona a cargo de la tesis aprobó los ocho puntos del diseño y pidió escribir el script el 13 de diciembre de 2026 («Sí, escríbelo»), y aprobó crearlo en el proyecto ese mismo día («Sí, crea el script 23 en el proyecto, con la decisión D85»), después de la prueba en bioserver5.
- **Precisa a:** D76, en la semilla, el atajo y lo que acompaña a la importancia; D77, en cómo se desordenan los grupos; D80, en lo que lee y deja el script 23, y D84, en dos frases del reporte del script 22.
- **Evidencia:** el borrador, con comprobaciones livianas en el portátil y datos inventados, y la prueba en bioserver5, cuyo resumen (`salidas/resumen.txt` en `~/Tesis_Javiera/prueba_23/`) pegó la persona a cargo el 13 de diciembre de 2026. El script, sus parámetros, su prueba y el 22 corregido se copiaron al proyecto idénticos por SHA-256 a los del kit (`df063083…554d`, `bccde799…c6c4`, `607ad8f6…328d` y `924e2b37…4c33`).
- **Estado:** Adoptada. Pendiente de validar con profesor guía.

---

### H50 · 2026-12-16 · La primera corrida del script 23: su prueba falló por empates del Random Forest, y el 23 ahora suma los árboles en un orden fijo
- **Actividad:** 3.3 (paso 3 de D69)
- **La corrida:** La corrida oficial del script 23 (D85) se lanzó en el clon del proyecto en bioserver5 el 13 de diciembre de 2026 a las 17:51, con el commit `9bcf0fa`, en una cadena que corre el 23, su prueba, el script 22 y la prueba del 22:

  | Paso | Resultado |
  |---|---|
  | El script 23 | Terminó el 14 de diciembre a las 04:25, con código 0, en 632,9 minutos: las 24 combinaciones guardadas, en 120 vueltas, y sus 19 verificaciones, bien |
  | Su prueba | Terminó a las 04:51 con código 1, en 1.544 segundos: se cumplieron 25 de sus 27 comprobaciones. Como falló, la cadena se detuvo, y el 22 y su prueba no corrieron |
  | La copia | Los cuatro reportes, las 24 tablas de importancias y las salidas, en un archivo comprimido con el mismo SHA-256 en el servidor y en el portátil (`76d04537…c7f5`), en `Resultados_servidor/2026-12-14_importancia_23/`, fuera de Git |

- **Lo que falló:** La parte 7 de la prueba (D85) entrena otra vez la vuelta 1 de `REING_7D_CDM` y calcula de nuevo algunas caídas, prediciendo a todos los casos en una sola llamada al modelo. En el Random Forest, las del grupo de la historia (HOSP_PREVIAS, HOSP_PREVIAS_NO_PLANIF y DIAS_ULTIMA_HOSP) no calzaron con las guardadas dentro del límite, que era 10⁻⁶:

  | Modelo | Repetición 1 | Repetición 5 |
  |---|---|---|
  | Random Forest, con hospital | 5,4 × 10⁻⁵ | 4,7 × 10⁻⁵ |
  | Random Forest, sin hospital | 7,8 × 10⁻⁵ | 4,7 × 10⁻⁵ |

  Con hospital, la caída guardada de la repetición 1 era 0,264223 (la AUPRC caía 26,4 %), y la de la prueba, 0,264169. Los casos que cambian, 221.306 y 221.292, eran los mismos en las dos. En la misma comprobación, XGBoost y el LASSO calzaron a 6,1 × 10⁻¹⁶ o menos, y el Random Forest entrenado otra vez dio las probabilidades guardadas, a 1,4 × 10⁻¹⁶. Las otras 25 comprobaciones se cumplieron, entre ellas la de la AUPRC y el AUROC de cada vuelta.
- **La causa:** El atajo de D85 vuelve a predecir solo a los casos que cambian al desordenar, y a los demás les deja la predicción del pliegue sin desordenar: la AUPRC de cada desorden junta dos llamadas al modelo. El Random Forest de scikit-learn suma los votos de sus 100 árboles en el orden en que terminan, que cambia de una llamada a otra (H37, bitácora de la 3.2), y sumar en otro orden cambia el último decimal, unos 10⁻¹⁶. Dos casos con las mismas variables, uno de cada llamada, pueden quedar separados en ese decimal, y el empate se rompe. Al desordenar la historia pasa a menudo: el 78 % de los casos del pliegue no tiene hospitalizaciones previas, y muchos de los que sí reciben «ninguna» y quedan iguales a otros que no cambiaron. Si el empate roto junta casos con y sin reingreso y está alto en el orden, mueve la AUPRC: con los 7.210 reingresos del pliegue, separar tres casos empatados en el puesto 160 puede moverla unos 5 × 10⁻⁵, del tamaño de lo que falló. La prueba predice a todos en una llamada y no rompe empates. La verificación del atajo en el script 23 compara probabilidades, que calzan a 10⁻¹⁶, y no el orden: por eso no lo vio.
- **Cómo se comprobó:**

  | Cuándo y dónde | Qué se hizo | Resultado |
  |---|---|---|
  | 14 de diciembre, en el servidor, solo lectura | Se revisó lo que falló y las áreas de cada vuelta | La AUPRC y el AUROC de cada vuelta calzan a 2,3 × 10⁻¹⁰: fallan solo las dos caídas de la historia |
  | 14 de diciembre, en el portátil, con filas reales y un bosque chico | Se sumaron los árboles en un orden al azar, como pasa con 50 procesadores | Juntar dos llamadas movió la caída de la historia hasta 6,2 × 10⁻⁶, y la de la gravedad, nada; con el mismo orden en las dos llamadas, nada. Con 5 procesadores el orden casi no cambia, y no se veía |
  | 16 de diciembre, en el servidor, con el bosque real (RF13, vuelta 1 de `REING_7D_CDM`, con hospital; 848 segundos) | Se midieron otra vez las 460 caídas de la vuelta con el script 23 como estaba, y también con las probabilidades redondeadas a 12 decimales | Frente a lo guardado, hasta 3,7 × 10⁻⁵ en las variables, 3,7 × 10⁻⁶ en los grupos y 1,1 × 10⁻⁶ en los códigos: 12 de las 460 caídas se movieron más de 10⁻⁶. Con el redondeo, dos mediciones dieron lo mismo, y lo mismo que el cálculo de la prueba, también redondeado. En el orden, 17 grupos de casos empatados mezclan casos que cambian y que no, con y sin reingreso (739 casos); el más alto está en el puesto 160 de 571.258, con 3 casos, de los que 2 reingresan |

- **Cuánto pesaba en la votación:** Con la copia de la primera corrida y las funciones del borrador del script 24 (D78), que todavía no está en el proyecto, se buscaron en las 8 tablas del Random Forest (cuatro variables, con y sin hospital) las candidatas vecinas en un corte de la votación (la 10.ª y la 11.ª, la 15.ª y la 16.ª, y así hasta la 30.ª y la 31.ª), los grupos frente a un corte y los pares de miembros de un grupo, a menos de 1,2 × 10⁻⁴, una cota holgada. Son 17. Dados vuelta de a uno, cinco cambian un subconjunto:

  | Variable y versión | Subconjunto | Las vecinas del bosque | Distancia | Si se dan vuelta |
  |---|---|---|---|---|
  | `REING_7D`, sin hospital | K10, el estable | HOSP_PREVIAS (10.ª) y REGION (11.ª) | 3,3 × 10⁻⁵ | Entra REGION |
  | `REING_7D_CDM`, con hospital | K15 | 99.21 (15.ª) y N_DIAGNOSTICOS (16.ª) | 4,2 × 10⁻⁵ | Sale 99.21 y entra N_DIAGNOSTICOS |
  | `REING_30D`, con hospital | K30 | O34.3 (30.ª) y 99.23 (31.ª) | 4,9 × 10⁻⁵ | Entra 99.23 |
  | `REING_30D`, sin hospital | K30 | C91.0 (30.ª) y 99.23 (31.ª) | 7,7 × 10⁻⁶ | Sale C91.0 y entra 99.23 |
  | `REING_30D_CDM`, con hospital | K30 | 54.91 (30.ª) y 93.94 (31.ª) | 1,1 × 10⁻⁵ | Sale 54.91 |

  Las cinco distancias son menores que lo que el atajo movió una caída en la prueba (hasta 7,8 × 10⁻⁵). Con todas las importancias del bosque movidas al azar, en mil sorteos, cambia algún subconjunto en 963 si se mueven hasta 1,2 × 10⁻⁴, en 882 si hasta 5 × 10⁻⁵ y en 630 si hasta 2,4 × 10⁻⁵. Es una cota pesimista: en el bosque real, casi todas las caídas no se mueven. En XGBoost y el LASSO también hay cortes así de apretados (desde 3,9 × 10⁻⁶), pero esos dos modelos dan siempre lo mismo.
- **El arreglo:** Había dos maneras de que un caso dé lo mismo, se prediga junto con todos o aparte:

  | Opción | Qué hace | Resultado |
  |---|---|---|
  | Redondear las probabilidades a 12 decimales antes de medir | Los dos casos de un empate roto vuelven a quedar iguales | Descartada antes de pasarla al proyecto. Con las predicciones de la lista A de la 3.2, que usan los mismos pliegues, en el Random Forest junta en cada vuelta de 20.065 a 33.692 valores distintos que difieren en menos de 10⁻¹², y cambia la AUPRC de la vuelta hasta 3,2 × 10⁻⁶ (en proporción) y el AUROC hasta 1,2 × 10⁻⁶. Eso habría hecho fallar dos comprobaciones con límite de 10⁻⁹: la del script 23 contra scikit-learn y la de las áreas de cada vuelta en su prueba. En XGBoost no cambia nada, y en el LASSO, a lo más 1,2 × 10⁻¹⁰ |
  | Sumar los árboles siempre en el mismo orden | Una función nueva del script 23, `probabilidad`, reparte los casos entre los procesadores, y cada uno suma los 100 árboles en su orden; al final divide por 100, como scikit-learn. XGBoost y el LASSO se predicen como siempre. La usan la predicción del pliegue sin desordenar y la de los casos que cambian; las comprobaciones del atajo y de las predicciones del script 20 siguen usando scikit-learn | Adoptada. Con un bosque chico y datos inventados, en el portátil: frente a scikit-learn difiere a lo más en 2,2 × 10⁻¹⁶; dos llamadas dan exactamente lo mismo; 5.000 casos predichos aparte dan exactamente lo mismo que dentro de la llamada con todos; dos casos con las mismas variables dan lo mismo; con el LASSO es la predicción de scikit-learn tal cual, y tarda lo mismo (0,99 segundos frente a 1,02, con 256.000 casos y 4 procesadores) |

- **Lectura:** El ruido era chico frente a lo que se sabe de cada importancia: en el bosque, la mediana del error estándar entre vueltas de las 31 primeras candidatas va de 3,4 × 10⁻⁴ a 2,3 × 10⁻³ según la tabla, de 8 a 70 veces la distancia de cada par de la tabla anterior. Que una candidata quede 30.ª y otra 31.ª a 10⁻⁵ de distancia no dice nada de los datos, y por eso D78 vota con cinco valores de k y separa el subconjunto estable de las limítrofes. Pero un resultado de la tesis tiene que repetirse igual con el mismo código y los mismos datos, y con el atajo como estaba, la parte del bosque dependía del orden en que terminan los procesadores. H37 sigue valiendo para las predicciones, que cambian a lo más 10⁻¹⁶; lo que no anticipó es que juntar dos llamadas rompe empates que la AUPRC sí ve. Con el arreglo, la predicción de cada caso ya no depende de ese orden, y el script 23 da exactamente lo mismo cada vez.
- **Consecuencia:** El script 23 se corre otra vez entero: su prueba exige que las 24 tablas sean del script de ahora, así que no basta con rehacer las del bosque. La prueba no cambia. El arreglo es el commit `bdde434`, del 16 de diciembre de 2026; como el servidor no lograba llegar a GitHub («Could not resolve host: github.com»), se llevó en un archivo de Git (`git bundle`) con el mismo commit. La primera corrida quedó guardada, sin borrar nada, en `~/Tesis_Javiera/respaldo_23_primera`, y la segunda se lanzó el 16 de diciembre a las 10:53, con el servidor muy cargado por otro usuario (una carga de 165 en sus 128 procesadores). Al terminar se comprueba que XGBoost y el LASSO den exactamente lo mismo que en la primera, y que el bosque cambie a lo más del tamaño de las diferencias de la prueba. Las importancias van a un hallazgo nuevo, con la votación (script 24).
- **Evidencia:** la salida y el reporte de la prueba, y la copia de la primera corrida, en `Resultados_servidor/2026-12-14_importancia_23/`; los dos diagnósticos de solo lectura, en `Borradores/3.3_script23/diagnostico_prueba_23/`, cuyas salidas pegó la persona a cargo el 14 y el 16 de diciembre de 2026; las mediciones de la votación, del redondeo y de la función nueva, con programas de solo lectura en la carpeta temporal. El script 23 corregido se copió al proyecto idéntico por SHA-256 al borrador (`fab77833…7fcc`).
- **Visto bueno:** La persona a cargo de la tesis aprobó corregir el script 23 y volver a correrlo el 16 de diciembre de 2026 («Sí, hazlo»), y ese mismo día, pasar al proyecto la suma en un orden fijo en vez del redondeo («Sí, pásalo»). Aprobó pasar este hallazgo a la bitácora el 16 de diciembre de 2026 («Sí, pásalos»).
- **Precisa a:** D85, en el atajo, y H37 (bitácora de la 3.2), en lo que puede cambiar el orden en que el Random Forest suma sus árboles.

---

### D86 · 2026-12-16 · El script 24, la votación, con precisiones de D77, D78 y D80
- **Actividad:** 3.3 (paso 3 de D69)
- **Qué hace:** `scripts/24_votacion.py` cuenta los votos de los tres modelos con las importancias que dejó el script 23 y deja los subconjuntos que entrena el script 21 en el paso 4. No entrena nada ni lee los casos: tarda segundos y usa un procesador.

  | Parte | Cómo |
  |---|---|
  | Entradas | Las 24 tablas de importancias del script 23 (cuatro variables, tres modelos, con y sin hospital), las candidatas y los grupos del script 19 (H46) y las elegidas de los parámetros (H48). La importancia de cada candidata y de cada grupo es el promedio de sus 25 caídas de la AUPRC (D76). Nunca el conjunto de prueba |
  | La votación | Con cada k (10, 15, 20, 25 y 30), cada modelo vota por sus k primeras candidatas, solo si su importancia es mayor que 0, y una candidata queda elegida si la votan al menos dos de los tres (D78). Para no armar quince listas, el script le pone a cada candidata un solo número, el puesto con que junta su segundo voto, y queda elegida con el menor k que lo alcanza. Da lo mismo que armar las listas: lo comprueba con k de 1 a 30 |
  | El resguardo | El de D77: si un grupo de casi iguales, entero, quedaría entre las k primeras de un modelo y ninguno de sus miembros llega solo, entra el miembro más importante, con el puesto del grupo |
  | Los votos repartidos | Regla nueva (abajo): si un grupo junta los votos de dos modelos y ninguno de sus miembros los junta solo, entra uno, el que estaba más cerca de juntarlos |
  | El orden | El de Borda: el promedio de los tres puestos, con 31 para quien no está entre las 30 primeras de un modelo |
  | Las cuatro definiciones | El subconjunto estable (k = 10) de cada una, en cuántas es estable cada candidata y en cuántas compite, el índice de Jaccard de cada par, el núcleo común (estable en las cuatro) y el ampliado (estable en al menos tres) |
  | Con y sin hospital | La misma votación con los modelos sin hospital, comparada en los cinco k. Solo informa |
  | Lo que solo informa | El acuerdo entre los tres modelos, en cuántas de las cinco vueltas sería estable cada candidata si se votara solo con esa vuelta, cuánto pesa cada estable en cada modelo, y dónde actuaron el resguardo y los votos repartidos, con la diálisis y el parto por su nombre (H46) |
  | Salidas | `data/processed/subconjuntos_3.3/subconjuntos.parquet`, con los subconjuntos con hospital que entrena el script 21 (K10 a K30, NUCLEO y AMPLIADO, los nombres de D84), fuera de Git; en Git, `reportes/24_votacion.csv`, `24_subconjuntos.csv`, `24_acuerdos.csv` y `24_votacion.md` |
  | Verificaciones | 10. Si alguna falla, deja solo el reporte y no guarda ninguna tabla. La principal arma otra vez cada lista con las palabras de D77 y D78, con k de 1 a 30, y exige que dé lo mismo |
  | Parámetros | 3 nuevos en `reglas/parametros.csv` de la 3.3, que queda con 46: `k_votacion` (10, 15, 20, 25 y 30), `votos_minimos` (2) y `definiciones_ampliado` (3) |

- **Precisiones de D77, D78 y D80:** Puntos que esas decisiones no fijaban:

  | Punto | Cómo quedó | Por qué |
  |---|---|---|
  | El resguardo suma | La candidata que entra por su grupo se agrega a la lista del modelo y no le quita el lugar a otra. El «mayor que 0» se le pide al grupo | Así, al subir k solo entran candidatas, y el subconjunto estable es el de k = 10, como dice D78. En 4.000 votaciones inventadas, quitando el lugar a otra salía alguna elegida al subir k (1.604 veces); sumando, nunca |
  | Los votos repartidos | Regla nueva: si un grupo junta los votos de dos modelos y ninguno de sus miembros los junta solo, entra un miembro, el de mejor segundo puesto, y si empatan, el de mejor promedio | Dos casi iguales pueden repartirse los votos: en el ensayo de D78, XGBoost ponía a SERVICIO_INGRESO (15.ª) antes que a SERVICIO_ALTA (16.ª), y los otros dos modelos, al revés. Si un modelo vota por una y otro por la otra, el grupo junta dos votos y, sin esta regla, no entraría ninguna |
  | El orden | Quien no está entre las 30 primeras de un modelo cuenta ahí como 31. A igual promedio, va primero la que junta antes su segundo voto | Es la convención de Fagin, Kumar y Sivakumar (2003, SIAM Journal on Discrete Mathematics 17(1):134–160, sección 3.2) para comparar listas de las k primeras. En el ensayo de D78, PESO_GRD (2.ª, 2.ª y fuera de las 30 en el LASSO) promedia 11,7 |
  | El núcleo, el ampliado y los códigos | En cada definición van sin los códigos que ahí no compiten, y el reporte dice «3 de 3» y no solo «3» | De los 490 códigos distintos de las cuatro listas A, solo 15 compiten en las cuatro definiciones: 99.04, por ejemplo, no está en la de `REING_7D_CDM` |
  | Con y sin hospital | Se comparan los cinco k, con las variables y los códigos por separado | En el ensayo, el subconjunto estable no tenía ningún código: compararlo solo ahí no diría nada de los códigos |
  | El acuerdo entre los modelos | En cada k, cuántas candidatas tienen los tres entre sus k primeras y el índice de Jaccard de cada par | Lo pide el criterio de éxito iii de la propuesta, que D78 no traía. En el ensayo, con k = 10, XGBoost y el Random Forest compartían 9 (0,82), y cada uno con el LASSO, 6 (0,43) |
  | Por vuelta | En cuántas de las cinco vueltas sería estable cada candidata si se votara solo con esa vuelta. Solo informa | Una estable en 0 o 1 de las cinco vueltas probablemente entró por azar |
  | Lo que deja | Un tercer CSV, `24_acuerdos.csv`, con los índices de Jaccard, además de los dos de D78 | Para que la prueba los revise y se puedan citar |

- **La prueba:** `pruebas/verificar_24_votacion.py` vota otra vez sin usar ninguna función del script: arma una por una las listas de cada modelo, con las palabras de D77, D78 y esta decisión, y cuenta los votos. Deja `reportes/pruebas_votacion.md` y termina con código 0 solo si todo se cumple.

  | Parte | Qué revisa |
  |---|---|
  | 1. Parámetros y elegidas | Los parámetros coinciden con una segunda transcripción, y cada elegida es la que marcó el script 20 |
  | 2. Entradas | Están las 24 tablas de importancias y ninguna más; cada una dice lo que es y la hizo el script 23 de ahora, con las candidatas de ahora, y cada candidata y cada grupo tiene sus 25 caídas |
  | 3. Importancias y puestos | Los de `24_votacion.csv` son los calculados desde las tablas |
  | 4. Votos | Con cada k, la lista de cada modelo armada con las palabras de D77 y D78: los votos, en qué k entra cada candidata y cómo entró |
  | 5. Orden y vueltas | El promedio de los tres puestos, y en cuántas vueltas sería estable cada candidata |
  | 6. Subconjuntos | Cada uno es el que sale de contar votos, en su orden; el de un k contiene al del anterior; el núcleo y el ampliado salen de las cuatro definiciones, y la tabla que lee el script 21 trae los mismos, solo con hospital |
  | 7. Acuerdos | Cada índice de Jaccard de `24_acuerdos.csv`, calculado otra vez |
  | 8. Reporte | Cuántas estables dice, y qué dice del resguardo en la diálisis y en el parto (H46) |

  Son 18 comprobaciones. Para que todas las reglas actúen, la prueba se puso a prueba con importancias inventadas sobre las candidatas reales: con unas cualquiera, el resguardo podría no actuar nunca y un error ahí no se notaría. El primer ensayo, en el portátil, detectó 27 de 28 errores, porque ninguna candidata inventada era estable justo en dos definiciones, y se agregó ese caso. En bioserver5 detectó los 28; en cada uno falló la comprobación que debía fallar:

  | Error puesto | Comprobación que debía fallar |
  |---|---|
  | Una caída cambiada en una tabla del script 23, sin votar otra vez | Las importancias y los puestos |
  | Una elegida de los parámetros que no es la que marcó el script 20 | Las elegidas |
  | En los parámetros, k solo hasta 25 | Los parámetros |
  | Falta una tabla de importancias | Las tablas |
  | Una tabla hecha con otras candidatas | La información de cada tabla |
  | A una candidata le falta una repetición | Las caídas de cada tabla |
  | Una candidata de más en el subconjunto que lee el script 21 | La tabla que lee el script 21 |
  | Dos candidatas del subconjunto estable, en el orden cambiado | Los subconjuntos |
  | El ampliado con un código que no compite en esa variable | Los subconjuntos |
  | Un índice de Jaccard cambiado | Los acuerdos |
  | El reporte dice que el resguardo no actuó en la diálisis | El reporte |
  | Una candidata con importancia 0 también tiene puesto | Las importancias y los puestos |
  | La importancia, desde el AUROC y no desde la AUPRC | Las importancias y los puestos |
  | El puesto de un grupo cuenta también a los otros grupos | Las importancias y los puestos |
  | La que entra por el resguardo le quita el lugar a otra | Los votos |
  | Sin el resguardo | Los votos |
  | El resguardo pone al miembro menos importante del grupo | Los votos |
  | El resguardo pide que el miembro, y no el grupo, pese más que 0 | Los votos |
  | Los votos repartidos no se juntan | Con qué k entra cada una |
  | Con los votos repartidos entra la de mejor promedio, y no la que estaba más cerca | Con qué k entra cada una |
  | Basta un voto | Con qué k entra cada una |
  | El promedio, con el puesto de cada una aunque pase de 30 | El orden |
  | Quien no está entre las 30 primeras cuenta como 30 | El orden |
  | Las vueltas, con k = 15 | Las vueltas |
  | El ampliado, con dos definiciones | Los subconjuntos |
  | La tabla para el script 21, con los modelos sin hospital | La tabla que lee el script 21 |
  | El índice de Jaccard, dividido por el conjunto más chico | Los acuerdos |
  | Con y sin hospital, se cuenta también a HOSPITAL | Los acuerdos |

- **La prueba en bioserver5:** Como los scripts 20 a 23, el 24 se probó en el servidor con un kit armado en el portátil, en una carpeta aparte, `~/Tesis_Javiera/prueba_24`, que leyó las importancias que dejó con la muestra del 2 % de los pacientes el kit del script 23 (D85) y las candidatas del proyecto. Corrió el 16 de diciembre de 2026, de 10:56 a 10:59, con un procesador y la menor prioridad, junto a la segunda corrida del script 23 (H50), y sus 9 pasos terminaron con código 0:

  | Qué | Resultado |
  |---|---|
  | Con las importancias de la muestra | Las 10 verificaciones, bien, en 4 segundos. Los subconjuntos estables, de 9 a 12 candidatas, y el núcleo común, 5. En la muestra la diálisis no forma grupo (N18.5 con 39.95 no llega a 0,7), y en el parto el resguardo actuó: Z37.0 entra con k = 10 en vez de 15 en `REING_7D` y en `REING_30D`. No se lee nada de los resultados: la muestra es el 2 % de los pacientes, con la grilla reducida del script 20 |
  | La segunda corrida | Los tres CSV, idénticos a los de la primera |
  | La prueba | Las 18 comprobaciones, en 3 segundos. Hasta k = 30, con y sin hospital, hay 200 elegidas: 188 solas, 7 por el resguardo y 5 por votos repartidos |
  | Los scripts 21 y 22 | Los dos aceptan la tabla de subconjuntos sin entrenar nada: 28 subconjuntos con sus variables y sus códigos, y el 22 espera los mismos |
  | Con importancias inventadas | Las 10 verificaciones y las 18 comprobaciones, bien. Hay 173 elegidas: 157 solas, 6 por el resguardo y 10 por votos repartidos. En `REING_30D` el resguardo actuó en la diálisis (39.95 entra con k = 20 en vez de 30, por votos repartidos) y en el parto (Z37.0 entra con k = 25, y sola no entraría) |
  | Los errores puestos | Detectó los 28, en 2,5 minutos. La prueba sin cambios pasó antes y después |

- **Lo que falta:** La corrida oficial, cuando el script 23 y su prueba terminen bien (H50): el 24 y su prueba, en minutos, con el lanzador del kit, que se niega si la cadena del 23 no terminó bien. Después, el paso 4 (D79): el script 21 con `--etapa subconjuntos` y el 22.
- **Visto bueno:** La persona a cargo de la tesis aprobó los ocho puntos del diseño, también la regla de los votos repartidos y el voto por vuelta, y pidió escribir el script el 13 de diciembre de 2026 («Sí, escríbelo»). Aprobó crearlo en el proyecto, con esta decisión y con H50, el 16 de diciembre de 2026 («Sí, pásalos»), después de la prueba en bioserver5.
- **Precisa a:** D77, en cómo actúa el resguardo y en la regla de los votos repartidos; D78, en el orden, el núcleo, el ampliado, el acuerdo entre los modelos y la comparación con y sin hospital, y D80, en lo que lee y deja el script 24.
- **Evidencia:** el borrador, con comprobaciones livianas en el portátil y datos inventados, y la prueba en bioserver5, cuyo resumen (`salidas/resumen.txt` en `~/Tesis_Javiera/prueba_24/`) pegó la persona a cargo el 16 de diciembre de 2026. El script, sus parámetros y su prueba se copiaron al proyecto idénticos por SHA-256 a los del kit (`771c8901…109c`, `bd9fddb1…41b1` y `4e6e8c1a…d9c0`).
- **Estado:** Adoptada. Pendiente de validar con profesor guía.

---

### H51 · 2026-12-17 · La segunda corrida del script 23: cuánto pesa cada candidata en cada modelo, y la A sin hospital
- **Actividad:** 3.3 (paso 3 de D69)
- **La corrida:** Con el arreglo de H50 (commit `bdde434`), la cadena del script 23 corrió otra vez en el clon del proyecto en bioserver5, dentro de tmux y sin cambios sin confirmar:

  | Paso | Cuándo | Resultado |
  |---|---|---|
  | El script 23 | Del 16 de diciembre a las 10:53 al 17 a las 05:00 | Bien, en 1.086,7 minutos (18,1 horas): las 24 combinaciones, con sus 120 vueltas, y las 19 verificaciones del reporte |
  | Su prueba | 17 de diciembre, de 05:00 a 05:34 | Las 27 comprobaciones, sin fallas, en 2.038 segundos. Las caídas del Random Forest que fallaron en la primera corrida (H50) calzan ahora a 3,2 × 10⁻¹⁶ con hospital y a 1,2 × 10⁻¹⁰ sin él |
  | El script 22 | 17 de diciembre, de 05:34 a 07:24 | Bien, en 109,5 minutos: las 120 tablas de métricas, con sus 6 verificaciones. Son las 108 de antes, que recalculó porque el script cambió en dos frases (H49), y las 12 de la A sin hospital |
  | Su prueba | 17 de diciembre, de 07:24 a 07:25 | Las 19 comprobaciones, sin fallas, en 90 segundos |

  Tardó más que la primera vez (632,9 minutos) porque otro usuario tenía el servidor con una carga de 165 a 190 en sus 128 procesadores. Se notó sobre todo en XGBoost, cuyos procesos se esperan entre sí en cada paso: entrenar sus 40 vueltas sumó 5,1 horas, frente a 0,6 en la primera corrida. Los cuatro reportes del 23 y los cuatro del 22, las 24 tablas de importancias, las 12 de métricas de la A sin hospital y las salidas de la cadena se trajeron al portátil en un archivo comprimido con el mismo SHA-256 en el servidor y en el portátil (`4ececbd8…3f90f`), a `Resultados_servidor/2026-12-17_importancia_23/`. Las 4.752 filas de `22_metricas.csv` y las 228 de `22_comparaciones.csv` que ya estaban en Git quedaron idénticas, y en el mismo orden; lo nuevo son las de la A sin hospital.
- **Frente a la primera corrida:** Lo que H50 dejó por comprobar, con la primera corrida guardada en `~/Tesis_Javiera/respaldo_23_primera` y su copia en el portátil:

  | Qué se comparó | Resultado |
  |---|---|
  | XGBoost y el LASSO | Idénticos: las 46.400 filas de cada uno (cada candidata, vuelta y repetición, con y sin hospital), con sus dos caídas, las áreas de cada vuelta y todas las columnas de `23_importancias.csv` |
  | Las caídas del Random Forest | De las 46.400 de la AUPRC cambian 12.120, casi todas en el último decimal: 238 más de 10⁻⁶, 90 más de 10⁻⁵ y 9 más de 8 × 10⁻⁵. Esas 9 son de `REING_7D_CDM`: el código 75.34 en la vuelta 1 (1,2 × 10⁻⁴ en las cinco repeticiones) y la historia en la vuelta 2 (repeticiones 3 y 4: 3,6 y 3,2 × 10⁻⁴ con hospital; 3,3 y 2,0 × 10⁻⁴ sin él). Las del AUROC, a lo más 2,3 × 10⁻⁹ |
  | La importancia del Random Forest, el promedio de las 25 caídas | Cambia a lo más 4,5 × 10⁻⁵: la historia en `REING_7D_CDM` con hospital, de 0,249749 a 0,249704, con un error estándar entre vueltas de 0,006 |
  | Los puestos | Cambian 10, de a pares que se dan vuelta, entre el 81 y el 184; ninguno entre los 31 primeros. Las k primeras de cada modelo (k = 10 a 30) son las mismas en las 24 tablas, y los cinco pares apretados de H50 quedan en el mismo orden y a la misma distancia |

  En la vuelta 1, la historia salió como anticipó el diagnóstico de H50: en la repetición 5, la primera corrida había guardado 0,266693, la prueba midió 0,266646, y la segunda corrida guarda 0,266646. Ese diagnóstico había mirado solo la vuelta 1. En la vuelta 2, el atajo había movido una caída hasta 3,6 × 10⁻⁴, más que las diferencias de la prueba (hasta 7,8 × 10⁻⁵). Aun así, no alcanzó a cambiar ninguna lista de la votación: los subconjuntos son los mismos con las dos corridas (H52).
- **Cuánto pesa cada candidata:** Cuánto cae la AUPRC, en % relativo, al desordenar la candidata sola en el pliegue de validación, en promedio de las cinco vueltas y las cinco repeticiones (D76), con hospital. Las cinco primeras de cada modelo:

  | Variable | Modelo | Las cinco primeras (caída de la AUPRC, % relativo) |
  |---|---|---|
  | `REING_7D` | XGBoost | ESTADIA 12,5; TIPO_ALTA 12,2; ESPECIALIDAD_INTERVENCION 9,0; HOSP_PREVIAS_NO_PLANIF 8,9; EDAD 8,7 |
  | `REING_7D` | Random Forest | TIPO_ALTA 13,2; DIAS_ULTIMA_HOSP 7,0; ESTADIA 5,9; EDAD 5,8; ESPECIALIDAD_INTERVENCION 5,8 |
  | `REING_7D` | LASSO | TIPO_ALTA 15,3; HOSP_PREVIAS_NO_PLANIF 8,9; ESPECIALIDAD_INTERVENCION 5,7; CDM 5,1; ESPECIALIDAD 4,7 |
  | `REING_7D_CDM` | XGBoost | CDM 18,8; ESTADIA 16,4; PESO_GRD 15,1; ESPECIALIDAD_INTERVENCION 13,4; TIPO_ALTA 13,1 |
  | `REING_7D_CDM` | Random Forest | TIPO_ALTA 15,2; ESTADIA 11,9; PESO_GRD 11,5; CDM 10,0; TIPO_INGRESO 8,2 |
  | `REING_7D_CDM` | LASSO | TIPO_ALTA 17,4; CDM 10,4; ESPECIALIDAD_INTERVENCION 9,6; HOSP_PREVIAS_NO_PLANIF 8,8; TIPO_INGRESO 7,7 |
  | `REING_30D` | XGBoost | HOSP_PREVIAS_NO_PLANIF 7,6; CDM 5,4; DIAS_ULTIMA_HOSP 4,8; HOSPITAL 3,5; ESPECIALIDAD_INTERVENCION 3,5 |
  | `REING_30D` | Random Forest | DIAS_ULTIMA_HOSP 6,3; HOSP_PREVIAS_NO_PLANIF 5,6; ESPECIALIDAD_INTERVENCION 3,5; TIPO_INGRESO 2,9; CDM 2,6 |
  | `REING_30D` | LASSO | HOSP_PREVIAS_NO_PLANIF 12,0; CDM 7,5; TIPO_INGRESO 5,9; ESPECIALIDAD_INTERVENCION 4,4; TIPO_ALTA 2,8 |
  | `REING_30D_CDM` | XGBoost | CDM 21,6; HOSP_PREVIAS_NO_PLANIF 10,6; PESO_GRD 9,1; ESPECIALIDAD_INTERVENCION 7,6; TIPO_INGRESO 6,6 |
  | `REING_30D_CDM` | Random Forest | CDM 11,9; HOSP_PREVIAS_NO_PLANIF 8,1; ESPECIALIDAD_INTERVENCION 6,0; DIAS_ULTIMA_HOSP 6,0; PESO_GRD 5,9 |
  | `REING_30D_CDM` | LASSO | HOSP_PREVIAS_NO_PLANIF 10,4; CDM 9,2; TIPO_INGRESO 8,0; ESPECIALIDAD_INTERVENCION 7,0; TIPO_ALTA 3,5 |

  Ningún código está entre las cinco primeras de ningún modelo. El error estándar entre vueltas de las diez primeras de cada tabla es, en la mediana, de 0,1 a 0,6 puntos: el orden de las primeras está bien determinado, y más abajo las distancias son del tamaño del error (H50). Las de cada candidata, con y sin hospital, están en `23_importancias.csv`.
- **Cuántas usa cada modelo:** Cuántas candidatas tienen importancia positiva, exactamente 0 o negativa, con hospital:

  | Variable | Candidatas | XGBoost | Random Forest | LASSO |
  |---|---|---|---|---|
  | `REING_7D` | 138 | 106 positivas y 32 negativas | 123 y 15 | 76 positivas, 13 en 0 y 49 negativas |
  | `REING_7D_CDM` | 87 | 72, 1 en 0 y 14 | 75, 1 en 0 y 11 | 60, 6 en 0 y 21 |
  | `REING_30D` | 454 | 353 y 101 | 334 y 120 | 263, 53 en 0 y 138 |
  | `REING_30D_CDM` | 221 | 189, 1 en 0 y 31 | 183, 1 en 0 y 37 | 145, 25 en 0 y 51 |

  Un 0 exacto quiere decir que el modelo no usa la candidata en ninguna vuelta. En los árboles es solo O43.0, que no está en la lista de ninguna vuelta (H46). En el LASSO son las que quedaron con todos sus pesos en 0 (D76), entre ellas varias de las 30 variables: PESO_GRD y N_PROCEDIMIENTOS en `REING_7D`; EDAD, SEVERIDAD, UCI_UTI, N_DIAGNOSTICOS y PUEBLO_ORIGINARIO en `REING_7D_CDM`; N_PROCEDIMIENTOS y PUEBLO_ORIGINARIO en `REING_30D`, y EDAD, CMA_PREVIAS y PUEBLO_ORIGINARIO en `REING_30D_CDM`. Una caída negativa quiere decir que desordenar subió apenas la AUPRC: es ruido alrededor de 0. Casi siempre son códigos: de las 30 variables, sumando las cuatro definiciones, tienen caída negativa 6 en XGBoost, 9 en el Random Forest y 16 en el LASSO.
- **Las casi iguales, desordenadas enteras (D77):** Cada grupo, desordenado entero, con hospital, en las tablas en que existe (tres modelos por definición):

  | Grupo | Definiciones | Caída de la AUPRC del grupo entero (% relativo) | Su puesto si compitiera entero | El mejor de sus miembros, solo (% relativo) |
  |---|---|---|---|---|
  | La historia: HOSP_PREVIAS, HOSP_PREVIAS_NO_PLANIF y DIAS_ULTIMA_HOSP | Las cuatro | 18,9 a 29,6 | 1.º en las 12 tablas | Hasta 12,0 |
  | El lugar: REGION y HOSPITAL | Las cuatro | 1,4 a 11,7 | 4.º a 11.º | Hasta 8,2 |
  | El parto: O80.0, Z37.0, 73.59, 75.34 y 99.24 | `REING_7D` y `REING_30D` | 1,3 a 3,3 | 7.º a 13.º | Hasta 1,8 |
  | Los servicios: SERVICIO_INGRESO y SERVICIO_ALTA | Las cuatro | 0,6 a 2,5 | 8.º a 16.º | Hasta 1,3 |
  | La gravedad: SEVERIDAD y RIESGO_MORTALIDAD | Las cuatro | −0,1 a 2,0 | 12.º a 87.º | Hasta 1,2 |
  | E11.5 e I79.2 | Todas menos `REING_7D_CDM` | 0,0 a 0,6 | 18.º a 215.º | Hasta 0,3 |
  | La diálisis: N18.5 y 39.95 | Todas menos `REING_7D_CDM` | 0,0 a 0,4 | 15.º a 207.º | Hasta 0,4 |
  | O70.0 y 75.69; E11.3 y H36.0; E11.4 y G63.2 | `REING_7D` y `REING_30D`; solo `REING_30D` las otras dos | 0,0 a 0,1 | 66.º a 413.º | 0,0 |

  La historia, desordenada entera, es lo que más pesa en los tres modelos y las cuatro definiciones, y quita más que la suma de sus tres variables desordenadas una por una (de 10,4 % a 19,4 %): cuando se desordena una, las otras dos la reemplazan, y cada una sola parece pesar menos de lo que pesa. Para eso D77 mide los grupos enteros y tiene el resguardo. Sin hospital, la historia entera va de 19,5 % a 30,1 %.
- **Todos los códigos juntos:** Desordenarlos a la vez (D85, solo informa), con hospital, y entre paréntesis sin él:

  | Variable | XGBoost (% relativo) | Random Forest (% relativo) | LASSO (% relativo) |
  |---|---|---|---|
  | `REING_7D` | 14,9 (16,3) | 13,7 (14,1) | 17,3 (17,8) |
  | `REING_7D_CDM` | 15,8 (16,2) | 15,6 (16,6) | 22,5 (22,8) |
  | `REING_30D` | 19,3 (21,1) | 13,2 (13,5) | 19,4 (19,8) |
  | `REING_30D_CDM` | 18,4 (19,1) | 16,1 (16,5) | 25,5 (25,7) |

  Si compitieran como una sola candidata, quedarían entre las tres primeras de cada tabla, y primeros en diez de las doce. Desordenarlos juntos quita casi tanto como la historia, aunque ningún código pesa mucho solo ni es estable (H52): lo que aportan está repartido en muchos. Entrenar sin ellos cuesta bastante menos, de 3,5 % a 11,1 % (H49), porque entonces el modelo se apoya en las 30 variables.
- **El hospital:** Desordenar HOSPITAL en el modelo que lo usa baja la AUPRC de 0,9 % a 8,2 % (puestos 4.º a 13.º), y el grupo del lugar, de 1,4 % a 11,7 %. Entrenar sin él cuesta menos, de 0,6 % a 2,2 % (la tabla siguiente): sin el hospital, el modelo se apoya en otras variables, sobre todo en REGION, casi igual a HOSPITAL (V de Cramér 0,94, D77). Es la limitación que declara D85: desordenar mide cuánto depende de una candidata el modelo ya entrenado, no cuánta información se perdería sin ella.
- **La A sin hospital frente a H44:** Cuánto cae la A sin el hospital (las columnas del hospital quitadas y el modelo entrenado otra vez con los valores elegidos, D85) desde la A con hospital, con los mismos 1.000 remuestreos por paciente. Al lado, la misma caída en la 3.2, con los valores por defecto (H44, bitácora de la 3.2):

  | Variable | Modelo | Caída de la AUPRC (% relativo) | En la 3.2 (% relativo) | Caída del AUROC (puntos) | En la 3.2 (puntos) |
  |---|---|---|---|---|---|
  | `REING_7D` | XGBoost | 1,7 % (1,2 % a 2,2 %) | 1,5 % (0,6 % a 2,3 %) | +0,0024 (+0,0020 a +0,0027) | +0,0024 (+0,0017 a +0,0030) |
  | `REING_7D` | Random Forest | 2,2 % (1,7 % a 2,7 %) | 0,8 % (−0,1 % a 1,6 %) | +0,0029 (+0,0022 a +0,0036) | +0,0018 (+0,0006 a +0,0030) |
  | `REING_7D` | LASSO | 1,5 % (1,2 % a 1,9 %) | 1,3 % (1,0 % a 1,7 %) | +0,0024 (+0,0021 a +0,0027) | +0,0024 (+0,0021 a +0,0028) |
  | `REING_7D_CDM` | XGBoost | 1,7 % (0,9 % a 2,6 %) | 1,6 % (−0,3 % a 3,4 %) | +0,0017 (+0,0012 a +0,0021) | +0,0026 (+0,0017 a +0,0034) |
  | `REING_7D_CDM` | Random Forest | 1,5 % (0,8 % a 2,3 %) | 3,5 % (2,1 % a 4,7 %) | +0,0012 (+0,0001 a +0,0021) | +0,0032 (+0,0014 a +0,0049) |
  | `REING_7D_CDM` | LASSO | 1,4 % (1,0 % a 1,8 %) | 1,4 % (1,0 % a 1,8 %) | +0,0019 (+0,0016 a +0,0023) | +0,0022 (+0,0017 a +0,0027) |
  | `REING_30D` | XGBoost | 0,8 % (0,6 % a 1,0 %) | 0,8 % (0,6 % a 1,1 %) | +0,0013 (+0,0011 a +0,0014) | +0,0007 (+0,0005 a +0,0009) |
  | `REING_30D` | Random Forest | 0,6 % (0,4 % a 0,8 %) | 0,7 % (0,3 % a 1,0 %) | +0,0011 (+0,0008 a +0,0014) | +0,0008 (+0,0004 a +0,0013) |
  | `REING_30D` | LASSO | 0,9 % (0,8 % a 1,0 %) | 0,9 % (0,8 % a 1,1 %) | +0,0011 (+0,0010 a +0,0013) | +0,0012 (+0,0010 a +0,0013) |
  | `REING_30D_CDM` | XGBoost | 1,0 % (0,7 % a 1,4 %) | 0,5 % (−0,0 % a 1,0 %) | +0,0011 (+0,0008 a +0,0013) | +0,0003 (−0,0001 a +0,0007) |
  | `REING_30D_CDM` | Random Forest | 0,7 % (0,4 % a 1,0 %) | 0,6 % (0,0 % a 1,2 %) | +0,0006 (+0,0002 a +0,0011) | +0,0003 (−0,0005 a +0,0010) |
  | `REING_30D_CDM` | LASSO | 0,6 % (0,5 % a 0,7 %) | 0,8 % (0,6 % a 0,9 %) | +0,0008 (+0,0007 a +0,0009) | +0,0010 (+0,0008 a +0,0011) |

  Las doce dan «no pierde», que aquí solo informa (D64 y D55). Sin el hospital, la AUPRC de la A queda entre 0,0478 y 0,1894 y el AUROC entre 0,710 y 0,786; la pendiente de calibración, entre 0,96 y 1,04, y el Random Forest deja menos casos con probabilidad 0 que con hospital (364, 40.407, 100 y 16.667, frente a 423, 48.451, 224 y 19.778, H48).
- **Lectura:** La segunda corrida repite a la primera salvo el ruido que H50 explicó, y ese ruido no cambió nada de la votación; con el arreglo, el 23 da exactamente lo mismo cada vez. Los tres modelos ponen arriba las mismas familias de variables: la historia de hospitalizaciones, cómo terminó y cómo empezó el episodio (TIPO_ALTA y TIPO_INGRESO), la especialidad y el grupo diagnóstico (ESPECIALIDAD_INTERVENCION y CDM), la duración y el peso del episodio (ESTADIA y PESO_GRD) y el hospital. La historia, entera, es lo que más pesa en los doce modelos. Los árboles se apoyan además en ESTADIA, EDAD y PESO_GRD, que el LASSO casi no usa: lo más probable es que su relación con el reingreso no sea una línea recta, o que el LASSO tome lo mismo de otras variables, pero eso no se midió. Las importancias miden cuánto depende de cada candidata el modelo ya entrenado (D85). Con variables que se reemplazan entre sí, como la historia, el lugar o los códigos, desordenar una sola subestima lo que pesan juntas, y desordenar en el modelo entrenado sobrestima lo que se perdería sin ellas: el hospital quita hasta 8,2 % desordenado y 2,2 % entrenando sin él. Sin hospital, la A pierde poco, como en la 3.2.
- **Consecuencia:** Queda cerrado lo que H50 dejó por comprobar. Las importancias de esta corrida son las que usa la votación (H52). Los cuatro reportes del 23 y los cuatro del 22 quedan en `reportes/`. En el servidor, antes del siguiente `git pull`, los cuatro del 23, que no están en Git, se mueven a `reportes_respaldo/3.3/`, y los cuatro del 22, que el script reescribió, se respaldan y vuelven a su versión de Git. El informe de avance 7 debe declarar la limitación de la importancia por permutación (D85), con los ejemplos del hospital y de los códigos.
- **Evidencia:** los reportes `23_importancia.md`, `23_importancias.csv`, `23_registro.csv`, `pruebas_importancia.md`, `22_metricas.md`, `22_metricas.csv`, `22_comparaciones.csv` y `pruebas_metricas.md`, copiados a `reportes/` idénticos por SHA-256 a los de la copia del servidor (`Resultados_servidor/2026-12-17_importancia_23/`, fuera de Git), donde están también las 24 tablas de importancias, las 12 de métricas de la A sin hospital y las salidas de la cadena. La comparación con la primera corrida (`Resultados_servidor/2026-12-14_importancia_23/`) y las cifras de esta entrada salen de esas tablas, con programas de solo lectura en la carpeta temporal.
- **Visto bueno:** La persona a cargo de la tesis aprobó pasar este hallazgo a la bitácora el 17 de diciembre de 2026 («Sí, pásalos»).
- **Completa a:** D76, D77, D85 y H44 (bitácora de la 3.2).
- **Precisa a:** H50, en cuánto había movido el atajo las caídas del bosque y en que no alcanzó a cambiar la votación.

---

### H52 · 2026-12-17 · La votación con todos los casos: los subconjuntos del script 24
- **Actividad:** 3.3 (paso 3 de D69: cierra la extracción del subconjunto, la Etapa 6 de la propuesta)
- **La corrida:** El script 24 (D86) y su prueba corrieron en el clon del proyecto en bioserver5 el 17 de diciembre de 2026, de 10:04:26 a 10:04:29, con el commit `a1cee3b`, que llegó en un archivo de Git (`git bundle`) porque el servidor seguía sin llegar a GitHub. El 24 terminó bien en 2 segundos, con sus 10 verificaciones, y su prueba cumplió sus 18 comprobaciones en 1 segundo. Los cinco reportes y la tabla de subconjuntos para el script 21 se trajeron al portátil en un archivo comprimido con el mismo SHA-256 en el servidor y en el portátil (`79290d2a…312f`), a `Resultados_servidor/2026-12-17_votacion_24/`. Los tamaños de los subconjuntos son los mismos que daban las tablas de la primera corrida del 23 (H50): el ruido del bosque no cambió la votación (H51).
- **El subconjunto estable, con hospital:** Con k = 10, una candidata queda elegida si está entre las diez primeras de dos de los tres modelos (D78). Las cuatro definiciones comparten las mismas diez variables, y las de 30 días suman HOSP_PREVIAS. El promedio de sus puestos en los tres modelos (Borda; quien no está entre las 30 primeras de un modelo cuenta como 31, D86), en cada definición; una raya, si ahí no es estable:

  | Candidata | `REING_7D` | `REING_7D_CDM` | `REING_30D` | `REING_30D_CDM` | Estable en |
  |---|---|---|---|---|---|
  | CDM | 7,0 | 2,3 | 3,0 | 1,3 | 4 de 4 |
  | HOSP_PREVIAS_NO_PLANIF | 4,3 | 7,3 | 1,3 | 1,7 | 4 de 4 |
  | ESPECIALIDAD_INTERVENCION | 3,7 | 5,0 | 4,0 | 3,7 | 4 de 4 |
  | TIPO_ALTA | 1,3 | 2,3 | 7,3 | 8,3 | 4 de 4 |
  | TIPO_INGRESO | 8,3 | 5,3 | 6,0 | 4,7 | 4 de 4 |
  | HOSPITAL | 7,7 | 8,7 | 7,7 | 8,7 | 4 de 4 |
  | DIAS_ULTIMA_HOSP | 7,0 | 14,3 | 4,7 | 14,0 | 4 de 4 |
  | ESTADIA | 11,7 | 6,0 | 12,3 | 16,0 | 4 de 4 |
  | PESO_GRD | 15,3 | 12,3 | 15,7 | 8,0 | 4 de 4 |
  | EDAD | 13,3 | 14,7 | 14,3 | 15,0 | 4 de 4 |
  | HOSP_PREVIAS | — | — | 9,0 | 8,7 | 2 de 4 |

  El núcleo común (las estables en las cuatro) y el ampliado (en al menos tres) son las mismas diez. Ningún código es estable. Las 42 estables (10, 10, 11 y 11) entraron con sus propios dos votos: ni el resguardo de D77 ni los votos repartidos de D86 decidieron ninguna. Votando con cada vuelta por separado, cada una sería estable en las cinco vueltas, salvo HOSP_PREVIAS y ESTADIA en `REING_30D`, en cuatro.
- **Los subconjuntos de cada k:** Cuántas candidatas tiene cada uno, y entre paréntesis cuántas son códigos:

  | Variable | Hospital | k = 10 | k = 15 | k = 20 | k = 25 | k = 30 | Núcleo | Ampliado |
  |---|---|---|---|---|---|---|---|---|
  | `REING_7D` | Con | 10 (0) | 15 (1) | 22 (4) | 24 (4) | 30 (8) | 10 (0) | 10 (0) |
  | `REING_7D_CDM` | Con | 10 (0) | 16 (1) | 22 (4) | 26 (7) | 30 (8) | 10 (0) | 10 (0) |
  | `REING_30D` | Con | 11 (0) | 18 (1) | 23 (3) | 25 (5) | 31 (9) | 10 (0) | 10 (0) |
  | `REING_30D_CDM` | Con | 11 (0) | 14 (0) | 21 (2) | 26 (5) | 30 (9) | 10 (0) | 10 (0) |
  | `REING_7D` | Sin | 10 (0) | 17 (2) | 22 (3) | 24 (4) | 32 (10) | 9 (0) | 9 (0) |
  | `REING_7D_CDM` | Sin | 10 (0) | 17 (1) | 21 (4) | 26 (7) | 31 (10) | 9 (0) | 9 (0) |
  | `REING_30D` | Sin | 9 (0) | 18 (1) | 22 (2) | 26 (5) | 32 (11) | 9 (0) | 9 (0) |
  | `REING_30D_CDM` | Sin | 10 (0) | 14 (0) | 21 (2) | 25 (5) | 30 (10) | 9 (0) | 9 (0) |

  Los primeros códigos entran con k = 15: Z37.0 (nacido vivo único) en `REING_7D` y `REING_30D`, y 99.21 (inyección de antibiótico) en `REING_7D_CDM`. Entre las limítrofes de k = 15 está ESPECIALIDAD en las cuatro definiciones. Qué candidata entra con cada k, y con qué votos, está en `24_votacion.md` y `24_votacion.csv`.
- **Las cinco variables de la hipótesis:** Con hospital:

  | Variable | En la hipótesis | `REING_7D` | `REING_7D_CDM` | `REING_30D` | `REING_30D_CDM` |
  |---|---|---|---|---|---|
  | HOSP_PREVIAS | Número de hospitalizaciones previas | Desde k = 20 | Desde k = 15 | Estable | Estable |
  | INDICE_COMORBILIDAD | Índice de comorbilidad | Desde k = 20 | Desde k = 25 | Desde k = 15 | Desde k = 20 |
  | ESTADIA | Duración de la estadía índice | Estable | Estable | Estable | Estable |
  | CDM | Grupo diagnóstico | Estable | Estable | Estable | Estable |
  | EDAD | Edad | Estable | Estable | Estable | Estable |

  Tres de las cinco son estables en las cuatro definiciones. El número de hospitalizaciones previas lo es en las de 30 días; en las de 7 días entra como limítrofe, pero sus dos casi iguales (D77), HOSP_PREVIAS_NO_PLANIF y DIAS_ULTIMA_HOSP, son estables, y la historia entera es lo que más pesa en los tres modelos (H51). El índice de comorbilidad no es estable en ninguna.
- **El resguardo y los votos repartidos (D77 y D86):** Hasta k = 30, con y sin hospital, quedaron elegidas 246 candidatas: 217 con sus propios votos, 24 por el resguardo y 5 por votos repartidos. Todas son limítrofes, salvo una: sin hospital, en `REING_7D`, SERVICIO_ALTA es estable porque el grupo de los dos servicios quedó 10.º en el Random Forest. Lo que H46 dejó por decir:

  | Grupo | Qué pasó, con hospital |
  |---|---|
  | La diálisis, N18.5 con 39.95, en `REING_30D_CDM`, donde llegó al umbral por 0,00001 | El resguardo no actuó: el grupo quedó 59.º en XGBoost y en el Random Forest y 207.º en el LASSO, lejos del corte de 30. Ese borde no tuvo efecto |
  | La diálisis en `REING_7D` | Actuó en los tres modelos: N18.5 entra con k = 30, y sola no entraría (está 41.ª, 31.ª y 27.ª) |
  | La diálisis en `REING_30D` | Actuó en los tres modelos: N18.5 entra con k = 20 en vez de 25 |
  | El parto en `REING_7D` y `REING_30D` | El resguardo puso a Z37.0 en la lista de XGBoost y a 75.34 en la del Random Forest: el grupo juntó dos votos, repartidos entre dos miembros. Por la regla de D86 entra uno solo, Z37.0, con k = 15 en vez de 25; sin hospital, igual |

- **Sin hospital:** Solo informa (D55). Los modelos sin hospital votan igual, y el núcleo común son las mismas nueve, sin HOSPITAL. Con k = 10, en `REING_7D` entra SERVICIO_ALTA; en `REING_7D_CDM`, REGION, casi igual a HOSPITAL (V de Cramér 0,94, D77), que toma su lugar; en `REING_30D` sale HOSP_PREVIAS, que estaba en el borde, y en `REING_30D_CDM` no cambia nada más. Sin contar HOSPITAL, el índice de Jaccard entre las versiones con y sin hospital va de 0,82 a 1,00, según k y la definición.
- **El acuerdo entre los tres modelos:** La propuesta evalúa la estabilidad de la selección por la concordancia de las variables entre los tres modelos (criterio de éxito iii), sin fijar un umbral. Cuántas comparten entre sus diez primeras, con hospital, y entre paréntesis el índice de Jaccard:

  | Par de modelos | `REING_7D` | `REING_7D_CDM` | `REING_30D` | `REING_30D_CDM` |
  |---|---|---|---|---|
  | XGBoost y Random Forest | 10 (1,00) | 10 (1,00) | 9 (0,82) | 10 (0,91) |
  | XGBoost y LASSO | 6 (0,43) | 6 (0,43) | 6 (0,43) | 6 (0,40) |
  | Random Forest y LASSO | 6 (0,43) | 6 (0,43) | 6 (0,43) | 7 (0,47) |
  | Los tres | 6 de 14 | 6 de 14 | 5 de 14 | 6 de 15 |

  Al subir k, los dos árboles se mantienen entre 0,65 y 0,85, y cada uno con el LASSO, entre 0,32 y 0,61; las tres listas comparten de 8 a 21 candidatas, de entre 24 y 46. Los árboles coinciden casi por completo, y el LASSO elige distinto: casi no usa ESTADIA, EDAD ni PESO_GRD, que los árboles ponen entre sus primeras (H51). Con la regla de dos de tres, cuando los árboles coinciden deciden ellos: esas tres entran con sus dos votos, y lo que solo el LASSO pone arriba (por ejemplo, ESPECIALIDAD, 5.ª en el LASSO de `REING_7D`) entra recién como limítrofe.
- **Entre las cuatro definiciones:** El índice de Jaccard entre los subconjuntos estables de cada par de definiciones va de 0,91 a 1,00 con hospital (10 de 10, 10 de 11 u 11 de 11) y de 0,82 a 0,90 sin él. La tabla de cada par está en `24_votacion.md` y `24_acuerdos.csv`.
- **Frente al ensayo de D78:** Con el 10 % de los pacientes de `REING_7D_CDM` y una sola vuelta, el ensayo de D78 dio nueve estables. Con todos los casos y las cinco vueltas son esas nueve y EDAD, que en el ensayo entraba con k = 25.
- **Lectura:** La selección casi no depende de la definición, de la vuelta ni del hospital: las mismas diez variables en las cuatro definiciones, cada una estable en las cinco vueltas, y sin hospital las mismas nueve más una que lo reemplaza. La propuesta advertía que los cuatro subconjuntos podían no coincidir y que esas diferencias serían un resultado: coinciden casi por completo, y la única diferencia es el número total de hospitalizaciones previas, estable solo a 30 días. Ningún código es estable, en línea con H49: el aporte de la lista A es reducir la dimensión, y lo que traen los códigos está repartido en muchos (H51). El núcleo tiene diez variables y no las cinco de la hipótesis: suma cómo empezó y cómo terminó el episodio, la especialidad, el peso GRD y el hospital, y deja fuera el índice de comorbilidad. Si esas diez alcanzan para reproducir al modelo completo lo dice el paso 4, en validación cruzada, y la evaluación final de la 4.1. Los cortes desde k = 15 dependen de diferencias del tamaño del error (H50): por eso las limítrofes se informan con el k en que entran, sin darles más peso.
- **Consecuencia:** Se cierra la extracción del subconjunto, el paso 3 de D69. Sigue el paso 4 (D79): el script 21 con `--etapa subconjuntos` entrena, con hospital, los 28 subconjuntos de la tabla que dejó el 24 (K10 a K30, NUCLEO y AMPLIADO de cada definición; 495 filas), y el 22 los compara con el modelo completo, con los márgenes del objetivo específico 3. Algunos se repiten: en `REING_7D` y `REING_7D_CDM`, el núcleo y el ampliado son el mismo K10, y en las de 30 días son el K10 sin HOSP_PREVIAS; el 21 los entrena tal como están en la tabla. Los cinco reportes del 24 quedan en `reportes/`; en el servidor, antes del siguiente `git pull`, se mueven a `reportes_respaldo/3.3/`. El informe de avance 7 debe presentar los subconjuntos, lo que pasó con la hipótesis y el acuerdo entre los modelos y entre las definiciones.
- **Evidencia:** los reportes `24_votacion.md`, `24_votacion.csv`, `24_subconjuntos.csv`, `24_acuerdos.csv` y `pruebas_votacion.md`, copiados a `reportes/` idénticos por SHA-256 a los de la copia del servidor (`Resultados_servidor/2026-12-17_votacion_24/`, fuera de Git), donde está también `subconjuntos.parquet`, la tabla que leerá el script 21. Los puestos del grupo de la diálisis en `REING_30D_CDM` salen de `23_importancias.csv` (H51).
- **Visto bueno:** La persona a cargo de la tesis aprobó pasar este hallazgo a la bitácora el 17 de diciembre de 2026 («Sí, pásalos»).
- **Completa a:** D77, D78 y D86, y H46, en lo que dejó por decir del resguardo.

---

### H53 · 2026-12-18 · El paso 4 con todos los casos: los subconjuntos frente al modelo completo
- **Actividad:** 3.3 (paso 4 de D69; la comprobación de D79)
- **La corrida:** El script 21, en su etapa `subconjuntos` (D83), y el 22 (D84), cada uno con su prueba, corrieron en el clon del proyecto en bioserver5 con el commit `bca9593`, dentro de tmux y sin cambios sin confirmar. El primer lanzamiento, el 17 de diciembre a las 10:46, empezaba por XGBoost, pero otro usuario tenía el servidor con una carga de 172 a 176 en sus 128 procesadores, y la primera vuelta llevaba más de 7 minutos sin terminar: en la etapa `listas`, sin carga, una vuelta parecida tardaba unos 40 segundos, y la segunda corrida del 23 ya había mostrado cuánto frena la carga a XGBoost (H51). Se detuvo a las 10:54, sin ninguna tabla guardada, y se lanzó otra vez con el LASSO y el Random Forest primero y XGBoost al final. El orden no cambia ningún resultado: cada tabla se entrena y se guarda sola, con 50 procesadores (H47).

  | Paso | Cuándo | Resultado |
  |---|---|---|
  | El script 21, LASSO y Random Forest | Del 17 de diciembre a las 10:56 al 18 a las 05:30 | Bien, en 1.114,4 minutos (18,6 horas): 56 tablas |
  | El script 21, XGBoost | 18 de diciembre, de 05:30 a 07:48 | Bien, en 137,7 minutos, con la carga ya en unos 70: 28 tablas, y las 13 verificaciones del reporte |
  | Su prueba | 18 de diciembre, de 07:48 a 08:17 | Las 18 comprobaciones, sin fallas, en 1.715 segundos |
  | El script 22 | 18 de diciembre, de 08:17 a 09:29 | Bien, en 72,8 minutos: las 84 tablas de métricas nuevas (las 120 de antes estaban al día) y sus 6 verificaciones, sobre 204 tablas |
  | Su prueba | 18 de diciembre, de 09:29 a 09:31 | Las 19 comprobaciones, sin fallas, en 120 segundos |

  Tardó más que las «horas» que estimaba D80, sobre todo por el Random Forest con los valores elegidos. Los ocho reportes, las 84 tablas de métricas y las salidas se trajeron al portátil en un archivo comprimido con el mismo SHA-256 en el servidor y en el portátil (`5ff610dc…ab9a`), a `Resultados_servidor/2026-12-18_paso4/`. Lo que ya estaba en los reportes no cambió: las 5.280 filas de `22_metricas.csv` y las 252 de `22_comparaciones.csv`, y las filas de la etapa `listas` de `21_resultados.csv` y `21_registro.csv`, son idénticas; lo nuevo son las de los subconjuntos.
- **Qué se comprobó:** Los 28 subconjuntos que dejó la votación (H52): K10, K15, K20, K25 y K30, el núcleo y el ampliado de cada definición, con hospital y en los tres modelos (84 tablas). Cada modelo se entrenó solo con las columnas de sus candidatas, de 156 a 443 (el modelo completo, con todas las de la lista A, usa de unas 500 a 870), con los valores elegidos (H48) y los mismos cinco pliegues, y se comparó con el modelo completo con los mismos 1.000 remuestreos por paciente y la regla de D64, con los márgenes del objetivo específico 3: 10 % de AUPRC y 0,02 de AUROC (D79). Seis subconjuntos se repiten (H52): en `REING_7D` y `REING_7D_CDM`, el núcleo y el ampliado son el mismo K10, y en las de 30 días son el mismo subconjunto entre sí; dan las mismas cifras.
- **El subconjunto estable:** El K10, las diez variables estables de cada definición (once en las de 30 días), frente al modelo completo:

  | Variable | Modelo | AUPRC del completo | AUPRC del K10 | Caída de la AUPRC (% relativo) | Caída del AUROC (puntos) | Veredicto |
  |---|---|---|---|---|---|---|
  | `REING_7D` | XGBoost | 0,0748 | 0,0686 | 8,2 % (7,2 % a 9,2 %) | +0,0108 (+0,0101 a +0,0116) | No pierde |
  | `REING_7D` | Random Forest | 0,0714 | 0,0662 | 7,2 % (6,3 % a 8,1 %) | +0,0097 (+0,0086 a +0,0108) | No pierde |
  | `REING_7D` | LASSO | 0,0583 | 0,0530 | 9,1 % (8,2 % a 10,1 %) | +0,0214 (+0,0205 a +0,0223) | Pierde |
  | `REING_7D_CDM` | XGBoost | 0,0683 | 0,0619 | 9,3 % (7,5 % a 11,1 %) | +0,0051 (+0,0043 a +0,0059) | No se puede afirmar |
  | `REING_7D_CDM` | Random Forest | 0,0650 | 0,0580 | 10,8 % (9,1 % a 12,6 %) | +0,0042 (+0,0028 a +0,0056) | No se puede afirmar |
  | `REING_7D_CDM` | LASSO | 0,0485 | 0,0422 | 12,9 % (11,5 % a 14,4 %) | +0,0165 (+0,0156 a +0,0175) | Pierde |
  | `REING_30D` | XGBoost | 0,1910 | 0,1778 | 6,9 % (6,5 % a 7,3 %) | +0,0113 (+0,0109 a +0,0117) | No pierde |
  | `REING_30D` | Random Forest | 0,1846 | 0,1715 | 7,1 % (6,8 % a 7,4 %) | +0,0150 (+0,0145 a +0,0155) | No pierde |
  | `REING_30D` | LASSO | 0,1687 | 0,1526 | 9,6 % (9,0 % a 10,1 %) | +0,0241 (+0,0235 a +0,0246) | Pierde |
  | `REING_30D_CDM` | XGBoost | 0,1471 | 0,1345 | 8,6 % (7,9 % a 9,3 %) | +0,0080 (+0,0075 a +0,0085) | No pierde |
  | `REING_30D_CDM` | Random Forest | 0,1407 | 0,1283 | 8,8 % (8,2 % a 9,4 %) | +0,0092 (+0,0085 a +0,0100) | No pierde |
  | `REING_30D_CDM` | LASSO | 0,1217 | 0,1082 | 11,1 % (10,4 % a 11,9 %) | +0,0225 (+0,0217 a +0,0232) | Pierde |

  Con los dos árboles, el estable no pierde en tres definiciones, y en `REING_7D_CDM`, la de menos reingresos (1,26 %) y los intervalos más anchos, no se puede afirmar: la caída de la AUPRC cruza el 10 %. Con el LASSO pierde en las cuatro: por el AUROC en `REING_7D` y `REING_30D`, por la AUPRC en `REING_7D_CDM` y por las dos en `REING_30D_CDM`. El núcleo común da los mismos veredictos que el K10 en las cuatro definiciones (en las de 30 días, sin HOSP_PREVIAS: de 6,8 % a 8,5 % en los árboles y 9,7 % y 11,2 % en el LASSO).
- **La curva, de K10 a K30:** Cuánto cae la AUPRC (% relativo) con el subconjunto de cada k; entre paréntesis, el veredicto cuando no es «no pierde»:

  | Variable | Modelo | K10 | K15 | K20 | K25 | K30 |
  |---|---|---|---|---|---|---|
  | `REING_7D` | XGBoost | 8,2 % | 6,6 % | 2,7 % | 2,2 % | 1,4 % |
  | `REING_7D` | Random Forest | 7,2 % | 4,8 % | 1,9 % | 1,9 % | 1,7 % |
  | `REING_7D` | LASSO | 9,1 % (pierde) | 7,5 % | 4,6 % | 4,2 % | 3,3 % |
  | `REING_7D_CDM` | XGBoost | 9,3 % (no se puede afirmar) | 7,0 % | 3,3 % | 2,0 % | 1,0 % |
  | `REING_7D_CDM` | Random Forest | 10,8 % (no se puede afirmar) | 7,6 % | 3,4 % | 2,0 % | 1,6 % |
  | `REING_7D_CDM` | LASSO | 12,9 % (pierde) | 11,3 % (no se puede afirmar) | 6,6 % | 5,1 % | 4,9 % |
  | `REING_30D` | XGBoost | 6,9 % | 4,2 % | 3,7 % | 3,6 % | 2,8 % |
  | `REING_30D` | Random Forest | 7,1 % | 3,8 % | 3,5 % | 3,1 % | 2,5 % |
  | `REING_30D` | LASSO | 9,6 % (pierde) | 6,2 % | 5,8 % | 5,3 % | 4,3 % |
  | `REING_30D_CDM` | XGBoost | 8,6 % | 7,3 % | 5,9 % | 4,8 % | 3,9 % |
  | `REING_30D_CDM` | Random Forest | 8,8 % | 7,0 % | 6,0 % | 4,3 % | 3,3 % |
  | `REING_30D_CDM` | LASSO | 11,1 % (pierde) | 10,1 % (no se puede afirmar) | 8,9 % | 8,0 % | 6,5 % |

  Con K15, los árboles no pierden en ninguna definición, y el LASSO todavía no se puede afirmar en `REING_7D_CDM` y `REING_30D_CDM`. Desde K20 (de 21 a 23 candidatas, con 2 a 4 códigos), los tres modelos no pierden en las cuatro definiciones: los árboles caen de 1,9 % a 6,0 % de AUPRC y el LASSO de 4,6 % a 8,9 %; el AUROC, de 0,0007 a 0,0066 y de 0,0100 a 0,0136. Con K30, los árboles caen de 1,0 % a 3,9 % y el LASSO de 3,3 % a 6,5 %.
- **La calibración del estable:** XGBoost y el LASSO quedan bien calibrados con el K10: pendientes de 1,00 a 1,02 y de 1,02 a 1,04, como el modelo completo (1,02 a 1,04). El Random Forest da probabilidades algo más extremas que con todas las candidatas (pendientes de 0,85 a 0,93, frente a 0,97 a 1,03), con 50, 37.750, 46 y 21.377 casos en 0 (el completo, 423, 48.451, 224 y 19.778).
- **Por qué el LASSO pierde más:** Tres de las diez variables del estable (ESTADIA, EDAD y PESO_GRD) entraron con los votos de los dos árboles, y en el modelo completo el LASSO casi no las usaba: dejó en 0 todos los pesos de PESO_GRD en `REING_7D` y los de EDAD en `REING_7D_CDM` y `REING_30D_CDM` (H51). Lo más probable es que también le sirvan poco en el K10, pero eso no se midió. Además, es el modelo que más depende de los códigos: con las 30 variables y sin ninguno ya caía de 5,1 % a 11,1 % (H49), y el estable no tiene códigos.
- **Lo que dice D79:** El subconjunto estable pierde en alguna definición: con el LASSO, en las cuatro. D79, fijada antes de ver los resultados, dice qué hacer en ese caso: se informa con la curva y se lleva al profesor guía antes de la 4.1, sin cambiar el subconjunto por cuenta propia. El reporte del 22 lo dice igual. El subconjunto no se cambia.
- **Lectura:** Con los árboles, las variables estables (diez, y once en las de 30 días) reproducen casi toda la capacidad del modelo completo: pierden de 6,9 % a 10,8 % de AUPRC y de 0,004 a 0,015 de AUROC, dentro de los márgenes en tres de las cuatro definiciones. Con el LASSO no alcanzan: le faltan los códigos y las relaciones que solo los árboles aprovechan. La curva muestra cuánto hace falta: con unas 20 candidatas (K20), los tres modelos quedan dentro de los márgenes en las cuatro definiciones. Las cifras son algo optimistas, porque los subconjuntos salieron de estos mismos pliegues (D79): la cifra oficial, la que evalúa la hipótesis, es la del conjunto de prueba en la 4.1 (Etapa 7).
- **Consecuencia:** Se cierra el paso 4 de D69, y con él los cuatro pasos de la actividad. El subconjunto no se cambia. Antes de la 4.1 se lleva al profesor guía el resultado del LASSO, con la curva (D79): va en el informe de avance 7, que puede plantear, por ejemplo, si en la 4.1 se evalúa el K10 tal cual, el K20 o la hipótesis modelo por modelo; lo decide él. Los ocho reportes del paso 4 (los tres del 21, que ahora traen también los subconjuntos; su prueba de la etapa `subconjuntos`, nueva, y los cuatro del 22) quedan en `reportes/`. En el servidor, antes del siguiente `git pull`, la prueba nueva, que no está en Git, se mueve a un respaldo, y los siete reescritos se respaldan y vuelven a su versión de Git.
- **Evidencia:** los reportes `21_entrenamiento.md`, `21_registro.csv`, `21_resultados.csv`, `pruebas_entrenamiento_subconjuntos.md`, `22_metricas.md`, `22_metricas.csv`, `22_comparaciones.csv` y `pruebas_metricas.md`, copiados a `reportes/` idénticos por SHA-256 a los de la copia del servidor (`Resultados_servidor/2026-12-18_paso4/`, fuera de Git), donde están también las 84 tablas de métricas de los subconjuntos y las salidas de la cadena. Las tablas de esta entrada se armaron desde `22_comparaciones.csv` y `22_metricas.csv` y se contrastaron con la sección 4 de `22_metricas.md`, con programas de solo lectura en la carpeta temporal.
- **Visto bueno:** La persona a cargo de la tesis aprobó pasar este hallazgo a la bitácora el 18 de diciembre de 2026 («Sí, pásalos»).
- **Completa a:** D79, D83, D84 y H52.
- **Precisa a:** D80, en cuánto tarda el paso 4.

---

### H54 · 2026-12-20 · La revisión del informe de avance 7 y lo que ya se podía responder con las tablas de la actividad
- **Actividad:** 3.3 (la revisión del profesor guía del 19 de diciembre de 2026, que revisó el informe de avance 7)
- **La revisión:** El profesor guía revisó el informe de avance 7 el 19 de diciembre de 2026 (`Informes de avance/Correcciones profesor/revision3.3.pdf`, 5 páginas). Encontró las cifras de las tablas consistentes entre sí, salvo dos que señala en sus observaciones de forma, y reprodujo los veredictos de la Tabla 5 con la regla de los márgenes. Pero pidió no decidir todavía qué subconjunto va al conjunto de prueba: la pérdida del LASSO con el subconjunto estable puede venir en parte de cómo se hizo la comparación y no del subconjunto, y el informe no comparó las cinco variables de la hipótesis. Todo lo que pide se hace con el conjunto de desarrollo, sin abrir el conjunto de prueba:

  | Punto | Qué dice | Dónde se responde |
  |---|---|---|
  | Decisión 1 | En el conjunto de prueba se evalúa el subconjunto estable tal como se definió, en los tres modelos y con el veredicto de cada modelo por separado. La regla con que se juzga la hipótesis debe quedar escrita antes de abrir el conjunto de prueba: si exige que no pierda en los tres modelos, un mal resultado del LASSO la rechaza; si se juzga modelo por modelo, hay que declarar que ese criterio se adoptó después de ver la validación cruzada. El de k = 20, a lo más como análisis secundario, declarado exploratorio antes. La decisión definitiva espera las observaciones 1 a 3 | D79 y D87; la regla, en los pendientes |
  | Decisión 2 | HOSPITAL en el análisis principal, como proponía el informe, y la versión sin hospital como análisis de sensibilidad declarado de antemano. Falta medir si los códigos que entran solo sin hospital distinguen hospitales | D55 (bitácora de la 3.1); esta entrada |
  | Decisión 3 | La lista A queda como definitiva, con su aporte presentado como reducción de la dimensión: supera a las listas de referencia en las 72 comparaciones, pero nunca por el margen. En el LASSO de `REING_7D_CDM` se mantiene «no se puede afirmar», con los 764 de los 1.000 remuestreos que pasan algún margen. Queda sujeta a la observación 1 | D75 y D87 |
  | Decisión 4 | El ajuste sin validación anidada se aprueba: el conjunto de prueba dará la cifra sin optimismo, y las mejoras de los árboles (3,6 % a 14,6 %) superan de lejos el optimismo estimado. Hay que explicar cómo se obtuvo el rango de 0,1 % a 1,2 % | D70; esta entrada |
  | Observación 1 | El subconjunto y las listas de referencia usaron los valores ajustados para la lista A. Hay que ajustar con el mismo protocolo el subconjunto estable, la sin filtro y al menos las más frecuentes, y repetir las Tablas 3 y 5; primero el LASSO | D87 |
  | Observación 2 | Con la regla de dos de tres deciden los dos árboles. Hay que decir cómo entran las numéricas al LASSO y, si entran en línea recta, repetir la comprobación con tramos o splines; informar el puesto de cada variable en cada modelo y en cuántas vueltas queda entre las diez primeras, y mostrar que el corte de k = 10 no queda en el ruido | D60 (bitácora de la 3.2), D87 y esta entrada |
  | Observación 3 | Las variables compiten en bloque y los códigos uno a uno: declararlo y justificarlo, o evaluar los códigos de diagnóstico y de procedimiento como bloques. Aclarar cómo se tratan las casi iguales y si REGION y HOSPITAL fueron grupo | Pendiente; esta entrada |
  | Observación 4 | Comparar con el modelo completo las cinco variables de la hipótesis y escribir, antes de la 4.1, qué resultado del conjunto de prueba la respalda y cuál la rechaza | D87; la regla, en los pendientes |
  | Observación 5 | El LASSO probó 19 valores, el Random Forest 20 combinaciones y XGBoost 50, y el informe compara luego los modelos entre sí. Darle al Random Forest las mismas que a XGBoost o justificar la diferencia, mostrar los rangos y ampliarlos si la elegida queda en un borde | Pendiente; esta entrada |
  | Observación 6 y forma | No decir «conserva casi toda la capacidad» con caídas de 6,9 % a 10,8 %: la caída, junto a cada veredicto, y esa expresión solo para k = 25 o 30. El número de casos y la prevalencia en la Tabla 2; aclarar el índice de Jaccard con listas de 11; las reglas, completas donde se usan | Informe de avance 8; esta entrada |

  El informe dio una idea equivocada en dos puntos, por cómo estaba escrito. Primero: el Random Forest y XGBoost eligen igual (D72 y D73), con la mejor AUPRC y, entre las que quedan a menos de un error estándar, la de pendiente más cercana a 1; ese desempate actuó en el Random Forest (H48) y no en XGBoost. Segundo: los miembros de un grupo de casi iguales compiten cada uno solo. El grupo entero se mide además, pero no reparte su importancia ni ocupa un lugar entre las k primeras: solo sirve para el resguardo, que suma a su mejor miembro sin quitarle el lugar a nadie (D77 y D86). REGION y HOSPITAL sí fueron grupo, en las cuatro definiciones (V de Cramér 0,94, H46).
- **El corte de k = 10 (observación 2):** Con las 24 tablas de importancias del script 23, con hospital, la importancia de cada vuelta es el promedio de sus cinco repeticiones. Un voto de una estable es holgado si, en ese modelo, queda sobre la candidata 11.ª por más de dos errores estándar de la diferencia, pareada por vuelta:

  | Variable | Estables | Con al menos dos votos holgados | Las que no |
  |---|---|---|---|
  | `REING_7D` | 10 | 10 | — |
  | `REING_7D_CDM` | 10 | 10 | — |
  | `REING_30D` | 11 | 9 | HOSP_PREVIAS (XGBoost 9.ª y Random Forest 7.ª, a 0,5 y 1,7 errores estándar) y ESTADIA (XGBoost 10.ª, a 0,8, sobre TIPO_INGRESO, que es la 11.ª) |
  | `REING_30D_CDM` | 11 | 11 | — |

  Las dos excepciones son las mismas que H52 daba estables en 4 de las 5 vueltas. Las que quedan más cerca de entrar sin entrar quedan fuera con margen. ESPECIALIDAD (en `REING_7D`, `REING_30D` y `REING_30D_CDM`) tiene un voto del LASSO, pero su segundo mejor puesto queda de 5,4 a 9,5 errores estándar bajo la 10.ª de ese modelo. HOSP_PREVIAS, en `REING_7D_CDM`, es 11.ª en el Random Forest y en el LASSO: en el LASSO queda a 1,1 errores estándar de la 10.ª, pero en el Random Forest a 7,8, y le hacen falta los dos votos. El corte de k = 10 es firme, salvo en esas dos de `REING_30D`.
- **En cuántas vueltas queda cada estable entre las diez primeras (observación 2):** El puesto de cada estable en cada modelo está en `24_votacion.md` (sección 2). En los dos árboles, cada estable queda entre las diez primeras en las cinco vueltas, salvo:

  | Variable | Modelo | Candidata | Puesto | Vueltas entre las diez primeras |
  |---|---|---|---|---|
  | `REING_7D` | Random Forest | HOSPITAL | 10.º | 3 |
  | `REING_30D` | XGBoost | HOSP_PREVIAS | 9.º | 4 |
  | `REING_30D` | XGBoost | ESTADIA | 10.º | 4 |
  | `REING_30D` | XGBoost | TIPO_INGRESO | 11.º | 2 |
  | `REING_30D` | Random Forest | HOSP_PREVIAS | 7.º | 4 |
  | `REING_30D` | Random Forest | HOSPITAL | 13.º | 0 |
  | `REING_30D_CDM` | XGBoost | HOSP_PREVIAS | 12.º | 0 |
  | `REING_30D_CDM` | Random Forest | HOSPITAL | 11.º | 0 (entra a la lista por su grupo, D77) |

  En el LASSO, EDAD, ESTADIA y PESO_GRD no están entre las diez primeras en ninguna vuelta de ninguna definición, y DIAS_ULTIMA_HOSP lo está en las cinco vueltas en `REING_30D` (10.ª), en 2 de 5 en `REING_7D` (13.ª) y en ninguna en las otras dos: donde el LASSO no las pone arriba, entran con los votos de los dos árboles.
- **El optimismo de elegir con los mismos pliegues (decisión 4):** D70 lo estimó con el peor caso: si se prueban n combinaciones que en verdad rinden igual y se elige la mejor, la ganadora queda arriba por suerte, en promedio, el máximo esperado de n normales, que se pasa al semiancho del intervalo pareado (dividido por la raíz de 2 y por 1,96). Con n = 20 el factor es 0,674; pero XGBoost probó 50 (D73), y con 50 es 0,811: su peor caso es 1,5 % en `REING_7D_CDM`, no 1,2 %, y el rango con los tres modelos queda de 0,1 % a 1,5 %. Además se puede medir con las AUPRC de cada vuelta que ya están en `20_ajuste.csv` (Tibshirani y Tibshirani, 2009): en cada vuelta, la AUPRC de la mejor combinación de esa vuelta menos la de la mejor de todas, en promedio de las cinco y en proporción:

  | Variable | LASSO | Random Forest | XGBoost |
  |---|---|---|---|
  | `REING_7D` | 0,06 % | 0,23 % | 0,02 % |
  | `REING_7D_CDM` | 0,05 % | 0,34 % | 0,24 % |
  | `REING_30D` | 0,02 % | 0 | 0 |
  | `REING_30D_CDM` | 0,02 % | 0,05 % | 0 |

  En las de 30 días la misma combinación de XGBoost gana en las cinco vueltas. Es el optimismo de elegir la mejor; el LASSO elige a propósito una algo más baja (D71).
- **Los bordes de los rangos (observación 5):** En XGBoost, la elegida de `REING_30D` y `REING_30D_CDM` (XGB21) tiene 1.500 árboles y profundidad 10, los dos máximos de D73; la de las de 7 días (XGB20, 990 árboles y profundidad 9) queda adentro. A menos de 1 % de la mejor hay 2, 2, 6 y 3 combinaciones (`REING_7D`, `REING_7D_CDM`, `REING_30D` y `REING_30D_CDM`). En el Random Forest, la mejor de cada definición mira el triple de la raíz de las columnas por pregunta (RF04 o RF13), el extremo del rango de D72, con todos los casos por árbol; la elegida también, salvo en `REING_7D`, donde el desempate por la pendiente eligió RF12, con el doble. Las hojas mínimas elegidas, de 12 a 19 casos, quedan adentro. A menos de 1 % de la mejor hay 4, 2, 7 y 2. El borde que señala el profesor guía está también en el Random Forest.
- **El LASSO del subconjunto estable (observación 1):** Con el C de la A, el LASSO del K10 dejó con peso 10 de 10, 9 de 10, 11 de 11 y 11 de 11 candidatas, lo mismo en las cinco vueltas (`21_registro.csv`): no está dejando fuera las variables. Y con la A, entre el C elegido y C = 1 la AUPRC cambia a lo más 0,3 % (`20_ajuste.csv`). Lo probable es que ajustar el C mueva poco al K10, y que pese más la forma de las numéricas; lo dirá D87.
- **La forma de las numéricas (observación 2):** Según D60, al LASSO entran ESTADIA y PESO_GRD como log(1 + x) estandarizado y EDAD estandarizada: un solo término cada una, una línea recta (en escala logarítmica las dos primeras). La tasa de reingreso por tramo, con todo el desarrollo:

  | Variable | Tramo | `REING_30D` | `REING_7D_CDM` |
  |---|---|---|---|
  | EDAD | Menos de 1 año | 6,96 % | 1,67 % |
  | EDAD | 5 a 14 | 4,57 % | 0,94 % |
  | EDAD | 15 a 24 | 4,07 % | 1,53 % |
  | EDAD | 25 a 34 | 4,19 % | 1,85 % |
  | EDAD | 45 a 54 | 5,68 % | 0,97 % |
  | EDAD | 85 o más | 8,67 % | 1,17 % |
  | ESTADIA | 0 días | 4,48 % | 1,51 % |
  | ESTADIA | 2 días | 3,78 % | 1,25 % |
  | ESTADIA | 8 a 14 días | 8,58 % | 1,31 % |
  | ESTADIA | 90 días o más | 11,56 % | 1,13 % |
  | PESO_GRD | Primer decil | 4,73 % | 4,14 % |
  | PESO_GRD | Tercer decil | 3,54 % | 1,27 % |
  | PESO_GRD | Sexto decil | 5,30 % | 0,85 % |
  | PESO_GRD | Último decil | 8,24 % | 1,01 % |

  Una línea no puede subir en los dos extremos de la edad. En `REING_7D_CDM` la estadía es casi plana sola (de 1,1 % a 1,5 %) y aun así los árboles la ponen 2.ª: ahí usan su combinación con otras variables, que ni una línea ni unos tramos dan. Además, cinco numéricas tienen casi todos sus casos en un solo valor: HOSP_PREVIAS 78,9 % en 0, HOSP_PREVIAS_NO_PLANIF 82,4 %, CMA_PREVIAS 98,3 % y SESIONES_PREVIAS 99,3 %, y DIAS_ULTIMA_HOSP vale 366 («sin hospitalización previa») en el 78,9 %.
- **Los códigos que entran solo sin hospital (decisión 2):** Con k de 10 a 30, en la votación sin hospital (H52) entran códigos que con hospital no entran, o entran antes: 73.59, 99.23 y 99.26 en `REING_7D` (y P07.3 con k = 15 en vez de 20); 51.23, O21.0 y Z35.8 en `REING_7D_CDM`; C91.0 y O34.3 en `REING_30D`, y O00.9 en `REING_30D_CDM` (y O21.1 con k = 25 en vez de 30). Al revés, sin hospital entran más tarde 99.25 en `REING_7D`, N18.5 en `REING_30D` y J84.1 en `REING_30D_CDM`, y no entran 75.34 (`REING_7D`) ni 88.78 (`REING_7D_CDM`). Si los que entran solo sin hospital distinguen hospitales no se ha medido.
- **La forma del informe:** Con k = 10, cada árbol comparte 6 de sus 10 primeras con el LASSO en `REING_7D`, `REING_7D_CDM` y `REING_30D`: un índice de Jaccard de 0,43 (6 de 14). Los 0,40 y 0,47 son de `REING_30D_CDM`, donde dos listas tienen 11: el resguardo de D77 agregó HOSPITAL a la del Random Forest (su grupo quedó 9.º; sola, 11.ª) y SERVICIO_INGRESO a la del LASSO (su grupo, 9.º; sola, 13.ª), sin quitarle el lugar a nadie (D86). XGBoost comparte 6 con el LASSO (6 de 15, 0,40), y el Random Forest, 7 (7 de 15, 0,47). Los porcentajes de casos con probabilidad 0 del Random Forest son sobre los casos de cada definición: 455.804 de los 2.855.319 de `REING_7D_CDM` son 16,0 %; sobre todo el desarrollo, 3.347.652 casos, serían 13,6 %.
- **Lectura:** El subconjunto estable no depende de diferencias del tamaño del error, salvo HOSP_PREVIAS y ESTADIA en `REING_30D`, que hay que informar como estables por poco. El optimismo medido es menor que el peor caso de D70, que en XGBoost debió ser 1,5 % y no 1,2 %. Las elegidas de los dos árboles tocan el borde de sus rangos en alguna perilla. En el K10 el LASSO no está dejando variables fuera; lo que más probablemente lo frena es que la edad, la estadía y el peso GRD no actúan en línea recta.
- **Consecuencia:** D87, el script 25, ajusta cada conjunto con el protocolo de la lista A y repite las Tablas 3 y 5, también con las numéricas del LASSO en tramos. Lo demás queda en los pendientes: lo que se decide antes de que salgan sus resultados (la regla de la hipótesis), lo que queda por decidir (las observaciones 3 y 5 y la medición de la decisión 2) y lo que va al informe de avance 8.
- **Evidencia:** programas de solo lectura en la carpeta temporal, del 20 de diciembre de 2026, sobre las tablas de importancias del script 23 (`Resultados_servidor/2026-12-17_importancia_23/`), `20_ajuste.csv`, `21_registro.csv`, `24_votacion.csv`, `24_acuerdos.csv` y `modelos_casos.parquet`.
- **Visto bueno:** La persona a cargo de la tesis aprobó anotar la revisión en las bitácoras el 20 de diciembre de 2026 («si») y pasarla al proyecto junto con el script 25 el 21 de diciembre («Sí, pásalo»).
- **Corrige a:** D70, en el factor del optimismo de XGBoost (50 combinaciones y no 20).
- **Completa a:** D77, D78, H48, H52 y H53.

---

### D87 · 2026-12-21 · El script 25: cada conjunto con su propio ajuste, y el LASSO también con las numéricas en tramos
- **Actividad:** 3.3 (responde a la revisión del profesor guía del 19 de diciembre de 2026: decisiones 1 a 3 y observaciones 1, 2 y 4; H54)
- **Por qué:** Los pasos 2 y 4 compararon las listas de referencia y los subconjuntos usando los valores ajustados para la lista A (D74 y D79). El profesor guía pidió darle a cada conjunto el mismo esfuerzo de ajuste. Con un C elegido para cientos de columnas, el LASSO de diez variables podía quedar castigado de más, y las listas de referencia, en desventaja frente a la A. Pidió además comparar las cinco variables de la hipótesis y repetir la comprobación del LASSO con las numéricas en tramos o splines, porque la estadía, la edad y el peso GRD probablemente no actúan en línea recta (H54).
- **Qué hace:** `scripts/25_ajuste_conjuntos.py`:

  | Parte | Cómo |
  |---|---|
  | Conjuntos | Del script 24, el K10 y el NUCLEO de cada definición; en `REING_7D` y `REING_7D_CDM` el núcleo es el mismo K10 y no se entrena otra vez. HIPOTESIS, las cinco variables de la propuesta (HOSP_PREVIAS, INDICE_COMORBILIDAD, ESTADIA, CDM y EDAD), sin códigos. Del script 19, la lista sin filtro y la de los más frecuentes. Con tramos, solo en el LASSO: el modelo completo (A_TRAMOS), el K10, el NUCLEO y la HIPOTESIS |
  | Combinaciones y elección | Las del script 20, con sus mismos códigos (LR01 a LR19, RF01 a RF20 y XGB01 a XGB50) y su regla (D71 a D73): el mismo protocolo que la lista A. Así, cada conjunto prueba también los valores de la A, y el reporte muestra cuánto gana con su propio ajuste |
  | Tramos | Cada numérica del conjunto pasa a una columna sí/no por tramo. Los cortes son los deciles del entrenamiento de cada vuelta, que son valores de los datos, sin repetir y sin el máximo. Cada columna se divide por su desviación típica en el entrenamiento, como las demás sí/no (D60). En cada vuelta, el script comprueba que los tramos salgan iguales desde los valores originales de la tabla de casos |
  | Entrenamiento | Con las funciones de los scripts 17, 20 y 21. XGBoost y el Random Forest, una combinación tras otra, con los 50 procesadores de la 3.2 (H47). El LASSO, todas las combinaciones y vueltas pendientes de una variable a la vez, cada ajuste en su propio proceso, hasta 40 a la vez (D83), y cada combinación se guarda apenas tiene sus cinco vueltas |
  | Métricas y veredictos | Con la función del script 22 y los mismos 1.000 remuestreos por paciente. Cada subconjunto ajustado (K10, NUCLEO e HIPOTESIS) frente al modelo completo, que es la elegida del script 20 con la A (D79). Cada subconjunto con tramos frente al completo con tramos (D79). El completo con tramos frente al de siempre (solo informa). La A frente a la sin filtro ajustada (D64) y las más frecuentes ajustadas frente a la A (D75). Al lado, cuando existe, la misma comparación con los valores de la A (script 22) |
  | Salida | Las predicciones de cada combinación en `data/processed/predicciones_3.3/conjuntos/` y las métricas de los modelos completos y de las elegidas en `data/processed/metricas_3.3/conjuntos/`, fuera de Git. En Git, `reportes/25_ajuste.csv`, `25_registro.csv`, `25_metricas.csv`, `25_comparaciones.csv` y `25_ajuste_conjuntos.md`, rehechos desde las tablas guardadas |
  | Etapas | `ajuste` (con `--modelos`, `--conjuntos` y `--variables`), `reporte` y `metricas`. Si se corta, el mismo comando sigue con lo que falta; una tabla hecha con otra combinación, otro conjunto, otra semilla, otra versión de las tablas u otro número de procesadores (H47) detiene la ejecución |
  | Parámetros | 4 nuevos en `reglas/parametros.csv`, que queda con 50: `conjuntos_25`, `candidatas_hipotesis`, `tramos_numericas` (10) y `carpeta_predicciones_conjuntos` |

- **Precisiones:** Puntos de diseño que la revisión no fijaba. Los siete primeros se explicaron antes de escribir el script; los dos últimos cambiaron con las pruebas:

  | Punto | Cómo quedó | Por qué |
  |---|---|---|
  | Tramos y no splines | Hasta 10 tramos por numérica, cortados en los deciles | Cinco de las trece numéricas tienen casi todos sus casos en un solo valor (HOSP_PREVIAS 78,9 % en 0, HOSP_PREVIAS_NO_PLANIF 82,4 %, CMA_PREVIAS 98,3 %, SESIONES_PREVIAS 99,3 % y DIAS_ULTIMA_HOSP 78,9 % en 366, H54): los nudos de un spline en percentiles caerían todos en el mismo valor. Los tramos las toman tal cual, y se leen fácil |
  | La misma forma en las dos puntas | Los tramos van en el modelo completo y en los subconjuntos | Para que en cada comparación cambie una sola cosa: si solo el subconjunto tuviera tramos, cambiarían a la vez las variables y su forma |
  | El protocolo | El mismo número de combinaciones y la misma regla para cada conjunto | Lo pidió el profesor guía (observación 1). Si la observación 5 cambia el protocolo del Random Forest, se decide aparte |
  | El modelo completo | La elegida del script 20 con la A, sin entrenar otra vez | Ya está ajustada con este protocolo. Sus métricas se calculan otra vez con los mismos remuestreos y se comprueban contra las del script 22 |
  | Las cinco listas al azar | Siguen con los valores de la A (D74) | El profesor guía pidió «al menos» las más frecuentes, y cada lista al azar costaría lo mismo |
  | El núcleo igual al K10 | No se entrena otra vez | Sería entrenar dos veces lo mismo |
  | El orden de la corrida | Primero el LASSO; en los árboles, el Random Forest antes que XGBoost | Del LASSO depende lo principal de la decisión 1 (observación 1). El Random Forest pasó antes después de la prueba en bioserver5: XGBoost es el que más se frena con la carga de otros usuarios (H51 y la prueba). El orden no cambia ningún resultado |
  | La escala de los tramos | La proporción de cada tramo, con su conteo exacto dividido por los casos | Cambió después del primer ensayo en el portátil: el promedio de scipy suma 1/n muchas veces y cambia el último decimal, y la vuelta repetida por la prueba daba 2,7 × 10⁻¹⁴ y no 0 |

- **La prueba:** `pruebas/verificar_25_ajuste_conjuntos.py` revisa por otro camino lo que deja el script, sin usar sus funciones: de los scripts 17, 20 y 21 usa solo las matrices sin tramos; los tramos y los modelos los arma ella. Deja `reportes/pruebas_ajuste_conjuntos.md` (o, si revisa solo algunos conjuntos y modelos, con ellos en el nombre) y termina con código 0 solo si todo se cumple. Son 24 comprobaciones, la última, que la prueba corrió entera, sin errores:

  | Parte | Qué revisa |
  |---|---|
  | 1. Versión y parámetros | Las tablas son la versión registrada, y los parámetros del 25 y los fijos de la 3.2 coinciden con una segunda transcripción |
  | 2. Elegidas | Cada elegida del script 20 es la que marcó ELEGIDA, y cada tabla del 25 usa una combinación de `20_combinaciones.csv`, con su código y sus valores |
  | 3. Conjuntos | Rehechos desde las tablas de los scripts 14, 19 y 24, y las cinco de la hipótesis desde la transcripción, que deben ser candidatas en las cuatro definiciones; sus firmas deben ser las de cada tabla, y el núcleo igual al K10 no se entrena |
  | 4. Tablas | Están todas las combinaciones de los conjuntos y modelos revisados, y ninguna más; cada una, con la información que dice su nombre, los procesadores de la 3.2 (H47), los scripts 25, 21, 20 y 17 de ahora y las versiones de D65, y exactamente los casos con dato en su variable, con su pliegue. Se revisan en paralelo |
  | 5. Medidas | Las de `25_ajuste.csv` y `25_registro.csv`, calculadas otra vez desde las predicciones |
  | 6. Elección | La regla de D71 a D73, escrita aquí, elige en cada conjunto y modelo la marcada ELEGIDA |
  | 7. Reproducción | Con la elegida del script 20, el K10, el núcleo, la sin filtro y las más frecuentes dan las predicciones del script 21 |
  | 8. Repetición | La vuelta 1 de `REING_7D_CDM` entrenada otra vez aquí, uno tras otro y con las respuestas de validación desordenadas: en el LASSO, con HIPOTESIS_TRAMOS y los tramos hechos aquí con pandas desde la tabla de casos; en XGBoost y el Random Forest, con HIPOTESIS. Debe dar las probabilidades guardadas |
  | 9. Métricas y veredictos | Hay una tabla de métricas por cada modelo completo y cada elegida, con los 1.000 remuestreos y la semilla de la 3.2, y las del completo son las del script 22; cada comparación de `25_comparaciones.csv` junta tablas con los mismos casos y se rehace desde las tablas de métricas con las reglas de D64, D75 y D79 escritas aquí |

- **Los errores puestos:** Para comprobar que la prueba los detecta, en la copia con la muestra:

  | Error puesto | Comprobación que debía fallar |
  |---|---|
  | Una tabla con otros valores en su información | La información de cada tabla |
  | Falta una tabla | Están todas las tablas |
  | El núcleo de `REING_7D`, igual al K10, entrenado igual | Están todas las tablas (una de más) |
  | 2.000 probabilidades cambiadas | Las medidas |
  | Una tabla con un caso de menos | Los casos de cada tabla |
  | El pliegue de 10 casos, cambiado | Los casos de cada tabla |
  | Una tabla hecha con 8 procesadores (H47) | La información de cada tabla |
  | La firma de otro conjunto | El conjunto de cada tabla |
  | La AUPRC 1 % más alta en `25_ajuste.csv` | Las medidas |
  | Otra elegida marcada en `25_ajuste.csv` | La regla de D71 a D73 |
  | Los tramos cortados también con el pliegue de validación | La repetición del LASSO |
  | Los tramos sin dividir por su desviación típica | La repetición del LASSO |
  | El LASSO en hilos y no en procesos | La repetición del LASSO |
  | XGBoost con otra profundidad | La repetición de XGBoost |
  | El Random Forest entrena también con el pliegue de validación | La repetición del Random Forest |
  | Una predicción del script 21 distinta | La reproducción del 21 |
  | La AUPRC de una tabla de métricas, cambiada | Los valores de las comparaciones |
  | Un veredicto cambiado en `25_comparaciones.csv` | Los veredictos |
  | Falta una fila en `25_comparaciones.csv` | Las comparaciones que hay |
  | La caída dividida por la que cae y no por el valor desde el que se cae (D67) | Los valores de las comparaciones |
  | Las cinco de la hipótesis con SEXO en vez de EDAD | Los parámetros |
  | Una elegida del script 20 que no es la marcada | Las elegidas |
  | Una tabla de métricas con otra semilla | Las tablas de métricas |

- **La prueba en bioserver5:** Como los scripts 20 a 24, con un kit, en una carpeta aparte, `~/Tesis_Javiera/prueba_25`, con la muestra del 2 % de los pacientes y la grilla reducida del ajuste (5 valores de C, 3 combinaciones del Random Forest y 4 de XGBoost). El K10 y el núcleo, los reales del script 24. Antes se ensayó entero en el portátil con un proyecto inventado. Corrió el 20 de diciembre de 2026, de 17:38 a 22:48, con una carga de otro usuario de 62 a 90 al empezar, y sus 15 pasos terminaron con código 0:

  | Qué | Resultado |
  |---|---|
  | La muestra y las elegidas del 20 | 50.182 pacientes, 66.993 casos y 1.181.647 pares, los de las pruebas anteriores; LR03, RF01 y XGB01 en las cuatro definiciones |
  | El script 25 | Las 286 combinaciones, con sus 21 verificaciones. Los 4 conjuntos iguales al K10 (el NUCLEO y el NUCLEO_TRAMOS de las de 7 días) no se entrenaron. 68 elegidas y 80 tablas de métricas, en 1,3 minutos |
  | La segunda corrida de las métricas | No calculó nada y dejó los mismos tres CSV |
  | La prueba | Las 24 comprobaciones, en 6 segundos. Frente al script 21, 42 tablas con una diferencia máxima de 1,7 × 10⁻¹⁶. La vuelta 1 entrenada otra vez dio 0 en el LASSO con tramos, 0 en XGBoost y 2,1 × 10⁻¹⁷ en el Random Forest |
  | Los errores puestos | Detectó los 23, en 5,4 minutos; la prueba sin cambios pasó antes y después |
  | Los tiempos | El paso de los árboles tardó 273,7 minutos, casi todo XGBoost: con el 2 % de los casos, el K10 sumó 188,6 minutos (con el proyecto inventado, 0,7), por la carga de otro usuario, como en H51. El Random Forest tardó de 0,2 a 0,5 minutos por conjunto |

  No se lee nada de los veredictos: es una muestra con la grilla reducida.
- **La corrida oficial:** Con `lanzar_25.sh`, dentro de tmux, en este orden. Las duraciones son gruesas y no se prometen; con carga, más:

  | Paso | Qué | Para qué | Tiempo grueso |
  |---|---|---|---|
  | 1 | El LASSO de K10, NUCLEO, HIPOTESIS y los mismos con tramos, y del completo con tramos | La parte del LASSO de la decisión 1 | Un día |
  | 2 | Las métricas | Sus veredictos | Minutos |
  | 3 | El Random Forest y XGBoost de K10, NUCLEO e HIPOTESIS | La Tabla 5 completa | Dos días |
  | 4 y 5 | Las métricas y la prueba de lo anterior | Lo que necesita la decisión 1 | Una hora |
  | 6 y 7 | Los tres modelos de la sin filtro y de las más frecuentes | La Tabla 3 | Cinco días |
  | 8 y 9 | Las métricas y la prueba de todo | La condición de la decisión 3 | Una hora |

  Si un paso falla, los siguientes no corren; la prueba final corre aunque falle la última métrica.
- **Lo que falta:** La corrida oficial y una entrada con sus resultados. Antes de que salgan, escribir la regla con que se juzga la hipótesis (decisión 1 y observación 4), y con ella cuál LASSO cuenta en el conjunto de prueba, el de siempre o el de tramos: lo que se juzga ahí debe quedar escrito antes de abrirlo.
- **Visto bueno:** La persona a cargo de la tesis aprobó el diseño y pidió escribir el script el 20 de diciembre de 2026 («Sí, escríbelo»), y pasarlo al proyecto el 21 de diciembre («Sí, pásalo»), después de la prueba en bioserver5.
- **Precisa a:** D71, D72 y D73, en que su protocolo se aplica también a los subconjuntos y a las listas; D75 y D79, en que sus comparaciones se repiten con cada conjunto ajustado, y D60 (bitácora de la 3.2), en una segunda forma de las numéricas en el LASSO.
- **Reemplaza en parte a:** D74, en la lista sin filtro y la de los más frecuentes.
- **Evidencia:** el resumen de la prueba en bioserver5 (`salidas/resumen.txt` en `~/Tesis_Javiera/prueba_25/`), que pegó la persona a cargo el 21 de diciembre de 2026. El script, su prueba y los parámetros se copiaron al proyecto idénticos por SHA-256 a los del kit (`75b86ff4…8c87`, `444849c9…be35` y `5aeb4e54…c415`).
- **Estado:** Adoptada. Pendiente de validar con profesor guía.

---

### D88 · 2026-12-21 · La regla con que se juzga la hipótesis en el conjunto de prueba, escrita antes de los resultados del script 25
- **Actividad:** 3.3 (responde a la revisión del profesor guía del 19 de diciembre de 2026: decisión 1 y observación 4; H54). Se aplica en la actividad 4.1, en la Etapa 7.
- **Por qué:** El profesor guía pidió dejar escrita, antes de abrir el conjunto de prueba, la regla con que se juzga la hipótesis (decisión 1) y qué resultado la respalda y cuál la rechaza (observación 4). Se escribe el 21 de diciembre de 2026, mientras corre el primer paso de la corrida oficial del script 25 (D87), lanzada ese día a las 10:00, y antes de mirar sus resultados: lo último que se vio de la corrida fue que empezaba el LASSO de `REING_7D`. Hasta aquí se conoce la validación cruzada con los valores de la A: con el subconjunto estable (el K10), XGBoost y el Random Forest no pierden en tres definiciones y en `REING_7D_CDM` no se puede afirmar, y el LASSO pierde en las cuatro (H53). Esta regla no se cambia después de ver los resultados del script 25 ni los del conjunto de prueba; si hubiera que cambiarla, sería con una entrada nueva que lo declare.
- **La hipótesis:** La propuesta afirma que un subconjunto de variables, en particular cinco (las hospitalizaciones previas, el índice de comorbilidad, la estadía índice, el grupo diagnóstico y la edad), basta para reproducir la capacidad discriminativa del conjunto completo, y que la selección de variables lo recupera con una caída no mayor que 0,02 de AUROC ni que 10 % relativo de AUPRC, medida en el conjunto de prueba y en cada definición de reingreso por separado. El subconjunto al que alude es el núcleo común. Son tres preguntas:

  | Pregunta | Con qué se responde | Cuándo |
  |---|---|---|
  | 1. ¿Bastan las cinco variables de la hipótesis? | Las cinco solas (HIPOTESIS) frente al modelo completo | En el conjunto de prueba, con la regla de esta entrada |
  | 2. ¿Las recupera la selección? | Qué variables quedaron elegidas | Ya se sabe, con el conjunto de desarrollo (H52); el conjunto de prueba no lo cambia |
  | 3. ¿Conserva la capacidad el subconjunto elegido? | El subconjunto estable (K10), que es el principal, y el núcleo común, cada uno frente al modelo completo | En el conjunto de prueba, con la regla de esta entrada |

- **La segunda pregunta, ya respondida:** La votación (H52) recuperó tres de las cinco en las cuatro definiciones: CDM, ESTADIA y EDAD. HOSP_PREVIAS quedó estable solo en las de 30 días, pero sus dos casi iguales del grupo de la historia (HOSP_PREVIAS_NO_PLANIF y DIAS_ULTIMA_HOSP, D77) están en las cuatro. INDICE_COMORBILIDAD no quedó estable en ninguna. El núcleo trae además cinco variables que la hipótesis no nombraba: ESPECIALIDAD_INTERVENCION, TIPO_ALTA, TIPO_INGRESO, HOSPITAL y PESO_GRD. Así se informa: esta parte de la hipótesis no se confirma entera.
- **Decisión, qué se compara:** Cada modelo se entrena con todo el conjunto de desarrollo, con la lista A de todo el desarrollo (`PLIEGUE` = 0, D53), y se evalúa una sola vez en el conjunto de prueba. Los cortes de los tramos son los deciles de todo el desarrollo, calculados como en cada vuelta (D87):

  | Modelo | El restringido | El completo | ¿Entra en la regla? |
  |---|---|---|---|
  | XGBoost | El subconjunto, con la combinación que le eligió el script 25 (observación 1) | La lista A, con la combinación del script 20 (H48) | Sí |
  | Random Forest | Igual que XGBoost | Igual que XGBoost | Sí |
  | LASSO con tramos | El subconjunto con sus numéricas en tramos, con el C que le eligió el script 25 | La lista A con sus numéricas en tramos (A_TRAMOS), con el C que le eligió el script 25 | Sí |
  | LASSO de siempre (D60) | El subconjunto, con el C que le eligió el script 25 | La lista A, con el C del script 20 | No: se informa al lado |

- **Decisión, el veredicto de cada modelo:** La regla de D64, la misma de toda la actividad (D75 y D79), con los dos márgenes del objetivo específico 3, que se tienen que cumplir los dos. La caída del AUROC se mide en puntos y no puede pasar de 0,02: si el completo da 0,776, el restringido tiene que llegar al menos a 0,756. La caída de la AUPRC se mide en proporción del valor del completo y no puede pasar de 10 %: si el completo da 0,0683, el restringido tiene que llegar al menos a 0,0615. Los intervalos son pareados, al 95 %, con 1.000 remuestreos por paciente del conjunto de prueba, la semilla 2026 y los percentiles 2,5 y 97,5 (D41 y D63):

  | Veredicto | Cuándo |
  |---|---|
  | No pierde | Todo el intervalo de las dos caídas queda dentro de su margen |
  | No se puede afirmar | Ninguna caída pasa entera su margen, pero el intervalo de alguna lo cruza |
  | Pierde | Todo el intervalo de alguna de las dos caídas pasa su margen |

- **Decisión, la regla de la hipótesis:** Estricta: en cada definición, para cada pregunta (las cinco de la hipótesis en la primera; el K10 y el núcleo común en la tercera), se juntan los veredictos de los tres modelos que entran en la regla, XGBoost, el Random Forest y el LASSO con tramos:

  | Los tres modelos | Lectura en esa definición |
  |---|---|
  | Los tres «no pierde» | La respalda |
  | Alguno «pierde» | La rechaza |
  | Ninguno pierde y alguno «no se puede afirmar» | No permite afirmarlo, y se informa tal cual |

  El veredicto de cada modelo se informa siempre, también el del LASSO de siempre. Por ejemplo, si en `REING_30D` XGBoost y el Random Forest no pierden y el LASSO con tramos pierde, la hipótesis queda rechazada en `REING_30D`, y se informa que el subconjunto se sostiene con los árboles y no con el modelo lineal. Un resultado adverso de un solo modelo es un hallazgo del trabajo y se informa como tal (decisión 1).
- **Decisión, las cuatro definiciones:** La propuesta evalúa la hipótesis en cada definición por separado. Se da la lectura de cada una y, al final, en cuántas de las cuatro se respalda, en cuántas se rechaza y en cuántas no se puede afirmar, sin juntarlas en una sola. En `REING_7D` y `REING_7D_CDM` el K10 y el núcleo son el mismo conjunto, y tienen la misma lectura.
- **Por qué así:** Los cuatro puntos se explicaron con las cifras de H52 y H53, antes de ver los resultados del script 25:

  | Punto | Por qué |
  |---|---|
  | El K10 como principal y el núcleo al lado | El profesor guía pidió evaluar el subconjunto estable tal como se definió (decisión 1), y el núcleo es el subconjunto al que alude la hipótesis (D79). En las de 30 días, el núcleo es el K10 sin HOSP_PREVIAS (H52) |
  | Las cinco de la hipótesis | Es la comparación que dice si las variables propuestas bastan (observación 4) |
  | La regla estricta | Es la más exigente y no favorece a ningún resultado: con las cifras de H53, que son del LASSO de siempre, habría rechazado el K10 en las cuatro definiciones. Elegir ahora juzgar modelo por modelo salvaría a los árboles después de saber que el LASSO perdía, y habría que declararlo como adoptado después de ver la validación cruzada (decisión 1) |
  | El LASSO con tramos | Es la prueba que propuso el profesor guía: si con las numéricas en tramos el LASSO deja de perder, el subconjunto se sostiene en los tres modelos cuando cada uno puede representar las variables (observación 2). Se declara que se eligió después de ver que el LASSO de siempre pierde (H53) y antes de ver los resultados del LASSO con tramos. El de siempre, que es el modelo que nombra la propuesta, se informa al lado |
  | La regla de D64, en cada definición | Es la de toda la actividad (D64, D75 y D79), y la propuesta evalúa cada definición por separado |

- **Lo que no entra en la regla:**

  | Qué | Cómo se informa |
  |---|---|
  | La calibración | Aparte, en general y por año (D41, D43 y D56): la hipótesis habla de la capacidad discriminativa |
  | Los subconjuntos de k = 15 a 30, entre ellos el de k = 20 | Si se informan, como análisis exploratorio, declarado así aquí: no respaldan ni rechazan la hipótesis (decisión 1) |
  | La versión sin hospital | Como análisis de sensibilidad declarado aquí, con la misma regla y sin cambiar la lectura principal; cómo se arma se fija al empezar la 4.1, antes de abrir el conjunto de prueba (decisión 2) |
  | La validación cruzada | Se informa en paralelo (D79), y la Etapa 7 compara las dos cifras; la regla juzga solo con el conjunto de prueba |

- **Si cambia el subconjunto:** Las observaciones 3 y 5 de la revisión siguen por decidir (H54) y podrían cambiar el subconjunto o las combinaciones elegidas. La regla se aplica igual a lo que quede, y el cambio se declara en su propia entrada. Lo que den el script 25 y la validación cruzada no cambia esta regla ni el subconjunto por cuenta propia (D79).
- **Visto bueno:** La persona a cargo de la tesis aprobó las cuatro decisiones el 21 de diciembre de 2026 («Sí, apruébalas»), antes de ver los resultados del script 25, y pasar esta entrada a la bitácora el mismo día («Sí, pásala»).
- **Precisa a:** D79, en qué se hace con el subconjunto en el conjunto de prueba, y D87, en cuál LASSO cuenta.
- **Completa a:** D41 (bitácora de la 2.3), en cómo se juzga la hipótesis con las métricas del conjunto de prueba.
- **Estado:** Adoptada. Aprobada por el profesor guía el 30 de diciembre de 2026, en su revisión del informe de avance 8 (decisión 1): es exigente, porque basta que un modelo pierda para rechazar la hipótesis, pero se escribió antes y se mantiene.

---

### D89 · 2026-12-21 · Los códigos siguen compitiendo uno a uno: la diferencia con las variables, declarada como decisión de diseño
- **Actividad:** 3.3 (responde a la observación 3 de la revisión del profesor guía del 19 de diciembre de 2026; H54)
- **Lo que señaló el profesor guía:** Al medir la importancia, todas las columnas de una variable se desordenan juntas (las 72 de HOSPITAL compiten como una sola candidata), mientras que cada código compite solo. Un código suelto difícilmente alcanza la caída de una variable entera como CDM, así que la conclusión de que ningún código es estable depende de esa unidad. Pidió declarar esta asimetría como una decisión de diseño y justificarla, o bien evaluar los códigos de diagnóstico y de procedimiento como bloques, del mismo modo que las variables. Da las dos opciones como válidas; esta entrada toma la primera.
- **Decisión:** Los códigos siguen compitiendo uno a uno (D76 y D80), y el subconjunto estable no cambia. La asimetría queda declarada como decisión de diseño, con la justificación de abajo, y se informa también cuánto pesan los códigos en conjunto.
- **Las cifras, con hospital:** De las importancias del script 23 (H51) y de la lista sin códigos del paso 2 (H49):

  | | `REING_7D` | `REING_7D_CDM` | `REING_30D` | `REING_30D_CDM` |
  |---|---|---|---|---|
  | Códigos de la lista A (diagnósticos / procedimientos) | 108 (60 / 48) | 57 (43 / 14) | 424 (282 / 142) | 191 (132 / 59) |
  | Todos los códigos desordenados juntos: caída de la AUPRC (XGBoost / Random Forest / LASSO) | 14,9 / 13,7 / 17,3 % | 15,8 / 15,6 / 22,5 % | 19,3 / 13,2 / 19,4 % | 18,4 / 16,1 / 25,5 % |
  | Puesto que ocuparía ese bloque entre las candidatas | 1.º / 1.º / 1.º | 3.º / 1.º / 1.º | 1.º / 1.º / 1.º | 2.º / 1.º / 1.º |
  | Puesto del mejor código solo | 11.º / 16.º / 8.º | 12.º / 15.º / 6.º | 16.º / 19.º / 8.º | 13.º / 16.º / 6.º |
  | Entrenar sin ningún código: caída de la AUPRC | 4,4 / 4,4 / 5,1 % | 6,0 / 6,9 / 11,1 % | 3,5 / 3,5 / 5,6 % | 5,8 / 5,9 / 9,3 % |

  Como un solo bloque, los códigos quedarían primeros en 10 de las 12 tablas. Cada uno por separado pesa poco: en XGBoost de `REING_30D`, el mejor, Z37.0, pesa 0,64 % y queda 16.º, cuando la 10.ª candidata, ESTADIA, pesa 2,17 %. En los árboles, el mejor código queda entre los puestos 11 y 19; en el LASSO, entre el 6 y el 8 (51.23, 73.59 y O00.9), pero como los árboles no lo ponen entre sus diez primeros, no junta los dos votos.
- **Por qué uno a uno:**

  | Razón | Detalle |
  |---|---|
  | La propuesta | En la Etapa 3, la codificación CIE-10 de diagnósticos y procedimientos, «como indicadores binarios, genera miles de variables», y el filtro las evalúa una por una; la Etapa 6 selecciona entre esas variables. La pregunta que la tesis le hace a los códigos es cuál importa |
  | La lectura clínica | Es la misma razón que dio el informe de avance 7 para preferir la lista A a la agrupada, como pidió el profesor guía (pendientes de la bitácora de la 3.2): en `REING_30D`, E11.9 tiene 8,3 % de reingreso y E11.5, 14,8 %. Un bloque de todos los diagnósticos no distingue entre ellos |
  | El tamaño | Un bloque no es una variable que se pueda nombrar ni registrar aparte: es la codificación clínica entera (en `REING_30D`, 282 diagnósticos y 142 procedimientos). Dentro del subconjunto devolvería cientos de columnas, al revés de la reducción que busca la Etapa 6 |
  | Lo que ya está resumido | Lo esencial de esos códigos entra al subconjunto resumido: CDM y PESO_GRD salen del GRD, que se asigna con los diagnósticos y los procedimientos, y ESPECIALIDAD_INTERVENCION describe la intervención. Por eso, entrenar sin ningún código cuesta de 3,5 % a 6,9 % en los árboles, mucho menos que desordenarlos en esos mismos modelos (13,2 % a 19,3 %): cuando el modelo puede volver a aprender, las otras variables cubren casi todo. Además, desordenar cientos de códigos a la vez crea combinaciones que no existen, como un parto en un hombre, que es la limitación declarada en D85 (Hooker, Mentch y Zhou, 2021) |
  | La decisión 1 del profesor | Cambiar ahora la unidad redefiniría el subconjunto estable después de ver los resultados, y el profesor guía pidió evaluarlo tal como se definió. Con bloques, además, el K10 que ajusta el script 25 (D87) quedaría desactualizado |

- **Cómo se informa:** En el informe de avance 8, la conclusión dice «ningún código por separado entra al subconjunto estable, aunque en conjunto los códigos pesan tanto como la primera variable», con la tabla de arriba. Queda declarado como limitación que el subconjunto no lleva la información repartida entre los códigos, y que eso puede explicar parte de la pérdida del LASSO, que es el modelo que más usa códigos sueltos (su mejor código queda entre el 6.º y el 8.º puesto).
- **Alternativas descartadas:** (1) Dos bloques, diagnósticos y procedimientos, que compiten en la votación: otra medición de la importancia, otra votación y, si cambiara el K10, rehacer esa parte del script 25 (de 1 a 2 días de servidor); además, redefiniría el subconjunto después de ver los resultados. (2) Medir los dos bloques solo para informar, sin que voten: diría si el peso está en los diagnósticos o en los procedimientos, sin cambiar el subconjunto (un script chico y medio día de servidor, después del 25). Se puede agregar si el profesor guía lo pide.
- **Evidencia:** `reportes/23_importancias.csv` (las candidatas de tipo CODIGO y la fila CODIGOS de cada modelo, con hospital), `reportes/22_comparaciones.csv` (las filas SIN_CODIGOS) y `data/processed/listas_codigos.parquet` (la lista A de todo el desarrollo, por bloque), leídos con un programa de solo lectura el 21 de diciembre de 2026.
- **Visto bueno:** La persona a cargo de la tesis la aprobó el 21 de diciembre de 2026 («Sí, apruébala si es lo que el profesor recomienda hacer»). Se le aclaró que el profesor guía da las dos opciones como válidas y que esta es la primera que nombra, y aprobó pasarla a la bitácora el mismo día («Sí, pásala»).
- **Precisa a:** D76, en la unidad con que compiten los códigos, y D80, en qué compite en la votación.
- **Completa a:** H51, en lo que pesan los códigos juntos.
- **Estado:** Adoptada. Aprobada por el profesor guía el 30 de diciembre de 2026, en su revisión del informe de avance 8 (decisión 4). Pidió que la conclusión se escriba siempre como «ningún código por separado».

---

### D90 · 2026-12-21 · El Random Forest sigue con 20 combinaciones, y los bordes de los rangos se revisan después del script 25
- **Actividad:** 3.3 (responde a la observación 5 de la revisión del profesor guía del 19 de diciembre de 2026; H54)
- **Lo que pidió el profesor guía:** El LASSO probó 19 valores, el Random Forest 20 combinaciones y XGBoost 50, y el informe compara después los modelos entre sí. Pidió darle al Random Forest las mismas combinaciones que a XGBoost o justificar la diferencia, mostrar los rangos de búsqueda y, si un valor elegido queda en un extremo del rango, como los 1.500 árboles de XGBoost, ampliar el rango. (Leyó también que cada modelo eligió con un criterio distinto; el Random Forest y XGBoost eligen con la misma regla, H54.)
- **Decisión:** El Random Forest sigue con 20 combinaciones (D72), con la justificación de abajo. Los rangos de D71 a D73, y dónde cae cada elegida, se muestran en el informe de avance 8. Los bordes que tocan las elegidas se revisan cuando termine el script 25, con las combinaciones y la regla que se fijan aquí.
- **Los rangos y las elegidas:** Las elegidas del script 20 (H48):

  | Modelo | Perilla | Rango | Elegidas | ¿En un borde? |
  |---|---|---|---|---|
  | LASSO | C | 19 valores, de 0,000001 a 1 | 0,00464 en las de 7 días y 0,00215 en las de 30 | No |
  | Random Forest | Hoja mínima | 1 a 1.000, en escala logarítmica | 15 (`REING_7D`), 19 (`REING_7D_CDM`) y 12 (las de 30 días) | No |
  | Random Forest | Columnas por pregunta | La raíz, el doble o el triple | El doble en `REING_7D` y el triple en las otras tres; la mejor de cada definición usa siempre el triple | Sí: el triple es el máximo |
  | Random Forest | Casos por árbol | Todos o la mitad | La mitad en `REING_7D` y todos en las otras tres | Todos es el máximo posible: no se puede ampliar |
  | XGBoost | Árboles | 100 a 1.500 | 990 en las de 7 días y 1.500 en las de 30 | Sí, en las de 30 días |
  | XGBoost | Tasa de aprendizaje | 0,01 a 0,3, en escala logarítmica | 0,0188 y 0,0288 | No |
  | XGBoost | Profundidad | 3 a 10 | 9 y 10 | Sí, en las de 30 días |
  | XGBoost | Peso mínimo por hoja | 1 a 100, en escala logarítmica | 4,14 y 2,32 | No |
  | XGBoost | Casos por árbol | 0,5 a 1 | 0,629 y 0,838 | No |
  | XGBoost | Columnas por árbol | 0,3 a 1 | 0,667 y 0,481 | No |

- **Lo que muestran las 20 combinaciones del Random Forest:** De los 20 sorteos (`20_combinaciones.csv` y `20_ajuste.csv`), 13 usan la mitad de los casos por árbol, que queda en promedio de 7,5 % a 7,7 % bajo la mejor de su definición, y 7 usan todos, de 1,9 % a 2,9 % bajo la mejor. Solo 3 cayeron en el triple de la raíz con todos los casos (RF03 con hoja 320, RF04 con hoja 12 y RF13 con hoja 19), y RF04 o RF13 es la mejor en las cuatro definiciones. Arriba la superficie es plana: la segunda mejor queda de 0,10 % a 0,41 % bajo la mejor (en XGBoost, de 0,48 % a 0,90 %).
- **Por qué 20 en el Random Forest:**

  | Razón | Detalle |
  |---|---|
  | Un espacio más chico | El Random Forest tiene tres perillas, y dos de ellas solo dan seis combinaciones (tres de columnas por dos de casos); XGBoost tiene seis, casi todas continuas. Las 50 de XGBoost se eligieron por ese espacio más grande (D73; Bergstra y Bengio, 2012). Con el mismo argumento, 20 sorteos dan 64 % de probabilidad de caer en el 5 % mejor del espacio y 50 dan 92 %; pero en el Random Forest la mejor zona está en el borde del rango, y ningún sorteo dentro del rango puede ir más allá: eso lo responde la revisión de los bordes |
  | La cima es plana | Lo esperable de 30 sorteos más es ganar del orden de la distancia entre las dos mejores, de 0,1 % a 0,4 %, del tamaño del optimismo de elegir con los mismos pliegues (D70 y H54). Como cada opción se sortea con la misma probabilidad, de esos 30 unos 15 caerían en la mitad de los casos y solo unos 5 en la zona de las mejores, el triple con todos los casos |
  | Ningún veredicto compara modelos | Cada comparación de la actividad se hace dentro de un mismo modelo y con el mismo protocolo en los dos lados (D79 y D87). Las comparaciones entre modelos se informan como descripción |
  | El modelo para SHAP | La única comparación entre modelos que usa la propuesta es elegir el de mejor desempeño para SHAP (Etapa 8): con las elegidas, XGBoost le saca al Random Forest 4,7 %, 5,0 %, 3,5 % y 4,5 % de AUPRC (`REING_7D`, `REING_7D_CDM`, `REING_30D` y `REING_30D_CDM`, sin parear), unas diez veces lo que el Random Forest podría ganar |
  | El costo | 30 combinaciones más serían unos 2 días de servidor con la A y, como el protocolo debe ser el mismo para cada conjunto (observación 1), unos 5 más en el script 25 |

- **La revisión de los bordes:** Cuando termine el script 25, con la A de cada vuelta, con hospital, en los mismos cinco pliegues y con las mismas reglas de D72 y D73 para todo lo demás:

  | Modelo | Dónde | Combinaciones nuevas |
  |---|---|---|
  | Random Forest | Las cuatro definiciones | El cuádruple y el quíntuple de la raíz, cada uno con hoja 12 y 19 y todos los casos: 4 por definición |
  | XGBoost | `REING_30D` y `REING_30D_CDM` | Los demás valores de XGB21, con 2.000 y 3.000 árboles y profundidad 10, y con 1.500, 2.000 y 3.000 árboles y profundidad 12: 5 por definición |

  Son 26 combinaciones. Tiempo estimado con el servidor libre: unas 25 horas el Random Forest (el triple tardó en total unas 8 horas en las cuatro definiciones con RF04 y RF13) y unas 2 a 3 el XGBoost; con carga de otro usuario, bastante más. Las corre un script nuevo, que se diseña aparte.
- **La regla, escrita antes de correr:**

  | Resultado | Qué se hace |
  |---|---|
  | Ninguna combinación nueva supera la AUPRC de la elegida por más de un error estándar (el de la mejor combinación de esa variable y modelo, D82) | El rango queda como está, y se informa que se amplió y no cambió la elegida |
  | Alguna la supera por más de un error estándar | Se lleva al profesor guía antes de cambiar nada, porque cambiar una elegida obliga a rehacer los scripts 21 a 25 |

  En esta revisión no se aplica el desempate por la pendiente: solo cuenta si la AUPRC sube más de un error estándar. Lo mismo, con la misma regla, se hace después con las elegidas del script 25 que caigan en un borde.
- **Alternativas descartadas:** (1) 50 combinaciones en el Random Forest, con la A y en los conjuntos del script 25: cerca de una semana más de servidor, para una ganancia esperada del tamaño del optimismo, y sin mirar más allá del borde. (2) Solo justificar, sin revisar los bordes: el profesor guía escribió que, si el elegido queda en un extremo, el rango debe ampliarse.
- **Evidencia:** `reportes/20_combinaciones.csv` y `reportes/20_ajuste.csv`, leídos con un programa de solo lectura el 21 de diciembre de 2026.
- **Visto bueno:** La persona a cargo de la tesis la aprobó el 21 de diciembre de 2026 («Sí, apruébala»), y pasarla a la bitácora el mismo día («Sí, pásala»).
- **Precisa a:** D72, en el número de combinaciones del Random Forest, y D72 y D73, en los bordes de sus rangos.
- **Completa a:** H54, en los bordes.
- **Estado:** Adoptada. Aprobada por el profesor guía el 30 de diciembre de 2026, en su revisión del informe de avance 8: las 20 combinaciones del Random Forest se aceptan (decisión 4), y el rango no se amplía más (decisión 3). En los seis casos de la lista sin filtro en que mejoró una combinación de más allá del borde (H58) pidió usar esa, con sus intervalos exactos; en el de las cinco variables se deja la elegida.

---

### H55 · 2026-12-21 · Los códigos que entran solo sin hospital: tres reemplazan en parte al hospital y ocho entran porque queda un lugar libre
- **Actividad:** 3.3 (responde a la decisión 2 de la revisión del profesor guía del 19 de diciembre de 2026, que pidió medir si los códigos que entran sin hospital distinguen hospitales; H54)
- **Qué se midió:** Los 11 códigos que, en la votación sin hospital (H52), entran con k = 30 o antes y con hospital no entran, o entran más tarde. Con todos los casos del desarrollo con dato en cada definición, dos medidas:

  | Medida | Cómo se calcula | Qué diría |
  |---|---|---|
  | Concentración | La parte de los casos del código que está en los 5 hospitales que más lo usan, dividida por la parte de todos los casos que tienen esos mismos 5 hospitales | Si el código distingue hospitales, su número de veces es alto. Como referencia, los 32 códigos que entran con hospital tienen una mediana de ×1,55 (de ×1,0 a ×3,6) |
  | Importancia sin hospital | La importancia de cada modelo sin hospital menos la importancia con hospital (script 23, H51), en errores estándar de la de con hospital | Si el código reemplaza al hospital, su importancia sube cuando el hospital no está; si no, casi no cambia |

- **Los 11 códigos:**

  | Definición | Código | Casos | Hospitales con 10 casos o más | Sus casos en sus 5 hospitales principales | Casos de esos 5 entre todos | Veces | Cambio de la importancia, en errores estándar (XGBoost / Random Forest / LASSO) |
  |---|---|---|---|---|---|---|---|
  | `REING_7D` | 73.59, otro parto asistido manualmente | 265.132 | 61 | 21,6 % | 15,4 % | ×1,4 | −0,2 / +0,7 / −0,7 |
  | `REING_7D` | 99.23, inyección de esteroides | 432.626 | 72 | 21,0 % | 12,4 % | ×1,7 | +0,6 / +1,7 / +0,3 |
  | `REING_7D` | 99.26, inyección de tranquilizante | 403.174 | 72 | 50,7 % | 13,7 % | ×3,7 | +2,1 / −0,2 / +5,3 |
  | `REING_7D` | P07.3, otros recién nacidos pretérmino | 31.941 | 57 | 22,6 % | 16,3 % | ×1,4 | −1,5 / −1,2 / 0,0 |
  | `REING_7D_CDM` | 51.23, colecistectomía laparoscópica | 112.574 | 69 | 16,2 % | 16,9 % | ×1,0 | +1,8 / +0,3 / +0,3 |
  | `REING_7D_CDM` | O21.0, hiperémesis gravídica leve | 2.617 | 50 | 27,8 % | 13,6 % | ×2,1 | +0,2 / −0,7 / +0,1 |
  | `REING_7D_CDM` | Z35.8, supervisión de otros embarazos de alto riesgo | 10.276 | 47 | 75,6 % | 13,0 % | ×5,8 | +3,1 / +2,1 / +0,6 |
  | `REING_30D` | C91.0, leucemia linfoblástica aguda | 8.710 | 28 | 53,5 % | 13,5 % | ×4,0 | +3,4 / +1,5 / +0,4 |
  | `REING_30D` | O34.3, atención materna por incompetencia del cuello uterino | 11.973 | 56 | 23,6 % | 12,3 % | ×1,9 | +0,6 / −0,0 / −0,0 |
  | `REING_30D_CDM` | O00.9, embarazo ectópico no especificado | 4.213 | 53 | 30,8 % | 15,3 % | ×2,0 | 0,0 / −0,1 / +0,3 |
  | `REING_30D_CDM` | O21.1, hiperémesis gravídica con trastorno metabólico | 1.178 | 33 | 27,5 % | 11,2 % | ×2,5 | +1,2 / −0,5 / +0,1 |

- **Lo que muestran:** Tres códigos destacan en las dos medidas a la vez. Z35.8 se concentra 5,8 veces y, sin hospital, su importancia en el Random Forest pasa de 0,14 % a 0,44 % (+2,1 errores estándar) y en XGBoost sube 3,1. C91.0 se concentra 4,0 veces, solo 28 hospitales tienen 10 casos o más, y en XGBoost sube 3,4. 99.26 se concentra 3,7 veces y en el LASSO pasa de 0,08 % a 0,24 % (+5,3). Los otros ocho se reparten como los códigos que entran con hospital (de ×1,0 a ×2,5) y su importancia cambia menos de 2 errores estándar, casi siempre menos de 1. La concentración sola no basta para hablar de reemplazo: dos códigos que entran con hospital también se concentran (99.25 y 99.28, ×3,6).
- **Por qué entran los otros ocho:** Con hospital, HOSPITAL ocupa uno de los lugares altos de cada modelo (del 4.º al 10.º en XGBoost, del 9.º al 13.º en el Random Forest y del 6.º al 8.º en el LASSO). Sin él, las candidatas que estaban debajo suben un puesto, y entran las que estaban justo bajo el corte: nueve de los once entran exactamente con k = 30, y los otros dos un paso antes (P07.3 con k = 15 en vez de 20 y O21.1 con 25 en vez de 30). Es el borde que, según H50, depende de diferencias del tamaño del error.
- **Lectura:** Sin hospital, la selección repite casi entera la principal: el núcleo común es el mismo sin HOSPITAL, y el subconjunto estable de cada definición cambia a lo más en una variable (H52). De los códigos que entran hasta k = 30, tres reemplazan en parte al hospital. En C91.0 hay una razón clínica (la leucemia infantil se trata en centros especializados); en Z35.8 y 99.26 lo probable es la costumbre de codificación de unos pocos hospitales. Los demás entran porque queda un lugar libre.
- **Consecuencia:** Nada cambia en el análisis principal ni en el subconjunto. En el análisis de sensibilidad sin hospital (decisión 2 y D88), esos tres códigos se informan como reemplazo parcial del hospital, y el informe de avance 8 dice qué códigos cambian sin hospital y por qué, con esta tabla.
- **Evidencia:** programas de solo lectura del 21 de diciembre de 2026, con `reportes/24_votacion.csv`, `reportes/23_importancias.csv`, `data/processed/modelos_casos.parquet` y `data/processed/modelos_codigos.parquet`.
- **Visto bueno:** La persona a cargo de la tesis aprobó prepararlo el 21 de diciembre de 2026 («Sí, prepárala») y pasarlo a la bitácora el mismo día («Sí, pásala»).
- **Completa a:** D55 (bitácora de la 3.1) y H52, en la comparación con y sin hospital, y H54, en la decisión 2.

---

### D91 · 2026-12-22 · El script 27: XGBoost con un procesador por ajuste
- **Actividad:** 3.3 (la corrida del script 25, D87; no cambia ningún análisis)
- **Por qué:** El script 25 entrena XGBoost una combinación tras otra y reparte cada ajuste entre 50 procesadores. En cada nivel de cada árbol, los 50 se esperan entre sí. Con el servidor libre eso es rápido, pero cuando otro usuario lo llena, siempre hay uno que llega tarde. En la segunda corrida del script 23, una vuelta de `REING_30D` pasó de 1 minuto a 32 (H51). En la mañana del 22 de diciembre la carga del servidor era de 175 en 128 procesadores. A ese ritmo, a XGBoost le faltaban entre 17 y 20 días para los subconjuntos y otros 14 a 16 para las listas de referencia. En la noche la carga había bajado a entre 63 y 95, contando la propia corrida, pero puede volver a subir en cualquier momento. Y aun con el servidor libre, el 25 tardaría unas 19 horas en los subconjuntos y 20 en las listas, y el 27, unas 4 en cada parte si cada ajuste tiene un procesador para él solo (son estimaciones gruesas). El LASSO y el Random Forest casi no se frenan, porque cada procesador hace su parte sin esperar a los demás.
- **Qué hace:** `scripts/27_xgboost_en_procesos.py` hace los mismos ajustes de otra manera: cada uno con un solo procesador, y hasta 50 a la vez, cada cual en su propio proceso, como ya corre el LASSO (D83). Es como pasar de 50 personas armando juntas cada mesa, que se esperan en cada paso, a 50 personas que arman cada una la suya.

  | Parte | Cómo |
  |---|---|
  | Lo que no cambia | Las combinaciones, los conjuntos, los pliegues, la semilla, las matrices, las verificaciones y el formato de cada tabla: usa las funciones de los scripts 17, 20, 21 y 25. El script 25 no se toca, y sigue calculando las métricas, las elecciones y los veredictos |
  | Control | Antes de entrenar nada, la combinación que el script 20 eligió para cada variable con la lista A se entrena otra vez con un procesador, en las cinco vueltas: 20 ajustes. Cada probabilidad se compara con la que el script 20 guardó con 50 procesadores. Si alguna difiere en más de 10⁻¹², el control no pasa y el script no entrena nada |
  | Ajuste | Las combinaciones de XGBoost que le faltan al 25, todas las de una variable a la vez, las más largas primero. Cada proceso devuelve los valores de su modelo y las medidas de la matriz que recibió, y se comprueba que sean los de su combinación, su conjunto y su vuelta. Cada combinación se guarda apenas tiene sus cinco vueltas |
  | Salida | Las tablas que dejaría el 25, en la misma carpeta. Cada una dice en su detalle que la entrenó este script, con un procesador, y cuánto tiempo de procesador usó. Además, las predicciones del control en `data/processed/predicciones_3.3/control_27/`, fuera de Git, y `reportes/27_control.csv` y `27_xgboost_en_procesos.md` |
  | Etapas | `control`, `ajuste` (con `--conjuntos` y `--variables`) y `reporte`. Si se corta, el mismo comando sigue con lo que falta. No agrega parámetros |

- **Por qué se puede:** H47 midió que, con todos los casos, XGBoost da las mismas probabilidades con 50, 40 y 1 procesadores, pero lo midió en una sola vuelta. En el portátil, con una muestra chica, sí cambiaban. Por eso el control va antes de todo y en las 20 vueltas, y no se da por sabido.
- **La prueba:** `pruebas/verificar_27_xgboost_en_procesos.py` revisa por otro camino lo propio de este script; lo demás de cada tabla lo sigue revisando la prueba del 25, que también compara el K10, el núcleo, la sin filtro y las más frecuentes con lo que entrenó el script 21 con 50 procesadores. Son 14 comprobaciones, la última, que la prueba corrió entera, sin errores:

  | Parte | Qué revisa |
  |---|---|
  | 1. Versión y parámetros | Las tablas son la versión registrada, los parámetros coinciden con una segunda transcripción y las combinaciones del control son las que el script 20 marcó ELEGIDA |
  | 2. Control | Una tabla por variable, hecha con los scripts de ahora y frente a la tabla del script 20 de ahora, con sus casos y sus pliegues; las diferencias se calculan otra vez, caso por caso |
  | 3. El CSV | `27_control.csv` dice lo mismo que se calcula aquí |
  | 4. Tablas | Están todas las combinaciones de los conjuntos revisados; las de este script dicen cómo se entrenaron, y ninguna es anterior al control |
  | 5. Repetición | Una vuelta del control y tres ajustes sorteados, entrenados otra vez uno tras otro, con un modelo armado en la prueba y las respuestas de validación desordenadas, dan las probabilidades guardadas |

- **Los errores puestos:** Para comprobar que se detectan, en la copia con la muestra. Unos los debe detectar la prueba; otros, el propio script, que tiene que detenerse sin guardar la tabla:

  | Error puesto | Quién lo detecta y con qué |
  |---|---|
  | Una predicción del script 20 distinta; el control con 2.000 probabilidades cambiadas | La prueba: la comparación caso por caso |
  | El control con un caso de menos; el pliegue de 10 casos, cambiado | La prueba: los casos del control |
  | Falta una tabla del control | La prueba: las tablas del control |
  | Un control hecho con otra versión del script | La prueba: con qué se hizo el control |
  | Falta una vuelta en `27_control.csv`; una diferencia cambiada en `27_control.csv` | La prueba: el CSV |
  | Una tabla que dice 50 procesadores por ajuste; una con 30 veces más tiempo de procesador que de reloj; una hecha con otra versión del script | La prueba: cómo dice cada tabla que se entrenó |
  | Falta la tabla de una combinación | La prueba: están todas |
  | Una tabla anterior al control | La prueba: ninguna es anterior |
  | Otra elegida en los parámetros | La prueba: las combinaciones del control |
  | Una combinación entrenada con otra profundidad, aunque diga la suya | La prueba: la repetición |
  | Falta el control de una variable; un control que difiere | El script: no entrena nada |
  | El control entrenado con otra profundidad | El script: el control no pasa |
  | Dos vueltas que llegan con el nombre cambiado; un ajuste que recibe también el pliegue de validación | El script: el modelo o la matriz no son los suyos |

- **La prueba en bioserver5:** Como los scripts 20 a 25, con un kit, en una carpeta aparte, `~/Tesis_Javiera/prueba_27`, con un solo procesador y junto a la corrida oficial del 25. Con la muestra del 2 % de los pacientes y una grilla corta (2 valores de C, una combinación del Random Forest y 3 de XGBoost) y, al final, con todos los casos. Antes se ensayó entero en el portátil con un proyecto inventado. Corrió el 22 de diciembre de 2026, en dos partes, de 10:22 a 11:52 y de 20:50 a 20:56, y sus 21 pasos quedaron con código 0:

  | Qué | Resultado |
  |---|---|
  | La muestra y las elegidas del 20 | 50.182 pacientes, 66.993 casos y 1.181.647 pares, los de las pruebas anteriores; LR01, RF01 y XGB01 en las cuatro definiciones |
  | El control | Las 20 vueltas dan las probabilidades del script 20 |
  | El 27 frente al 25 | Las 30 combinaciones de XGBoost de los subconjuntos, entrenadas por los dos: 1.838.475 probabilidades, todas iguales. Las 4 verificaciones de su reporte, bien |
  | La segunda corrida | Con dos tablas quitadas, entrenó solo esas dos y dieron lo mismo; las otras 28 no cambiaron |
  | Las pruebas | Las 22 comprobaciones de la del 25 que tocan a XGBoost, en 6 segundos, y las 14 de la del 27, en 12 |
  | Los errores puestos | Detectó los 20, en 2,3 minutos; la prueba sin cambios pasó antes y después |
  | El relevo, en seco | Las 10 situaciones, bien. El proceso de la corrida oficial del 25 era el mismo antes y después |

  Con todos los casos se entrenó la vuelta 1 de la combinación elegida en cada definición, con un procesador, y se comparó con lo que guardó el script 20 con 50:

  | Definición | Combinación | Casos comparados | Mayor diferencia | Minutos de procesador, con uno | Minutos, con 50 |
  |---|---|---|---|---|---|
  | `REING_7D` | XGB20 | 669.548 | 0 | 7,4 | 0,6 |
  | `REING_7D_CDM` | XGB20 | 571.258 | 0 | 6,0 | 0,6 |
  | `REING_30D` | XGB21 | 655.176 | 0 | 11,0 | 1,5 |
  | `REING_30D_CDM` | XGB21 | 558.765 | 0 | 9,0 | 0,7 |

  Con esos tiempos, los subconjuntos pedirían unas 194 horas de procesador y las listas, 204: cerca de 4 horas cada parte con 50 ajustes a la vez, si cada uno tuviera un procesador para él solo, y más con el servidor lleno.

  En la primera parte del kit, el paso de las métricas terminó con un error, y por eso no corrieron las pruebas ni los errores puestos. Fallaron solo dos tablas, las del LASSO en las dos definiciones de 7 días, y solo en la verificación de la calibración. La causa era la grilla del kit y no el script: C = 0,0001 y 0,001 penalizan demasiado con el 2 % de los casos, y con un LASSO que casi no distingue a los pacientes la calibración no siempre tiene solución. En la segunda parte se cambiaron por 0,01 y 0,1, se entrenó otra vez solo ese LASSO y todo pasó. La corrida oficial no tiene ese problema: el 25 ya midió los 12 modelos completos sin fallas.
- **La corrida oficial:** Con `lanzar_27.sh`, dentro de tmux, que releva al lanzador del 25. Espera a que el 25 termine el Random Forest de los subconjuntos y llegue a XGBoost, detiene ese proceso y sigue su cadena, en el mismo orden y en el mismo `salida_cadena_25.txt`: el control, XGBoost de los subconjuntos, las métricas y la prueba, el LASSO, el Random Forest y XGBoost de las listas, las métricas y las pruebas de todo. Lo guardado por el 25 queda; a lo más se pierde la combinación que estaba a medias. Si el control no pasa, o falla algo de XGBoost, sigue lo que no depende de él y después se decide.
- **Lo que falta:** La corrida oficial y una entrada con los resultados del script 25.
- **Visto bueno:** La persona a cargo de la tesis pidió escribir el script el 22 de diciembre de 2026 («si escribelo»), y pasarlo al proyecto el mismo día («Sí, pásalo»), después de la prueba en bioserver5.
- **Precisa a:** D87, en cómo se entrena XGBoost y en el lanzador que termina su corrida oficial.
- **Evidencia:** el resumen de la prueba en bioserver5 (`salidas/resumen.txt` en `~/Tesis_Javiera/prueba_27/`), que pegó la persona a cargo el 22 de diciembre de 2026. El script y su prueba se copiaron al proyecto idénticos por SHA-256 a los del kit (`65f04419…9be9` y `929503a0…6d77`).
- **Estado:** Adoptada. Pendiente de validar con profesor guía.

---

### D92 · 2026-12-23 · El script 26: qué se prueba más allá de los bordes y cómo
- **Actividad:** 3.3 (responde a la observación 5 de la revisión del profesor guía del 19 de diciembre de 2026; D90 y H54)
- **Por qué:** El script 20 buscó la mejor combinación de cada modelo dentro de unos rangos. En algunas perillas, la elegida quedó en un extremo del suyo: XGB21, la elegida de XGBoost en las de 30 días, usa 1.500 árboles y profundidad 10, los dos máximos que se probaron. Cuando pasa eso no se sabe si más allá habría algo mejor, porque nadie miró. D90 decidió mirar y fijó la regla para decidir. Esta entrada dice cuándo un valor está en un extremo, qué combinaciones se prueban y cómo se entrenan.
- **Cuándo un valor está en un extremo:** Si la perilla tiene opciones contadas (las columnas por pregunta y los casos por árbol del Random Forest), cuando es la menor o la mayor. Si es un número dentro de un rango, cuando cae en el 5 % final, medido en la escala con que se sorteó. Con ese margen, 1.473 árboles cuentan como el extremo de 1.500; es la única combinación de las 50 de XGBoost que el margen agrega.
- **Qué hace:** `scripts/26_bordes.py`, solo con el conjunto de desarrollo:

  | Parte | Cómo |
  |---|---|
  | De dónde parte | Con la lista A, de las que fijó D90: RF04 y RF13 en las cuatro definiciones, RF12 en `REING_7D` y XGB21 en las dos de 30 días. En los conjuntos del script 25, de la elegida de cada conjunto y modelo y, si es otra, también de la de mayor AUPRC |
  | Qué valores prueba | En el Random Forest, 4 y 5 veces la raíz de columnas por pregunta (o la mitad de la raíz, si quedó abajo) y un cuarto de los casos por árbol. En XGBoost, 2.000 y 3.000 árboles, y profundidad 12 (o 2, si quedó abajo). En el LASSO, C = 2,15 y 4,64 |
  | Qué combinaciones | Cada perilla que está en un extremo prueba, además de su valor, los de ese lado, y se prueban todas las mezclas. Lo demás queda como en la partida |
  | Cómo entrena | Igual que antes: los mismos cinco pliegues, con hospital y sin ponderar, con las funciones de los scripts 17, 20, 21 y 25. El Random Forest y el LASSO, una combinación tras otra; XGBoost, como en el script 27 (D91), con un procesador por ajuste y varios ajustes a la vez |
  | Un atajo en XGBoost | XGBoost agrega los árboles uno tras otro: los primeros 2.000 árboles de un modelo de 3.000 son el modelo de 2.000. Por eso las combinaciones que solo difieren en el número de árboles salen de un solo entrenamiento, el más largo. Como control, ese mismo modelo leído hasta los 1.500 árboles tiene que dar las probabilidades que guardó el script 20 con XGB21. Si difieren en más de 10⁻¹², el script se detiene y no guarda nada |
  | La regla | La de D90. La vara es la AUPRC de la elegida más un error estándar de la mejor combinación anterior. Si ninguna nueva la pasa, el rango queda como está; si alguna la pasa, se lleva al profesor guía antes de cambiar nada |
  | Salida | Las predicciones de cada combinación en `data/processed/predicciones_3.3/bordes/`, fuera de Git, y `reportes/26_bordes.csv`, `26_decisiones.csv`, `26_rangos.csv`, `26_registro.csv` y `26_bordes.md` |
  | Etapas | `A` (la lista A), `conjuntos` (las elegidas del script 25, cuando ya están todas) y `reporte`. Si se corta, el mismo comando sigue con lo que falta |

- **Las combinaciones de la lista A:** Son 27, y no 26 como dice D90: faltaba contar la de RF12, que usa la mitad de los casos por árbol, la menor de sus dos opciones.

  | Definición | Random Forest | Su vara | XGBoost | Su vara |
  |---|---|---|---|---|
  | `REING_7D` | RF04 y RF13 con 4 y 5 veces la raíz, y RF12 con un cuarto de los casos (5) | 0,07172 | Ninguna: XGB20 no quedó en un extremo | — |
  | `REING_7D_CDM` | RF04 y RF13 con 4 y 5 veces la raíz (4) | 0,06544 | Ninguna | — |
  | `REING_30D` | RF04 y RF13 con 4 y 5 veces la raíz (4) | 0,18490 | XGB21 con 2.000 y 3.000 árboles y profundidad 10, y con 1.500, 2.000 y 3.000 y profundidad 12 (5) | 0,19143 |
  | `REING_30D_CDM` | RF04 y RF13 con 4 y 5 veces la raíz (4) | 0,14148 | XGB21, las mismas cinco | 0,14785 |

  Por ejemplo, en `REING_30D` la elegida de XGBoost tiene una AUPRC de 0,19101 y el error estándar es de 0,00041: para llevar algo al profesor guía, una combinación nueva tiene que pasar de 0,19143, un 0,22 % más.
- **Un cuidado, escrito antes de ver resultados:** En el Random Forest de `REING_7D` la elegida (RF12: 0,07137) no es la de mayor AUPRC (RF13: 0,07166), y la vara queda apenas sobre esta última: basta un 0,08 % más que RF13 para pasarla. Si ahí alguna la pasa, se lleva igual al profesor guía, pero con ese dato, porque puede ser solo ruido.
- **Los conjuntos del script 25:** Se revisan después y con la misma regla, porque primero tienen que estar sus elegidas. Cuántas combinaciones serán depende de cuáles queden en un extremo; en el Random Forest es lo más probable, porque 18 de sus 20 combinaciones tienen alguna perilla en uno que se puede ampliar.
- **La prueba:** `pruebas/verificar_26_bordes.py` revisa por otro camino, con las reglas y las medidas escritas otra vez. Son 20 comprobaciones con la lista A y, cuando están los conjuntos, una más por cada modelo que tenga combinaciones nuevas en ellos, o sea hasta 23:

  | Parte | Qué revisa |
  |---|---|
  | 1. Versión y parámetros | Las tablas son la versión registrada y los parámetros coinciden con una segunda transcripción |
  | 2. Las combinaciones | Las elegidas y las mejores de los scripts 20 y 25, y que estén las combinaciones que da la regla y ninguna otra |
  | 3. Cada tabla | Su información, el conjunto con que se entrenó, los scripts que la hicieron, sus casos y pliegues, de qué entrenamiento salió y cuántos procesadores usó cada ajuste |
  | 4. Las medidas y la regla | La AUPRC, el AUROC, el error estándar y la calibración, calculados otra vez desde las predicciones; la vara y el resultado de cada caso; y dónde cae cada elegida en su rango |
  | 5. Repetición | Unos pocos ajustes, entrenados otra vez con las respuestas de validación desordenadas, dan lo guardado: una partida y una nueva del Random Forest y una de XGBoost en la lista A, y una nueva de cada modelo en los conjuntos. La de XGBoost se entrena aparte, solo con sus árboles, y así comprueba el atajo |

- **Los errores puestos:** 29, en la copia con la muestra. Unos los debe detectar la prueba y otros, el propio script, que tiene que detenerse sin guardar la tabla:

  | Error puesto | Quién lo detecta y con qué |
  |---|---|
  | Otros valores, otra partida u otro número de procesadores en la información de una tabla | La prueba: la información de cada tabla |
  | Falta una tabla; sobra una combinación que la regla no da | La prueba: las combinaciones de la carpeta |
  | 2.000 probabilidades cambiadas; la AUPRC un 1 % más alta en el CSV | La prueba: las medidas |
  | Un caso de menos; el pliegue de 10 casos, cambiado | La prueba: los casos de cada tabla |
  | La firma de otro conjunto | La prueba: el conjunto de cada tabla |
  | Una de XGBoost que dice salir de su propio entrenamiento | La prueba: de qué entrenamiento salió |
  | Una que dice 50 procesadores por ajuste; una con 30 veces más tiempo de procesador que de reloj | La prueba: los procesadores de cada ajuste |
  | Otras columnas por pregunta en el registro | La prueba: las columnas del Random Forest |
  | Un resultado cambiado; un caso de menos en las decisiones; un extremo mal marcado | La prueba: las decisiones y los rangos |
  | La vara con dos errores estándar; la decisión con la peor combinación nueva | La prueba: la vara |
  | Otra mejor marcada en el script 25 | La prueba: las elegidas y las mejores |
  | Sin la partida de RF12, o hasta 6 veces la raíz, en los parámetros | La prueba: los parámetros |
  | El Random Forest con el triple de la raíz aunque diga el cuádruple; o entrenado también con el pliegue de validación; XGBoost leído con un árbol menos; una predicción del script 20 distinta | La prueba: la repetición |
  | Una partida de XGBoost que no da lo que guardó el script 20; dos vueltas que llegan con el nombre cambiado; un ajuste que recibe también el pliegue de validación | El script: se detiene y no guarda |

- **La prueba en bioserver5:** Como los scripts 20 a 25 y el 27, con un kit, en una carpeta aparte, `~/Tesis_Javiera/prueba_26`, con un solo procesador y junto a la corrida oficial del 25. Con la muestra del 0,5 % de los pacientes de desarrollo y una grilla más corta, que llega hasta las combinaciones de D90: 5 valores de C, las 13 primeras del Random Forest y las 21 primeras de XGBoost. Del 25, tres conjuntos: el K10, el núcleo y las cinco de la hipótesis con tramos. Antes se ensayó entero en el portátil con un proyecto inventado. Corrió el 23 de diciembre de 2026, de 09:38 a 10:42, y sus 17 pasos quedaron con código 0:

  | Qué | Resultado |
  |---|---|
  | La muestra | 12.545 pacientes, 16.554 casos y 292.382 pares caso-código |
  | El lanzador oficial, en seco | Las 14 situaciones, bien. Los lanzadores de la corrida oficial del 25 eran los mismos antes y después |
  | Los scripts 25 y 27 con los 8 parámetros nuevos | Corrieron sin cambios, y el control del 27 pasó en las 20 vueltas |
  | El 26 | 53 combinaciones nuevas entre la lista A y los conjuntos, y las 18 verificaciones de su reporte, bien |
  | El atajo de XGBoost | 3 controles, dos con 1.500 árboles y uno con 1.473: en los tres, la diferencia con lo guardado es 0 |
  | La regla | En 17 casos había algo que ampliar: 16 no pasan la vara y uno sí, el Random Forest del núcleo en `REING_30D_CDM`. La prueba llegó a lo mismo por su cuenta |
  | La segunda corrida | No entrenó nada, y los cuatro CSV quedaron idénticos |
  | La prueba | 20 comprobaciones con la lista A y 23 al final, todas bien |
  | Los errores puestos | Detectó los 29, en 8,1 minutos; la prueba sin cambios pasó antes y después |

  Con una muestra tan chica, las AUPRC no dicen nada de los resultados: solo muestran que el programa funciona. Tampoco dice nada el caso que pasó la vara, pero sirvió para ver funcionar esa parte de la regla.
- **La corrida oficial:** Con `lanzar_26.sh`, dentro de tmux. Espera a que termine entera la cadena del 25, que sigue el 27 (D91), y parte solo. Primero la lista A, XGBoost y después el Random Forest, con su prueba. Si queda bien y la cadena del 25 terminó con su prueba en código 0, siguen los conjuntos y la prueba de todo. Es una estimación gruesa: una o dos horas el XGBoost de la lista A y cerca de un día su Random Forest; los conjuntos, hasta dos días más, según cuántas elegidas queden en un extremo.
- **Alternativas descartadas:** (1) Un entrenamiento por cada combinación de XGBoost, sin el atajo: el doble de tiempo para obtener las mismas probabilidades. (2) Ampliar también las perillas que no quedaron en un extremo: ahí el rango ya cubrió los dos lados.
- **Lo que falta:** La corrida oficial y una entrada con sus resultados.
- **Visto bueno:** La persona a cargo de la tesis pidió diseñarlo y escribirlo el 21 de diciembre de 2026 («Sí, diséñalo» y «Sí, escríbelo»), y pasarlo al proyecto el 23 («si pasalo»), después de la prueba en bioserver5.
- **Precisa a:** D90, en el número de combinaciones de la lista A (27 y no 26), en cómo se entrena XGBoost (D91) y en cuándo un valor está en un extremo.
- **Evidencia:** el resumen de la prueba en bioserver5 (`salidas/resumen.txt` en `~/Tesis_Javiera/prueba_26/`), que pegó la persona a cargo el 23 de diciembre de 2026. El script, su prueba y los parámetros se copiaron al proyecto idénticos por SHA-256 a los del kit (`267bfc9c…33e4`, `2e4a2022…5684` y `de92c0c4…2690`). Las varas salen de `reportes/20_ajuste.csv`.
- **Estado:** Adoptada. Pendiente de validar con profesor guía.

---

### H56 · 2026-12-24 · La prueba de los subconjuntos del script 25 falló en una de sus comprobaciones, por combinaciones del LASSO sin pendiente; ningún resultado cambia
- **Actividad:** 3.3 (la corrida oficial del script 25, D87)
- **La corrida:** El 23 de diciembre de 2026 terminaron en bioserver5 el entrenamiento y las métricas de los subconjuntos con los tres modelos (D87 y D91). Su prueba corrió ese día de 23:15 a 23:20 y terminó con código 1: se cumplieron 23 de sus 24 comprobaciones. La cadena siguió con las listas, porque ese paso no la detiene.
- **Lo que falló:** La comprobación que calcula otra vez las medidas de cada combinación desde sus predicciones: 117 de las 1.156 tablas no calzaron con `25_ajuste.csv`.
- **La causa:** Con las penalizaciones más fuertes de la grilla (C desde 0,000001), el LASSO no deja ninguna variable con peso, o casi ninguna, y le da a cada caso prácticamente la misma probabilidad. La pendiente de calibración dice si los riesgos del modelo se separan tanto como los reales; ahí no hay separación que medir, y no tiene sentido (H48). El script la calcula con la función del 18, que en esos casos puede no llegar a una solución, y la deja en blanco. La prueba usa otro método numérico, que sí llega a un número, aunque no diga nada. Cómo son esos números se ve en una combinación en que el script 20 también llegó a uno: LR05 en `REING_7D_CDM`, con la lista A y sin ninguna variable con peso, quedó con una pendiente de −4,07. Un blanco frente a un número no calza. La prueba del script 20 lo tenía previsto: acepta el blanco si la combinación quedó fuera del límite de D71, y con la lista A lo aceptó en 19 de las 76 combinaciones del LASSO. Al escribir la prueba del 25, esa regla no se copió.
- **Por qué no se vio en los ensayos:** Con pocos casos, el script sí llega a un número, o las probabilidades son exactamente iguales y los dos métodos dejan el blanco.
- **Cómo se comprobó:**

  | Qué | Resultado |
  |---|---|
  | Las combinaciones de los subconjuntos sin pendiente en `25_ajuste.csv`, contadas en el servidor | 117, tantas como las que marcó la prueba: todas del LASSO y todas fuera del límite de D71. En 116, el modelo no usa ninguna variable en ninguna de las cinco vueltas; en la otra usa 0,8 en promedio |
  | Las otras 23 comprobaciones de la misma prueba | Se cumplieron. Entre ellas, la elección hecha otra vez en los 44 conjuntos y modelos; los valores, los intervalos y los veredictos de las 88 filas de `25_comparaciones.csv`, y la vuelta 1 entrenada otra vez en los tres modelos |
  | La prueba corregida, en el portátil, con un proyecto inventado | Con 160 tablas, la versión anterior y la corregida cumplen sus 24 comprobaciones. Con una pendiente en blanco puesta en una combinación del LASSO fuera del límite, la anterior cumple 23 y falla en esta, como en el servidor, y la corregida cumple las 24 e informa que aceptó una |
  | Siete errores puestos a propósito en esa copia | Los detectó todos, siempre en esa comprobación: la pendiente en blanco en la elegida del K10, en otra del LASSO dentro del límite y en una de XGBoost; una pendiente 1 % distinta; una en blanco con el Brier también cambiado, y los dos del kit del script 25 que tocan esta parte (la AUPRC 1 % más alta y 2.000 probabilidades cambiadas) |

- **El arreglo:** `pruebas/verificar_25_ajuste_conjuntos.py` acepta una pendiente en blanco solo si la combinación es del LASSO y su AUPRC, calculada por la prueba, queda fuera del límite de D71: ahí no puede ser la elegida. Es la regla de la prueba del 20, más estricta en dos cosas: vale solo para el LASSO, y el límite lo calcula la prueba en vez de leerlo del archivo. Las demás medidas de esas combinaciones se siguen comparando, y el reporte dice cuántas pendientes en blanco aceptó.
- **Qué no cambia:** Ningún script, ninguna tabla, ninguna elección y ningún veredicto. El LASSO elige con la AUPRC y con C, no con la pendiente (D71), y esas combinaciones quedan muy lejos de la mejor. Con la lista A, las que no usan ninguna variable se quedan en la prevalencia (en `REING_30D`, 5,9 % frente al 16,9 % de la mejor), y la única que usa una, LR05 en `REING_30D_CDM`, llega a 7,1 % frente a 12,2 %.
- **Consecuencia:** La prueba de todos los conjuntos, que corre al final de la cadena, usa la versión corregida y revisa otra vez los subconjuntos, así que la primera no se repite. Los resultados del script 25 se anotan cuando esa prueba termine bien. De ella depende también que el script 26 revise los bordes de los conjuntos (D92).
- **Evidencia:** la salida de la prueba (`salida_25_prueba_1.txt`) y la cuenta de las pendientes en blanco, en bioserver5, que pegó la persona a cargo el 24 de diciembre de 2026; `reportes/pruebas_ajuste_LR.md`, para las 19 de la lista A; los ensayos, con programas en la carpeta temporal.
- **Visto bueno:** La persona a cargo de la tesis aprobó corregir la prueba y pasar este hallazgo a la bitácora el 25 de diciembre de 2026 («Sí, pásalas»).
- **Corrige a:** D87, en la parte 5 de su prueba.

---

### H57 · 2026-12-27 · El script 25 con todos los casos: cada conjunto con su propio ajuste, y ningún veredicto cambia
- **Actividad:** 3.3 (la corrida oficial de D87 y D91; responde a las observaciones 1, 2 y 4 de la revisión del profesor guía del 19 de diciembre de 2026, H54)
- **La corrida:** Los scripts 25 y 27 corrieron en el clon del proyecto en bioserver5, dentro de tmux y sin cambios sin confirmar, del 21 de diciembre a las 10:00 al 27 a las 14:08. La cadena empezó con el commit `cff3513` y terminó con el `0c4251d`: en ese tiempo se agregaron los scripts 26 y 27 y se corrigió la prueba (H56), y no cambiaron el 25 ni ninguno de los que usa.

  | Paso | Cuándo | Resultado |
  |---|---|---|
  | El LASSO de los subconjuntos, con y sin tramos, y sus métricas | Del 21 de diciembre a las 10:00 al 22 a las 08:12 | Bien, en 22,2 horas: 456 combinaciones |
  | El Random Forest de los subconjuntos | Del 22 de diciembre a las 08:12 al 23 a las 18:37 | 200 combinaciones, en 34,4 horas. El lanzador del 27 detuvo al 25 cuando llegó a XGBoost, como estaba previsto (D91): por eso la cadena anota ahí el código 143 |
  | El control del 27 y XGBoost de los subconjuntos | 23 de diciembre, de 18:38 a 22:41 | Bien: el control, en 11 minutos y sin ninguna probabilidad distinta en las 20 vueltas, y las 500 combinaciones, en 3,9 horas |
  | Las métricas y la prueba de los subconjuntos | 23 de diciembre, de 22:41 a 23:20 | 23 de las 24 comprobaciones; la otra era una omisión de la prueba (H56) |
  | El LASSO de las listas | Del 23 de diciembre a las 23:20 al 24 a las 17:31 | Bien, en 18,2 horas: 152 combinaciones |
  | El Random Forest de las listas | Del 24 de diciembre a las 17:31 al 27 a las 10:01 | Bien, en 64,5 horas: 160 combinaciones |
  | XGBoost de las listas, con el 27 | 27 de diciembre, de 10:01 a 13:15 | Bien, en 3,2 horas: 400 combinaciones |
  | Las métricas de todo | 27 de diciembre, de 13:15 a 13:53 | Bien, en 37,5 minutos: 80 tablas y las 21 verificaciones del reporte |
  | La prueba de todo, ya corregida | 27 de diciembre, de 13:53 a 13:59 | Las 24 comprobaciones, sin fallas, en 331 segundos |
  | La prueba del 27 | 27 de diciembre, de 13:59 a 14:08 | Las 14 comprobaciones, sin fallas, en 545 segundos |

  Son 1.868 combinaciones y 9.340 vueltas, sin avisos, y las 3.040 vueltas del LASSO llegaron a la solución. Las 68 comparaciones se rehicieron en el portátil desde las tablas de los remuestreos, sin usar los programas del proyecto: los mismos valores, intervalos y veredictos.
- **Cuánto gana cada conjunto con su propio ajuste (observación 1):** Cuánto cambia la AUPRC de cada conjunto (% relativo) con la combinación que él mismo elige, frente a la que tenía con los valores de la A:

  | Conjunto | XGBoost | Random Forest | LASSO |
  |---|---|---|---|
  | El K10 | De 0,0 % a 0,7 % | De 0,0 % a 1,7 % | De −0,1 % a 0,0 % |
  | El núcleo, en las de 30 días | 0,0 % | De 1,3 % a 1,9 % | De −0,1 % a 0,0 % |
  | Las cinco de la hipótesis | De 0,5 % a 4,2 % | De 12,5 % a 22,5 % | De −0,7 % a −0,2 % |
  | La lista sin filtro | De 0,0 % a 1,2 % | De 0,0 % a 2,7 % | 0,0 % |
  | La de las más frecuentes | 0,0 % | De 0,0 % a 1,3 % | De 0,0 % a 0,5 % |

  El LASSO casi no se mueve, como anticipaba H54: el C de la A no lo castigaba. Donde baja, es porque la regla de un error estándar prefiere una penalización más fuerte que la de la mejor AUPRC (D71). El que más gana es el Random Forest con las cinco variables de la hipótesis: con los valores de la A sus hojas eran de 12 a 19 casos, muy chicas para tan pocas variables, y con su propio ajuste las prefiere de 123 o 159. Ahí la observación acertaba: con los valores prestados, su caída frente al modelo completo habría salido de 8 a 12 puntos porcentuales más alta.
- **El subconjunto estable (la Tabla 5 del informe de avance 7):** El K10 de cada definición frente al modelo completo, con los mismos 1.000 remuestreos por paciente, la regla de D64 y los márgenes de 10 % de AUPRC y 0,02 de AUROC (D79). «Antes» es la caída de la AUPRC con los valores de la A (H53):

  | Variable | Modelo | AUPRC del K10 | Caída de la AUPRC (% relativo) | Caída del AUROC (puntos) | Veredicto | Antes |
  |---|---|---|---|---|---|---|
  | `REING_7D` | XGBoost | 0,0686 | 8,2 % (7,2 % a 9,2 %) | +0,0108 (+0,0101 a +0,0116) | No pierde | 8,2 % |
  | `REING_7D` | Random Forest | 0,0663 | 7,2 % (6,3 % a 8,0 %) | +0,0062 (+0,0052 a +0,0072) | No pierde | 7,2 % |
  | `REING_7D` | LASSO | 0,0529 | 9,2 % (8,3 % a 10,2 %) | +0,0223 (+0,0214 a +0,0232) | Pierde | 9,1 % |
  | `REING_7D_CDM` | XGBoost | 0,0619 | 9,3 % (7,5 % a 11,1 %) | +0,0051 (+0,0043 a +0,0059) | No se puede afirmar | 9,3 % |
  | `REING_7D_CDM` | Random Forest | 0,0585 | 9,9 % (8,3 % a 11,4 %) | −0,0052 (−0,0065 a −0,0040) | No se puede afirmar | 10,8 % |
  | `REING_7D_CDM` | LASSO | 0,0422 | 12,9 % (11,5 % a 14,4 %) | +0,0165 (+0,0156 a +0,0175) | Pierde | 12,9 % |
  | `REING_30D` | XGBoost | 0,1781 | 6,8 % (6,4 % a 7,2 %) | +0,0124 (+0,0120 a +0,0128) | No pierde | 6,9 % |
  | `REING_30D` | Random Forest | 0,1739 | 5,8 % (5,5 % a 6,1 %) | +0,0101 (+0,0096 a +0,0106) | No pierde | 7,1 % |
  | `REING_30D` | LASSO | 0,1524 | 9,6 % (9,1 % a 10,2 %) | +0,0247 (+0,0242 a +0,0252) | Pierde | 9,6 % |
  | `REING_30D_CDM` | XGBoost | 0,1354 | 8,0 % (7,2 % a 8,7 %) | +0,0087 (+0,0082 a +0,0093) | No pierde | 8,6 % |
  | `REING_30D_CDM` | Random Forest | 0,1305 | 7,3 % (6,7 % a 7,9 %) | +0,0040 (+0,0033 a +0,0047) | No pierde | 8,8 % |
  | `REING_30D_CDM` | LASSO | 0,1082 | 11,1 % (10,4 % a 11,9 %) | +0,0225 (+0,0217 a +0,0232) | Pierde | 11,1 % |

  Son los mismos 12 veredictos de H53. En los árboles, la AUPRC cae lo mismo o hasta 1,5 puntos porcentuales menos que con los valores de la A. En `REING_7D_CDM`, el Random Forest ordena mejor con el K10 que con todas las candidatas (su AUROC sube 0,0052), pero la caída de su AUPRC sigue cruzando el 10 %. El LASSO pierde por el AUROC en `REING_7D` y `REING_30D`, por la AUPRC en `REING_7D_CDM` y por las dos en `REING_30D_CDM`. El núcleo de las de 30 días, que es el K10 sin HOSP_PREVIAS, da los mismos veredictos que el K10, también los de H53: su AUPRC cae de 5,6 % a 8,2 % en los árboles, y 9,8 % y 11,2 % en el LASSO.
- **El LASSO con las numéricas en tramos (observación 2):** Primero, el modelo completo con tramos frente al de siempre, que dice si la línea recta lo frenaba (en positivo, mejora con tramos). Después, el K10 con tramos frente al completo con tramos, cada uno con su propio C:

  | Variable | Completo con tramos: cambio de la AUPRC (% relativo) | Completo con tramos: cambio del AUROC (puntos) | K10 con tramos: caída de la AUPRC (% relativo) | K10 con tramos: caída del AUROC (puntos) | Veredicto del K10 |
  |---|---|---|---|---|---|
  | `REING_7D` | 0,3 % (−0,3 % a 0,8 %) | +0,0019 (+0,0015 a +0,0022) | 10,2 % (9,3 % a 11,0 %) | +0,0210 (+0,0201 a +0,0219) | Pierde |
  | `REING_7D_CDM` | −0,2 % (−1,1 % a 0,6 %) | +0,0017 (+0,0012 a +0,0022) | 13,6 % (12,4 % a 14,9 %) | +0,0152 (+0,0142 a +0,0162) | Pierde |
  | `REING_30D` | −0,5 % (−0,9 % a −0,2 %) | +0,0008 (+0,0006 a +0,0010) | 11,5 % (11,1 % a 11,9 %) | +0,0237 (+0,0232 a +0,0242) | Pierde |
  | `REING_30D_CDM` | −1,7 % (−2,3 % a −1,1 %) | +0,0008 (+0,0006 a +0,0011) | 12,5 % (11,9 % a 13,1 %) | +0,0219 (+0,0212 a +0,0226) | Pierde |

  El completo queda casi igual, y el K10 con tramos pierde en las cuatro definiciones: por el AUROC en `REING_7D`, por la AUPRC en `REING_7D_CDM` y por las dos en las de 30 días. En `REING_7D` es por muy poco: el intervalo del AUROC empieza en 0,0201, y el margen es 0,02. El núcleo con tramos pierde igual que su K10 (11,5 % y 12,5 % de AUPRC).
- **Por qué los tramos no ayudan al LASSO:** Con tramos, el AUROC sube un poco en todos los conjuntos (de 0,0008 a 0,0068), pero la AUPRC queda igual o baja: en el K10, de 0,7 % a 3,2 %, y en las cinco de la hipótesis, de 4,3 % a 5,1 %. Lo más probable es que se deba a las hospitalizaciones previas. El 82,4 % de los casos no tiene ninguna no planificada, así que los deciles dejan solo tres tramos: 0, 1, y 2 o más. En el último quedan juntos 163.608 casos muy distintos: con 2 hospitalizaciones reingresa a 30 días el 14,53 %; con 5 a 9, el 35,45 %, y con 10 o más, el 65,98 %. En la forma de siempre, el riesgo sigue subiendo con cada una. El AUROC mira a todos los casos, y ahí los tramos ayudan; la AUPRC depende sobre todo de los de más riesgo, justo los que el último tramo junta. Una forma mixta, con tramos solo en la edad, la estadía y el peso GRD, no se probó.
- **Las cinco variables de la hipótesis (observación 4):** HOSP_PREVIAS, INDICE_COMORBILIDAD, ESTADIA, CDM y EDAD, solas, frente al modelo completo. Cuánto cae la AUPRC (% relativo) y, después del punto y coma, el AUROC (puntos):

  | Variable | XGBoost | Random Forest | LASSO con tramos | LASSO de siempre |
  |---|---|---|---|---|
  | `REING_7D` | 34,9 %; +0,0550 | 33,4 %; +0,0491 | 31,8 %; +0,0516 | 27,9 %; +0,0541 |
  | `REING_7D_CDM` | 46,5 %; +0,0699 | 46,2 %; +0,0610 | 44,2 %; +0,0782 | 41,4 %; +0,0833 |
  | `REING_30D` | 21,7 %; +0,0438 | 20,1 %; +0,0402 | 22,2 %; +0,0440 | 19,2 %; +0,0461 |
  | `REING_30D_CDM` | 32,4 %; +0,0624 | 30,7 %; +0,0547 | 33,7 %; +0,0690 | 31,7 %; +0,0733 |

  Pierden en las 16 comparaciones, y en todas pasa entero su margen el intervalo de las dos caídas: la más chica de la AUPRC, 19,2 %, es casi el doble del margen. El K10, que comparte con ellas CDM, ESTADIA y EDAD (y HOSP_PREVIAS en las de 30 días), cae mucho menos.
- **La lista A frente a la sin filtro (la Tabla 3 del informe de avance 7):** Cuánto cae la A desde la sin filtro, cada una con su propio ajuste. «Antes» es la caída de la AUPRC con los valores de la A (H49):

  | Variable | Modelo | AUPRC de la sin filtro | Caída de la AUPRC (% relativo) | Caída del AUROC (puntos) | Veredicto | Antes |
  |---|---|---|---|---|---|---|
  | `REING_7D` | XGBoost | 0,0776 | 3,7 % (2,8 % a 4,4 %) | +0,0071 (+0,0064 a +0,0077) | No pierde | 2,7 % |
  | `REING_7D` | Random Forest | 0,0736 | 3,0 % (2,2 % a 3,7 %) | +0,0066 (+0,0057 a +0,0074) | No pierde | 0,3 % |
  | `REING_7D` | LASSO | 0,0620 | 5,9 % (5,3 % a 6,5 %) | +0,0123 (+0,0116 a +0,0130) | No pierde | 5,9 % |
  | `REING_7D_CDM` | XGBoost | 0,0732 | 6,7 % (5,5 % a 8,1 %) | +0,0077 (+0,0068 a +0,0086) | No pierde | 5,5 % |
  | `REING_7D_CDM` | Random Forest | 0,0674 | 3,6 % (2,6 % a 4,8 %) | +0,0084 (+0,0071 a +0,0098) | No pierde | 1,7 % |
  | `REING_7D_CDM` | LASSO | 0,0537 | 9,7 % (8,4 % a 11,0 %) | +0,0203 (+0,0192 a +0,0214) | No se puede afirmar | 9,7 % |
  | `REING_30D` | XGBoost | 0,1931 | 1,1 % (0,8 % a 1,3 %) | +0,0023 (+0,0021 a +0,0026) | No pierde | 1,1 % |
  | `REING_30D` | Random Forest | 0,1856 | 0,6 % (0,3 % a 0,8 %) | +0,0032 (+0,0029 a +0,0035) | No pierde | 0,6 % |
  | `REING_30D` | LASSO | 0,1732 | 2,6 % (2,4 % a 2,8 %) | +0,0084 (+0,0081 a +0,0087) | No pierde | 2,6 % |
  | `REING_30D_CDM` | XGBoost | 0,1496 | 1,7 % (1,1 % a 2,2 %) | +0,0035 (+0,0030 a +0,0039) | No pierde | 1,7 % |
  | `REING_30D_CDM` | Random Forest | 0,1421 | 0,9 % (0,5 % a 1,4 %) | +0,0051 (+0,0046 a +0,0057) | No pierde | 0,9 % |
  | `REING_30D_CDM` | LASSO | 0,1276 | 4,6 % (4,2 % a 5,0 %) | +0,0141 (+0,0136 a +0,0146) | No pierde | 4,6 % |

  Son los 12 veredictos de H49: once «no pierde» y un «no se puede afirmar», el del LASSO en `REING_7D_CDM`. Ahí las dos listas eligen el mismo C, así que nada cambia: siguen siendo 764 de los 1.000 remuestreos los que pasan algún margen. Con su propio ajuste, la sin filtro mejora en las de 7 días, sobre todo en el Random Forest; en las de 30 días elige las mismas combinaciones que la A.
- **Las más frecuentes frente a la lista A (D75):** Cuánto cae desde la A la lista de las más frecuentes, que tiene su mismo tamaño, cada una con su propio ajuste; «Antes», con los valores de la A (H49):

  | Variable | Modelo | AUPRC de la lista | Caída de la AUPRC (% relativo) | Caída del AUROC (puntos) | Veredicto | Antes |
  |---|---|---|---|---|---|---|
  | `REING_7D` | XGBoost | 0,0735 | 1,7 % (1,0 % a 2,5 %) | −0,0005 (−0,0009 a −0,0001) | La A no la supera | 1,7 % |
  | `REING_7D` | Random Forest | 0,0703 | 1,5 % (0,8 % a 2,2 %) | +0,0025 (+0,0018 a +0,0033) | La A no la supera | 2,8 % |
  | `REING_7D` | LASSO | 0,0567 | 2,8 % (2,2 % a 3,4 %) | +0,0017 (+0,0013 a +0,0022) | La A no la supera | 2,8 % |
  | `REING_7D_CDM` | XGBoost | 0,0658 | 3,6 % (2,3 % a 4,8 %) | +0,0000 (−0,0005 a +0,0006) | La A no la supera | 3,6 % |
  | `REING_7D_CDM` | Random Forest | 0,0625 | 3,9 % (2,6 % a 5,1 %) | +0,0004 (−0,0008 a +0,0014) | La A no la supera | 3,9 % |
  | `REING_7D_CDM` | LASSO | 0,0438 | 9,6 % (8,2 % a 10,9 %) | +0,0052 (+0,0046 a +0,0058) | No se puede afirmar | 9,6 % |
  | `REING_30D` | XGBoost | 0,1903 | 0,4 % (0,1 % a 0,6 %) | −0,0005 (−0,0007 a −0,0002) | La A no la supera | 0,4 % |
  | `REING_30D` | Random Forest | 0,1834 | 0,6 % (0,4 % a 0,8 %) | +0,0005 (+0,0002 a +0,0008) | La A no la supera | 0,6 % |
  | `REING_30D` | LASSO | 0,1668 | 1,1 % (0,8 % a 1,4 %) | +0,0001 (−0,0002 a +0,0004) | La A no la supera | 1,3 % |
  | `REING_30D_CDM` | XGBoost | 0,1436 | 2,4 % (1,8 % a 3,1 %) | +0,0005 (+0,0001 a +0,0009) | La A no la supera | 2,4 % |
  | `REING_30D_CDM` | Random Forest | 0,1366 | 2,9 % (2,5 % a 3,4 %) | +0,0026 (+0,0020 a +0,0031) | La A no la supera | 2,9 % |
  | `REING_30D_CDM` | LASSO | 0,1157 | 5,0 % (4,4 % a 5,6 %) | +0,0025 (+0,0021 a +0,0029) | La A no la supera | 5,4 % |

  También son los de H49. La A es mejor en las doce, con todo el intervalo de la caída de la AUPRC sobre cero y en las cinco vueltas de cada una, pero en once la ventaja es menor que el margen y en el LASSO de `REING_7D_CDM` no se puede afirmar. Las cinco listas al azar siguen con los valores de la A (D74 y D87).
- **La calibración:** Con su propio ajuste, el K10 y el núcleo quedan bien calibrados en los tres modelos: pendientes de 0,99 a 1,02 en los árboles y de 1,03 a 1,05 en el LASSO, con tramos y sin ellos. El Random Forest del K10 daba probabilidades demasiado extremas con los valores de la A (pendientes de 0,85 a 0,93, H53), y ahora queda entre 1,00 y 1,01. En la lista sin filtro, H49 atribuía las probabilidades tímidas de los árboles a que sus valores eran los de la A, y eso explica solo una parte: con su propio ajuste la pendiente baja en las de 7 días (el Random Forest, de 1,20 y 1,15 a 1,08 y 1,09; XGBoost, de 1,08 y 1,09 a 1,04), pero en las de 30 días, donde elige las mismas combinaciones, sigue en 1,12 y 1,15 en el Random Forest y en 1,05 y 1,06 en XGBoost.
- **El optimismo de elegir con los mismos pliegues (D70):** Ahora cada conjunto elige su combinación con los pliegues con que se mide, y eso lo favorece un poco. Medido como en H54, ese optimismo va de 0 a 0,6 % en el K10, y el mayor es 0,9 %, el de XGBoost con las cinco de la hipótesis en `REING_7D_CDM`. Descontarlo de las 64 caídas de la AUPRC no cambia ningún veredicto.
- **Qué diría la regla de D88:** Se aplica solo en el conjunto de prueba, y estas cifras no la reemplazan. Si allá salieran los mismos veredictos, la hipótesis quedaría rechazada en las cuatro definiciones: con el K10 y con el núcleo, por el LASSO con tramos, y con las cinco variables, por los tres modelos. Con el LASSO de siempre la lectura sería la misma. El conjunto de prueba tiene la cuarta parte de los casos, así que sus intervalos serán más anchos: lo que aquí queda junto a un margen, como el LASSO con el K10 en `REING_7D`, allá puede salir «no se puede afirmar». D88 se escribió antes de ver estos resultados, y no se cambia por ellos.
- **Lectura:** La revisión planteaba dos explicaciones para la pérdida del LASSO: que usaba un C ajustado para otro conjunto y que las numéricas entraban en línea recta, lo que H54 suponía más probable. Corregidas las dos, pierde igual en las cuatro definiciones. Lo más probable es lo que decía H53: le faltan los códigos y las demás variables. Sin ningún código, el LASSO ya caía de 5,1 % a 11,1 % (H49), y con unas 20 candidatas no pierde (H53). A los árboles les alcanza con las estables en tres definiciones, seguramente porque las combinan entre sí. Las cinco variables de la hipótesis no bastan en ningún modelo ni en ninguna definición. Y la lista A se sostiene con un ajuste parejo: baja de unos 7.000 códigos a entre 57 y 424 sin perder en once de doce comparaciones, y su ventaja sobre las más frecuentes es constante, pero chica.
- **Consecuencia:** El subconjunto no se cambia (D79). La condición que ponía la decisión 3 se cumple, y la lista A queda como definitiva, presentada como reducción de la dimensión. Con esta entrada y D89 están respondidas las observaciones 1 a 3, que esperaba la decisión 1. Las dos decisiones se llevan al profesor guía en el informe de avance 8, y la 4.1 no empieza antes de que las apruebe. Falta la revisión de los bordes (D90 y D92): el script 26 empezó el 27 de diciembre, apenas terminó esta cadena, y también mira más allá de las elegidas de esta entrada. Si alguna combinación supera su vara, se lleva al profesor guía antes de cambiar nada. Los reportes de esta entrada van a bioserver5 por Git cuando termine el 26, para no mover nada allá mientras corre; antes del `git pull`, las copias de allá se mueven a un respaldo.
- **Evidencia:** los reportes `25_ajuste.csv`, `25_ajuste_conjuntos.md`, `25_comparaciones.csv`, `25_metricas.csv`, `25_registro.csv`, `27_control.csv`, `27_xgboost_en_procesos.md`, `pruebas_ajuste_conjuntos.md` y `pruebas_xgboost_en_procesos.md`, copiados a `reportes/` idénticos por SHA-256 a los de la copia del servidor (`Resultados_servidor/2026-12-27_ajuste_25/`, fuera de Git; el archivo comprimido, `96e65862…d796` en el servidor y en el portátil). En la copia están también las 80 tablas con los 1.000 remuestreos, las salidas de la cadena y el reporte de la prueba que falló el 23 de diciembre (H56). Las métricas de los 12 modelos completos son, remuestreo por remuestreo, las que se trajeron el 12 de diciembre (H49). Lo que gana cada ajuste, la calibración con los valores de la A y el optimismo salen de `25_ajuste.csv` y `20_ajuste.csv`; los tramos frente a la forma de siempre, de las tablas de los remuestreos, y las tasas por hospitalizaciones previas, de `modelos_casos.parquet`, con programas de solo lectura en la carpeta temporal.
- **Visto bueno:** La persona a cargo de la tesis aprobó pasar estos resultados a la bitácora el 28 de diciembre de 2026 («Sí, pásalo»).
- **Corrige a:** H54, en su lectura de lo que más frena al LASSO: no es la forma de las numéricas.
- **Precisa a:** H49, en por qué los árboles dan probabilidades tímidas con la lista sin filtro.
- **Completa a:** D75, D79, D87, D91, H49 y H53.

---

### H58 · 2026-12-30 · El script 26 con todos los casos: más allá de los bordes no cambian ni la lista A ni el subconjunto estable, y siete casos pasan la vara
- **Actividad:** 3.3 (la corrida oficial de D92; responde a la observación 5 de la revisión del profesor guía del 19 de diciembre de 2026, H54 y D90)
- **La corrida:** El script 26 corrió en el clon del proyecto en bioserver5, dentro de tmux, con el commit `0c4251d` y sin cambios sin confirmar, del 27 de diciembre a las 14:11 al 29 a las 20:23. Partió solo, apenas terminó la cadena de los scripts 25 y 27 (H57):

  | Paso | Cuándo | Resultado |
  |---|---|---|
  | XGBoost con la lista A | 27 de diciembre, de 14:11 a 14:56 | Bien, en 45 minutos: 10 combinaciones |
  | El Random Forest con la lista A | Del 27 de diciembre a las 14:56 al 28 a las 13:39 | Bien, en 22,7 horas: 17 combinaciones |
  | La prueba de la lista A | 28 de diciembre, de 13:39 a 13:59 | Las 20 comprobaciones, sin fallas |
  | XGBoost y el LASSO con los conjuntos del script 25 | 28 de diciembre, de 13:59 a 15:42 | Bien, en 1,7 horas: 40 y 2 combinaciones |
  | El Random Forest con esos conjuntos | Del 28 de diciembre a las 15:42 al 29 a las 19:45 | Bien, en 28,0 horas: 41 combinaciones |
  | La prueba de todo | 29 de diciembre, de 19:45 a 20:23 | Las 23 comprobaciones, sin fallas |

  Son 110 combinaciones nuevas y 550 vueltas, sin avisos. Los resultados se trajeron el 30 de diciembre, y ese día se rehicieron en el portátil la vara y la decisión de cada caso, desde las AUPRC de cada vuelta y sin usar los programas del proyecto: son las mismas.
- **Qué había que mirar:** Un caso es un conjunto de candidatas con un modelo en una definición. El script revisó 74, y en 35 la elegida, o la de mayor AUPRC, tenía alguna perilla en un extremo que se podía ampliar. En el script 20, el Random Forest miraba de 1 a 3 veces la raíz de las columnas en cada pregunta y usaba la mitad de los casos por árbol o todos; XGBoost tenía de 100 a 1.500 árboles y profundidad de 3 a 10, y el LASSO, un C de hasta 1. La vara es la de D90: la AUPRC de la elegida más un error estándar.

  | Conjunto | Casos con algo que probar | Casos que pasan la vara |
  |---|---|---|
  | La lista A | 6 | 0 |
  | El K10 | 4 | 0 |
  | El núcleo de las de 30 días, con y sin tramos | 4 | 0 |
  | Las más frecuentes | 6 | 0 |
  | La lista sin filtro | 8 | 6 |
  | Las cinco variables de la hipótesis | 7 | 1 |
  | Todos | 35 | 7 |

- **La lista A, que es el modelo completo:** Ninguna combinación nueva pasa la vara, y el rango queda como está (D90):

  | Variable | Modelo | La elegida y su AUPRC | La vara | La mejor nueva y su AUPRC | Cambio de la AUPRC (% relativo) |
  |---|---|---|---|---|---|
  | `REING_7D` | Random Forest | RF12: 0,07137 | 0,07172 | RF13 con 5 veces la raíz: 0,07136 | −0,01 % |
  | `REING_7D_CDM` | Random Forest | RF13: 0,06500 | 0,06544 | RF13 con 4 veces la raíz: 0,06521 | +0,33 % |
  | `REING_30D` | XGBoost | XGB21: 0,19101 | 0,19143 | XGB21 con 2.000 árboles: 0,19088 | −0,07 % |
  | `REING_30D` | Random Forest | RF04: 0,18459 | 0,18490 | RF13 con 4 veces la raíz: 0,18411 | −0,26 % |
  | `REING_30D_CDM` | XGBoost | XGB21: 0,14712 | 0,14785 | XGB21 con 2.000 árboles: 0,14653 | −0,40 % |
  | `REING_30D_CDM` | Random Forest | RF04: 0,14074 | 0,14148 | RF13 con 4 veces la raíz: 0,14096 | +0,16 % |

  El profesor guía había señalado los 1.500 árboles de XGBoost. Con 2.000 la AUPRC ya baja un poco (un 0,07 % en `REING_30D` y un 0,40 % en `REING_30D_CDM`), y con 3.000 baja más (un 0,75 % en `REING_30D` y un 1,59 % en `REING_30D_CDM`): el tope de 1.500 no le estaba quitando nada. En el Random Forest, mirar 4 o 5 veces la raíz de las columnas en cada pregunta no gana más de un 0,33 %. En el de `REING_7D`, donde D92 advertía que bastaba un 0,08 % sobre RF13 para pasar la vara, tampoco pasa ninguna.
- **El subconjunto estable y las demás listas:** En el K10, la única perilla que se podía ampliar era la de los casos por árbol del Random Forest, y con un cuarto de los casos la AUPRC baja (de 0,41 % a 1,65 %). En el núcleo pasa lo mismo (baja 0,38 % y 0,60 % en el Random Forest y 1,09 % en el XGBoost de `REING_30D_CDM`), y su LASSO con tramos, en esa misma definición, mejora 0,41 % con un C mayor que 1, menos que un error estándar. En las más frecuentes, la mejor nueva cambia la AUPRC entre −0,42 % y +0,29 %, y ninguna pasa.
- **Los siete casos que pasan la vara:** Seis son de la lista sin filtro y uno, de las cinco variables de la hipótesis. La combinación nueva de cada fila es la de mayor AUPRC del caso:

  | Variable | Conjunto y modelo | La combinación nueva | AUPRC | La vara | Mejora (% relativo) | Vueltas en que gana |
  |---|---|---|---|---|---|---|
  | `REING_7D` | Sin filtro, Random Forest | RF04 con 5 veces la raíz | 0,07356 → 0,07409 | 0,07403 | +0,7 % | 5 de 5 |
  | `REING_7D_CDM` | Sin filtro, Random Forest | RF04 con 5 veces la raíz | 0,06744 → 0,06836 | 0,06810 | +1,4 % | 4 de 5 |
  | `REING_30D` | Sin filtro, XGBoost | XGB21 con 3.000 árboles | 0,19307 → 0,19386 | 0,19331 | +0,4 % | 5 de 5 |
  | `REING_30D` | Sin filtro, Random Forest | RF04 con 5 veces la raíz | 0,18565 → 0,18632 | 0,18588 | +0,4 % | 5 de 5 |
  | `REING_30D_CDM` | Sin filtro, XGBoost | XGB21 con 3.000 árboles | 0,14960 → 0,15060 | 0,15049 | +0,7 % | 5 de 5 |
  | `REING_30D_CDM` | Sin filtro, Random Forest | RF04 con 5 veces la raíz | 0,14208 → 0,14336 | 0,14272 | +0,9 % | 5 de 5 |
  | `REING_7D_CDM` | Las cinco de la hipótesis, Random Forest | RF18 con un cuarto de los casos por árbol | 0,03496 → 0,03520 | 0,03512 | +0,7 % | 5 de 5 |

  Las mejoras son chicas, pero parejas. Y las siete usan el valor más lejano que se probó: la mejor podría estar todavía más allá, y eso no se sabe.
- **Qué comparaciones tocan:** Las seis de la sin filtro tocan solo la comparación de la lista A con ella (H49 y H57), porque cuando la sin filtro mejora, la A queda un poco más abajo. No tocan el modelo completo, las importancias, la votación, el K10 ni el núcleo, que salen solo de la lista A (D76 a D79). La de la hipótesis toca solo al Random Forest de `REING_7D_CDM` con esas cinco variables.
- **Cuánto cambiaría la comparación de la lista A con la sin filtro:** Cuánto cae la A desde la sin filtro, en H57 y con la combinación nueva. En H57, el «hasta» es el extremo superior del intervalo; con la nueva es una cuenta pesimista, que se explica abajo. Los márgenes son 10 % de AUPRC y 0,02 de AUROC (D64):

  | Definición y modelo | Caída de la AUPRC en H57 (% relativo) | Caída de la AUPRC con la nueva (% relativo) | Caída del AUROC, en H57 y con la nueva (puntos) |
  |---|---|---|---|
  | `REING_7D`, Random Forest | 3,0 % (hasta 3,7 %) | 3,7 % (hasta 4,9 %) | 0,0066 → 0,0047 |
  | `REING_7D_CDM`, Random Forest | 3,6 % (hasta 4,8 %) | 4,9 % (hasta 7,2 %) | 0,0084 → 0,0073 |
  | `REING_30D`, XGBoost | 1,1 % (hasta 1,3 %) | 1,5 % (hasta 1,8 %) | 0,0023 → 0,0038 |
  | `REING_30D`, Random Forest | 0,6 % (hasta 0,8 %) | 0,9 % (hasta 1,4 %) | 0,0032 → 0,0033 |
  | `REING_30D_CDM`, XGBoost | 1,7 % (hasta 2,2 %) | 2,3 % (hasta 2,9 %) | 0,0035 → 0,0053 |
  | `REING_30D_CDM`, Random Forest | 0,9 % (hasta 1,4 %) | 1,8 % (hasta 2,7 %) | 0,0051 → 0,0057 |

  Es una cuenta de escritorio, no un veredicto. La caída sale de las AUPRC de las cinco vueltas juntas; los intervalos exactos necesitan las predicciones, que están guardadas en bioserver5. La cuenta pesimista parte del extremo superior del intervalo de H57 y le suma la mayor mejora que tuvo la combinación nueva en alguna de las cinco vueltas. Aun así, las seis quedan bajo los dos márgenes. Para que la caída llegara al 10 %, la sin filtro tendría que mejorar todavía entre 5,6 % y 10,1 % más: en el caso más justo, el Random Forest de `REING_7D_CDM`, unas cuatro veces lo que ya ganó.
- **Las cinco variables de la hipótesis:** En el Random Forest de `REING_7D_CDM`, su caída frente al modelo completo pasaría de 46,2 % a 45,8 %. Sigue perdiendo, muy lejos del margen.
- **Por qué la sin filtro pide más:** No se midió; lo más probable es el número de columnas. En `REING_30D` la sin filtro tiene 7.563 columnas y la A, 870. Con el triple de la raíz, cada pregunta de un árbol mira 258 columnas en la sin filtro (3,4 %) y 87 en la A (10,0 %). Casi todas las columnas de la sin filtro son códigos que pesan poco, así que tiene que mirar más para dar con una que sirva. Con XGBoost pasa algo parecido: en las de 30 días sigue mejorando hasta los 3.000 árboles, y la A ya no.
- **Lectura:** La observación 5 queda respondida para lo que va a la 4.1: en la lista A y en el subconjunto estable los rangos alcanzaban, y las elegidas quedan. Donde no alcanzaban es en la lista sin filtro, la rival de la A: con un rango más amplio, su AUPRC sube de 0,4 % a 1,4 %. En H57 competía con un rango que le quedaba algo corto, y eso favorecía un poco a la A, pero no tanto como para cambiar un veredicto en esta cuenta.
- **Consecuencia:** No se cambia nada: ni las elegidas, ni los rangos, ni `reglas/parametros.csv`. Los siete casos se llevan al profesor guía en el informe de avance 8, como manda D90, con la propuesta de dejar las elegidas como están e informar lo que se vio. Si prefiere, esas seis comparaciones se pueden repetir con sus intervalos exactos sin entrenar nada, porque las predicciones están guardadas. Con esta entrada quedan hechas todas las comprobaciones que pidió la revisión del 19 de diciembre. La actividad sigue abierta hasta que el profesor guía responda, y la 4.1 no empieza antes de que apruebe la decisión 1. Los reportes de esta entrada, junto con los de los scripts 25 y 27, van a bioserver5 por Git; antes del `git pull`, las copias de allá se mueven a un respaldo.
- **Evidencia:** los reportes `26_bordes.csv`, `26_bordes.md`, `26_decisiones.csv`, `26_rangos.csv`, `26_registro.csv`, `pruebas_bordes.md` y `pruebas_bordes_A.md`, copiados a `reportes/` idénticos por SHA-256 a los de la copia del servidor (`Resultados_servidor/2026-12-29_bordes_26/`, fuera de Git; el archivo comprimido, `99d242b8…f047` en el servidor y en el portátil). La cuenta de escritorio sale de esos reportes, de `20_ajuste.csv`, `25_ajuste.csv` y `25_comparaciones.csv`, con programas de solo lectura del 30 de diciembre de 2026.
- **Visto bueno:** La persona a cargo de la tesis aprobó pasar estos resultados a la bitácora el 30 de diciembre de 2026 («escribelo porfa»).
- **Precisa a:** H57, en la comparación de la lista A con la sin filtro.
- **Completa a:** D90 y D92.

---

### H59 · 2027-01-01 · Los dos puntos de los datos que pidió confirmar el profesor guía: las hospitalizaciones previas ya se cuentan con una ventana fija de 365 días, y entre los casos de estudio no hay fallecidos
- **Actividad:** 3.3 (la revisión del profesor guía del 30 de diciembre de 2026, sobre el informe de avance 8)
- **Qué pidió:** El profesor guía revisó el informe de avance 8 el 30 de diciembre de 2026 (`Informes de avance/Correcciones profesor/revision3.3(parte2).pdf`, 4 páginas) y aprobó sus cuatro decisiones, la tercera con un cambio. Antes de abrir el conjunto de prueba pidió confirmar dos puntos de cómo se armaron los datos, porque pueden cambiar el subconjunto y después ya no se pueden corregir:

  | Punto | Qué le preocupa | Qué pidió | Qué se encontró |
  |---|---|---|---|
  | Las hospitalizaciones previas | El identificador cambia en 2021. Si se contara toda la historia, un alta de enero de 2021 casi no tendría pasado y una de fines de 2024 tendría casi cuatro años | Decir con qué ventana se cuentan. Si es toda la historia, usar una fija, por ejemplo de 365 días, y dejar fuera o marcar los casos sin la ventana completa. Si ya se hizo así, basta decirlo | Ya se hizo así: 365 días fijos y una marca (D42, D44 y D47) |
  | El tipo de alta | Quien fallece en el hospital no puede reingresar. Con fallecidos entre los casos, `TIPO_ALTA` pesaría por cómo se definió el caso y no por el riesgo. Lo mismo, con los traslados a otro hospital | Las categorías, con sus casos y su tasa de reingreso. Si hay fallecidos, excluirlos y repetir la selección | No hay fallecidos ni derivados a otro hospital (D19, D23 y D35). No hay que repetir nada |

- **Cómo se comprobó:** Con dos programas de solo lectura, que no usan ninguna función del proyecto y parten de los egresos del conjunto de desarrollo. El primero junta los egresos de cada episodio, busca los episodios de la misma persona que terminaron en los 365 días anteriores a cada ingreso índice y calcula otra vez las seis variables de la ventana: `HOSP_PREVIAS`, `HOSP_PREVIAS_NO_PLANIF`, `DIAS_ULTIMA_HOSP`, `CMA_PREVIAS`, `SESIONES_PREVIAS` y `VENTANA_CORTADA`. De la depuración toma la persona, el episodio y las marcas de cirugía, sesión y tratamiento periódico (E13 a E15). En los 3.347.652 casos, las seis son idénticas a las de la tabla con que se entrenan los modelos. El segundo cuenta el tipo de alta en la columna original de los archivos (`TIPOALTA`), y también es idéntico. El conjunto de prueba no se abrió.
- **La ventana:** Cada caso cuenta solo lo que terminó en los 365 días anteriores a su ingreso índice, sea del año que sea (D47). Una misma persona muestra las tres situaciones posibles:

  | Caso | Ingreso índice | Hospitalizaciones anteriores a la vista (fecha del alta) | `HOSP_PREVIAS` | `VENTANA_CORTADA` |
  |---|---|---|---|---|
  | `20210236672` | 21-10-2021 | Ninguna | 0 | 1: su ventana empieza en octubre de 2020, y en el bloque B no se ve nada anterior al 1 de enero de 2021 |
  | `20220902649` | 14-03-2022 | 29-10-2021 y 02-11-2021 | 2 | 0 |
  | `20240001184` | 13-11-2024 | Las dos de 2021 y la del 22-03-2022 | 0: las tres terminaron hace más de 365 días | 0 |

  Con toda la historia, el caso de 2024 tendría 3, y uno de enero de 2021 tendría casi siempre 0, aunque la persona se hubiera hospitalizado en 2020.
- **Qué pasaría con toda la historia:** `HOSP_PREVIAS` cambiaría en 249.250 casos (7,45 %), y su promedio crecería más cada año, porque se vería cada vez más pasado. Entre los años con la ventana completa iría de 0,389 en 2020 a 0,786 en 2024; con los 365 días va de 0,334 a 0,428:

  | Año del alta | Casos | Promedio con 365 días | Promedio con toda la historia | Con la ventana cortada |
  |---|---|---|---|---|
  | 2019 | 644.415 | 0,245 | 0,245 | 644.415 (100 %) |
  | 2020 | 446.923 | 0,334 | 0,389 | 9.346 (2,1 %) |
  | 2021 | 508.698 | 0,217 | 0,217 | 508.698 (100 %) |
  | 2022 | 564.053 | 0,368 | 0,444 | 8.820 (1,6 %) |
  | 2023 | 615.867 | 0,396 | 0,614 | 8 (0,0 %) |
  | 2024 | 567.696 | 0,428 | 0,786 | 0 |
  | Todos | 3.347.652 | 0,332 | 0,453 | 1.171.287 (35,0 %) |

- **Los casos sin la ventana completa:** No se dejan fuera: se marcan, que es una de las dos salidas que propone la revisión. Son todos los de 2019 y 2021, y cerca del 2 % de los de 2020 y 2022, los que ingresaron el año anterior. La marca entra al modelo como una variable más, para que pueda aprender que ahí un 0 puede ser falta de datos. Para la 4.1 ya está decidida, además, la sensibilidad que entrena solo con los casos de 2020 y 2022 (D44).
- **El tipo de alta:** Los egresos de las personas del conjunto de desarrollo, cuántos son casos de estudio y qué parte de ellos reingresa. Cada tasa usa los casos con dato en esa definición:

  | Tipo de alta | Egresos | Casos de estudio | `REING_7D` | `REING_7D_CDM` | `REING_30D` | `REING_30D_CDM` |
  |---|---|---|---|---|---|---|
  | Domicilio | 4.144.335 | 3.172.547 (94,77 %) | 1,91 % | 1,16 % | 5,57 % | 3,36 % |
  | Hospitalización domiciliaria | 110.656 | 103.571 (3,09 %) | 3,50 % | 1,75 % | 10,88 % | 5,05 % |
  | Alta voluntaria | 46.481 | 42.128 (1,26 %) | 6,31 % | 4,53 % | 12,56 % | 8,60 % |
  | Derivación a otros centros (cárcel, hogar) | 17.378 | 16.105 (0,48 %) | 3,37 % | 1,87 % | 9,56 % | 5,06 % |
  | Fuga del paciente | 14.986 | 13.301 (0,40 %) | 12,48 % | 9,25 % | 20,08 % | 14,30 % |
  | Fallecido | 135.516 | 0 | — | — | — | — |
  | Derivación a otro hospital | 133.199 | 0 | — | — | — | — |
  | Derivación a una institución privada | 20.659 | 0 | — | — | — | — |
  | Sin dato | 76 | 0 | — | — | — | — |
  | Todos | 4.623.286 | 3.347.652 (100 %) | 2,07 % | 1,27 % | 5,90 % | 3,55 % |

  El fallecido queda fuera por el criterio E06. El derivado a otro hospital, si su continuación está en la base, es un tramo del mismo episodio, y el caso es el alta final (E05, D19); si no está, queda fuera porque sigue hospitalizado donde no se lo puede ver (E07), igual que el derivado a una institución privada (E08). Los demás egresos que no son casos de estudio salen por criterios que no dependen del tipo de alta, la mayoría por ser cirugías mayores ambulatorias (E13). En toda la cohorte, con sus 4.184.372 casos de estudio, son las mismas cinco categorías y casi las mismas tasas (`2.2_depuracion_etiquetado/reportes/09_etiquetado.md`, sección 7).
- **Por qué pesa el tipo de alta:** En `REING_7D`, `TIPO_ALTA` es la 2.ª variable de XGBoost y la 1.ª del Random Forest y del LASSO (H52). No es por la definición del caso, porque en las cinco categorías hay reingresos. Lo que separa es el riesgo: quienes se van antes de que el equipo les dé el alta vuelven mucho más. Las altas voluntarias y las fugas son 1,66 % de los casos y 6,24 % de los reingresos a 7 días. El caso `20190010608` ingresó por urgencia el 6 de julio de 2019 por un traumatismo abdominal, se fugó al día siguiente y volvió por urgencia el 10 de julio, con una obstrucción intestinal. Tampoco viene de cómo se separan los episodios: sin contar a quienes vuelven el mismo día, a 7 días reingresa el 10,68 % de las fugas y el 1,88 % de las altas a domicilio.
- **Lo que la base no dice:** Quién fallece fuera del hospital, después del alta. Esa persona queda como un caso sin reingreso, en cualquiera de las cinco categorías. Con estos datos no se puede medir ni corregir, y se declara como limitación.
- **Lo que faltó decir:** El informe de avance 8 no nombraba ni la ventana ni a los fallecidos. Sí lo hacían el 2 (los criterios de exclusión) y el 4 y el 5 (la ventana de 12 meses y su marca). La ventana de 12 meses la sugirió el profesor guía el 13 de octubre de 2026. Dio por aprobados la ventana con su marca (D42) y los criterios (D35) el 24 de octubre, y las 30 variables (D47) el 30 de octubre.
- **Consecuencia:** No se recalcula ninguna variable, no se excluye ningún caso y no se repite la selección: el subconjunto estable queda como está (H52). Las tablas del año y del tipo de alta van en la respuesta a la revisión y en el documento final.
- **Evidencia:** `rehacer_historia.py` y `tabla_tipo_alta.py`, con sus salidas, en `Borradores/3.3_revision_30dic/` (fuera de Git), corridos el 30 de diciembre de 2026 sobre `desarrollo.parquet` y `modelos_casos.parquet`; `contrastar_h59.py`, que rehace con otro método cada fila de las dos tablas de casos; `3.1_filtro_dimensionalidad/reportes/15_variables_casos.md` y `2.2_depuracion_etiquetado/reportes/08_depuracion.md` y `09_etiquetado.md`.
- **Visto bueno:** La persona a cargo de la tesis aprobó pasar esta entrada a la bitácora el 1 de enero de 2027 («Sí, pásalos»).
- **Completa a:** D35 (bitácora de la 2.2), D42 y D44 (bitácora de la 2.3), D47 (bitácora de la 3.1) y H52.

---

### D93 · 2027-01-01 · El LASSO con tramos: los conteos de la historia con cortes fijos, y cómo se decide la forma definitiva
- **Actividad:** 3.3 (responde a la revisión del profesor guía del 30 de diciembre de 2026, sobre el informe de avance 8; completa a D87 y D88)
- **Por qué:** El LASSO con tramos (D87) corta cada numérica en los deciles del entrenamiento. En los cuatro conteos de los 12 meses anteriores al ingreso eso no funciona bien: casi todos los casos tienen 0, los deciles se repiten y quedan 2 o 3 tramos, que juntan a personas muy distintas. El profesor guía pidió cortes fijos (0, 1, 2, 3 y más), quedarse con ellos si mejoran y declarar que no se probará otra forma después de abrir el conjunto de prueba. En los casos de desarrollo se ve lo que hoy queda junto:

  | Conteo | Tramos con deciles | Con 0 | Con 1 | Con 2 | Con 3 o más |
  |---|---|---|---|---|---|
  | `HOSP_PREVIAS` | 0; 1; 2 o más | 2.641.539 (4,58 %) | 487.361 (8,44 %) | 132.628 (12,73 %) | 86.124 (21,63 %) |
  | `HOSP_PREVIAS_NO_PLANIF` | 0; 1; 2 o más | 2.759.927 (4,62 %) | 424.117 (9,37 %) | 104.135 (14,53 %) | 59.473 (25,26 %) |
  | `CMA_PREVIAS` | 0; 1 o más | 3.290.208 (5,85 %) | 50.033 (8,25 %) | 6.657 (8,73 %) | 754 (11,55 %) |
  | `SESIONES_PREVIAS` | 0; 1 o más | 3.325.408 (5,83 %) | 9.565 (13,74 %) | 3.481 (16,86 %) | 9.198 (19,65 %) |

  Son los casos y, entre paréntesis, su tasa de `REING_30D`. Con los deciles, quien tuvo 2 hospitalizaciones previas no planificadas (14,53 %) queda en la misma columna que quien tuvo 3 o más (25,26 %).
- **Qué cambia y qué no:**

  | Qué | Cómo queda |
  |---|---|
  | Los cuatro conteos | Un tramo por valor: 0, 1, 2 y 3 o más |
  | Las demás numéricas | Como en D87, en deciles. También `DIAS_ULTIMA_HOSP`, que no es un conteo y queda en 3 tramos: se le informa al profesor guía |
  | Las demás columnas | Las mismas del script 25, una por una |
  | Los valores de C, los pliegues y la regla de elección | Los de siempre: 19 valores de C, los cinco pliegues por paciente (D52), con hospital, sin ponderar y D71. Cada conjunto elige su propio C |
  | Los conjuntos | El completo (lista A), el K10, el núcleo (en las de 30 días; en las de 7 es el mismo K10) y las cinco de la hipótesis: 14 conjuntos y 1.330 ajustes |

- **Cuándo se dice que mejora (escrito antes de ver resultados):** El profesor guía pidió quedarse con los cortes fijos «si mejora», pero no dijo cómo medirlo. Queda así:

  | Punto | Cómo |
  |---|---|
  | Qué se compara | La AUPRC con cortes fijos y con deciles, con los mismos casos y los mismos 1.000 remuestreos por paciente, y cada forma con su propio C |
  | En cuáles | El completo y el K10, en las cuatro definiciones: 8 comparaciones. Son las dos partes de la comparación principal de D88 |
  | Mejora | Si todo el intervalo del cambio queda sobre 0. Empeora, si todo queda bajo 0. Si no, no se distinguen |
  | La decisión | Se quedan los cortes fijos si mejoran al menos 4 de las 8 y no empeora ninguna. Si no, siguen los deciles |
  | Una sola forma | La que salga vale para todos los conjuntos y las cuatro definiciones |

- **Lo que no se mira para decidir:** Si el K10 pierde o no frente al completo con los cortes fijos. Elegir la forma por eso sería elegirla por el resultado de la hipótesis. Se calcula y se informa aparte, igual que el núcleo, las cinco de la hipótesis y el AUROC.
- **Qué significa en D88:** La regla de la hipótesis no cambia: el LASSO que cuenta sigue siendo el de tramos, y el de siempre se informa al lado. Lo único que se precisa es cómo son esos tramos:

  | Si | En el conjunto de prueba |
  |---|---|
  | Se quedan los cortes fijos | El LASSO con tramos, tanto en el completo como en cada subconjunto, usa 0, 1, 2 y 3 o más en los cuatro conteos y el C que le eligió el script 28. Las demás numéricas, los deciles de todo el desarrollo |
  | Siguen los deciles | Todo como está escrito en D88 |

  En los dos casos, después de abrir el conjunto de prueba no se prueba otra forma del LASSO.
- **Qué hace:** `scripts/28_conteos_lasso.py`, solo con el conjunto de desarrollo:

  | Parte | Cómo |
  |---|---|
  | Las matrices | Las arma el script 25, con sus verificaciones, y en ellas se cambian solo las columnas de los conteos. Cada columna se divide por su desviación típica en el entrenamiento (D60). Si en una vuelta un tramo no tuviera casos, se junta con el que sigue; con todos los casos de desarrollo no pasa |
  | El entrenamiento | Con la función del script 25, cada ajuste en su propio proceso y hasta 40 a la vez (D83). Los de las cuatro definiciones van en una sola tanda, los más largos primero, para que no queden procesadores esperando |
  | Las métricas | Con la función del script 22 y los mismos remuestreos. Las de los deciles son las que ya dejó el script 25 |
  | Salida | Las predicciones en `data/processed/predicciones_3.3/conteos/` y las métricas en `metricas_3.3/conteos/`, fuera de Git. En Git, `reportes/28_ajuste.csv`, `28_registro.csv`, `28_metricas.csv`, `28_comparaciones.csv`, `28_decision.csv` y `28_conteos_lasso.md` |
  | Etapas | `ajuste`, `metricas` y `reporte`. Si se corta, el mismo comando sigue con lo que falta |
  | Parámetros | 6 nuevos en `reglas/parametros.csv`, que queda con 64: `conjuntos_28`, `conteos_cortes_fijos`, `conteos_tope`, `conteos_deciden`, `conteos_minimo_mejoras` y `carpeta_predicciones_conteos` |

- **La prueba:** `pruebas/verificar_28_conteos_lasso.py` revisa por otro camino, sin las funciones del script 28. Son 25 comprobaciones:

  | Parte | Qué revisa |
  |---|---|
  | 1 a 3. Versión, conjuntos y tablas | Las tablas son la versión registrada; los parámetros coinciden con una segunda transcripción; cada conjunto se arma otra vez; y están todas las tablas y ninguna más, con su información, sus casos y sus pliegues |
  | 4. Medidas y elección | Las de los CSV, calculadas otra vez desde las predicciones, y el C de D71 |
  | 5. Tramos | Los tramos de cada conteo, sus casos y sus reingresos en cada vuelta, contados desde la tabla de casos; y que las demás columnas sean las del script 25 |
  | 6. Repetición | La vuelta 1 de `REING_7D_CDM` entrenada otra vez, con las respuestas de validación desordenadas: el completo y el K10, con cortes fijos (debe dar lo del 28) y con deciles (debe dar lo del 25) |
  | 7. Métricas | Las tablas salen de las predicciones de ahora, y dos remuestreos se rehacen con scikit-learn |
  | 8. Comparaciones y decisión | Cada fila de `28_comparaciones.csv` y la decisión, con el criterio escrito aparte |

- **La prueba en bioserver5:** Como los scripts 20 a 27, con un kit, en una carpeta aparte, `~/Tesis_Javiera/prueba_28`, con la muestra del 2 % de los pacientes y una grilla corta (5 valores de C). El K10 y el núcleo, los reales del script 24. Antes se ensayó entero en el portátil con un proyecto inventado. Corrió el 30 de diciembre de 2026, de 19:52 a 20:42, con una carga de 169 al empezar, de otros usuarios. De sus 13 pasos, 12 terminaron con código 0; en el de los errores puestos, uno no se pudo poner:

  | Qué | Resultado |
  |---|---|
  | La muestra y las elegidas del 20 | 50.182 pacientes, 66.993 casos y 1.181.647 pares, los de las pruebas anteriores; LR03, RF01 y XGB01 en las cuatro definiciones |
  | El lanzador oficial, en seco | Las 9 situaciones, bien |
  | El script 28 | Las 70 combinaciones (14 conjuntos y 5 valores de C) en 1,9 minutos, con sus 22 verificaciones. Los cuatro tramos tienen casos en las cinco vueltas de todos los conjuntos |
  | La segunda corrida | Sin tres de sus tablas entrenó solo esas, y salieron iguales hasta el último decimal. Con todo guardado no entrenó ni calculó nada, y los CSV de las métricas, las comparaciones y la decisión quedaron idénticos |
  | La prueba | Las 25 comprobaciones, en 37 segundos. La vuelta 1 de `REING_7D_CDM` entrenada otra vez, con 304 respuestas cambiadas, dio lo mismo: a lo más 2,2 × 10⁻¹⁶ de diferencia |
  | Los errores puestos | Detectó 27 de los 28, en 22,1 minutos; la prueba sin cambios pasó antes y después. El que faltó, un LASSO que entrena también con el pliegue de validación, no se pudo poner en el kit. Con el programa que los pone ya corregido se corrió solo, y la prueba lo detectó en la comprobación que se esperaba, en 3,0 minutos |

  Por qué no se pudo poner ese error: el programa que los pone juntaba dos matrices y repartía el resultado en procesos sin ordenarlo antes, el mismo tropiezo que tuvo el script 21 en su prueba (D83). El script 28 sí ordena la suya. Se corrigió ese programa; el script 28, su prueba y los parámetros son los del kit.

  No se lee nada de la decisión: es una muestra con una grilla corta. Dio 2 mejoras de 8 y ninguna que empeora, y el criterio quedó como estaba escrito.
- **La corrida oficial:** Con `lanzar_28.sh`, dentro de tmux: el ajuste, las métricas y la prueba, cada paso solo si el anterior terminó bien. Es una estimación gruesa: cerca de un día, más si el servidor está cargado, y unos 250 GB de memoria.
- **Alternativa descartada:** Elegir la forma por separado en cada definición o conjunto: con los mismos datos se elegirían ocho formas, y el LASSO que cuenta en D88 dejaría de ser uno solo.
- **Lo que falta:** La corrida oficial y una entrada con sus resultados y la forma que queda.
- **Visto bueno:** La persona a cargo de la tesis aprobó el diseño y el criterio y pidió escribir el script el 30 de diciembre de 2026 («Sí, escríbelo»), y pasarlo al proyecto el 1 de enero de 2027 («Sí, pásalos»), después de la prueba en bioserver5.
- **Precisa a:** D87, en los cortes de los cuatro conteos, y D88, en cómo son los tramos del LASSO que cuenta y con qué C.
- **Evidencia:** el resumen de la prueba en bioserver5 (`salidas/resumen.txt` en `~/Tesis_Javiera/prueba_28/`) y la repetición de ese error (`salidas/error_17.txt`), que pegó la persona a cargo el 31 de diciembre de 2026 y el 1 de enero de 2027. El script, su prueba y los parámetros se copiaron al proyecto idénticos por SHA-256 a los del kit (`171f6617…d877`, `f90ddb95…eb42` y `421887fc…5fdb`). Los casos y las tasas de la primera tabla salen de `modelos_casos.parquet`, con un programa de solo lectura.
- **Estado:** Adoptada. Pendiente de validar con profesor guía.

---

### D94 · 2027-01-01 · El script 29: la importancia de cada variable en cada período, y cuándo una variable es estable entre los dos
- **Actividad:** 3.3 (responde a la revisión del profesor guía del 30 de diciembre de 2026, sobre el informe de avance 8; completa a D76 y D78)
- **Por qué:** El subconjunto estable (K10) lo es entre valores de k, entre modelos y entre vueltas, pero siempre con todos los años juntos. El profesor guía pidió mirarlo también en el tiempo: «Un subconjunto «estable» debería serlo también entre años. El análisis por período de la sección 2.3 sirve para esto, y se debe agregar la importancia de cada variable calculada por período». Los períodos de esa sección son 2019 a 2020 y 2021 a 2024, los dos bloques del identificador (D03).
- **Qué hace:** `scripts/29_importancia_periodos.py` repite la medición del script 23 (D85) y la votación del 24 (D86), por separado en los casos de cada período. Solo usa el conjunto de desarrollo.

  | Parte | Cómo |
  |---|---|
  | Los modelos | Los de la votación: la combinación elegida de cada definición y modelo (H48), con la lista A y con hospital, entrenada en cada vuelta con sus cuatro pliegues, de todos los años. El LASSO es el de siempre, porque de esa votación salió el K10. Son 60 entrenamientos (4 definiciones, 3 modelos y 5 vueltas), porque los modelos no se guardan (D63) |
  | Los períodos | Los casos del pliegue de validación se separan por el año del alta. Cada candidata se desordena solo entre los casos de un período, y se mira cuánto cae la AUPRC de esos casos, como proporción de la que tienen sin desordenar. Las candidatas, los grupos, las cinco repeticiones y las semillas son las del 23 |
  | La votación | La de D78, sin cambios, una vez en cada período: las 10 primeras de al menos dos de los tres modelos, con el resguardo de D77 |
  | La ventana completa | Con los mismos modelos, otra medición solo en los casos de cada período con `VENTANA_CORTADA` = 0. Ayuda a explicar y no decide nada |
  | Lo que acompaña | En cuántas de las cinco vueltas saldría elegida cada una si se votara solo con esa vuelta, y cuánto cambia su importancia de un período al otro, con su error estándar entre vueltas. Solo informan |
  | Comprobaciones propias | Cada modelo debe dar las predicciones que guardó el script 20; en cada vuelta, tres caídas medidas con todo el pliegue deben ser las del 23; y con las caídas del 23, la votación debe dar el subconjunto del 24. Si algo no calza, se detiene sin guardar esa tabla |
  | Salida | Una tabla por definición y modelo en `data/processed/importancias_periodos_3.3/`, fuera de Git. En Git, `reportes/29_importancias.csv`, `29_registro.csv`, `29_votacion.csv`, `29_estabilidad.csv` y `29_importancia_periodos.md` |
  | Los procesadores | Cada ajuste de XGBoost usa uno solo, y las cinco vueltas van a la vez, como en el script 27 (D91), que ya comprobó en estos mismos 20 ajustes que las predicciones son idénticas. El LASSO y el Random Forest, como en el 23. `procesadores` sigue en 50 |
  | Parámetros | 2 nuevos en `reglas/parametros.csv`, que queda con 66: `periodos_importancia` (2019-2020 y 2021-2024) y `carpeta_importancias_periodos` |

- **Lo que se deja escrito antes de ver resultados:**

  | Punto | Cómo |
  |---|---|
  | Estable entre períodos | Una variable lo es si la votación la elige en los dos |
  | El subconjunto | No cambia, salga lo que salga: el profesor guía lo aprobó tal como se definió. Es el que va al conjunto de prueba (D88) |
  | Qué se informa | Cuántas de sus 10 u 11 variables siguen en los dos períodos, cuáles no siguen y en cuál, y las que entran en uno solo |
  | La ventana completa | No decide. Dice si una variable de la historia pesa menos en 2019 a 2020 por el período o porque a muchos casos les faltan meses de historia |

- **Los dos períodos, en desarrollo:**

  | Casos | Cuántos | `REING_7D` | `REING_7D_CDM` | `REING_30D` | `REING_30D_CDM` | Con la ventana cortada |
  |---|---|---|---|---|---|---|
  | 2019 a 2020 | 1.091.338 | 2,07 % | 1,26 % | 5,68 % | 3,46 % | 59,9 % |
  | 2021 a 2024 | 2.256.314 | 2,07 % | 1,27 % | 6,00 % | 3,60 % | 22,9 % |
  | 2019 a 2020, con la ventana completa | 437.577 | 2,08 % | 1,27 % | 5,59 % | 3,38 % | 0 |
  | 2021 a 2024, con la ventana completa | 1.738.788 | 2,10 % | 1,29 % | 6,10 % | 3,66 % | 0 |

- **Lo que hay que tener presente al leerlo:**

  | Límite | Qué significa |
  |---|---|
  | La ventana completa no cubre todos los años | Ninguna alta de 2019 ni de 2021 la tiene, porque son el primer año de cada identificador. «2019 a 2020 con la ventana completa» son solo altas de 2020, el año de la pandemia, y «2021 a 2024», altas de 2022 a 2024 |
  | Cada período tiene menos casos | El puesto de una variable que estaba cerca del décimo lugar puede moverse solo por azar. Para eso van las vueltas y el error estándar del cambio |
  | Los modelos son los mismos en los dos períodos | Dice si los modelos que se van a evaluar se apoyan en lo mismo en cada período, no qué elegiría cada período por su cuenta |

- **La prueba:** `pruebas/verificar_29_importancia_periodos.py` revisa por otro camino, sin las funciones del script 29. Son 24 comprobaciones:

  | Parte | Qué revisa |
  |---|---|
  | 1 y 2. Versión, parámetros y tablas | Las tablas son la versión registrada; los parámetros coinciden con una segunda transcripción; las elegidas son las del script 20; y están las 12 tablas y ninguna más, con su información |
  | 3. Los casos | Los de cada período y vuelta, y sus reingresos, contados otra vez por el año del alta y por la ventana; y la AUPRC y el AUROC sin desordenar, con scikit-learn |
  | 4. Qué se desordenó | Cada candidata, cada grupo y todos los códigos juntos, cinco veces por vuelta; y al desordenar una candidata cambian los mismos casos en los tres modelos |
  | 5. Promedios, puestos y votación | Las columnas de los CSV, calculadas otra vez desde las tablas, y la votación contada con las palabras de D77, D78 y D86 |
  | 6. La lectura | Cuáles siguen en los dos períodos, cuáles no y cuáles entran, con lo escrito en esta entrada, y lo que dice el reporte |
  | 7. Repetición | La vuelta 1 de `REING_7D_CDM` con los tres modelos, entrenada otra vez con las respuestas de validación desordenadas, y unas 70 caídas de cada uno, calculadas otra vez |

- **La prueba en bioserver5:** Como los scripts 20 a 28, con un kit, en una carpeta aparte, `~/Tesis_Javiera/prueba_29`, con la muestra del 2 % de los pacientes y una grilla corta, y además una vuelta con todos los casos. Antes se ensayó entero en el portátil con un proyecto inventado. Corrió el 1 de enero de 2027, de 12:10 a 16:16, con a lo más 10 procesadores y menor prioridad, a la vez que la corrida oficial del script 28 y con una carga de 165 a 178 al empezar, sobre todo de otros usuarios. Sus 12 pasos terminaron con código 0:

  | Qué | Resultado |
  |---|---|
  | El lanzador oficial, en seco | Las 8 situaciones, bien |
  | Con todos los casos, antes de medir | Las elegidas, las candidatas y los casos de cada período son los esperados, y con las caídas del script 23 la votación da el subconjunto del 24: 10 variables en las definiciones de 7 días y 11 en las de 30 |
  | Con todos los casos, la vuelta 1 de `REING_7D_CDM` | Con XGBoost y el LASSO, sin mostrar ninguna importancia: las predicciones son las que guardó el script 20 y las caídas con todo el pliegue, las del 23, con diferencia 0 |
  | La muestra y las elegidas del 20 | 50.182 pacientes, 66.993 casos y 1.181.647 pares, los de las pruebas anteriores; LR03, RF01 y XGB01 en las cuatro definiciones |
  | El script 29 con la muestra | Las 12 tablas en 18,7 minutos, con sus 24 verificaciones. Frente al 20, a lo más 1,4 × 10⁻¹⁶ de diferencia; frente al 23, 0 |
  | La segunda corrida | Con todo guardado no midió nada, y los CSV quedaron idénticos. Sin las tres tablas de `REING_7D_CDM` midió solo esas, y salieron iguales hasta el último decimal |
  | La prueba | Las 24 comprobaciones, en 33 segundos. La vuelta 1 de `REING_7D_CDM` entrenada otra vez, con 304 respuestas cambiadas, dio lo mismo: a lo más 4,5 × 10⁻¹⁶ de diferencia en las caídas |
  | Los errores puestos | Detectó los 31, en 20,7 minutos; la prueba sin cambios pasó antes y después |

  No se lee nada de la estabilidad: es una muestra con una grilla corta, y en alguna vuelta de un período hay solo 16 reingresos.
- **La corrida oficial:** Con `lanzar_29.sh`, dentro de tmux, cuando termine la del script 28, porque juntas pasarían de los 51 procesadores de D68. Es una estimación gruesa: unas 10 horas con la carga que había al correr el script 23, de las que 4 son del Random Forest y otras 4, de desordenar y medir. Con el servidor muy ocupado puede pasar de un día: en la prueba, con menor prioridad, entrenar una vuelta del LASSO tardó 3,5 veces lo que en el 23.
- **Alternativa descartada:** Entrenar un modelo por período. Responde otra pregunta, si cada período elegiría lo mismo por su cuenta, y esos modelos no son los que se evalúan en la 4.1.
- **Lo que falta:** La corrida oficial y una entrada con sus resultados.
- **Visto bueno:** La persona a cargo de la tesis aprobó el diseño y lo que se deja escrito antes de ver resultados, y pidió escribir el script, el 1 de enero de 2027 («Sí, escríbelo»), y pasarlo al proyecto el 1 de enero de 2027 («Sí, pásalos»), después de la prueba en bioserver5.
- **Completa a:** D76 y D78, con la importancia y la votación de cada período.
- **Evidencia:** El resumen de la prueba en bioserver5 (`salidas/resumen.txt` en `~/Tesis_Javiera/prueba_29/`), que pegó la persona a cargo el 1 de enero de 2027. El script, su prueba y los parámetros se copiaron al proyecto idénticos por SHA-256 a los del kit (`1a3d9f8d…0a3f`, `24e1376c…0464` y `e934f918…5dc7`). Los casos, las tasas y la ventana de cada período salen de `modelos_casos.parquet`, con un programa de solo lectura.
- **Estado:** Adoptada. Pendiente de validar con profesor guía.

---

### D95 · 2027-01-01 · Cómo se informa un «no se puede afirmar» en el conjunto de prueba, escrito antes de abrirlo
- **Actividad:** 3.3 (responde a la revisión del profesor guía del 30 de diciembre de 2026, sobre el informe de avance 8). Se aplica en la actividad 4.1, en la Etapa 7.
- **Por qué:** La regla de D88 dice que, si en una definición ningún modelo pierde y alguno da «no se puede afirmar», el conjunto de prueba no permite afirmar la hipótesis y «se informa tal cual». Faltaba escribir qué se dice en ese caso y qué no se hace después. El profesor guía pidió dejarlo escrito antes de abrir el conjunto de prueba: «Se propone informar la caída con su intervalo, decir que la prueba no tiene la precisión para decidir con ese margen y no agregar análisis después de ver el resultado». Si se resolviera con el resultado a la vista, cualquier análisis nuevo parecería buscado hasta que saliera bien.
- **Por qué puede salir:** El conjunto de prueba tiene 836.720 casos, la cuarta parte de los 3.347.652 de desarrollo. El ancho de un intervalo depende de la raíz del número de casos: con 4 veces menos casos, el intervalo es el doble de ancho. Una caída igual a la de hoy puede entonces cruzar el margen. De las 12 comparaciones del subconjunto estable (K10) que cuentan para la hipótesis, hoy son 2 las que dan «no se puede afirmar» (H57). Con las mismas caídas y los intervalos el doble de anchos serían 4:

  | Definición y modelo | Caída de la AUPRC, hoy | Con el doble de ancho | Caída del AUROC, hoy | Con el doble de ancho | Veredicto |
  |---|---|---|---|---|---|
  | `REING_7D`, XGBoost | 8,2 % (7,2 a 9,2) | 6,2 a 10,2 | 0,0108 (0,0101 a 0,0116) | 0,0093 a 0,0124 | De «no pierde» a «no se puede afirmar» |
  | `REING_7D`, LASSO con tramos | 10,2 % (9,3 a 11,0) | 8,5 a 11,8 | 0,0210 (0,0201 a 0,0219) | 0,0192 a 0,0228 | De «pierde» a «no se puede afirmar» |
  | `REING_7D_CDM`, XGBoost | 9,3 % (7,5 a 11,1) | 5,7 a 12,8 | 0,0051 (0,0043 a 0,0059) | 0,0034 a 0,0067 | Sigue en «no se puede afirmar» |
  | `REING_7D_CDM`, Random Forest | 9,9 % (8,3 a 11,4) | 6,7 a 12,9 | −0,0052 (−0,0065 a −0,0040) | −0,0077 a −0,0027 | Sigue en «no se puede afirmar» |

  Las otras 8 no cambian: 5 «no pierde» y 3 «pierde». Es una cuenta aproximada, hecha con la validación cruzada, y no un resultado del conjunto de prueba. Ahí las caídas pueden ser algo mayores, porque el subconjunto se eligió con los mismos pliegues con que se midió. El LASSO es el de los deciles: su forma definitiva la decide el script 28 (D93).
- **Decisión, qué se informa:** En cada comparación de D88 con ese veredicto, del K10, el núcleo común o las cinco variables de la hipótesis frente al modelo completo:

  | Qué | Cómo |
  |---|---|
  | La caída | La de la AUPRC, en % relativo, y la del AUROC, en puntos, cada una con su intervalo al 95 %, igual que con los otros dos veredictos |
  | La frase, siempre la misma | «En `REING_7D`, con XGBoost, la AUPRC cae 8,2 %, con un intervalo de 6,2 % a 10,2 %. El conjunto de prueba no tiene la precisión para decidir con un margen de 10 %: no se puede afirmar que el subconjunto conserve la capacidad, ni que la pierda». Estas cifras son el ejemplo de la tabla anterior. Si lo que cruza es el AUROC, la frase lleva su caída y el margen de 0,02; si cruzan los dos, lleva los dos |
  | La hipótesis en esa definición | La lectura de D88, que no cambia |

- **Decisión, qué no se hace después de ver el resultado:**

  | Qué | Detalle |
  |---|---|
  | Agregar análisis | Ninguno que no esté escrito en las bitácoras antes de abrir el conjunto de prueba |
  | Cambiar la medida | Ni los márgenes de 10 % y 0,02, ni el intervalo al 95 %, ni los 1.000 remuestreos por paciente |
  | Cambiar lo que se compara | Ni los subconjuntos, ni los modelos y sus valores, ni la forma del LASSO (D93) |
  | Juntar definiciones | Cada una se lee por separado, como en D88: no se promedian ni se suman para tener más casos |

- **Qué propuso el profesor guía y qué se precisa aquí:** Informar la caída con su intervalo, decir que falta precisión y no agregar análisis son su propuesta. La frase exacta y la lista de lo que no se cambia se precisan en esta entrada, y se le informan.
- **Qué se sabía al escribirla:** Los resultados de la validación cruzada (H57). No los del script 28, que corría en bioserver5, ni nada del conjunto de prueba, que sigue cerrado. Si hubiera que cambiar algo de esta entrada, sería con otra que lo declare, como en D88.
- **Visto bueno:** La persona a cargo de la tesis aprobó esta decisión el 1 de enero de 2027, con el ejemplo de `REING_7D` a la vista, y pidió escribirla («Sí, escríbela»).
- **Completa a:** D88, en cómo se informa su tercera lectura, y D64 (bitácora de la 3.2), en el mismo veredicto.
- **Evidencia:** La revisión, en `Informes de avance/Correcciones profesor/revision3.3(parte2).pdf` (fuera de Git). Las caídas y sus intervalos, de `reportes/25_comparaciones.csv`. Los intervalos el doble de anchos se calcularon con un programa de solo lectura y se rehicieron con otro, desde los 1.000 remuestreos guardados por los scripts 25 y 27: salen los mismos 12 veredictos.
- **Estado:** Adoptada. Pendiente de validar con profesor guía.

---

### D96 · 2027-01-01 · Las métricas del conjunto de prueba, también por período, por el identificador que cambia en 2021
- **Actividad:** 3.3 (responde a la revisión del profesor guía del 30 de diciembre de 2026, sobre el informe de avance 8). Se aplica en la actividad 4.1, en la Etapa 7.
- **Por qué:** El identificador de paciente cambia en 2021 (D03) y los dos bloques no se pueden enlazar (D27 y H19, bitácora de la 2.3). Una persona puede quedar en el conjunto de desarrollo con un identificador y en el de prueba con el otro. El modelo ya habría visto lo que no cambia en ella, como su edad, su sexo o sus diagnósticos crónicos, y las cifras saldrían algo mejores de lo que corresponde. El profesor guía pidió decir cuánto puede pesar y dejar escrito antes un análisis simple: «Las métricas de la prueba se informan también por período, 2019 a 2020 y 2021 a 2024. Si los resultados son parecidos entre los dos períodos, el efecto es chico. Si difieren, se informa».
- **Cuánto puede pesar:** No se puede medir, porque los bloques no se enlazan. H19 lo estima por analogía con el bloque B: cerca de 1 de cada 5 personas del bloque A (19,5 %) estaría también en el bloque B, unas 280 mil. Como cada identificador va al conjunto de prueba con una probabilidad de 1 en 5, resulta:

  | En el conjunto de prueba | 2019 a 2020 | 2021 a 2024 |
  |---|---|---|
  | Identificadores | 287.391 | 519.762 |
  | De ellos, los que estarían en desarrollo con otro identificador | 44.833 (15,6 %) | 44.833 (8,6 %) |

  En total serían unas 90 mil personas: el 6,2 % de las del bloque A, como dice H19, y cerca del 11 % de las del conjunto de prueba. En 2019 a 2020 la proporción es casi el doble. Si las personas repetidas inflaran los resultados, ese período debería salir mejor que el otro.
- **Decisión, qué se informa:**

  | Qué | Cómo |
  |---|---|
  | Los períodos | El año del alta: 2019 a 2020 y 2021 a 2024, los dos bloques del identificador |
  | Las medidas | El AUROC y la AUPRC, con su intervalo al 95 %, con los mismos 1.000 remuestreos por paciente, y con los casos, los reingresos y la tasa de cada período. La AUPRC, también dividida por la tasa, como en D41 |
  | De qué modelos | Los de D88: el completo, el subconjunto estable (K10), el núcleo común y las cinco variables de la hipótesis, en los tres modelos y las cuatro definiciones |
  | Al lado | Lo mismo en la validación cruzada, con las predicciones guardadas y sin entrenar nada. Se calcula antes de abrir el conjunto de prueba |

- **Decisión, cómo se comparan los dos períodos:** Con la diferencia de AUROC entre ellos y su intervalo al 95 %, y con el margen de 0,02 que ya usa la regla de D64:

  | Lectura | Cuándo |
  |---|---|
  | Parecidos | Todo el intervalo de la diferencia queda entre −0,02 y 0,02 |
  | Difieren | Todo el intervalo queda fuera de ese rango |
  | No se puede afirmar | El intervalo cruza uno de los dos límites |

  La AUPRC no se usa para compararlos porque depende de la tasa de reingreso, que no es la misma: en desarrollo, la de `REING_30D` es 5,68 % en 2019 a 2020 y 6,00 % en 2021 a 2024. La precisión alcanza para este margen: con los reingresos que tendría cada período en el conjunto de prueba, el intervalo de la diferencia iría de ± 0,005 en `REING_30D` a ± 0,011 en `REING_7D_CDM`. Es una cuenta aproximada, hecha con los remuestreos de la validación cruzada.
- **Decisión, qué no se hace:**

  | Qué | Detalle |
  |---|---|
  | Juzgar la hipótesis por período | La regla de D88 usa todos los años juntos. Por período no se da ningún veredicto de los subconjuntos, para que nadie pueda quedarse con el período que más convenga |
  | Cambiar algo por el resultado | Ni los modelos, ni los conjuntos, ni la partición, ni la regla. Se informa salga lo que salga (D95) |

- **Lo que hay que declarar al leerlo:**

  | Límite | Qué significa |
  |---|---|
  | Los períodos difieren en otras cosas | En desarrollo, al 59,9 % de los casos de 2019 a 2020 le falta parte de los 12 meses de historia (`VENTANA_CORTADA`, D42), frente al 22,9 % de los de 2021 a 2024, y 2020 fue el año de la pandemia. Si los períodos difieren, el identificador es solo una de las causas posibles |
  | «Parecidos» no prueba que no pese | Dos efectos contrarios se pueden compensar: las personas repetidas subirían las cifras de 2019 a 2020, y la historia incompleta las bajaría |
  | La validación cruzada tiene el mismo problema | Sus pliegues se agrupan por identificador, así que una persona con dos puede quedar en dos pliegues. Sirve para comparar, no como una referencia sin ese efecto |

- **Qué pidió el profesor guía y qué se precisa aquí:** Las métricas por período y qué decir si son parecidas o si difieren son su propuesta. El margen de 0,02, no juzgar la hipótesis por período, lo que hay que declarar y agregar la validación cruzada se precisan en esta entrada, y se le informan.
- **Qué se sabía al escribirla:** Nada de estas métricas: el AUROC y la AUPRC no se habían calculado por período en ningún conjunto. Por año solo estaban el intercepto y la pendiente de calibración (D56, bitácora de la 2.3), que se siguen informando.
- **Alternativa descartada:** Enlazar los bloques por sexo, fecha de nacimiento y comuna, para sacar a las personas repetidas. Dentro del bloque B solo el 36,6 % de esas coincidencias es la misma persona (H19), y el profesor guía pidió no corregirlo con un emparejamiento así (D27).
- **Lo que falta:** Calcularlas en la validación cruzada, en bioserver5, y programarlas en la 4.1.
- **Visto bueno:** La persona a cargo de la tesis aprobó esta decisión el 1 de enero de 2027 («Sí, escríbela»), después de que se le explicara qué significa cada lectura y qué hay que declarar.
- **Completa a:** D41 (bitácora de la 2.3), en cómo se informan las métricas del conjunto de prueba; D88, en lo que no entra en su regla, y H19, en cuánto puede pesar en el conjunto de prueba.
- **Evidencia:** La revisión, en `Informes de avance/Correcciones profesor/revision3.3(parte2).pdf` (fuera de Git). Los identificadores, de `particion_identificadores.parquet`; las tasas y la ventana de cada período, de `modelos_casos.parquet`, que es solo de desarrollo; los errores estándar, de los 1.000 remuestreos guardados por los scripts 25 y 27. Todo con un programa de solo lectura: el conjunto de prueba no se abrió.
- **Estado:** Adoptada. Pendiente de validar con profesor guía.

---

### D97 · 2027-01-01 · Qué se concluye según lo que salga en el conjunto de prueba, y sobre todo si la hipótesis se rechaza
- **Actividad:** 3.3 (responde a la revisión del profesor guía del 30 de diciembre de 2026, sobre el informe de avance 8). Se aplica en la actividad 4.1, en la Etapa 7, y en las conclusiones del trabajo.
- **Por qué:** D88 dice cómo se lee la hipótesis en cada definición, pero no cómo se escribe la conclusión. El profesor guía advirtió que, si el conjunto de prueba repite la validación cruzada, la hipótesis se rechaza en las cuatro definiciones, y pidió que la conclusión no quede reducida a eso: «Es un resultado válido y no le quita valor al trabajo». Se escribe antes de abrir el conjunto de prueba para que quede claro que la forma de contarlo no se eligió después de ver el resultado.
- **Qué pasaría si se repitiera la validación cruzada:** Con el subconjunto estable (K10) frente al modelo completo (H57), la caída de la AUPRC y el veredicto, que mira también el AUROC:

  | Definición | XGBoost | Random Forest | LASSO con tramos | Lectura de D88 |
  |---|---|---|---|---|
  | `REING_7D` | 8,2 %: no pierde | 7,2 %: no pierde | 10,2 %: pierde | Se rechaza |
  | `REING_7D_CDM` | 9,3 %: no se puede afirmar | 9,9 %: no se puede afirmar | 13,6 %: pierde | Se rechaza |
  | `REING_30D` | 6,8 %: no pierde | 5,8 %: no pierde | 11,5 %: pierde | Se rechaza |
  | `REING_30D_CDM` | 8,0 %: no pierde | 7,3 %: no pierde | 12,5 %: pierde | Se rechaza |

  Basta que un modelo pierda para rechazarla. El LASSO es el de los deciles: su forma definitiva la decide el script 28 (D93).
- **Decisión, en qué orden se escribe la conclusión:** El mismo si la hipótesis se respalda, si se rechaza o si no se puede afirmar:

  | Orden | Qué se escribe |
  |---|---|
  | 1. El resultado | En cuántas de las cuatro definiciones se respalda, en cuántas se rechaza y en cuántas no se puede afirmar, con la regla de D88 y sin suavizarlo |
  | 2. Lo que sí se obtuvo | La frase que propuso el profesor guía, ajustada a lo que salga en el conjunto de prueba |
  | 3. Las cinco variables de la hipótesis | Si bastan solas, con su caída y su intervalo, y cuáles son estables |
  | 4. Al lado, como dato exploratorio | El subconjunto de unas 20 variables (K20) en la validación cruzada |

- **La frase:** «Un subconjunto de diez u once variables conserva la capacidad con los modelos de árboles en tres definiciones, pero no con un modelo lineal, y de las cinco variables propuestas solo tres son estables en todas las definiciones». Así quedaría si se repitiera la validación cruzada. Se ajusta de esta manera:

  | Parte | Cómo se ajusta |
  |---|---|
  | «Con los modelos de árboles en tres definiciones» | Se cuentan las definiciones en que XGBoost y el Random Forest dan «no pierde» los dos, en el conjunto de prueba. Si en una lo da solo uno, se nombra cuál. Si alguno da «no se puede afirmar», va además lo que dice D95 |
  | «Pero no con un modelo lineal» | Solo si el LASSO con tramos da «pierde». Si da otro veredicto, se escribe ese, en las definiciones que corresponda |
  | «Solo tres son estables en todas las definiciones» | No cambia: sale de la votación, que usa solo el conjunto de desarrollo (H52) |

- **Las cinco variables de la hipótesis:** Solas pierden hoy en los tres modelos y en las cuatro definiciones: la AUPRC cae de 19,2 % a 46,5 % (H57). La cifra oficial será la del conjunto de prueba. Cuáles son estables ya se sabe:

  | Variable | En qué definiciones es estable |
  |---|---|
  | `CDM`, `ESTADIA` y `EDAD` | En las cuatro |
  | `HOSP_PREVIAS` | Solo en las de 30 días. Otras dos de la historia, `HOSP_PREVIAS_NO_PLANIF` y `DIAS_ULTIMA_HOSP`, lo son en las cuatro |
  | `INDICE_COMORBILIDAD` | En ninguna |

- **El dato exploratorio:** Con el K20, que tiene de 21 a 23 variables y códigos, ninguno de los tres modelos pierde en ninguna definición, en la validación cruzada y con el LASSO de siempre (H53). Sugiere que el modelo lineal necesita más variables, no que el subconjunto no sirva. Como dice D88, no respalda ni rechaza la hipótesis.
- **Lo que no se hace:** Presentar el rechazo como si no lo fuera, ni cambiar la regla para juzgar modelo por modelo porque los árboles se sostienen (D88).
- **Qué pidió el profesor guía y qué se precisa aquí:** La frase, y que la conclusión no quede en «se rechaza», son suyas. El orden, cómo se ajusta la frase, el dato del K20 y que valga para cualquier resultado se precisan en esta entrada, y se le informan.
- **Qué se sabía al escribirla:** Los resultados de la validación cruzada (H52, H53 y H57). No los del script 28, que corría en bioserver5, ni nada del conjunto de prueba, que sigue cerrado.
- **Visto bueno:** La persona a cargo de la tesis aprobó esta decisión el 1 de enero de 2027, con el ejemplo de `REING_30D` a la vista, y pidió escribirla («Sí, escríbela»).
- **Completa a:** D88, en cómo se escribe la conclusión.
- **Evidencia:** La revisión, en `Informes de avance/Correcciones profesor/revision3.3(parte2).pdf` (fuera de Git). Las caídas y los veredictos, de `reportes/25_comparaciones.csv` y, los del K20, de `reportes/22_comparaciones.csv`. Las variables estables, de `reportes/24_subconjuntos.csv`. Todo se leyó con un programa de solo lectura.
- **Estado:** Adoptada. Pendiente de validar con profesor guía.

## Pendientes

- Los scripts, en el orden de D80. El 19 ya corrió en bioserver5, con su prueba, y sus reportes están en el proyecto (H46). El 20 corrió en bioserver5 del 6 al 10 de diciembre de 2026, con sus dos pruebas (H48): sus reportes están en el proyecto, y las 12 combinaciones elegidas, en `reglas/parametros.csv` (la pausa de D80). El 21 (D83) corrió su etapa `listas` del 10 al 12 de diciembre, con su prueba, y el 22 (D84), el paso 2 el 12 de diciembre, con la suya: los reportes de los dos están en el proyecto, y la elección de la lista quedó cerrada (H49). El 23 (D85) corrió el 13 y el 14 de diciembre, pero su prueba falló por los empates del Random Forest (H50); se corrigió y corrió otra vez del 16 al 17 de diciembre, con su prueba y con el 22 (H51). El 24 (D86) votó el 17 de diciembre, con su prueba (H52), y el paso 3 quedó cerrado. El 21 con `--etapa subconjuntos` y el 22 hicieron el paso 4 el 17 y el 18 de diciembre, con sus pruebas (H53): los cuatro pasos de D69 están hechos, y los reportes de todos los scripts están en el proyecto. El 25 (D87) se probó en bioserver5 el 20 de diciembre, con su kit, y su corrida oficial empezó el 21, con `lanzar_25.sh`; la parte del LASSO de los subconjuntos terminó el 22. Su XGBoost lo entrena el 27 (D91), con `lanzar_27.sh`, que releva a ese lanzador y sigue su orden. El 23 terminaron los árboles de los subconjuntos, y su prueba falló en una comprobación, que se corrigió (H56). La corrida entera terminó el 27, con la prueba corregida y la del script 27 sin fallas, y sus reportes están en el proyecto (H57). El 26 (D92), que revisa los bordes, se probó en bioserver5 el 23 de diciembre, con su kit; su corrida oficial empezó el 27, cuando terminó la del 25, y terminó el 29, con sus dos pruebas sin fallas, y sus reportes están en el proyecto (H58). El 28 (D93), que prueba los conteos de la historia con cortes fijos en el LASSO con tramos, se probó en bioserver5 el 30 de diciembre, con su kit, y su corrida oficial se lanzó el 1 de enero de 2027. El 29 (D94), que mide la importancia de cada variable en cada período, se probó en bioserver5 el 1 de enero, con su kit: falta su corrida oficial, después de la del 28.
- `procesadores` (50, en los parámetros de la 3.2) no cambia hasta que termine la 3.3 (D82 y H47).
- Terminar la corrida oficial del script 28 (D93), lanzada el 1 de enero de 2027, y una entrada con sus resultados y la forma definitiva del LASSO, según el criterio que ya está escrito.
- La corrida oficial del script 29 (D94), con `lanzar_29.sh`, cuando termine la del 28, y una entrada con sus resultados.
- Los siete casos de H58, que el profesor guía respondió el 30 de diciembre de 2026. En el de las cinco variables de la hipótesis se deja la elegida. En los seis de la lista sin filtro se usa la combinación mejor, con sus intervalos exactos, y el rango no se amplía más. Falta calcular esos intervalos en bioserver5, desde las predicciones guardadas y sin entrenar nada, y declarar que la mejora sale siempre en el valor más lejano que se probó.
- Lo que pidió el profesor guía el 30 de diciembre de 2026, en su revisión del informe de avance 8, en la que aprobó las cuatro decisiones, la tercera con el cambio de los siete casos de H58. Los dos puntos de los datos ya están comprobados (H59) y van en la respuesta. Falta:

  | Cuándo | Qué |
  |---|---|
  | Antes de abrir el conjunto de prueba | La forma definitiva del LASSO, con los resultados del script 28 (D93). Lo demás que pidió dejar escrito ya está en D95, D96 y D97 |
  | En la validación cruzada | La importancia de cada variable por período (D94: falta su corrida oficial); las métricas por período de los modelos de D88 (D96); y cuántos reingresos se dejan de detectar en el 5 % de casos con mayor riesgo al usar el subconjunto en vez del completo |
  | En el documento final | Declarar que los intervalos no incluyen la variación del entrenamiento, y las observaciones menores |

- La 4.1 no empieza hasta que esté lo que va antes de abrir el conjunto de prueba (el pendiente anterior) y el profesor guía dé su visto bueno. Ahí la hipótesis se juzga con la regla de D88, escrita antes de los resultados del script 25 (H57); un «no se puede afirmar» se informa como dice D95, las métricas van también por período (D96) y la conclusión sigue el orden de D97. Además de lo que el profesor guía pidió para la 4.1 en su revisión del 28 de noviembre (el pendiente siguiente), la versión sin hospital va como análisis de sensibilidad declarado de antemano (decisión 2), con los tres códigos de H55 señalados como reemplazo parcial del hospital.
- Lo que pidió el profesor guía para la 4.1 (la discriminación y la calibración por separado y un ajuste del intercepto con los datos más recientes) está en los pendientes de la bitácora de la 3.2.
