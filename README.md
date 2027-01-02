# Análisis de reingresos hospitalarios sobre datos GRD — Código

Los datos originales del DEIS están fuera de esta carpeta, en `..\Datos\` (`txt\`, `Zip\` y `Tablas auxiliares\`), y nunca se modifican.

## Estructura

El trabajo se organiza en una carpeta por actividad de la Carta Gantt. Cada carpeta de actividad contiene sus `scripts\`, sus `reportes\` y, si corresponde, sus `reglas\`.

| Carpeta | Contenido | En Git |
|---|---|---|
| `1.2_exploracion_calidad/` | Scripts que examinan los datos sin modificarlos, y sus reportes: identificador de paciente, cobertura de catálogos y perfil de columnas. | Sí |
| `2.1_integracion_homogenizacion/` | Scripts que transforman los datos (conversión, homogenización, integración y diccionario), sus reportes y las tablas de reglas revisables en Excel. | Sí |
| `2.2_depuracion_etiquetado/` | Depuración y etiquetado del reingreso: scripts, reportes, su propia `bitacora.md`, las tablas `reglas/criterios_exclusion.csv` (qué exclusiones están activas, con su justificación) y `reglas/parametros.csv` (umbrales), y `pruebas/`, con los programas que contrastan los resultados con otro método. | Sí |
| `2.3_validacion_particion/` | Partición inicial en desarrollo (80 %) y prueba (20 %), reserva del conjunto de prueba y grupos de la validación temporal: scripts, reportes, su propia `bitacora.md`, `reglas/parametros.csv` (semilla del proyecto, tamaño de la prueba, variable principal y años de la validación temporal) y `pruebas/`, con los programas que contrastan la partición y los grupos. | Sí |
| `3.1_filtro_dimensionalidad/` | Ingeniería de variables y filtro de dimensionalidad (Etapa 3 de la propuesta): deja, para cada variable de reingreso, los códigos de diagnósticos y procedimientos con un tamaño de efecto (V de Cramér) mayor o igual a 0,01 y al menos 100 casos (lista A), más tres listas para comparar y las listas de cada pliegue de la validación cruzada, arma las demás variables de cada caso de estudio (las de la propuesta, la historia de 12 meses, el índice de comorbilidad y las demás columnas del CMBD) y junta todo en las tablas para los modelos. Scripts, reportes (entre ellos la lista fija de códigos retenidos, `reportes/14_codigos_retenidos.csv`), su propia `bitacora.md`, `reglas/` (`parametros.csv`, con los umbrales de los dos scripts; `prevision_grupos.csv`, `provincia_region.csv`, `comorbilidad_quan2005.csv`, con los códigos de Quan et al., 2005, `pesos_elixhauser.csv`, con los pesos de Moore et al., 2017, y de van Walraven et al., 2009, y `columnas_modelos.csv`, con el papel y la descripción de cada columna de las tablas para los modelos) y `pruebas/`, con los programas que contrastan el filtro, las variables y las tablas. | Sí |
| `3.2_entrenamiento_modelos/` | Entrenamiento de la regresión logística con multa L1, Random Forest y XGBoost con la validación cruzada de cinco pliegues (Etapas 4 y 5 de la propuesta), sobre las tablas para los modelos de la actividad 3.1, y comparación de las listas de códigos y del modelo sin hospital. Se ejecuta en el servidor del laboratorio (D58 y D65). Scripts, reportes, su propia `bitacora.md` (decisiones D58 a D67 y hallazgos H35 y H36), `reglas/parametros.csv` (las variables, los modelos, las listas, los valores de cada modelo, los procesadores, la ponderación, los sorteos de las métricas, la regla de los 0 y los márgenes de las comparaciones) y `pruebas/`, con los programas que contrastan el entrenamiento y las métricas. | Sí |
| `3.3_hiperparametros_subconjunto/` | Ajuste de los hiperparámetros de los tres modelos con la validación cruzada de cinco pliegues (Etapa 5 de la propuesta), comparación de la lista A con la lista sin filtro y con listas de referencia del mismo tamaño, extracción del subconjunto de variables por consenso entre los modelos (Etapa 6), con y sin hospital, y ajuste de cada subconjunto y lista de referencia con el mismo protocolo, también con las numéricas del LASSO en tramos, por la revisión del informe de avance 7 (D87), y con los conteos de la historia en cortes fijos, por la del informe 8 (D93); y la importancia de cada variable en cada período, por la misma revisión (D94). Se ejecuta en bioserver5 (D68). Scripts, reportes, su propia `bitacora.md` (decisiones desde D69), `reglas/parametros.csv` (las listas que se comparan y la elegida, cuántas listas al azar, el umbral de las variables casi iguales, los rangos y tamaños de las búsquedas del ajuste, la regla de elección, la combinación elegida de cada variable y modelo (H48), las listas que se entrenan con los valores elegidos, cuántos ajustes del LASSO corren a la vez, cuántas veces se desordena cada candidata, los valores de k de la votación, cuántos modelos deben votar por una candidata, en cuántas definiciones debe ser estable para entrar al ampliado, los conjuntos que se ajustan de nuevo, las cinco variables de la hipótesis, cuántos tramos por numérica en el LASSO, desde qué combinaciones y con qué valores se mira más allá de los bordes, qué conteos van con cortes fijos y cuántas mejoras hacen falta para quedarse con ellos, los períodos en que se mide la importancia, y las carpetas de los insumos, de las predicciones, de las métricas, de las importancias y de los subconjuntos) y `pruebas/`, con los programas que contrastan cada script. | Sí |
| `data/interim/` | Parquet intermedios generados por los scripts (`crudo_<año>`, `homog_<año>`, `ids_<año>`). Compartida por todas las actividades. | No |
| `data/processed/` | Tabla integrada 2019–2024 (`grd_2019_2024.parquet`), tabla depurada (`grd_depurado.parquet`), tabla etiquetada con las variables objetivo (`grd_etiquetado.parquet`), conjunto de cada egreso (`particion.parquet`) y de cada identificador de paciente (`particion_identificadores.parquet`), conjunto de desarrollo (`desarrollo.parquet`), que es el único que usan las etapas de modelado, grupos de la validación temporal y pliegues de la validación cruzada de sus casos de estudio (`validacion_temporal.parquet`), asociación de cada código de diagnóstico o procedimiento con cada variable de reingreso, pase o no el filtro (`filtro_codigos.parquet`), códigos de cada lista, de todo desarrollo y de cada pliegue (`listas_codigos.parquet`), las 30 variables de cada caso de estudio de desarrollo (`variables_casos.parquet`) y las tablas que leen los modelos: una fila por caso de estudio de desarrollo (`modelos_casos.parquet`) y una por caso y código (`modelos_codigos.parquet`). En `predicciones_3.2/`, las predicciones fuera de pliegue de la validación cruzada, una tabla por combinación de variable, modelo, lista, hospital y ponderación (script 17, en el servidor). En `metricas_3.2/`, las métricas de cada combinación, sin sorteo y en cada uno de los 1.000 sorteos de pacientes (script 18, en el servidor). En `insumos_3.3/`, las listas de referencia y las candidatas de la 3.3 (script 19), en `predicciones_3.3/ajuste/`, las predicciones fuera de pliegue de cada variable y combinación del ajuste de los hiperparámetros (script 20), y en `predicciones_3.3/listas/` y `predicciones_3.3/subconjuntos/`, las del entrenamiento con los valores elegidos de cada variable, modelo y lista o subconjunto (script 21), que lee los subconjuntos que deja el script 24 en `subconjuntos_3.3/`. En `importancias_3.3/`, cada caída de la AUPRC y del AUROC al desordenar cada candidata en cada vuelta, y en `predicciones_3.3/sin_hospital/`, las predicciones fuera de pliegue de la lista A sin el hospital (script 23). En `metricas_3.3/`, las métricas de cada una de esas tablas, sin remuestreo y en cada uno de los 1.000 remuestreos por paciente (script 22). En `predicciones_3.3/conjuntos/`, las predicciones fuera de pliegue de cada variable, conjunto y combinación del ajuste de cada conjunto, y en `metricas_3.3/conjuntos/`, las métricas de los modelos completos y de las combinaciones elegidas (script 25). En `predicciones_3.3/control_27/`, las predicciones con que se comprueba que XGBoost da lo mismo con un procesador (script 27), y en `predicciones_3.3/bordes/`, las de las combinaciones más allá de los bordes de los rangos (script 26). En `predicciones_3.3/conteos/` y `metricas_3.3/conteos/`, las predicciones y las métricas del LASSO con los conteos en cortes fijos (script 28). En `importancias_periodos_3.3/`, las caídas de cada candidata en cada período (script 29); todo, en el servidor. | No |
| `data/reserva/` | Conjunto de prueba (`prueba.parquet`). Está apartado, como archivo de solo lectura: no se abre hasta la evaluación final. Su hash está registrado en `docs/version_particion.csv`. | No |
| `docs/` | Documentación transversal: `bitacora.md` (hallazgos y decisiones de las actividades 1.2 y 2.1) y su versión Word; `diccionario_datos.md` (las 136 columnas de la tabla integrada); `diccionario_conjunto_analitico.md` (las 163 columnas de la tabla etiquetada, que es la que usan las etapas siguientes); `version_conjunto_analitico.csv` (versiones registradas de esa tabla, con su hash) `version_particion.csv` (versiones registradas de la partición, con el hash del conjunto de prueba); `diccionario_tablas_modelos.md` (las columnas de las tablas para los modelos y cómo se usan) y `version_tablas_modelos.csv` (versiones registradas de esas tablas, con su hash). | Sí |
| `herramientas/` | Utilidades que no procesan datos, como `bitacora_word/`, que genera la versión Word de la bitácora. | Sí |

Todo lo que está en `data/` se puede regenerar ejecutando los scripts sobre `..\Datos\`.

## Scripts, en orden de ejecución

El número de cada script indica el orden, aunque estén en carpetas distintas.

| N.º | Actividad | Script | Qué hace | Salida |
|---|---|---|---|---|
| 01 | 1.2 | `1.2_exploracion_calidad/scripts/01_diagnostico_ids.py` | Revisa si el identificador de paciente se mantiene entre años. | `reportes/01_diagnostico_ids.md` |
| 02 | 1.2 | `1.2_exploracion_calidad/scripts/02_cobertura_tablas_auxiliares.py` | Cruza los códigos de la base con los catálogos del DEIS. | `reportes/02_cobertura_tablas_auxiliares.md` |
| 03 | 2.1 | `2.1_integracion_homogenizacion/scripts/03_convertir_parquet.py` | Convierte los seis txt a Parquet sin transformar. | `data/interim/crudo_<año>.parquet`, `reportes/03_conversion_parquet.md` |
| 04 | 1.2 | `1.2_exploracion_calidad/scripts/04_perfil_columnas.py` | Describe las 129 columnas por año (formatos, "sin dato", categorías). | `reportes/04_perfil_columnas.md` |
| 05 | 2.1 | `2.1_integracion_homogenizacion/scripts/05_homogenizar.py` | Aplica las reglas de homogenización y `reglas/equivalencias_categorias.csv`. | `data/interim/homog_<año>.parquet`, `reportes/05_homogenizacion.md` |
| 06 | 2.1 | `2.1_integracion_homogenizacion/scripts/06_integrar.py` | Une los seis años, agrega `ID_EGRESO` y marca los duplicados. | `data/processed/grd_2019_2024.parquet`, `reportes/06_integracion.md` |
| 07 | 2.1 | `2.1_integracion_homogenizacion/scripts/07_diccionario_datos.py` | Genera el diccionario de datos con `reglas/descripciones_columnas.csv`. | `docs/diccionario_datos.md` |
| 08 | 2.2 | `2.2_depuracion_etiquetado/scripts/08_depurar.py` | Elimina los duplicados, asigna la persona (y marca la identidad ambigua) y el episodio asistencial (traslados) y marca los criterios de exclusión de `reglas/criterios_exclusion.csv`, entre ellos los tratamientos periódicos (E15). | `data/processed/grd_depurado.parquet`, `reportes/08_depuracion.md`, `reportes/08_derivaciones_por_hospital.csv` |
| 09 | 2.2 | `2.2_depuracion_etiquetado/scripts/09_etiquetar.py` | Calcula las cuatro variables objetivo de reingreso no planificado (7 y 30 días; por cualquier causa y misma CDM) de cada caso de estudio. | `data/processed/grd_etiquetado.parquet`, `reportes/09_etiquetado.md`, `reportes/09_tasas_por_hospital.csv` |
| 10 | 2.3 | `2.3_validacion_particion/scripts/10_particionar.py` | Reparte los identificadores de paciente entre desarrollo (80 %) y prueba (20 %), estratificando por bloque y por las cuatro variables objetivo, y aparta el conjunto de prueba. Desde la versión 3 conserva el reparto registrado (`reparto` = REGISTRADO): cada identificador queda en el conjunto que ya tenía. Se ejecuta después del script 12: solo reparte la versión registrada de la tabla etiquetada. | `data/processed/particion.parquet`, `data/processed/particion_identificadores.parquet`, `data/processed/desarrollo.parquet`, `data/reserva/prueba.parquet`, `reportes/10_particion.md`, `docs/version_particion.csv` |
| 11 | 2.2 | `2.2_depuracion_etiquetado/scripts/11_sensibilidad.py` | Análisis de sensibilidad: vuelve a calcular las cuatro variables cambiando una decisión cada vez (actividades de 2019, cirugía mayor ambulatoria, sesiones Z51, partos con valor 0 en las variables relacionadas, CDM 13 y 14, censura sin margen, solo traslados con marca, derivados como casos de estudio, tratamientos periódicos, identidad ambigua). En los escenarios de traslados y derivados desglosa las cifras que pidió explicar la revisión del profesor guía del 24 de octubre de 2026. Usa las funciones de los scripts 08 y 09 y no modifica las tablas de datos; no depende del script 10. | `reportes/11_sensibilidad.md` |
| 12 | 2.2 | `2.2_depuracion_etiquetado/scripts/12_diccionario_version.py` | Describe las columnas de la tabla etiquetada y registra su versión: el hash SHA-256 del archivo y de lo que lo produce. Hay que ejecutarlo de nuevo cada vez que la tabla cambia; no depende del script 10. | `docs/diccionario_conjunto_analitico.md`, `docs/version_conjunto_analitico.csv` |
| 13 | 2.3 | `2.3_validacion_particion/scripts/13_validacion_temporal.py` | Marca los grupos de la validación temporal interna: cada caso de estudio de desarrollo es de entrenamiento (2019–2022) o de evaluación (2023–2024), y en la evaluación se separan los pacientes nuevos de los ya vistos en 2021–2022. Asigna además el pliegue de la validación cruzada (1 a 5), con todos los casos de un paciente en el mismo pliegue. Lee solo el conjunto de desarrollo y se ejecuta después del script 10. | `data/processed/validacion_temporal.parquet`, `reportes/13_validacion_temporal.md` |
| 14 | 3.1 | `3.1_filtro_dimensionalidad/scripts/14_filtro_codigos.py` | Filtro de dimensionalidad: para cada código de diagnóstico (CIE-10) o de procedimiento (CIE-9-MC) de los casos de estudio de desarrollo, arma la tabla de 2×2 con cada variable de reingreso y calcula el chi-cuadrado, su valor p y la V de Cramér. Deja la lista fija de los códigos que pasan los umbrales de `reglas/parametros.csv` (lista A), las listas para comparar (C, agrupada y sin filtro) y las listas A, C y agrupada de cada pliegue, y cuenta cuántos pasarían con los umbrales de la sensibilidad. Lee solo el conjunto de desarrollo y se ejecuta después del script 13. | `data/processed/filtro_codigos.parquet`, `data/processed/listas_codigos.parquet`, `reportes/14_codigos_retenidos.csv`, `reportes/14_filtro_codigos.md` |
| 15 | 3.1 | `3.1_filtro_dimensionalidad/scripts/15_variables_casos.py` | Variables de los casos de estudio de desarrollo, que no pasan por el filtro: las administrativas y demográficas de la propuesta, la historia de 12 meses con la marca de ventana cortada, el índice de reingreso de Moore con las condiciones de Elixhauser de los diagnósticos secundarios (con el conteo, van Walraven y Charlson como comparación en el reporte) y las demás columnas del CMBD, con las tablas de `reglas/`. Lee solo el conjunto de desarrollo y se ejecuta después del script 10. | `data/processed/variables_casos.parquet`, `reportes/15_variables_casos.md` |
| 16 | 3.1 | `3.1_filtro_dimensionalidad/scripts/16_tablas_modelos.py` | Cierre de la actividad 3.1: junta lo que dejaron los scripts 13, 14 y 15 en las tablas que leen los modelos de la actividad 3.2. Una fila por caso de estudio de desarrollo, con los identificadores, las columnas de la validación, las 30 variables y las cuatro variables objetivo, y una fila por caso y código de alguna lista. Comprueba que cada código tenga los mismos casos que en el filtro, describe las columnas y registra la versión. Lee solo el conjunto de desarrollo y se ejecuta después del script 15. | `data/processed/modelos_casos.parquet`, `data/processed/modelos_codigos.parquet`, `docs/diccionario_tablas_modelos.md`, `docs/version_tablas_modelos.csv`, `reportes/16_tablas_modelos.md` |
| 17 | 3.2 | `3.2_entrenamiento_modelos/scripts/17_entrenar_modelos.py` | Entrena la regresión logística con multa L1, Random Forest y XGBoost con la validación cruzada de cinco pliegues y guarda la probabilidad que le da a cada caso el modelo que no lo vio (la predicción fuera de pliegue). Se ejecuta por etapas, en el orden de D64 (`tiempos`, `ensayo`, `base`, `sin_filtro`, `agrupada`, `sin_hospital` y `c`), con `--etapa`; antes comprueba la versión de las tablas para los modelos, y no repite lo ya guardado. Usa los valores de `reglas/parametros.csv`. Se ejecuta en el servidor del laboratorio, con el entorno de D65 y dentro de tmux, después del script 16. | `data/processed/predicciones_3.2/`, `reportes/17_registro.csv`, `reportes/17_entrenamiento.md` |
| 18 | 3.2 | `3.2_entrenamiento_modelos/scripts/18_metricas.py` | Calcula, con las predicciones fuera de pliegue del script 17, las métricas de cada combinación: AUPRC (precisión promedio), AUROC, Brier, prevalencia e intercepto y pendiente de calibración, en general y por año del alta, con intervalos de 1.000 sorteos de pacientes, los mismos en todas las combinaciones. Con esos sorteos da el veredicto del ensayo de la ponderación y los de la lista A frente a las otras listas y sin hospital. Calcula solo lo que falta, con varias combinaciones a la vez. Se ejecuta en el servidor, después de cada etapa del script 17. | `data/processed/metricas_3.2/`, `reportes/18_metricas.csv`, `reportes/18_comparaciones.csv`, `reportes/18_metricas.md` |
| 19 | 3.3 | `3.3_hiperparametros_subconjunto/scripts/19_insumos.py` | Prepara, antes de entrenar y sin mirar el reingreso (solo qué casos tienen dato), lo que leen los scripts siguientes de la 3.3: las listas de referencia de cada variable y vuelta (las más frecuentes y cinco al azar, del tamaño de la lista A de esa vuelta, D75), las candidatas de la votación (las 30 variables y los códigos de la lista A de todo el desarrollo, con las vueltas cuya lista trae cada uno, D80) y los grupos de candidatas casi iguales (parecido de 0,7 o más, con y sin hospital, D77 y D81). Se ejecuta en el servidor. | `data/processed/insumos_3.3/listas_referencia.parquet`, `data/processed/insumos_3.3/candidatas.parquet`, `reportes/19_listas_referencia.csv`, `reportes/19_pares.csv`, `reportes/19_insumos.md` |
| 20 | 3.3 | `3.3_hiperparametros_subconjunto/scripts/20_ajuste.py` | Ajusta los hiperparámetros (paso 1 de D69): con la lista A de cada vuelta y con hospital, prueba en las cuatro variables de reingreso los 19 valores de C del LASSO, 20 combinaciones sorteadas del Random Forest y 50 de XGBoost con los mismos cinco pliegues de la 3.2, y elige una por variable y modelo con la regla de un error estándar (D71 a D73 y D82). Se ejecuta por etapas con `--etapa` (`tiempos`, `ajuste` y `reporte`); el ajuste, con `--modelos XGB,RF` y `--modelos LR` en dos procesos a la vez. No repite lo ya guardado y se detiene si encuentra una tabla hecha con otros valores o con otro número de procesadores (H47). Usa las funciones de los scripts 17 y 18. Se ejecuta en el servidor, en el orden de D80. | `data/processed/predicciones_3.3/ajuste/`, `reportes/20_combinaciones.csv`, `reportes/20_ajuste.csv`, `reportes/20_registro.csv`, `reportes/20_tiempos.csv`, `reportes/20_ajuste.md` |
| 21 | 3.3 | `3.3_hiperparametros_subconjunto/scripts/21_entrenamiento.py` | Entrena los tres modelos con la combinación que eligió el script 20 en cada variable y modelo, anotada en los parámetros en la pausa de D80 (D74 y D83), con los mismos cinco pliegues y con hospital. Con `--etapa listas` (paso 2 de D69), la lista sin filtro, las de referencia del script 19 y una lista sin códigos: 96 combinaciones (D75); la A no se vuelve a entrenar. Con `--etapa subconjuntos` (paso 4), cada subconjunto que deje el script 24 (D79). XGBoost primero, después el LASSO, con todas las vueltas de una variable a la vez, cada una en su propio proceso, y al final el Random Forest. No repite lo ya guardado y se niega sin las elegidas. Usa las funciones de los scripts 17 y 20. Se ejecuta en el servidor, en el orden de D80. | `data/processed/predicciones_3.3/listas/`, `data/processed/predicciones_3.3/subconjuntos/`, `reportes/21_resultados.csv`, `reportes/21_registro.csv`, `reportes/21_entrenamiento.md` |
| 22 | 3.3 | `3.3_hiperparametros_subconjunto/scripts/22_metricas.py` | Calcula las métricas y los veredictos de la 3.3 (pasos 2 y 4 de D69) con las predicciones fuera de pliegue de las elegidas del script 20 y de las listas y los subconjuntos del 21, y con los mismos 1.000 remuestreos por paciente de la 3.2: la lista A frente a la sin filtro (D64), el aporte del filtro frente a las listas de referencia del mismo tamaño (D75), cada subconjunto frente al modelo completo (D79) y, solo para informar, la A sin hospital y la A ajustada frente a la de la 3.2 (D84). No entrena nada y calcula solo lo que falta, hasta 50 tablas a la vez. Usa las funciones de los scripts 17, 18, 20 y 21. Se ejecuta en el servidor, después de cada etapa del script 21 y después del 23. | `data/processed/metricas_3.3/`, `reportes/22_metricas.csv`, `reportes/22_comparaciones.csv`, `reportes/22_metricas.md` |
| 23 | 3.3 | `3.3_hiperparametros_subconjunto/scripts/23_importancia.py` | Mide cuánto pesa cada candidata en cada modelo elegido (paso 3 de D69): en cada vuelta entrena la combinación elegida, con el hospital y sin él, desordena en el pliegue de validación las columnas de una variable, un código, un grupo de casi iguales o todos los códigos juntos, y mira cuánto cae la AUPRC (D76, D77 y D85). Con hospital, comprueba que los modelos den las predicciones del script 20. No elige nada: la votación es del script 24. Usa las funciones de los scripts 17, 18, 20 y 21. Se ejecuta en el servidor, cerca de un día, y si se corta sigue con lo que falta. | `data/processed/importancias_3.3/`, `data/processed/predicciones_3.3/sin_hospital/`, `reportes/23_importancias.csv`, `reportes/23_registro.csv`, `reportes/23_importancia.md` |
| 24 | 3.3 | `3.3_hiperparametros_subconjunto/scripts/24_votacion.py` | Cuenta los votos de los tres modelos (paso 3 de D69): con las importancias del script 23, cada modelo vota por sus k primeras candidatas (k = 10, 15, 20, 25 y 30), y una candidata queda elegida si la votan al menos dos, con el resguardo de D77 y los votos repartidos de D86. Arma el subconjunto estable (k = 10) y el de cada k, y el núcleo común y el ampliado de las cuatro definiciones, y compara entre modelos, por vuelta y con y sin hospital (D78 y D86). No entrena nada ni lee los casos: tarda segundos. Usa las funciones de los scripts 17, 20, 21 y 23. Se ejecuta en el servidor, después del script 23 y su prueba. | `data/processed/subconjuntos_3.3/subconjuntos.parquet`, `reportes/24_votacion.csv`, `reportes/24_subconjuntos.csv`, `reportes/24_acuerdos.csv`, `reportes/24_votacion.md` |
| 25 | 3.3 | `3.3_hiperparametros_subconjunto/scripts/25_ajuste_conjuntos.py` | Ajusta con el protocolo del script 20 cada conjunto que pidió revisar el profesor guía en su revisión del informe de avance 7 (D87): el subconjunto estable (K10), el núcleo común, las cinco variables de la hipótesis, la lista sin filtro y la de los más frecuentes, y en el LASSO también con las numéricas en tramos (A_TRAMOS, K10_TRAMOS, NUCLEO_TRAMOS e HIPOTESIS_TRAMOS). Prueba las mismas combinaciones del 20, con su misma regla de elección, en los mismos cinco pliegues y con hospital, y con la etapa `metricas` calcula, con los mismos 1.000 remuestreos por paciente, los veredictos de D64, D75 y D79 de cada conjunto ajustado, junto a los que dieron los valores de la A. Usa las funciones de los scripts 17, 18, 20, 21 y 22. Se ejecuta en el servidor, después del paso 4. | `data/processed/predicciones_3.3/conjuntos/`, `data/processed/metricas_3.3/conjuntos/`, `reportes/25_ajuste.csv`, `reportes/25_registro.csv`, `reportes/25_metricas.csv`, `reportes/25_comparaciones.csv`, `reportes/25_ajuste_conjuntos.md` |
| 26 | 3.3 | `3.3_hiperparametros_subconjunto/scripts/26_bordes.py` | Prueba combinaciones más allá de los rangos del ajuste cuando la elegida quedó en un borde, por la revisión del informe de avance 7 (D90 y D92). Con `--etapa A`, desde las combinaciones del script 20 con la lista A: 27 nuevas; con `--etapa conjuntos`, desde las elegidas del script 25. Usa los mismos cinco pliegues, con hospital, y XGBoost se entrena como en el script 27. Compara la mejor nueva con la elegida más un error estándar: si no la supera, nada cambia; si la supera, se lleva al profesor guía. Usa las funciones de los scripts 17, 18, 20, 21, 25 y 27. Se ejecuta en el servidor, cuando termina la cadena del 25. | `data/processed/predicciones_3.3/bordes/`, `reportes/26_bordes.csv`, `reportes/26_decisiones.csv`, `reportes/26_rangos.csv`, `reportes/26_registro.csv`, `reportes/26_bordes.md` |
| 27 | 3.3 | `3.3_hiperparametros_subconjunto/scripts/27_xgboost_en_procesos.py` | Entrena el XGBoost del script 25 con un solo procesador por ajuste y hasta 50 ajustes a la vez, cada uno en su propio proceso, para que la carga de otros usuarios del servidor no lo frene (D91). Antes de entrenar, su etapa `control` comprueba, en las cinco vueltas de la combinación que eligió el script 20 en cada variable, que da las probabilidades que ese script guardó con 50 procesadores. Las combinaciones, los conjuntos y las verificaciones son los del 25, que calcula las métricas y los veredictos. Usa las funciones de los scripts 17, 20, 21 y 25. Se ejecuta en el servidor. | `data/processed/predicciones_3.3/conjuntos/` (las tablas de XGBoost), `data/processed/predicciones_3.3/control_27/`, `reportes/27_control.csv`, `reportes/27_xgboost_en_procesos.md` |
| 28 | 3.3 | `3.3_hiperparametros_subconjunto/scripts/28_conteos_lasso.py` | Prueba en el LASSO con tramos del script 25 los cuatro conteos de la historia (hospitalizaciones previas, no planificadas, cirugías ambulatorias y sesiones) con cortes fijos, 0, 1, 2 y 3 o más, en vez de deciles, por la revisión del informe de avance 8 (D93): el completo, el K10, el núcleo y las cinco variables de la hipótesis, con los mismos valores de C, los mismos cinco pliegues y con hospital. Con la etapa `metricas` compara las dos formas con los mismos 1.000 remuestreos por paciente y aplica el criterio de D93 para decidir cuál queda. Usa las funciones de los scripts 17, 18, 20, 21, 22 y 25. Se ejecuta en el servidor, después del 25. | `data/processed/predicciones_3.3/conteos/`, `data/processed/metricas_3.3/conteos/`, `reportes/28_ajuste.csv`, `reportes/28_registro.csv`, `reportes/28_metricas.csv`, `reportes/28_comparaciones.csv`, `reportes/28_decision.csv`, `reportes/28_conteos_lasso.md` |
| 29 | 3.3 | `3.3_hiperparametros_subconjunto/scripts/29_importancia_periodos.py` | Mide si el subconjunto estable lo es también entre años, por la revisión del informe de avance 8 (D94). Entrena otra vez los modelos de la votación, con hospital, comprueba que sean los de los scripts 20 y 23 y desordena cada candidata solo entre los casos de validación de un período, 2019 a 2020 o 2021 a 2024. Vota en cada período con la regla del script 24 y dice qué variables del subconjunto siguen en los dos. Lo mide también solo en los casos con la ventana de 12 meses completa, que ayuda a explicar y no decide. Usa las funciones de los scripts 17, 18, 20, 21, 23 y 24. Se ejecuta en el servidor, después del 24. | `data/processed/importancias_periodos_3.3/`, `reportes/29_importancias.csv`, `reportes/29_registro.csv`, `reportes/29_votacion.csv`, `reportes/29_estabilidad.csv`, `reportes/29_importancia_periodos.md` |

Los reportes y las reglas de cada script están en la carpeta de su actividad. Para ejecutar un script, desde `Codigo`:

```
.venv\Scripts\python.exe 2.1_integracion_homogenizacion\scripts\05_homogenizar.py
```

Los scripts 17 a 23 y sus pruebas no se ejecutan en el portátil, sino en la Terminal del servidor, dentro de tmux, desde `~/Tesis_Javiera/Codigo` y con el Python del entorno de D65 (bitácora de la 3.2):

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.2_entrenamiento_modelos/scripts/17_entrenar_modelos.py --etapa tiempos
```

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.2_entrenamiento_modelos/scripts/18_metricas.py
```

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/scripts/19_insumos.py
```

