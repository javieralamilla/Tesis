# Insumos de la actividad 3.3 (script 19)

Última ejecución: el 2026-12-04 14:20, en 2.1 minutos. Commit del código: `ba933d3` (cambios sin confirmar en los scripts o las reglas: NO). Tablas para los modelos: versión 1 del 2026-11-03. Python 3.14.5, numpy 2.5.3, pandas 3.0.3, scipy 1.18.1. Semilla 2026. Lista comparada: A; lista elegida: A; universo: SIN_FILTRO; 5 listas al azar; umbral de parecido 0,7.

Del reingreso, este script usa solo qué casos tienen dato en cada variable, nunca si reingresaron.

## 1. Verificaciones

- ✓ Cada lista de referencia tiene, en cada variable y vuelta, tantos códigos como la lista A de esa vuelta, sin repetir ninguno (D75)
- ✓ Todos los códigos de las listas de referencia son de la lista sin filtro de todo el desarrollo (D75)
- ✓ Las más frecuentes: los casos de cada código, contados otra vez por otro camino, son los guardados, y ningún código que quedó fuera tiene más casos que uno que entró (los empates, en orden alfabético)
- ✓ Las listas al azar son distintas entre sí, y en cada una la lista de una vuelta está contenida en la de cualquier vuelta con más códigos
- ✓ Las candidatas son las 30 variables (29 sin hospital) y los códigos de la lista elegida de todo el desarrollo, sin nombres repetidos (D80)
- ✓ Las dos candidatas de cada par que se parece 0,7 o más quedan en el mismo grupo, y cada grupo está unido por esos pares (D77)

Códigos del universo con menos de 100 casos con dato: REING_7D 0, REING_7D_CDM 0, REING_30D 0, REING_30D_CDM 0. Códigos completos con al menos 100 casos que no están en el universo: REING_7D 0, REING_7D_CDM 0, REING_30D 0, REING_30D_CDM 0. Códigos de las listas que ningún caso de la tabla tiene: 0. Con las tablas completas los tres deben ser 0, porque la lista sin filtro son justamente los códigos con al menos ese mínimo de casos (D45 y D53).

## 2. Listas de referencia (D75)

En la vuelta k cada lista tiene tantos códigos como la lista A de esa vuelta: los primeros de su orden. La lista sin códigos (SIN_CODIGOS) es la vacía: solo las 30 variables. «En común con la A» cuenta los códigos que cada lista comparte con la A de la misma vuelta.

| Variable | Casos con dato | Universo (códigos) | Tamaño de la A en las vueltas 1 a 5 | Frecuentes: en común con la A | Al azar: en común con la A | Mediana de casos: frecuentes | Mediana de casos: al azar |
|---|---|---|---|---|---|---|---|
| REING_7D | 3.347.652 | 7.184 | 117, 113, 109, 113, 114 | 50 a 52 | 1 a 5 | 137.194 | 513 |
| REING_7D_CDM | 2.855.319 | 6.975 | 59, 56, 54, 53, 56 | 7 a 9 | 0 a 1 | 249.205 | 474 |
| REING_30D | 3.275.432 | 7.116 | 423, 425, 422, 419, 425 | 242 a 244 | 20 a 33 | 30.135 | 549 |
| REING_30D_CDM | 2.792.482 | 6.913 | 194, 197, 189, 188, 197 | 61 a 63 | 2 a 7 | 57.153 | 542 |

Los diez primeros códigos de cada orden (casos con dato en la variable):

