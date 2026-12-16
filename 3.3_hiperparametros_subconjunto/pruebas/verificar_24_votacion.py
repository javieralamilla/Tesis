"""Prueba independiente de la votación de los tres modelos de la actividad 3.3 (script 24).

Vota otra vez, por otro camino y sin usar ninguna función del script 24. El script resume a cada candidata en un solo número, el
puesto con que junta sus votos; aquí se arman las listas de cada modelo una por una, con las palabras de D77, D78 y D86, y se cuentan
los votos.

  1. Parámetros y elegidas. Los parámetros coinciden con una segunda transcripción, y cada elegida es la que el script 20 marcó.
  2. Entradas. Están las 24 tablas de importancias y ninguna más; cada una dice lo que es y la hizo el script 23 de ahora, con las
     candidatas de ahora. Cada candidata y cada grupo tiene sus 25 caídas.
  3. Importancias y puestos. Los de 24_votacion.csv son los calculados aquí desde las tablas.
  4. Votos. Con cada k, la lista de cada modelo: las k de mayor importancia, si es mayor que 0, más la más importante de cada grupo
     que entero quedaría entre las k primeras y no tiene a ningún miembro ahí. Los votos, las listas, en qué k entra cada una y cómo.
  5. Orden y vueltas. El promedio de los tres puestos y en cuántas vueltas sería estable si se votara solo con esa vuelta.
  6. Subconjuntos. Cada uno es el que sale de contar votos, en su orden; el de un k contiene al del anterior; el núcleo y el ampliado,
     desde las cuatro definiciones. La tabla que lee el script 21 trae los mismos, solo con hospital.
  7. Acuerdos. Cada índice de Jaccard de 24_acuerdos.csv, calculado otra vez.
  8. Reporte. Cuántas estables dice, y qué dice del resguardo en la diálisis y en el parto (H46).

Solo lee. Deja reportes/pruebas_votacion.md. Tarda segundos.

Uso (desde la carpeta Codigo; en el servidor, con el Python del entorno de D65), después del script 24:
    python 3.3_hiperparametros_subconjunto/pruebas/verificar_24_votacion.py

Termina con código 0 si todas las comprobaciones se cumplen y con 1 si alguna falla.
"""

import csv
import hashlib
import math
import re
import statistics
import sys
import time
from collections import Counter
from datetime import date
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

ACTIVIDAD = Path(__file__).resolve().parents[1]  # carpeta de la actividad
RAIZ = ACTIVIDAD.parent                          # carpeta Codigo
REPORTES = ACTIVIDAD / "reportes"
SALIDA = REPORTES / "pruebas_votacion.md"
PARAMETROS, PARAMETROS_32 = ACTIVIDAD / "reglas" / "parametros.csv", RAIZ / "3.2_entrenamiento_modelos" / "reglas" / "parametros.csv"
PARAMETROS_23 = RAIZ / "2.3_validacion_particion" / "reglas" / "parametros.csv"
REGISTRO_TABLAS = RAIZ / "docs" / "version_tablas_modelos.csv"
SCRIPT_23, SCRIPT_24 = ACTIVIDAD / "scripts" / "23_importancia.py", ACTIVIDAD / "scripts" / "24_votacion.py"

# Segunda transcripción (no se lee de los archivos del script)
VARIABLES = ["REING_7D", "REING_7D_CDM", "REING_30D", "REING_30D_CDM"]
MODELOS, VERSIONES = ["XGB", "RF", "LR"], ["CON", "SIN"]
KS, VOTOS, EN_AMPLIADO, FUERA = [10, 15, 20, 25, 30], 2, 3, 31
VALORES_33 = {"k_votacion": "10|15|20|25|30", "votos_minimos": "2", "definiciones_ampliado": "3", "lista_elegida": "A", "repeticiones_permutacion": "5",
              "carpeta_insumos": "data/processed/insumos_3.3", "carpeta_importancias": "data/processed/importancias_3.3",
              "carpeta_subconjuntos": "data/processed/subconjuntos_3.3"}
VALORES_23 = {"semilla": "2026", "pliegues_validacion_cruzada": "5"}
DIALISIS, PARTO = {"N18.5", "39.95"}, {"O80.0", "Z37.0", "73.59", "75.34", "99.24"}
TOL_CSV = 2e-5  # los CSV traen seis cifras significativas
resultados, errores = [], []