El script 20 mide primero los tiempos; después el ajuste corre en dos procesos a la vez, uno con XGBoost y el Random Forest (50 procesadores) y otro con el LASSO (uno), y al final se rehace el reporte con lo de los dos:

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/scripts/20_ajuste.py --etapa tiempos
```

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/scripts/20_ajuste.py --etapa ajuste --modelos XGB,RF
```

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/scripts/20_ajuste.py --etapa ajuste --modelos LR
```

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/scripts/20_ajuste.py --etapa reporte
```

El script 21 corre después de la pausa de D80, con las elegidas en los parámetros: primero la etapa de las listas (paso 2) y, después de la votación del script 24, la de los subconjuntos (paso 4). XGBoost y el Random Forest usan los 50 procesadores, y el LASSO, hasta 40 procesos de uno, nunca a la vez:

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/scripts/21_entrenamiento.py --etapa listas
```

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/scripts/21_entrenamiento.py --etapa subconjuntos
```

El script 22 corre después de cada etapa del 21 (y del 23), siempre con el mismo comando: calcula solo las métricas que faltan y rehace los veredictos con todo lo que haya:

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/scripts/22_metricas.py
```

El script 23 corre cuando la lista ya está elegida (H49): primero XGBoost, después el LASSO, con cada ajuste en su propio proceso, y al final el Random Forest. Al terminar, el 22 se corre otra vez para medir la A sin hospital:

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/scripts/23_importancia.py
```