| Variable | Lista | Primeros códigos |
|---|---|---|
| REING_7D | FRECUENTES | 99.29 (2.347.251), 90.59 (1.990.267), 99.21 (1.532.462), I10 (912.085), 99.19 (902.172), 89.52 (773.194), 90.39 (703.907), 93.18 (556.622), 91.39 (518.035), 87.44 (501.997) |
| REING_7D | AZAR_1 | 67.33 (126), K22.0 (864), P07.3 (31.941), Z91.2 (447), K92.8 (662), P03.8 (910), Z96.8 (3.189), V09.99 (2.785), S62.60 (3.425), J34.0 (188) |
| REING_7D_CDM | FRECUENTES | 99.29 (1.963.317), 90.59 (1.662.641), 99.21 (1.310.727), I10 (910.925), 99.19 (842.136), 89.52 (767.749), 90.39 (619.533), 93.18 (555.047), 87.44 (500.628), 91.39 (464.078) |
| REING_7D_CDM | AZAR_1 | F84.2 (237), M23.23 (171), O08.8 (288), W21.99 (229), G00.1 (151), T71 (1.734), Q64.4 (223), K43.5 (431), T87.5 (1.037), 20.49 (469) |
| REING_30D | FRECUENTES | 99.29 (2.296.190), 90.59 (1.946.278), 99.21 (1.498.873), I10 (891.544), 99.19 (882.488), 89.52 (755.885), 90.39 (688.766), 93.18 (544.535), 91.39 (506.644), 87.44 (491.795) |
| REING_30D | AZAR_1 | E27.3 (336), R52.2 (824), S46.0 (212), W18.99 (31.949), 89.19 (4.313), W01.04 (1.259), 95.41 (11.140), N41.0 (2.688), Q67.5 (486), J03.0 (204) |
| REING_30D_CDM | FRECUENTES | 99.29 (1.919.640), 90.59 (1.625.062), 99.21 (1.281.376), I10 (890.403), 99.19 (823.801), 89.52 (750.547), 90.39 (606.202), 93.18 (542.991), 87.44 (490.452), 91.39 (453.785) |
| REING_30D_CDM | AZAR_1 | Y87.1 (392), 21.89 (151), M43.12 (113), 78.57 (847), W24.99 (115), 79.69 (694), Q17.2 (699), 91.51 (130), M19.99 (43.408), Q83.1 (289) |

## 3. Candidatas (D80)

Compiten las 30 variables y los códigos de la lista elegida de todo el desarrollo (PLIEGUE = 0). Un código que falta en la lista de una vuelta tiene importancia 0 en esa vuelta; los que solo están en listas de vueltas siguen en el modelo de su vuelta, pero no compiten.

| Variable | Variables | Códigos de la lista elegida | En la lista de las cinco vueltas | Faltan en alguna vuelta | Solo en listas de vueltas (no compiten) |
|---|---|---|---|---|---|
| REING_7D | 30 | 108 | 99 | 9 | 25 |
| REING_7D_CDM | 30 | 57 | 47 | 10 | 7 |
| REING_30D | 30 | 424 | 398 | 26 | 24 |
| REING_30D_CDM | 30 | 191 | 176 | 15 | 26 |

Códigos de la lista elegida que faltan en alguna vuelta (entre paréntesis, en cuántas de las cinco están):

- REING_7D: I85.9 (3), N18.3 (4), R62.0 (4), Y95 (4), Z51.5 (4), Z93.2 (2), 89.29 (4), 99.15 (3), 99.83 (4).
- REING_7D_CDM: J44.1 (3), O35.8 (4), O36.1 (4), O42.2 (3), O43.0 (0), O46.9 (3), T85.0 (3), Z35.9 (4), Z93.1 (2), 96.59 (4).
- REING_30D: A49.9 (3), D46.9 (4), D47.9 (3), D62 (4), E27.4 (4), G31.2 (2), J96.00 (4), J96.01 (4), K29.6 (4), K70.1 (2), K91.8 (3), K92.1 (4), M86.97 (4), N10 (4), O61.0 (3), O99.0 (3), Q02 (3), T87.4 (4), Z53.2 (2), Z62.2 (4), Z95.1 (3), 03.92 (2), 84.14 (3), 89.13 (4), 91.82 (3), 99.29 (4).
- REING_30D_CDM: B96.8 (3), G40.9 (3), I98.2 (3), K74.6 (2), K83.1 (4), O42.2 (3), O43.0 (0), O98.8 (4), Z22.3 (3), Z62.2 (4), Z93.6 (3), 55.03 (3), 94.08 (4), 94.25 (3), 99.25 (3).