def comprobar(nombre: str, malos, detalle: str = "") -> None:
    """malos: la lista de lo que no calza; vacía si todo está bien."""
    malos = [str(x) for x in malos]
    detalle = f"({len(malos)} mal: {'; '.join(malos[:3])})" if malos else detalle
    resultados.append((f"{nombre} {detalle}".rstrip(), not malos))
    print(f"[{'FALLA' if malos else 'OK'}] {nombre} {detalle}".rstrip(), flush=True)


def leer_csv(ruta: Path) -> list[dict]:
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def sha256(ruta: Path) -> str:
    return hashlib.sha256(ruta.read_bytes()).hexdigest()


def numero(texto: str):
    return None if texto == "" else float(texto.replace(",", "."))


def cerca(texto: str, valor) -> bool:
    x = numero(texto)
    if x is None or valor is None:
        return x is None and valor is None
    return abs(x - valor) <= TOL_CSV * max(abs(valor), 1e-9) + 1e-15


# ------------------------------------------------------------------ la votación, con palabras
class Juez:
    """Un modelo: cuánto le pesa cada candidata y cada grupo entero, y a quiénes pone entre sus k primeras."""

    def __init__(self, peso: dict, peso_grupo: list, grupos: list[list[str]], numero: dict):
        self.peso, self.grupos = peso, grupos
        self.fila = sorted(peso, key=lambda n: (-peso[n], numero[n]))
        self.lugar = {n: i for i, n in enumerate(self.fila, 1) if peso[n] > 0}
        self.lugar_grupo = [1 + sum(p >= g for p in peso.values()) if g > 0 else None for g in peso_grupo]

    def mas_importante(self, miembros: list[str]) -> str:
        return next(n for n in self.fila if n in miembros)

    def solas(self, k: int) -> set:
        return {n for n in self.fila[:k] if self.peso[n] > 0}

    def rescatadas(self, k: int) -> dict:
        """El resguardo de D77: el grupo entero quedaría entre las k primeras y ninguno de sus miembros llega solo."""
        primeras = self.solas(k)
        return {self.mas_importante(g): j for j, (g, lugar) in enumerate(zip(self.grupos, self.lugar_grupo))
                if lugar is not None and lugar <= k and not primeras & set(g)}

    def lista(self, k: int) -> set:
        return self.solas(k) | set(self.rescatadas(k))

    def cuenta_con(self, n: str) -> int:
        """El puesto para el promedio: el propio; el del grupo, si entra por el resguardo; 31, si no está ni con k = 30 (D86)."""
        for k in KS:
            if n in self.solas(k):
                return self.lugar[n]
            if n in self.rescatadas(k):
                return self.lugar_grupo[self.rescatadas(k)[n]]
        return FUERA


class Votacion:
    def __init__(self, jueces: list[Juez], grupos: list[list[str]], numero: dict):
        self.jueces, self.grupos, self.numero = jueces, grupos, numero

    def promedio(self, n: str) -> float:
        return sum(j.cuenta_con(n) for j in self.jueces) / len(self.jueces)

    def primer_k_con_votos(self, n: str) -> float:
        """El menor k, de cualquier valor, con que junta dos votos."""
        return next((k for k in range(1, len(self.numero) + 1) if sum(n in j.lista(k) for j in self.jueces) >= VOTOS), math.inf)

    def la_mas_cerca(self, miembros: list[str]) -> str:
        return min(miembros, key=lambda n: (self.primer_k_con_votos(n), self.promedio(n), self.numero[n]))

    def elegidas(self, k: int) -> dict:
        """Quiénes quedan elegidas con k, y cómo entraron."""
        listas = [j.lista(k) for j in self.jueces]
        solas, votos = Counter(n for j in self.jueces for n in j.solas(k)), Counter(n for l in listas for n in l)
        salen = {n: "SOLA" if solas[n] >= VOTOS else "RESGUARDO" for n, x in votos.items() if x >= VOTOS}
        for g in self.grupos:
            if not salen.keys() & set(g) and sum(bool(l & set(g)) for l in listas) >= VOTOS:
                salen[self.la_mas_cerca(g)] = "VOTOS REPARTIDOS"
        return salen

    def segundo_voto(self, n: str, como: str):
        """Con qué k exacto junta sus votos: sola, con el resguardo o con los de su grupo."""
        if como in ("", "SOLA"):
            lugares = sorted(j.lugar[n] for j in self.jueces if n in j.lugar)
            return lugares[VOTOS - 1] if len(lugares) >= VOTOS else None
        if como == "RESGUARDO":
            return self.primer_k_con_votos(n)
        g = next(g for g in self.grupos if n in g)
        return next(k for k in range(1, len(self.numero) + 1) if sum(bool(j.lista(k) & set(g)) for j in self.jueces) >= VOTOS)