El script 24 vota con las importancias del 23, cuando el 23 y su prueba terminaron bien. Después, el 21 entrena los subconjuntos que deja (`--etapa subconjuntos`) y el 22 los compara con el modelo completo:

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/scripts/24_votacion.py
```

El script 25 corre después del paso 4, por la revisión del informe de avance 7 (D87), en este orden de prioridad: el LASSO de los subconjuntos y de los tramos, cada ajuste en su propio proceso; el Random Forest y XGBoost de los subconjuntos, con los 50 procesadores, y al final los tres modelos de la sin filtro y de las más frecuentes. Después de cada ajuste, la etapa `metricas` calcula solo las métricas que faltan y rehace los veredictos. En el servidor se corren en cadena, dentro de tmux; uno por uno, son:

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/scripts/25_ajuste_conjuntos.py --etapa ajuste --modelos LR --conjuntos K10,NUCLEO,HIPOTESIS,A_TRAMOS,K10_TRAMOS,NUCLEO_TRAMOS,HIPOTESIS_TRAMOS
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/scripts/25_ajuste_conjuntos.py --etapa ajuste --modelos RF,XGB --conjuntos K10,NUCLEO,HIPOTESIS
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/scripts/25_ajuste_conjuntos.py --etapa ajuste --modelos LR --conjuntos SIN_FILTRO,FRECUENTES
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/scripts/25_ajuste_conjuntos.py --etapa ajuste --modelos RF,XGB --conjuntos SIN_FILTRO,FRECUENTES
```