## 4. Candidatas casi iguales (D77)

Dos candidatas van en el mismo grupo si se parecen 0,7 o más, en valor absoluto: la correlación de rangos de Spearman entre las numéricas y las sí/no, la V de Cramér entre las categorías y phi entre los códigos, con todos los casos con dato en la variable. Un grupo son las candidatas unidas por esos pares. Las candidatas siguen compitiendo solas; cada grupo se desordena además entero (D77).

| Variable | Grupo | Candidatas | Pares que las unen |
|---|---|---|---|
| REING_7D | 1 | REGION, HOSPITAL | REGION y HOSPITAL 0,94 (V de Cramér) |
| REING_7D | 2 | HOSP_PREVIAS, HOSP_PREVIAS_NO_PLANIF, DIAS_ULTIMA_HOSP | HOSP_PREVIAS y HOSP_PREVIAS_NO_PLANIF 0,90 (Spearman); HOSP_PREVIAS y DIAS_ULTIMA_HOSP -0,99 (Spearman); HOSP_PREVIAS_NO_PLANIF y DIAS_ULTIMA_HOSP -0,89 (Spearman) |
| REING_7D | 3 | SEVERIDAD, RIESGO_MORTALIDAD | SEVERIDAD y RIESGO_MORTALIDAD 0,73 (Spearman) |
| REING_7D | 4 | SERVICIO_INGRESO, SERVICIO_ALTA | SERVICIO_INGRESO y SERVICIO_ALTA 0,76 (V de Cramér) |
| REING_7D | 5 | E11.5, I79.2 | E11.5 y I79.2 0,73 (phi) |
| REING_7D | 6 | N18.5, 39.95 | N18.5 y 39.95 0,70 (phi) |
| REING_7D | 7 | O70.0, 75.69 | O70.0 y 75.69 0,84 (phi) |
| REING_7D | 8 | O80.0, Z37.0, 73.59, 75.34, 99.24 | O80.0 y 73.59 0,92 (phi); Z37.0 y 73.59 0,70 (phi); Z37.0 y 75.34 0,80 (phi); Z37.0 y 99.24 0,72 (phi) |
| REING_7D_CDM | 1 | REGION, HOSPITAL | REGION y HOSPITAL 0,94 (V de Cramér) |
| REING_7D_CDM | 2 | HOSP_PREVIAS, HOSP_PREVIAS_NO_PLANIF, DIAS_ULTIMA_HOSP | HOSP_PREVIAS y HOSP_PREVIAS_NO_PLANIF 0,89 (Spearman); HOSP_PREVIAS y DIAS_ULTIMA_HOSP -0,99 (Spearman); HOSP_PREVIAS_NO_PLANIF y DIAS_ULTIMA_HOSP -0,87 (Spearman) |
| REING_7D_CDM | 3 | SEVERIDAD, RIESGO_MORTALIDAD | SEVERIDAD y RIESGO_MORTALIDAD 0,75 (Spearman) |
| REING_7D_CDM | 4 | SERVICIO_INGRESO, SERVICIO_ALTA | SERVICIO_INGRESO y SERVICIO_ALTA 0,76 (V de Cramér) |
| REING_30D | 1 | REGION, HOSPITAL | REGION y HOSPITAL 0,94 (V de Cramér) |
| REING_30D | 2 | HOSP_PREVIAS, HOSP_PREVIAS_NO_PLANIF, DIAS_ULTIMA_HOSP | HOSP_PREVIAS y HOSP_PREVIAS_NO_PLANIF 0,90 (Spearman); HOSP_PREVIAS y DIAS_ULTIMA_HOSP -0,99 (Spearman); HOSP_PREVIAS_NO_PLANIF y DIAS_ULTIMA_HOSP -0,89 (Spearman) |
| REING_30D | 3 | SEVERIDAD, RIESGO_MORTALIDAD | SEVERIDAD y RIESGO_MORTALIDAD 0,73 (Spearman) |
| REING_30D | 4 | SERVICIO_INGRESO, SERVICIO_ALTA | SERVICIO_INGRESO y SERVICIO_ALTA 0,76 (V de Cramér) |
| REING_30D | 5 | E11.3, H36.0 | E11.3 y H36.0 0,78 (phi) |
| REING_30D | 6 | E11.4, G63.2 | E11.4 y G63.2 0,71 (phi) |
| REING_30D | 7 | E11.5, I79.2 | E11.5 y I79.2 0,73 (phi) |
| REING_30D | 8 | N18.5, 39.95 | N18.5 y 39.95 0,70 (phi) |
| REING_30D | 9 | O70.0, 75.69 | O70.0 y 75.69 0,84 (phi) |
| REING_30D | 10 | O80.0, Z37.0, 73.59, 75.34, 99.24 | O80.0 y 73.59 0,92 (phi); Z37.0 y 73.59 0,70 (phi); Z37.0 y 75.34 0,80 (phi); Z37.0 y 99.24 0,72 (phi) |
| REING_30D_CDM | 1 | REGION, HOSPITAL | REGION y HOSPITAL 0,94 (V de Cramér) |
| REING_30D_CDM | 2 | HOSP_PREVIAS, HOSP_PREVIAS_NO_PLANIF, DIAS_ULTIMA_HOSP | HOSP_PREVIAS y HOSP_PREVIAS_NO_PLANIF 0,89 (Spearman); HOSP_PREVIAS y DIAS_ULTIMA_HOSP -0,99 (Spearman); HOSP_PREVIAS_NO_PLANIF y DIAS_ULTIMA_HOSP -0,87 (Spearman) |
| REING_30D_CDM | 3 | SEVERIDAD, RIESGO_MORTALIDAD | SEVERIDAD y RIESGO_MORTALIDAD 0,75 (Spearman) |
| REING_30D_CDM | 4 | SERVICIO_INGRESO, SERVICIO_ALTA | SERVICIO_INGRESO y SERVICIO_ALTA 0,76 (V de Cramér) |
| REING_30D_CDM | 5 | E11.5, I79.2 | E11.5 y I79.2 0,73 (phi) |
| REING_30D_CDM | 6 | N18.5, 39.95 | N18.5 y 39.95 0,70 (phi) |