def leer_jueces(tabla: pd.DataFrame, nombres: list[str], grupos: list[list[str]], numero: dict, vuelta: int | None = None) -> Juez:
    """Un modelo, con el promedio de todas las caídas o, si se pide, con las de una sola vuelta."""
    t = tabla if vuelta is None else tabla[tabla["PLIEGUE"] == vuelta]
    media = {n: statistics.fmean(g) for n, g in t.groupby("CANDIDATA")["CAIDA_AUPRC"]}
    return Juez({n: media[n] for n in nombres}, [media[" + ".join(g)] for g in grupos], grupos, numero)


def jaccard(a: set, b: set) -> tuple:
    return len(a & b), len(a | b), len(a & b) / len(a | b) if a | b else None


# ------------------------------------------------------------------ las partes
def revisar_entradas() -> tuple[dict, dict]:
    leidos = {f["parametro"]: f["valor"].strip() for f in leer_csv(PARAMETROS)}
    leidos_23 = {f["parametro"]: f["valor"].strip() for f in leer_csv(PARAMETROS_23)}
    malos = [f"{k} = {leidos.get(k)}" for k, x in VALORES_33.items() if leidos.get(k) != x] + [f"{k} = {leidos_23.get(k)}" for k, x in VALORES_23.items() if leidos_23.get(k) != x]
    comprobar("Los parámetros que usa el script 24 coinciden con la segunda transcripción", malos)
    marcadas = {(f["variable"], f["modelo"]): f["codigo"] for f in leer_csv(REPORTES / "20_ajuste.csv") if f["ELEGIDA"] == "SI"}
    elegidas = {(v, m): leidos.get(f"elegida_{v}_{m}") for v in VARIABLES for m in MODELOS}
    comprobar("Cada elegida de los parámetros es la que el script 20 marcó ELEGIDA", [f"{v} {m}" for (v, m), c in elegidas.items() if c is None or marcadas.get((v, m)) != c],
              "(12 variables y modelos)")
    carpeta = RAIZ / VALORES_33["carpeta_importancias"]
    rutas = {(v, h, m): carpeta / f"{v}__{m}__{h}.parquet" for v in VARIABLES for h in VERSIONES for m in MODELOS}
    hay = set(carpeta.glob("*.parquet"))
    comprobar("Están las 24 tablas de importancias del script 23, y ninguna más", [f"falta {r.name}" for r in sorted(set(rutas.values()) - hay)]
              + [f"sobra {r.name}" for r in sorted(hay - set(rutas.values()))])
    ruta_c = RAIZ / VALORES_33["carpeta_insumos"] / "candidatas.parquet"
    procesadores = {f["parametro"]: f["valor"].strip() for f in leer_csv(PARAMETROS_32)}["procesadores"]
    comunes = {"lista": "A", "ponderacion": "NO", "semilla": VALORES_23["semilla"], "repeticiones": VALORES_33["repeticiones_permutacion"], "procesadores": procesadores,
               "version_tablas": leer_csv(REGISTRO_TABLAS)[-1]["version"], "huella_candidatas": sha256(ruta_c), "script_23": sha256(SCRIPT_23)}
    malos, tablas = [], {}
    for (v, h, m), r in rutas.items():
        if not r.exists():
            continue
        tablas[(v, h, m)] = pd.read_parquet(r)
        meta = {k.decode(): x.decode() for k, x in pq.read_schema(r).metadata.items()}
        esperado = {**comunes, "variable": v, "modelo": m, "hospital": h, "codigo": elegidas[(v, m)]}
        malos += [f"{r.name}: {k}" for k, x in esperado.items() if meta.get(k) != x]
    comprobar("Cada tabla dice lo que es (la elegida, la lista A, con o sin hospital, la semilla, las repeticiones, los procesadores y la versión) y la hizo el script 23 de "
              "ahora, con las candidatas de ahora", malos)
    c = pd.read_parquet(ruta_c)
    candidatas, malos = {}, []
    for v in VARIABLES:
        con = c[(c["VARIABLE"] == v) & (c["HOSPITAL"] == "CON")]
        orden = {f.CANDIDATA: int(f.ORDEN) for f in con.itertuples()}
        for h in VERSIONES:
            g = c[(c["VARIABLE"] == v) & (c["HOSPITAL"] == h)]
            nombres = sorted(g["CANDIDATA"], key=orden.get)
            grupos = sorted((sorted(x["CANDIDATA"], key=orden.get) for _, x in g[g["GRUPO"].notna()].groupby("GRUPO")), key=lambda x: orden[x[0]])
            candidatas[(v, h)] = {"nombres": nombres, "grupos": grupos, "numero": {n: orden[n] for n in nombres}, "tipo": dict(zip(g["CANDIDATA"], g["TIPO"]))}
            esperadas = set(nombres) | {" + ".join(x) for x in grupos}
            for m in MODELOS:
                t = tablas.get((v, h, m))
                if t is None:
                    continue
                t = t[t["TIPO"] != "CODIGOS"]
                cuantas = t.groupby("CANDIDATA").size()
                if set(cuantas.index) != esperadas or set(cuantas) != {25} or t.duplicated(["CANDIDATA", "PLIEGUE", "REPETICION"]).any() or not t["CAIDA_AUPRC"].map(math.isfinite).all():
                    malos.append(f"{v} {h} {m}")
    comprobar("Cada tabla trae las candidatas y los grupos del script 19, cada uno con sus 25 caídas", malos)
    return tablas, candidatas