y, después de cada uno:

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/scripts/25_ajuste_conjuntos.py --etapa metricas
```

Desde el 22 de diciembre de 2026, el XGBoost de esa cadena lo entrena el script 27 (D91), que deja las mismas tablas: en vez de `--modelos RF,XGB`, el 25 corre con `--modelos RF`, y después:

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/scripts/27_xgboost_en_procesos.py --etapa control
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/scripts/27_xgboost_en_procesos.py --etapa ajuste --conjuntos K10,NUCLEO,HIPOTESIS
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/scripts/27_xgboost_en_procesos.py --etapa ajuste --conjuntos SIN_FILTRO,FRECUENTES
```

El script 26 corre cuando termina esa cadena (D92): primero la lista A y su prueba, y después las elegidas del script 25. XGBoost va antes que el Random Forest porque tarda mucho menos:

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/scripts/26_bordes.py --etapa A --modelos XGB
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/scripts/26_bordes.py --etapa A --modelos RF
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/scripts/26_bordes.py --etapa conjuntos --modelos XGB,LR
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/scripts/26_bordes.py --etapa conjuntos --modelos RF
```

El script 28 corre después, por la revisión del informe de avance 8 (D93): entrena hasta 40 ajustes del LASSO a la vez, cada uno en su propio proceso, y después calcula las métricas y la decisión:

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/scripts/28_conteos_lasso.py --etapa ajuste
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/scripts/28_conteos_lasso.py --etapa metricas
```