Sin hospital (las mismas candidatas, salvo HOSPITAL):

- REING_7D: los mismos grupos, sin HOSPITAL; deja de haber grupo en REGION y HOSPITAL.
- REING_7D_CDM: los mismos grupos, sin HOSPITAL; deja de haber grupo en REGION y HOSPITAL.
- REING_30D: los mismos grupos, sin HOSPITAL; deja de haber grupo en REGION y HOSPITAL.
- REING_30D_CDM: los mismos grupos, sin HOSPITAL; deja de haber grupo en REGION y HOSPITAL.

### Parecidos entre familias, que se informan y no forman grupo

Un código con un valor de una categoría no forma grupo con la categoría entera, porque la categoría dice mucho más que ese valor (D77); lo mismo una numérica con una categoría y un código con una numérica.

| Variable | Familia | Par | Medida | Valor |
|---|---|---|---|---|
| REING_7D | una numérica o sí/no con una categoría | EDAD y ESPECIALIDAD | eta | 0,76 |
| REING_7D | una numérica o sí/no con una categoría | EDAD y SERVICIO_INGRESO | eta | 0,77 |
| REING_7D | una numérica o sí/no con una categoría | EDAD y SERVICIO_ALTA | eta | 0,77 |
| REING_7D | una numérica o sí/no con una categoría | UCI_UTI y SERVICIO_INGRESO | eta | 0,83 |
| REING_7D | un código con un valor de una categoría | Z37.0 y TIPO_INGRESO = OBSTETRICA | phi | 0,79 |
| REING_7D | un código con un valor de una categoría | 75.34 y TIPO_INGRESO = OBSTETRICA | phi | 0,81 |
| REING_7D | un código con un valor de una categoría | Z37.0 y CDM = 14 | phi | 0,98 |
| REING_7D | un código con un valor de una categoría | 73.59 y CDM = 14 | phi | 0,70 |
| REING_7D | un código con un valor de una categoría | 75.34 y CDM = 14 | phi | 0,80 |
| REING_7D | un código con un valor de una categoría | 99.24 y CDM = 14 | phi | 0,72 |
| REING_7D | un código con un valor de una categoría | 73.59 y ESPECIALIDAD_INTERVENCION = MATRONAS(ES) | phi | 0,75 |
| REING_7D_CDM | una numérica o sí/no con una categoría | EDAD y ESPECIALIDAD | eta | 0,73 |
| REING_7D_CDM | una numérica o sí/no con una categoría | EDAD y SERVICIO_INGRESO | eta | 0,74 |
| REING_7D_CDM | una numérica o sí/no con una categoría | EDAD y SERVICIO_ALTA | eta | 0,74 |
| REING_7D_CDM | una numérica o sí/no con una categoría | UCI_UTI y SERVICIO_INGRESO | eta | 0,83 |
| REING_30D | una numérica o sí/no con una categoría | EDAD y ESPECIALIDAD | eta | 0,76 |
| REING_30D | una numérica o sí/no con una categoría | EDAD y SERVICIO_INGRESO | eta | 0,77 |
| REING_30D | una numérica o sí/no con una categoría | EDAD y SERVICIO_ALTA | eta | 0,77 |
| REING_30D | una numérica o sí/no con una categoría | UCI_UTI y SERVICIO_INGRESO | eta | 0,83 |
| REING_30D | un código con un valor de una categoría | Z37.0 y TIPO_INGRESO = OBSTETRICA | phi | 0,79 |
| REING_30D | un código con un valor de una categoría | 75.34 y TIPO_INGRESO = OBSTETRICA | phi | 0,81 |
| REING_30D | un código con un valor de una categoría | Z37.0 y CDM = 14 | phi | 0,98 |
| REING_30D | un código con un valor de una categoría | 73.59 y CDM = 14 | phi | 0,70 |
| REING_30D | un código con un valor de una categoría | 75.34 y CDM = 14 | phi | 0,80 |
| REING_30D | un código con un valor de una categoría | 99.24 y CDM = 14 | phi | 0,72 |
| REING_30D | un código con un valor de una categoría | 73.59 y ESPECIALIDAD_INTERVENCION = MATRONAS(ES) | phi | 0,75 |
| REING_30D_CDM | una numérica o sí/no con una categoría | EDAD y ESPECIALIDAD | eta | 0,73 |
| REING_30D_CDM | una numérica o sí/no con una categoría | EDAD y SERVICIO_INGRESO | eta | 0,74 |
| REING_30D_CDM | una numérica o sí/no con una categoría | EDAD y SERVICIO_ALTA | eta | 0,74 |
| REING_30D_CDM | una numérica o sí/no con una categoría | UCI_UTI y SERVICIO_INGRESO | eta | 0,83 |