def votar_otra_vez(tablas: dict, candidatas: dict) -> dict:
    """(variable, versión) → la votación con todas las caídas y con las de cada vuelta."""
    salida = {}
    for (v, h), c in candidatas.items():
        arma = lambda p: Votacion([leer_jueces(tablas[(v, h, m)], c["nombres"], c["grupos"], c["numero"], p) for m in MODELOS], c["grupos"], c["numero"])
        salida[(v, h)] = (arma(None), [arma(p) for p in range(1, 6)])
    return salida


def revisar_votacion(votaciones: dict, candidatas: dict) -> dict:
    """24_votacion.csv, columna por columna. Devuelve las elegidas con cada k: (variable, versión, k) → cómo entró cada una."""
    filas = {}
    for f in leer_csv(REPORTES / "24_votacion.csv"):
        filas.setdefault((f["variable"], f["hospital"]), {})[f["candidata"]] = f
    malos = {x: [] for x in ("filas", "importancias", "votos", "entra", "orden", "vueltas", "definiciones")}
    elegidas = {(v, h, k): votacion.elegidas(k) for (v, h), (votacion, _) in votaciones.items() for k in KS}
    estables = {(v, h): set(elegidas[(v, h, KS[0])]) for v in VARIABLES for h in VERSIONES}
    for (v, h), (votacion, por_vuelta) in votaciones.items():
        c, suyas = candidatas[(v, h)], filas.get((v, h), {})
        if list(suyas) != c["nombres"]:
            malos["filas"].append(f"{v} {h}: las candidatas")
            continue
        grupo_de = {n: j for j, g in enumerate(c["grupos"]) for n in g}
        en_vueltas = Counter(n for x in por_vuelta for n in x.elegidas(KS[0]))
        listas = {k: [j.lista(k) for j in votacion.jueces] for k in KS}
        rescates = {k: [j.rescatadas(k) for j in votacion.jueces] for k in KS}
        solas = {k: Counter(n for j in votacion.jueces for n in j.solas(k)) for k in KS}
        for n, f in suyas.items():
            aqui = f"{v} {h} {n}"
            j = grupo_de.get(n)
            if (f["tipo"], f["numero"], f["grupo"]) != (c["tipo"][n], str(c["numero"][n]), "" if j is None else " + ".join(c["grupos"][j])):
                malos["filas"].append(aqui)
            for juez, m in zip(votacion.jueces, MODELOS):
                if not (cerca(f[f"importancia_{m}"], juez.peso[n]) and numero(f[f"puesto_{m}"]) == juez.lugar.get(n)
                        and numero(f[f"puesto_del_grupo_{m}"]) == (None if j is None else juez.lugar_grupo[j])):
                    malos["importancias"].append(f"{aqui} {m}")
                if numero(f[f"puesto_que_cuenta_{m}"]) != juez.cuenta_con(n):
                    malos["orden"].append(f"{aqui} {m}")
            votos = [sum(n in l for l in listas[k]) for k in KS]
            if [numero(f[f"votos_k{k}"]) for k in KS] != votos or numero(f["listas"]) != sum(votos):
                malos["votos"].append(aqui)
            entra = next((k for k in KS if n in elegidas[(v, h, k)]), None)
            como = "" if entra is None else elegidas[(v, h, entra)][n]
            actuo = " | ".join(f"{m} con k = {', '.join(str(k) for k in KS if n in rescates[k][q])}" for q, m in enumerate(MODELOS) if any(n in rescates[k][q] for k in KS))
            if (numero(f["k_de_entrada"]), f["como_entro"], f["resguardo"]) != (entra, como, actuo) or numero(f["segundo_voto"]) != votacion.segundo_voto(n, como) \
                    or numero(f["k_si_entra_sola"]) != next((k for k in KS if solas[k][n] >= VOTOS), None):
                malos["entra"].append(aqui)
            if not cerca(f["promedio_de_puestos"], votacion.promedio(n)):
                malos["orden"].append(aqui)
            if numero(f["vueltas_estable"]) != en_vueltas[n]:
                malos["vueltas"].append(aqui)
            if (numero(f["definiciones_estable"]), numero(f["definiciones_en_que_compite"])) != (
                    sum(n in estables[(w, h)] for w in VARIABLES), sum(n in candidatas[(w, h)]["numero"] for w in VARIABLES)):
                malos["definiciones"].append(aqui)
    total = sum(len(c["nombres"]) for c in candidatas.values())
    maneras = Counter(elegidas[(v, h, k)][n] for v in VARIABLES for h in VERSIONES for n in elegidas[(v, h, KS[-1])] for k in [next(k for k in KS if n in elegidas[(v, h, k)])])
    comprobar("24_votacion.csv trae cada candidata de cada variable y versión, con su tipo, su número y su grupo", malos["filas"], f"({total} filas)")
    comprobar("Las importancias, los puestos y los puestos de los grupos enteros son los calculados aquí desde las tablas", malos["importancias"])
    comprobar("Los votos con cada k y las listas de 15 son los que salen de armar cada lista con las palabras de D77 y D78", malos["votos"])
    comprobar("Con qué k entra cada una, cómo entró, su segundo voto y dónde actuó el resguardo son los de aquí, también con los votos repartidos (D86)", malos["entra"],
              f"({sum(maneras.values())} elegidas hasta k = 30, con y sin hospital: {maneras['SOLA']} solas, {maneras['RESGUARDO']} por el resguardo y {maneras['VOTOS REPARTIDOS']} por votos repartidos)")
    comprobar("El puesto que cuenta en cada modelo y el promedio de los tres son los de aquí: quien no está entre las 30 primeras cuenta como 31 (D86)", malos["orden"])
    comprobar("En cuántas de las cinco vueltas sería estable cada una, votando otra vez con cada vuelta por separado", malos["vueltas"])
    comprobar("En cuántas definiciones es estable cada una, y en cuántas compite", malos["definiciones"])
    return elegidas