El script 29 corre después del 28, por la misma revisión (D94): los dos juntos pasarían de los procesadores de D68. Si se corta, el mismo comando sigue con las tablas que falten:

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/scripts/29_importancia_periodos.py
```

## Pruebas independientes

Los resultados de la actividad 2.2 se contrastan con programas que los vuelven a calcular con otro método, sin usar las funciones de los scripts 08, 09 y 11. Están en `2.2_depuracion_etiquetado/pruebas/` y se ejecutan con un solo comando, que tarda unos 8 minutos y deja `2.2_depuracion_etiquetado/reportes/pruebas_independientes.md`:

```
.venv\Scripts\python.exe 2.2_depuracion_etiquetado\pruebas\ejecutar_pruebas.py
```

Hay que ejecutarlas después de volver a generar las tablas (scripts 08, 09 y 11) y de registrar la versión (script 12).

La partición de la actividad 2.3 tiene su propio contraste, que tarda cerca de un minuto y deja `2.3_validacion_particion/reportes/pruebas_independientes.md`. Sirve también para comprobar, antes de la evaluación final, que el conjunto de prueba conserva el hash registrado:

```
.venv\Scripts\python.exe 2.3_validacion_particion\pruebas\verificar_10_particion.py
```

Los grupos de la validación temporal (script 13) se contrastan con otro programa, que también reconstruye los pliegues, y deja `2.3_validacion_particion/reportes/pruebas_validacion_temporal.md`:

```
.venv\Scripts\python.exe 2.3_validacion_particion\pruebas\verificar_13_validacion_temporal.py
```

El filtro de la actividad 3.1 (script 14) se contrasta con otro programa, que vuelve a calcular por otro camino una muestra de códigos y revisa la tabla completa y las listas, también las de una muestra de pliegues. Tarda unos 3 minutos y deja `3.1_filtro_dimensionalidad/reportes/pruebas_filtro_codigos.md`:

```
.venv\Scripts\python.exe 3.1_filtro_dimensionalidad\pruebas\verificar_14_filtro_codigos.py
```

Las variables de los casos de estudio (script 15) se contrastan con otro programa, que compara las tablas de reglas con una segunda transcripción, recalcula con otro método las variables de todos los casos y arma la historia de 12 meses egreso por egreso en una muestra. Tarda unos 2 minutos y deja `3.1_filtro_dimensionalidad/reportes/pruebas_variables_casos.md`:

```
.venv\Scripts\python.exe 3.1_filtro_dimensionalidad\pruebas\verificar_15_variables_casos.py
```

Las tablas para los modelos (script 16) se contrastan con otro programa, que vuelve a sacar los códigos de cada caso por otro camino y compara los pares uno por uno, compara cada columna con su origen, ejecuta la receta del diccionario y revisa el registro de versión. Tarda unos 3 minutos y deja `3.1_filtro_dimensionalidad/reportes/pruebas_tablas_modelos.md`:

```
.venv\Scripts\python.exe 3.1_filtro_dimensionalidad\pruebas\verificar_16_tablas_modelos.py
```

El entrenamiento (script 17) se contrasta con otro programa, que revisa cada tabla de predicciones y el registro, vuelve a armar por otro camino la matriz de una muestra de casos de cada vuelta y entrena otra vez una vuelta de XGBoost, también con las respuestas de los casos de validación desordenadas. Se ejecuta en el servidor, después del script 17, y deja `3.2_entrenamiento_modelos/reportes/pruebas_entrenamiento.md`:

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.2_entrenamiento_modelos/pruebas/verificar_17_entrenamiento.py
```

