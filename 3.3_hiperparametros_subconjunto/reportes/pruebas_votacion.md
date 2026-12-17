# Prueba independiente de la votación de los tres modelos (script 24)

Generado por `3.3_hiperparametros_subconjunto/pruebas/verificar_24_votacion.py` el 17-12-2026. Vota otra vez por otro camino, sin usar las funciones del script 24: arma cada lista de los tres modelos con las palabras de D77, D78 y D86 y cuenta los votos, con todas las caídas y con las de cada vuelta.

**Resultado: todas las comprobaciones se cumplen** (18 comprobaciones, 0 fallas, 1 s).

- Los parámetros que usa el script 24 coinciden con la segunda transcripción: **sí**.
- Cada elegida de los parámetros es la que el script 20 marcó ELEGIDA (12 variables y modelos): **sí**.
- Están las 24 tablas de importancias del script 23, y ninguna más: **sí**.
- Cada tabla dice lo que es (la elegida, la lista A, con o sin hospital, la semilla, las repeticiones, los procesadores y la versión) y la hizo el script 23 de ahora, con las candidatas de ahora: **sí**.
- Cada tabla trae las candidatas y los grupos del script 19, cada uno con sus 25 caídas: **sí**.
- 24_votacion.csv trae cada candidata de cada variable y versión, con su tipo, su número y su grupo (1796 filas): **sí**.
- Las importancias, los puestos y los puestos de los grupos enteros son los calculados aquí desde las tablas: **sí**.
- Los votos con cada k y las listas de 15 son los que salen de armar cada lista con las palabras de D77 y D78: **sí**.
- Con qué k entra cada una, cómo entró, su segundo voto y dónde actuó el resguardo son los de aquí, también con los votos repartidos (D86) (246 elegidas hasta k = 30, con y sin hospital: 217 solas, 24 por el resguardo y 5 por votos repartidos): **sí**.
- El puesto que cuenta en cada modelo y el promedio de los tres son los de aquí: quien no está entre las 30 primeras cuenta como 31 (D86): **sí**.
- En cuántas de las cinco vueltas sería estable cada una, votando otra vez con cada vuelta por separado: **sí**.
- En cuántas definiciones es estable cada una, y en cuántas compite: **sí**.
- Cada subconjunto de 24_subconjuntos.csv (de K10 a K30, el núcleo y el ampliado, con y sin hospital) es el que sale de contar votos, en su orden: **sí**.
- Al subir k solo entran candidatas, y el núcleo está en los cuatro estables y en el ampliado: **sí**.
- La tabla que lee el script 21 trae esos subconjuntos, solo con hospital, y la hizo el script 24 de ahora (28 subconjuntos, 495 filas): **sí**.
- Cada índice de Jaccard de 24_acuerdos.csv (entre modelos, entre definiciones y con y sin hospital) es el de aquí (192 comparaciones): **sí**.
- El reporte dice cuántas estables hay, y si el resguardo actuó en la diálisis y en el parto (H46): **sí**.
- La prueba corrió entera, sin errores: **sí**.