def revisar_subconjuntos(votaciones: dict, candidatas: dict, elegidas: dict) -> dict:
    esperados = {}
    for h in VERSIONES:
        cuenta = Counter(n for v in VARIABLES for n in elegidas[(v, h, KS[0])])
        for v in VARIABLES:
            votacion, c = votaciones[(v, h)][0], candidatas[(v, h)]
            entra = {n: next(k for k in KS if n in elegidas[(v, h, k)]) for n in elegidas[(v, h, KS[-1])]}
            ordenar = lambda s: sorted(s, key=lambda n: (votacion.promedio(n), votacion.segundo_voto(n, elegidas[(v, h, entra[n])][n]) if n in entra else
                                                         votacion.segundo_voto(n, "") or math.inf, c["numero"][n]))
            for k in KS:
                esperados[(h, v, f"K{k}")] = ordenar(elegidas[(v, h, k)])
            esperados[(h, v, "NUCLEO")] = ordenar({n for n, x in cuenta.items() if x == len(VARIABLES)})
            esperados[(h, v, "AMPLIADO")] = ordenar({n for n, x in cuenta.items() if x >= EN_AMPLIADO and n in c["numero"]})
    leidos = {}
    for f in leer_csv(REPORTES / "24_subconjuntos.csv"):
        leidos.setdefault((f["hospital"], f["variable"], f["subconjunto"]), []).append(f)
    malos = [" ".join(k) for k in set(esperados) | set(leidos) if [f["candidata"] for f in leidos.get(k, [])] != esperados.get(k)]
    malos += [f"{' '.join(k)}: {f['candidata']}" for k, fs in leidos.items() for i, f in enumerate(fs, 1)
              if f["orden"] != str(i) or f["tipo"] != candidatas[(k[1], k[0])]["tipo"].get(f["candidata"]) or not cerca(f["promedio_de_puestos"], votaciones[(k[1], k[0])][0].promedio(f["candidata"]))]
    comprobar("Cada subconjunto de 24_subconjuntos.csv (de K10 a K30, el núcleo y el ampliado, con y sin hospital) es el que sale de contar votos, en su orden", malos)
    malos = [f"{h} {v} K{a} y K{b}" for h in VERSIONES for v in VARIABLES for a, b in zip(KS, KS[1:]) if not set(esperados[(h, v, f"K{a}")]) <= set(esperados[(h, v, f"K{b}")])]
    malos += [f"{h} {v}: el núcleo" for h in VERSIONES for v in VARIABLES if not set(esperados[(h, v, "NUCLEO")]) <= set(esperados[(h, v, "K10")]) & set(esperados[(h, v, "AMPLIADO")])]
    comprobar("Al subir k solo entran candidatas, y el núcleo está en los cuatro estables y en el ampliado", malos)
    ruta = RAIZ / VALORES_33["carpeta_subconjuntos"] / "subconjuntos.parquet"
    if not ruta.exists():
        comprobar("La tabla que lee el script 21 trae esos subconjuntos, solo con hospital", [f"no está {ruta.name}"])
        return esperados
    t = pd.read_parquet(ruta)
    en_tabla = {k: g.sort_values("ORDEN")["CANDIDATA"].tolist() for k, g in t.groupby(["VARIABLE", "SUBCONJUNTO"])}
    quiero = {(v, n): s for (h, v, n), s in esperados.items() if h == "CON" and s}
    malos = [" ".join(k) for k in set(quiero) | set(en_tabla) if quiero.get(k) != en_tabla.get(k)]
    meta = {k.decode(): x.decode() for k, x in pq.read_schema(ruta).metadata.items()}
    malos += [k for k, x in {"k_votacion": VALORES_33["k_votacion"], "votos_minimos": "2", "definiciones_ampliado": "3", "script_23": sha256(SCRIPT_23),
                             "script_24": sha256(SCRIPT_24)}.items() if meta.get(k) != x]
    comprobar("La tabla que lee el script 21 trae esos subconjuntos, solo con hospital, y la hizo el script 24 de ahora", malos, f"({len(quiero)} subconjuntos, {len(t)} filas)")
    return esperados