Las métricas (script 18) se contrastan con otro programa, que recalcula con scikit-learn las áreas y el Brier y con scipy la calibración, rehace desde cero el primer y el último sorteo de cada combinación y vuelve a calcular las comparaciones y sus veredictos con una segunda transcripción de las reglas. Se ejecuta en el servidor, después del script 18, y deja `3.2_entrenamiento_modelos/reportes/pruebas_metricas.md`:

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.2_entrenamiento_modelos/pruebas/verificar_18_metricas.py
```

Los insumos de la 3.3 (script 19) se contrastan con otro programa, que compara los parámetros con una segunda transcripción, vuelve a contar los casos de cada código y a ordenar las más frecuentes, vuelve a sortear las listas al azar, revisa las candidatas, recalcula los parecidos por otro camino (Spearman con pandas, la V de Cramér con scipy y phi con la tabla de dos por dos) y arma los grupos con las componentes conexas de scipy, y le pide al script que calcule todo otra vez con el reingreso desordenado, para mostrar que no lo mira. Se ejecuta en el servidor, después del script 19, y deja `3.3_hiperparametros_subconjunto/reportes/pruebas_insumos.md`:

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/pruebas/verificar_19_insumos.py
```

El ajuste de los hiperparámetros (script 20) se contrasta con otro programa, que rehace las combinaciones, las medidas y la elección sin las funciones del script, comprueba que cada tabla se hizo con el número de procesadores de los parámetros, entrena otra vez la vuelta 1 de la elegida de cada modelo con las respuestas de validación desordenadas y comprueba que las matrices sean las de la 3.2. Se ejecuta en el servidor, después del script 20, una vez por cada grupo de modelos, y deja `3.3_hiperparametros_subconjunto/reportes/pruebas_ajuste_XGB_RF.md` y `pruebas_ajuste_LR.md`:

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/pruebas/verificar_20_ajuste.py --modelos XGB,RF
```

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/pruebas/verificar_20_ajuste.py --modelos LR
```