### El par más parecido que no llega al umbral, en cada familia

Muestra cuánto falta para el umbral: si el más parecido queda lejos, el umbral no está cortando un grupo por poco.

| Variable | Familia | Par | Medida | Valor |
|---|---|---|---|---|
| REING_7D | numéricas y sí/no entre sí | N_DIAGNOSTICOS y SEVERIDAD | Spearman | 0,58 |
| REING_7D | categorías entre sí | TIPO_INGRESO y SERVICIO_INGRESO | V de Cramér | 0,59 |
| REING_7D | códigos entre sí | 03.91 y 73.59 | phi | 0,70 |
| REING_7D | un código con un valor de una categoría | 75.34 y ESPECIALIDAD = OBSTETRICIA Y GINECOLOGÍA | phi | 0,69 |
| REING_7D | una numérica o sí/no con una categoría | PESO_GRD y SERVICIO_INGRESO | eta | 0,63 |
| REING_7D | un código con una numérica o sí/no | I10 y EDAD | Spearman | 0,61 |
| REING_7D_CDM | numéricas y sí/no entre sí | N_DIAGNOSTICOS y SEVERIDAD | Spearman | 0,63 |
| REING_7D_CDM | categorías entre sí | TIPO_INGRESO y SERVICIO_INGRESO | V de Cramér | 0,55 |
| REING_7D_CDM | códigos entre sí | 75.34 y 88.78 | phi | 0,57 |
| REING_7D_CDM | un código con un valor de una categoría | 88.78 y TIPO_INGRESO = OBSTETRICA | phi | 0,69 |
| REING_7D_CDM | una numérica o sí/no con una categoría | UCI_UTI y SERVICIO_ALTA | eta | 0,60 |
| REING_7D_CDM | un código con una numérica o sí/no | 90.59 y N_PROCEDIMIENTOS | Spearman | 0,39 |
| REING_30D | numéricas y sí/no entre sí | N_DIAGNOSTICOS y SEVERIDAD | Spearman | 0,58 |
| REING_30D | categorías entre sí | TIPO_INGRESO y SERVICIO_INGRESO | V de Cramér | 0,59 |
| REING_30D | códigos entre sí | 03.91 y 73.59 | phi | 0,70 |
| REING_30D | un código con un valor de una categoría | 75.34 y ESPECIALIDAD = OBSTETRICIA Y GINECOLOGÍA | phi | 0,69 |
| REING_30D | una numérica o sí/no con una categoría | PESO_GRD y SERVICIO_INGRESO | eta | 0,63 |
| REING_30D | un código con una numérica o sí/no | I10 y EDAD | Spearman | 0,61 |
| REING_30D_CDM | numéricas y sí/no entre sí | N_DIAGNOSTICOS y SEVERIDAD | Spearman | 0,63 |
| REING_30D_CDM | categorías entre sí | TIPO_INGRESO y SERVICIO_INGRESO | V de Cramér | 0,55 |
| REING_30D_CDM | códigos entre sí | N18.5 y Z99.2 | phi | 0,68 |
| REING_30D_CDM | un código con un valor de una categoría | 88.78 y TIPO_INGRESO = OBSTETRICA | phi | 0,69 |
| REING_30D_CDM | una numérica o sí/no con una categoría | UCI_UTI y SERVICIO_ALTA | eta | 0,60 |
| REING_30D_CDM | un código con una numérica o sí/no | 93.18 y N_PROCEDIMIENTOS | Spearman | 0,48 |

## 5. Archivos

- `data/processed/insumos_3.3/listas_referencia.parquet`: 23.538 filas, una por variable, lista, vuelta y código. SHA-256 `14b5dc75a6c6e70a0be91ac404ed7f28965add556ebef400374eac61932ce4f6`.
- `data/processed/insumos_3.3/candidatas.parquet`: 1.796 filas, una por variable, hospital (con y sin) y candidata, con su grupo. SHA-256 `7610ff4809f348d21a4decd8ac16193f56caaa3f7ec632f092382dd029396232`.
- `reportes/19_listas_referencia.csv`: el orden de cada lista de referencia y las vueltas en que entra cada código.
- `reportes/19_pares.csv`: los 72 pares que llegan al umbral, con su familia y si forman grupo.