def revisar_acuerdos(votaciones: dict, esperados: dict) -> None:
    quiero = {}
    for h in VERSIONES:
        for v in VARIABLES:
            for k in KS:
                l = dict(zip(MODELOS, (j.lista(k) for j in votaciones[(v, h)][0].jueces)))
                for a, b in (("XGB", "RF"), ("XGB", "LR"), ("RF", "LR")):
                    quiero[("MODELOS", h, v, str(k), a, b)] = (str(len(l[a])), str(len(l[b])), *jaccard(l[a], l[b]))
                en_los_tres, en_alguno = l["XGB"] & l["RF"] & l["LR"], l["XGB"] | l["RF"] | l["LR"]
                quiero[("LOS TRES MODELOS", h, v, str(k), "", "")] = ("", "", len(en_los_tres), len(en_alguno), len(en_los_tres) / len(en_alguno) if en_alguno else None)
        for i, a in enumerate(VARIABLES):
            for b in VARIABLES[i + 1:]:
                x, y = set(esperados[(h, a, "K10")]), set(esperados[(h, b, "K10")])
                quiero[("DEFINICIONES", h, "", "10", a, b)] = (str(len(x)), str(len(y)), *jaccard(x, y))
    for v in VARIABLES:
        for k in KS:
            x, y = set(esperados[("CON", v, f"K{k}")]) - {"HOSPITAL"}, set(esperados[("SIN", v, f"K{k}")])
            quiero[("CON Y SIN HOSPITAL", "", v, str(k), "CON", "SIN")] = (str(len(x)), str(len(y)), *jaccard(x, y))
    leidos = {tuple(f[c] for c in ("comparacion", "hospital", "variable", "k", "a", "b")): f for f in leer_csv(REPORTES / "24_acuerdos.csv")}
    malos = [" ".join(k) for k in set(quiero) ^ set(leidos)]
    for k in set(quiero) & set(leidos):
        ea, eb, comunes, alguna, indice = quiero[k]
        f = leidos[k]
        if (f["en_a"], f["en_b"], f["comunes"], f["en_alguna"]) != (ea, eb, str(comunes), str(alguna)) or not cerca(f["jaccard"], indice):
            malos.append(" ".join(k))
    comprobar("Cada índice de Jaccard de 24_acuerdos.csv (entre modelos, entre definiciones y con y sin hospital) es el de aquí", sorted(malos), f"({len(quiero)} comparaciones)")