El entrenamiento con los valores elegidos (script 21) se contrasta con otro programa, que comprueba las elegidas frente a los reportes del script 20, arma otra vez cada lista desde las tablas de los scripts 14 y 19, recalcula las medidas sin las funciones del script, entrena otra vez, uno tras otro, la vuelta 1 de una lista o subconjunto de cada modelo con las respuestas de validación desordenadas (en el LASSO muestra además que los procesos aparte dan lo mismo) y comprueba que con la lista A y la elegida se obtienen las predicciones del script 20. Se ejecuta en el servidor, después de cada etapa del script 21, y deja `3.3_hiperparametros_subconjunto/reportes/pruebas_entrenamiento_listas.md` o `pruebas_entrenamiento_subconjuntos.md`:

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/pruebas/verificar_21_entrenamiento.py --etapa listas
```

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/pruebas/verificar_21_entrenamiento.py --etapa subconjuntos
```

Las métricas y los veredictos de la 3.3 (script 22) se contrastan con otro programa, que comprueba que haya una tabla de métricas por cada tabla de predicciones y que los remuestreos sean los de la 3.2, recalcula con scikit-learn las áreas y el Brier y con scipy la calibración, rehace desde cero el primer y el último remuestreo de cada tabla y vuelve a calcular las comparaciones y sus veredictos con una segunda transcripción de las reglas. Se ejecuta en el servidor, después del script 22, y deja `3.3_hiperparametros_subconjunto/reportes/pruebas_metricas.md`:

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/pruebas/verificar_22_metricas.py
```

La importancia de cada candidata (script 23) se contrasta con otro programa, que arma otra vez las candidatas y los grupos, comprueba que el desorden sea el mismo en los tres modelos y con y sin hospital, recalcula los promedios, los errores estándar y los puestos, entrena otra vez la vuelta 1 de `REING_7D_CDM` con las respuestas de validación desordenadas y calcula otra vez varias caídas prediciendo todos los casos. Se ejecuta en el servidor, después del script 23, y deja `3.3_hiperparametros_subconjunto/reportes/pruebas_importancia.md`:

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/pruebas/verificar_23_importancia.py
```

La votación (script 24) se contrasta con otro programa, que vota otra vez sin las funciones del script: arma una por una las listas de cada modelo con las palabras de D77, D78 y D86, cuenta los votos y compara las importancias, los puestos, los subconjuntos, la tabla que lee el script 21, los índices de Jaccard y lo que dice el reporte de la diálisis y el parto. Se ejecuta en el servidor, después del script 24, y deja `3.3_hiperparametros_subconjunto/reportes/pruebas_votacion.md`:

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/pruebas/verificar_24_votacion.py
```

El ajuste de cada conjunto (script 25) se contrasta con otro programa, que arma otra vez los conjuntos desde las tablas de los scripts 14, 19 y 24, recalcula las medidas y la elección sin las funciones del script, comprueba que el K10, el núcleo, la sin filtro y las más frecuentes den con la elegida del script 20 las predicciones del 21, entrena otra vez la vuelta 1 de `REING_7D_CDM` con las respuestas de validación desordenadas (en el LASSO, con los tramos rehechos desde la tabla de casos) y rehace las comparaciones con las reglas de D64, D75 y D79. Se ejecuta en el servidor, después del script 25, y deja `3.3_hiperparametros_subconjunto/reportes/pruebas_ajuste_conjuntos.md`; con `--conjuntos` y `--modelos` revisa solo esa parte y deja su reporte con ellos en el nombre:

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/pruebas/verificar_25_ajuste_conjuntos.py
```