def revisar_reporte(votaciones: dict, candidatas: dict, esperados: dict) -> None:
    texto = (REPORTES / "24_votacion.md").read_text(encoding="utf-8")
    malos = ["hay una verificación que falló"] if "✗" in texto else []
    estable = texto.split("## 2.")[1].split("## 3.")[0] if "## 2." in texto else ""
    malos += [f"cuántas estables en {v}" for v in VARIABLES if f"**`{v}`**: {len(esperados[('CON', v, 'K10')])} candidatas." not in estable]
    for titulo, codigos in (("En la diálisis", DIALISIS), ("En el parto", PARTO)):
        actua, forma = set(), set()
        for v in VARIABLES:
            votacion, c = votaciones[(v, "CON")][0], candidatas[(v, "CON")]
            for g in (g for g in c["grupos"] if set(g) <= codigos):
                forma.add(v)
                if any(set(g) & set(j.rescatadas(k)) for j in votacion.jueces for k in KS) or any(x == "VOTOS REPARTIDOS" and n in g for k in KS for n, x in votacion.elegidas(k).items()):
                    actua.add(v)
        linea = next((l for l in texto.splitlines() if l.startswith(f"- {titulo}")), "")
        if bool(re.search(r"\bno actuó\.", linea)) != (bool(forma) and not actua) or any((f"En `{v}`" in linea) != (v in actua) for v in VARIABLES) or not linea:
            malos.append(f"lo que dice del resguardo {titulo.lower()}")
    comprobar("El reporte dice cuántas estables hay, y si el resguardo actuó en la diálisis y en el parto (H46)", malos)


def main() -> None:
    inicio = time.time()
    try:
        tablas, candidatas = revisar_entradas()
        votaciones = votar_otra_vez(tablas, candidatas)
        elegidas = revisar_votacion(votaciones, candidatas)
        esperados = revisar_subconjuntos(votaciones, candidatas, elegidas)
        revisar_acuerdos(votaciones, esperados)
        revisar_reporte(votaciones, candidatas, esperados)
    except Exception as e:
        errores.append(f"{type(e).__name__}: {e}")
    comprobar("La prueba corrió entera, sin errores", errores)
    bien = all(ok for _, ok in resultados)
    print(f"\nRESULTADO: {'todas las comprobaciones se cumplen' if bien else 'HAY FALLAS'} ({time.time() - inicio:.0f} s)")
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text("\n\n".join([
        "# Prueba independiente de la votación de los tres modelos (script 24)",
        f"Generado por `{ACTIVIDAD.name}/pruebas/verificar_24_votacion.py` el {date.today():%d-%m-%Y}. Vota otra vez por otro camino, sin usar las funciones del script 24: arma "
        "cada lista de los tres modelos con las palabras de D77, D78 y D86 y cuenta los votos, con todas las caídas y con las de cada vuelta.",
        f"**Resultado: {'todas las comprobaciones se cumplen' if bien else 'HAY FALLAS'}** ({len(resultados)} comprobaciones, "
        f"{sum(not ok for _, ok in resultados)} fallas, {time.time() - inicio:.0f} s).",
        "\n".join(f"- {texto}: **{'sí' if ok else 'NO'}**." for texto, ok in resultados)]) + "\n", encoding="utf-8", newline="\n")
    print(f"Reporte guardado en {SALIDA}")
    sys.exit(0 if bien else 1)


if __name__ == "__main__":
    main()