Lo propio del script 27 se contrasta con otro programa: compara caso por caso el control con las tablas del script 20, revisa que cada tabla diga cómo se entrenó y entrena otra vez una vuelta del control y tres ajustes sorteados, uno tras otro, con un modelo armado ahí y las respuestas de validación desordenadas. Se ejecuta en el servidor, después del script 27, y deja `3.3_hiperparametros_subconjunto/reportes/pruebas_xgboost_en_procesos.md`:

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/pruebas/verificar_27_xgboost_en_procesos.py
```

Los bordes del script 26 se contrastan con otro programa, que escribe otra vez la regla de las combinaciones nuevas, calcula de nuevo las medidas, las varas y las decisiones desde las predicciones y repite unos pocos ajustes con un modelo armado ahí y las respuestas de validación desordenadas. Se ejecuta en el servidor: con `--etapa A`, después de la lista A, y sin nada, al final. Deja `3.3_hiperparametros_subconjunto/reportes/pruebas_bordes_A.md` y `pruebas_bordes.md`:

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/pruebas/verificar_26_bordes.py --etapa A
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/pruebas/verificar_26_bordes.py
```

El LASSO con los conteos en cortes fijos (script 28) se contrasta con otro programa, que cuenta otra vez los tramos desde la tabla de casos, calcula de nuevo las medidas, la elección, las comparaciones y la decisión, y entrena otra vez la vuelta 1 de `REING_7D_CDM` con las respuestas de validación desordenadas. Se ejecuta en el servidor, después del script 28, y deja `3.3_hiperparametros_subconjunto/reportes/pruebas_conteos_lasso.md`:

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/pruebas/verificar_28_conteos_lasso.py
```

La importancia de cada período (script 29) se contrasta con otro programa, que cuenta otra vez los casos de cada período, calcula de nuevo los promedios, los puestos, la votación y la lectura desde las tablas, y entrena otra vez la vuelta 1 de `REING_7D_CDM` con los tres modelos para repetir varias caídas. Se ejecuta en el servidor, después del script 29, y deja `3.3_hiperparametros_subconjunto/reportes/pruebas_importancia_periodos.md`:

```
"$HOME/Tesis_Javiera/entorno/bin/python" 3.3_hiperparametros_subconjunto/pruebas/verificar_29_importancia_periodos.py
```

## Orden para regenerar todo desde la tabla integrada

Los scripts 08 y 09 generan la tabla etiquetada; el 11, el análisis de sensibilidad; el 12 registra la versión; las pruebas de la 2.2 la contrastan; el 10 hace la partición sobre la versión registrada, y su prueba la contrasta; el 13 marca los grupos de la validación temporal y los pliegues en el conjunto de desarrollo, y su prueba los contrasta; el 14 calcula el filtro de códigos y las listas sobre el conjunto de desarrollo, con los pliegues del 13, y su prueba lo contrasta; el 15 arma las variables de los casos de estudio de desarrollo, y su prueba las contrasta; el 16 junta las tablas para los modelos y registra su versión, y su prueba las contrasta; el 17 entrena los modelos en el servidor, por etapas, y su prueba contrasta las predicciones; el 18 calcula las métricas y los veredictos con esas predicciones, y su prueba los contrasta; el 19 prepara los insumos de la 3.3 (las listas de referencia, las candidatas y los grupos de casi iguales), y su prueba los contrasta; el 20 ajusta los hiperparámetros con la lista A, y su prueba lo contrasta; el 21 entrena con los valores elegidos las listas del paso 2 y, después de la votación, los subconjuntos, y su prueba lo contrasta; el 22 calcula, después de cada etapa del 21 y después del 23, las métricas y los veredictos, y su prueba los contrasta; el 23 mide, con la lista ya elegida, cuánto pesa cada candidata en cada modelo, con y sin hospital, y su prueba lo contrasta; el 24 cuenta los votos de los tres modelos con esas importancias y deja los subconjuntos que entrena el 21, y su prueba lo contrasta; el 25, después del paso 4 y por la revisión del informe de avance 7, ajusta con el mismo protocolo cada subconjunto y lista de referencia, también con las numéricas del LASSO en tramos, y calcula sus métricas y veredictos, y su prueba lo contrasta; el 27 entrena el XGBoost del 25 con un procesador por ajuste, y su prueba lo contrasta; el 26, después de ellos, mira más allá de los bordes de los rangos en que quedaron las elegidas, y su prueba lo contrasta; el 28, por la revisión del informe de avance 8, prueba los conteos de la historia con cortes fijos en el LASSO con tramos y decide cuál forma queda, y su prueba lo contrasta; el 29, por la misma revisión, mide la importancia de cada variable en cada período y vota en cada uno, y su prueba lo contrasta.

## Entorno

Desde esta carpeta (`Codigo`):

```
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Bitácoras

`docs/bitacora.md` registra los hallazgos y decisiones de las actividades 1.2 y 2.1. Desde la actividad 2.2, cada actividad lleva su propia bitácora dentro de su carpeta (`2.2_depuracion_etiquetado/bitacora.md`, `2.3_validacion_particion/bitacora.md`, `3.1_filtro_dimensionalidad/bitacora.md`, `3.2_entrenamiento_modelos/bitacora.md` y `3.3_hiperparametros_subconjunto/bitacora.md`), con códigos que continúan la numeración.

La versión Word se regenera cada vez que una bitácora cambia (requiere Node.js):

```
cd herramientas\bitacora_word
npm install
npm run generar
npm run generar:2.2
npm run generar:2.3
npm run generar:3.1
npm run generar:3.2
npm run generar:3.3
```

`npm run generar` actualiza `docs/bitacora.docx`; `npm run generar:2.2`, `npm run generar:2.3`, `npm run generar:3.1`, `npm run generar:3.2` y `npm run generar:3.3` actualizan el `bitacora.docx` de la carpeta de cada actividad.

## Semilla del proyecto

Todo componente aleatorio usa la semilla declarada en `2.3_validacion_particion/reglas/parametros.csv` (2026): la partición inicial y, en las etapas siguientes, la validación cruzada y los modelos.
