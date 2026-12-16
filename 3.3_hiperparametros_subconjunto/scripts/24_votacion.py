"""La votación de los tres modelos: de las importancias al subconjunto de variables (actividad 3.3, script 24).

Cierra el paso 3 de D69 (D77, D78, D80 y D86). No entrena nada ni lee los casos: toma las importancias por permutación que
dejó el script 23, con el hospital y sin él, y cuenta votos. Cada modelo vota por sus k primeras candidatas.

  1. Las k primeras de un modelo. Las de mayor importancia, el promedio de las 25 caídas de la AUPRC (D76), y solo si es
     mayor que 0. El k va de 10 a 30 (D78).
  2. El resguardo (D77). Si un grupo de casi iguales, entero, quedaría entre las k primeras de un modelo y ninguno de sus
     miembros llega solo, entra el más importante, con el puesto del grupo. Se suma a la lista, no le quita el lugar a
     nadie: así, al subir k solo entran candidatas (D86).
  3. El voto. Una candidata queda elegida con k si está entre las k primeras de al menos dos de los tres modelos, es decir,
     si su segundo mejor puesto no pasa de k. El subconjunto estable es el de k = 10, y las que entran con un k mayor son
     limítrofes (D78).
  4. Los votos repartidos (D86). Si un grupo junta votos de dos modelos y ninguno de sus miembros los junta solo, entra uno:
     el que estaba más cerca de juntarlos.
  5. El orden. El promedio de los tres puestos (Borda). Quien no está entre las 30 primeras de un modelo cuenta ahí con el
     puesto 31, y a igual promedio va primero la que junta antes su segundo voto (D86).
  6. Las cuatro definiciones. En cuántas es estable cada candidata y en cuántas compite, el índice de Jaccard de cada par, el
     núcleo común (las cuatro) y el ampliado (al menos tres), que en cada definición va sin los códigos que ahí no compiten.
  7. Con y sin hospital. La misma votación con los modelos sin hospital, comparada en los cinco k. Solo informa.
  8. Lo demás que solo informa: el acuerdo entre los tres modelos, en cuántas de las cinco vueltas sería estable cada
     candidata si se votara solo con esa vuelta, y dónde actuaron el resguardo y los votos repartidos.
  9. Salida. data/processed/subconjuntos_3.3/subconjuntos.parquet, con los subconjuntos con hospital que entrena el script
     21 en el paso 4 (K10 a K30, NUCLEO y AMPLIADO), y en Git reportes/24_votacion.csv, 24_subconjuntos.csv,
     24_acuerdos.csv y 24_votacion.md. Si una verificación falla, deja solo el reporte.

Tarda segundos y usa un procesador. Nunca abre el conjunto de prueba.

Uso (desde la carpeta Codigo; en el servidor, con el Python del entorno de D65, después del script 23):
    python 3.3_hiperparametros_subconjunto/scripts/24_votacion.py
"""

import importlib.util
import json
import time
from datetime import datetime
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa

ACTIVIDAD = Path(__file__).resolve().parents[1]  # carpeta de la actividad
RAIZ = ACTIVIDAD.parent                          # carpeta Codigo
SCRIPT_23 = ACTIVIDAD / "scripts" / "23_importancia.py"
PARAMETROS = ACTIVIDAD / "reglas" / "parametros.csv"
REPORTES = ACTIVIDAD / "reportes"
CSV_23 = REPORTES / "23_importancias.csv"
REPORTE, CSV_VOTACION = REPORTES / "24_votacion.md", REPORTES / "24_votacion.csv"
CSV_SUBCONJUNTOS, CSV_ACUERDOS = REPORTES / "24_subconjuntos.csv", REPORTES / "24_acuerdos.csv"

MODELOS = ["XGB", "RF", "LR"]
NOMBRE_MODELO = {"XGB": "XGBoost", "RF": "Random Forest", "LR": "LASSO"}
DE_MODELO = {"XGB": "de XGBoost", "RF": "del Random Forest", "LR": "del LASSO"}
VERSIONES = ["CON", "SIN"]
ESTABLE = "K10"  # el nombre con que el script 22 reconoce al subconjunto estable (D84)
NUCLEO, AMPLIADO = "NUCLEO", "AMPLIADO"
SOLA, RESGUARDO, REPARTIDOS = "SOLA", "RESGUARDO", "VOTOS REPARTIDOS"
NUMERO_GRUPOS = 1000   # el número de un grupo en el script 23: 1000 más el menor de sus miembros (D85)
TOLERANCIA_CSV = 1e-5  # los CSV traen seis cifras significativas
# Lo que el reporte sigue por su nombre: los grupos del borde (H46) y las cinco variables de la hipótesis de la propuesta
GRUPOS_SEGUIDOS = {"la diálisis": {"N18.5", "39.95"}, "el parto": {"O80.0", "Z37.0", "73.59", "75.34", "99.24"}}
HIPOTESIS = {"HOSP_PREVIAS": "Número de hospitalizaciones previas", "INDICE_COMORBILIDAD": "Índice de comorbilidad",
             "ESTADIA": "Duración de la estadía índice", "CDM": "Grupo diagnóstico", "EDAD": "Edad"}
TEXTOS = {
    "elegidas": "Cada variable y modelo usa la combinación que el script 20 eligió y guardó (D74)",
    "tablas": "Están las 24 tablas de importancias del script 23 y las 12 de predicciones sin hospital, hechas con la elegida, las candidatas, la semilla, la versión de las tablas y los procesadores de ahora, y ninguna más",
    "hechas_bien": "Las hizo el script 23 de ahora, y todas sus verificaciones se cumplieron",
    "completas": "Cada tabla trae las candidatas y los grupos del script 19, con sus números y todas sus caídas (D76, D77 y D80)",
    "igual_al_csv": "Las importancias y los puestos calculados aquí son los de reportes/23_importancias.csv",
    "palabras": "Con cada k de 1 al mayor, la lista de cada modelo es la misma si se arma paso a paso, con las palabras de D77 y D78",
    "solo_suma": "Al subir k solo entran candidatas: cada subconjunto contiene al del k anterior (D78)",
    "dos_votos": "Cada elegida está entre las k primeras de dos modelos, o su grupo lo está (D78 y D86)",
    "anidados": "El núcleo está dentro del ampliado y de los cuatro subconjuntos estables, y el ampliado de cada variable trae solo candidatas de esa variable",
    "contrato": "La tabla que lee el script 21 trae solo los subconjuntos con hospital, con los nombres que espera el 22 y sin candidatas repetidas (D84)",
}


# ------------------------------------------------------------------ 1. scripts, parámetros y entradas
def cargar_modulo(nombre: str, ruta: Path):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def cargar_parametros(s23, s21, s20, s17, s18) -> dict:
    """Los del script 23 (con las elegidas y las carpetas), más los de la votación."""
    par = s23.cargar_parametros(s21, s20, s17, s18)
    filas = {f["parametro"]: f["valor"].strip() for f in s17.leer_csv(PARAMETROS)}
    faltan = [n for n in ("k_votacion", "votos_minimos", "definiciones_ampliado") if n not in filas]
    if faltan:
        raise SystemExit(f"Faltan parámetros en {PARAMETROS}: {', '.join(faltan)}.")
    ks = [int(x) for x in s17.separar(filas["k_votacion"])]
    par.update(ks=ks, votos_minimos=int(filas["votos_minimos"]), definiciones_ampliado=int(filas["definiciones_ampliado"]))
    if ks != sorted(set(ks)) or f"K{ks[0]}" != ESTABLE:
        raise SystemExit(f"k_votacion debe ir de menor a mayor, sin repetir, y partir en {ESTABLE[1:]}: el script 22 llama {ESTABLE} al subconjunto estable (D84).")
    if not 2 <= par["votos_minimos"] <= len(MODELOS) or not 1 <= par["definiciones_ampliado"] <= len(par["variables"]):
        raise SystemExit("votos_minimos debe ser 2 o 3, y definiciones_ampliado, de 1 a 4.")
    return par


def cargar_candidatas(par: dict) -> dict:
    """(variable, versión) → las candidatas del script 19, en el orden de su número, y sus grupos de casi iguales. El número es
    el mismo con y sin hospital, como en el script 23 (D85)."""
    t = pd.read_parquet(par["carpeta_insumos"] / "candidatas.parquet")
    salida = {}
    for v in par["variables"]:
        con = t[(t["VARIABLE"] == v) & (t["HOSPITAL"] == "CON")]
        numero = dict(zip(con["CANDIDATA"], con["ORDEN"].astype(int)))
        for h in VERSIONES:
            g = t[(t["VARIABLE"] == v) & (t["HOSPITAL"] == h)].sort_values("ORDEN")
            nombres = sorted(g["CANDIDATA"], key=numero.get)
            lugar = {n: i for i, n in enumerate(nombres)}
            tipo = dict(zip(g["CANDIDATA"], g["TIPO"]))
            grupos = sorted((sorted(lugar[n] for n in x["CANDIDATA"]) for _, x in g[g["GRUPO"].notna()].groupby("GRUPO")))
            salida[(v, h)] = {"nombres": nombres, "lugar": lugar, "tipo": [tipo[n] for n in nombres], "numero": [numero[n] for n in nombres],
                              "grupos": [np.array(x) for x in grupos], "nombres_grupos": [" + ".join(nombres[i] for i in x) for x in grupos]}
    return salida


def leer_importancias(tabla: pd.DataFrame, c: dict) -> dict:
    """De una tabla del script 23, la importancia de cada candidata y de cada grupo: el promedio de todas sus caídas y el de
    cada vuelta."""
    total = tabla.groupby("CANDIDATA")["CAIDA_AUPRC"].mean()
    vuelta = tabla.groupby(["PLIEGUE", "CANDIDATA"])["CAIDA_AUPRC"].mean().unstack()
    return {"candidatas": total.reindex(c["nombres"]).to_numpy(), "grupos": total.reindex(c["nombres_grupos"]).to_numpy(),
            "por_vuelta": [(fila.reindex(c["nombres"]).to_numpy(), fila.reindex(c["nombres_grupos"]).to_numpy()) for _, fila in vuelta.iterrows()]}


def tabla_completa(tabla: pd.DataFrame, c: dict, par: dict) -> bool:
    """Están las candidatas y los grupos, con su tipo y su número, y cada uno con todas sus caídas."""
    sin_juntos = tabla[tabla["TIPO"] != "CODIGOS"]  # todos los códigos juntos solo informa (D85): no vota
    esperado = set(zip(c["nombres"], c["tipo"], c["numero"])) | {
        (n, "GRUPO", NUMERO_GRUPOS + c["numero"][int(g[0])]) for n, g in zip(c["nombres_grupos"], c["grupos"])}
    return (set(zip(sin_juntos["CANDIDATA"], sin_juntos["TIPO"], sin_juntos["NUMERO"].astype(int))) == esperado
            and not sin_juntos.duplicated(["CANDIDATA", "PLIEGUE", "REPETICION"]).any()
            and bool((sin_juntos.groupby("CANDIDATA").size() == par["pliegues"] * par["repeticiones"]).all())
            and bool(np.isfinite(sin_juntos["CAIDA_AUPRC"]).all()))


# ------------------------------------------------------------------ 2. la votación de una variable
def puestos(x: np.ndarray) -> np.ndarray:
    """1 para la de mayor importancia; infinito si no es mayor que 0 (D78). A igual importancia, la de menor número."""
    p = np.empty(len(x))
    p[np.argsort(-x, kind="stable")] = np.arange(1, len(x) + 1)
    return np.where(x > 0, p, np.inf)


def puestos_de_grupos(x: np.ndarray, g: np.ndarray) -> np.ndarray:
    """El puesto que tendría cada grupo si compitiera entero (D77); infinito si su importancia no es mayor que 0."""
    return np.array([1 + np.sum(x >= y) if y > 0 else np.inf for y in g], dtype=float)


def primer_k(p: np.ndarray, ks: list[int]) -> np.ndarray:
    """El menor k con que alcanza un puesto; infinito si no alcanza con ninguno."""
    return np.append(np.array(ks, dtype=float), np.inf)[np.searchsorted(ks, p)]


def votar(candidatas: list[np.ndarray], grupos_enteros: list[np.ndarray], grupos: list[np.ndarray], ks: list[int], minimos: int) -> dict:
    """La votación completa. Entra la importancia de las candidatas y de los grupos, una por modelo. Cada candidata queda con
    un solo número, el puesto con que junta los votos que necesita: elegida con k, si no pasa de k."""
    necesarios = lambda p: np.sort(p, axis=0)[minimos - 1]  # el segundo mejor puesto, con dos votos
    propio = np.stack([puestos(x) for x in candidatas])
    del_grupo = np.stack([puestos_de_grupos(x, g) for x, g in zip(candidatas, grupos_enteros)])
    # 2. el resguardo: el más importante de un grupo cuenta con el puesto del grupo si es mejor que el suyo. Con un k en que
    # algún miembro llega solo, da lo mismo: el más importante es el primero que llega
    cuenta = propio.copy()
    for j, miembros in enumerate(grupos):
        for i, x in enumerate(candidatas):
            mayor = miembros[np.argmax(x[miembros])]
            cuenta[i, mayor] = min(cuenta[i, mayor], del_grupo[i, j])
    sola, con_resguardo = necesarios(propio), necesarios(cuenta)
    # 5. el orden: el puesto propio o, si entra a la lista del modelo por el resguardo, el del grupo
    entra = primer_k(cuenta, ks)
    usado = np.where(np.isfinite(entra), np.where(propio <= entra, propio, cuenta), ks[-1] + 1)
    promedio = usado.mean(axis=0)
    # 4. los votos repartidos
    decisivo = con_resguardo.copy()
    for miembros in grupos:
        junta = necesarios(cuenta[:, miembros].min(axis=1))
        cerca = min(miembros, key=lambda i: (con_resguardo[i], promedio[i], i))
        decisivo[cerca] = min(decisivo[cerca], junta)
    k = primer_k(decisivo, ks)
    como = np.where(~np.isfinite(k), "", np.where(sola <= k, SOLA, np.where(con_resguardo <= k, RESGUARDO, REPARTIDOS)))
    segundo = np.where(sola <= k, sola, np.where(con_resguardo <= k, con_resguardo, decisivo))
    en_listas = cuenta[:, :, None] <= np.array(ks)
    return {"propio": propio, "del_grupo": del_grupo, "cuenta": cuenta, "usado": usado, "promedio": promedio, "k": k, "como": como,
            "segundo": segundo, "k_sola": primer_k(sola, ks), "decisivo": decisivo, "votos": en_listas.sum(axis=0), "listas": en_listas.sum(axis=(0, 2))}


def lista_con_palabras(x: np.ndarray, g: np.ndarray, grupos: list[np.ndarray], k: int) -> set[int]:
    """Las k primeras de un modelo armadas paso a paso, como lo dicen D77 y D78: comprueba la cuenta de votar."""
    primeras = {i for i in sorted(range(len(x)), key=lambda i: (-x[i], i))[:k] if x[i] > 0}
    rescatadas = {min(miembros, key=lambda i: (-x[i], i)) for peso, miembros in zip(g, grupos)
                  if peso > 0 and np.sum(x >= peso) < k and not primeras & set(miembros)}
    return primeras | rescatadas


def en_orden(r: dict, cuales) -> list[int]:
    """El orden de Borda; a igual promedio, la que junta antes su segundo voto."""
    return sorted(cuales, key=lambda i: (r["promedio"][i], r["segundo"][i], i))


def donde_actuo(r: dict, c: dict, ks: list[int]) -> list[dict]:
    """Cada grupo y modelo en que el resguardo puso a un miembro, con los k en que actuó."""
    filas = []
    for j, miembros in enumerate(c["grupos"]):
        for i, m in enumerate(MODELOS):
            mejor = r["propio"][i, miembros].min()
            con = [k for k in ks if r["del_grupo"][i, j] <= k < mejor]
            if con:
                quien = int(miembros[np.argmin(r["cuenta"][i, miembros])])
                filas.append({"grupo": j, "modelo": m, "puesto_grupo": r["del_grupo"][i, j], "quien": quien, "puesto_propio": r["propio"][i, quien], "ks": con})
    return filas


# ------------------------------------------------------------------ 3. subconjuntos, definiciones y acuerdos
def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a | b else float("nan")


def armar_subconjuntos(res: dict, cand: dict, par: dict) -> tuple[dict, dict, dict]:
    """(versión, variable, nombre) → sus candidatas, en orden; y en cuántas definiciones es estable y compite cada una."""
    subs, frecuencia, compite = {}, {h: {} for h in VERSIONES}, {h: {} for h in VERSIONES}
    for h in VERSIONES:
        for v in par["variables"]:
            r, c = res[(v, h)], cand[(v, h)]
            for k in par["ks"]:
                subs[(h, v, f"K{k}")] = [c["nombres"][i] for i in en_orden(r, np.flatnonzero(r["k"] <= k).tolist())]
            for n in c["nombres"]:
                compite[h][n] = compite[h].get(n, 0) + 1
                frecuencia[h][n] = frecuencia[h].get(n, 0) + (n in subs[(h, v, ESTABLE)])
        for nombre, minimo in ((NUCLEO, len(par["variables"])), (AMPLIADO, par["definiciones_ampliado"])):
            elegidas = {n for n, x in frecuencia[h].items() if x >= minimo}
            for v in par["variables"]:
                r, c = res[(v, h)], cand[(v, h)]  # un código que no compite en la variable no puede ir (D86)
                subs[(h, v, nombre)] = [c["nombres"][i] for i in en_orden(r, [c["lugar"][n] for n in elegidas if n in c["lugar"]])]
    return subs, frecuencia, compite


def listas_de_modelos(r: dict, k: int) -> dict[str, set[int]]:
    return {m: set(np.flatnonzero(r["cuenta"][i] <= k).tolist()) for i, m in enumerate(MODELOS)}


def medir_acuerdos(res: dict, subs: dict, par: dict) -> list[dict]:
    """Cuánto se parecen los tres modelos, las cuatro definiciones y las dos versiones, con el índice de Jaccard (D78)."""
    filas = []

    def agregar(que, h, v, k, a, b, sa, sb):
        filas.append({"comparacion": que, "hospital": h, "variable": v, "k": k, "a": a, "b": b, "en_a": len(sa), "en_b": len(sb),
                      "comunes": len(sa & sb), "en_alguna": len(sa | sb), "jaccard": jaccard(sa, sb)})

    for h in VERSIONES:
        for v in par["variables"]:
            for k in par["ks"]:
                l = listas_de_modelos(res[(v, h)], k)
                for a, b in combinations(MODELOS, 2):
                    agregar("MODELOS", h, v, k, a, b, l[a], l[b])
                comunes, alguna = set.intersection(*l.values()), set.union(*l.values())
                filas.append({"comparacion": "LOS TRES MODELOS", "hospital": h, "variable": v, "k": k, "a": "", "b": "", "en_a": "", "en_b": "",
                              "comunes": len(comunes), "en_alguna": len(alguna), "jaccard": jaccard(comunes, alguna)})
    for h in VERSIONES:
        for a, b in combinations(par["variables"], 2):
            agregar("DEFINICIONES", h, "", par["ks"][0], a, b, set(subs[(h, a, ESTABLE)]), set(subs[(h, b, ESTABLE)]))
    for v in par["variables"]:
        for k in par["ks"]:  # sin contar HOSPITAL, que en la versión sin él no puede estar
            agregar("CON Y SIN HOSPITAL", "", v, k, "CON", "SIN", set(subs[("CON", v, f"K{k}")]) - {par["col_hospital"]}, set(subs[("SIN", v, f"K{k}")]))
    return filas


# ------------------------------------------------------------------ 4. verificaciones
def igual_al_csv(s17, entradas: dict, res: dict, cand: dict) -> bool:
    """Las importancias y los puestos de las candidatas y de los grupos, contra reportes/23_importancias.csv."""
    if not CSV_23.exists():
        return False
    filas = {(f["variable"], f["hospital"], f["modelo"], f["candidata"]): f for f in s17.leer_csv(CSV_23)}
    for (v, h, m), e in entradas.items():
        r, c, i = res[(v, h)], cand[(v, h)], MODELOS.index(m)
        for nombres, pesos, lugares in ((c["nombres"], e["candidatas"], r["propio"][i]), (c["nombres_grupos"], e["grupos"], r["del_grupo"][i])):
            for n, peso, lugar in zip(nombres, pesos, lugares):
                f = filas.get((v, h, m, n))
                if f is None or abs(float(f["importancia"].replace(",", ".")) - peso) > TOLERANCIA_CSV * abs(peso) + 1e-12:
                    return False
                if np.isfinite(lugar) and int(f["puesto"]) != lugar:
                    return False
    return True


def verificar_votacion(res: dict, cand: dict, entradas: dict, par: dict) -> dict:
    verif = {"palabras": True, "solo_suma": True, "dos_votos": True}
    for (v, h), r in res.items():
        grupos = cand[(v, h)]["grupos"]
        anterior = set()
        for k in range(1, par["ks"][-1] + 1):
            listas = []
            for i, m in enumerate(MODELOS):
                e = entradas[(v, h, m)]
                listas.append(lista_con_palabras(e["candidatas"], e["grupos"], grupos, k))
                verif["palabras"] &= listas[-1] == set(np.flatnonzero(r["cuenta"][i] <= k).tolist())
            elegidas = set(np.flatnonzero(r["decisivo"] <= k).tolist())
            verif["solo_suma"] &= anterior <= elegidas
            anterior = elegidas
            for c in elegidas:
                suyo = next((set(g.tolist()) for g in grupos if c in g), {c})
                votos, del_grupo = sum(c in l for l in listas), sum(bool(l & suyo) for l in listas)
                verif["dos_votos"] &= votos >= par["votos_minimos"] or del_grupo >= par["votos_minimos"]
            for c in set(range(len(r["k"]))) - elegidas:
                verif["dos_votos"] &= sum(c in l for l in listas) < par["votos_minimos"]
    return {n: bool(x) for n, x in verif.items()}


def verificar_subconjuntos(subs: dict, cand: dict, tabla: pd.DataFrame, par: dict) -> dict:
    anidados = all(set(subs[(h, v, NUCLEO)]) <= set(subs[(h, v, AMPLIADO)]) and set(subs[(h, v, NUCLEO)]) <= set(subs[(h, v, ESTABLE)])
                   and set(subs[(h, v, AMPLIADO)]) <= set(cand[(v, h)]["nombres"]) for h in VERSIONES for v in par["variables"])
    esperados = {f"K{k}" for k in par["ks"]} | {NUCLEO, AMPLIADO}
    leidos = {clave: g["CANDIDATA"].tolist() for clave, g in tabla.groupby(["VARIABLE", "SUBCONJUNTO"])}
    contrato = (not tabla.duplicated(["VARIABLE", "SUBCONJUNTO", "CANDIDATA"]).any() and set(tabla["SUBCONJUNTO"]) <= esperados
                and leidos == {(v, n): subs[("CON", v, n)] for v in par["variables"] for n in esperados if subs[("CON", v, n)]})
    return {"anidados": anidados, "contrato": contrato}


# ------------------------------------------------------------------ 5. los CSV y la tabla para el script 21
def filas_de_votacion(res: dict, cand: dict, entradas: dict, vueltas: dict, frecuencia: dict, compite: dict, par: dict) -> tuple[list[str], list[dict]]:
    puesto = lambda x: int(x) if np.isfinite(x) else None
    campos = (["variable", "hospital", "candidata", "tipo", "numero", "grupo"]
              + [f"{c}_{m}" for m in MODELOS for c in ("importancia", "puesto", "puesto_del_grupo", "puesto_que_cuenta")]
              + [f"votos_k{k}" for k in par["ks"]] + ["listas", "segundo_voto", "k_si_entra_sola", "k_de_entrada", "como_entro", "resguardo",
              "promedio_de_puestos", "vueltas_estable", "definiciones_estable", "definiciones_en_que_compite"])
    filas = []
    for v in par["variables"]:
        for h in VERSIONES:
            r, c = res[(v, h)], cand[(v, h)]
            grupo = {int(i): j for j, g in enumerate(c["grupos"]) for i in g}
            actuo = donde_actuo(r, c, par["ks"])
            for i, n in enumerate(c["nombres"]):
                j = grupo.get(i)
                f = {"variable": v, "hospital": h, "candidata": n, "tipo": c["tipo"][i], "numero": c["numero"][i], "grupo": "" if j is None else c["nombres_grupos"][j]}
                for q, m in enumerate(MODELOS):
                    f.update({f"importancia_{m}": float(entradas[(v, h, m)]["candidatas"][i]), f"puesto_{m}": puesto(r["propio"][q, i]),
                              f"puesto_del_grupo_{m}": None if j is None else puesto(r["del_grupo"][q, j]), f"puesto_que_cuenta_{m}": int(r["usado"][q, i])})
                f.update({f"votos_k{k}": int(x) for k, x in zip(par["ks"], r["votos"][i])})
                f.update({"listas": int(r["listas"][i]), "segundo_voto": puesto(r["segundo"][i]), "k_si_entra_sola": puesto(r["k_sola"][i]),
                          "k_de_entrada": puesto(r["k"][i]), "como_entro": str(r["como"][i]),
                          "resguardo": " | ".join(f"{a['modelo']} con k = {', '.join(map(str, a['ks']))}" for a in actuo if a["quien"] == i),
                          "promedio_de_puestos": float(r["promedio"][i]), "vueltas_estable": int(vueltas[(v, h)][i]),
                          "definiciones_estable": frecuencia[h][n], "definiciones_en_que_compite": compite[h][n]})
                filas.append(f)
    return campos, filas


def filas_de_subconjuntos(subs: dict, res: dict, cand: dict, par: dict) -> tuple[list[str], list[dict]]:
    campos = ["hospital", "variable", "subconjunto", "orden", "candidata", "tipo", "promedio_de_puestos"]
    filas = []
    for (h, v, nombre), lista in subs.items():
        c = cand[(v, h)]
        filas += [{"hospital": h, "variable": v, "subconjunto": nombre, "orden": o, "candidata": n, "tipo": c["tipo"][c["lugar"][n]],
                   "promedio_de_puestos": float(res[(v, h)]["promedio"][c["lugar"][n]])} for o, n in enumerate(lista, 1)]
    orden = [f"K{k}" for k in par["ks"]] + [NUCLEO, AMPLIADO]
    return campos, sorted(filas, key=lambda f: (VERSIONES.index(f["hospital"]), par["variables"].index(f["variable"]), orden.index(f["subconjunto"]), f["orden"]))


def guardar_todo(s20, s23, par, campos_v, filas_v, campos_s, filas_s, acuerdos, tabla: pd.DataFrame, meta: dict) -> None:
    txt = lambda filas: [{k: s20.valor_csv(x) for k, x in f.items()} for f in filas]
    s20.escribir_csv(CSV_VOTACION, campos_v, txt(filas_v))
    s20.escribir_csv(CSV_SUBCONJUNTOS, campos_s, txt(filas_s))
    s20.escribir_csv(CSV_ACUERDOS, list(acuerdos[0]), txt(acuerdos))
    s23.escribir(pa.Table.from_pandas(tabla, preserve_index=False), meta, par["carpeta_subconjuntos"] / "subconjuntos.parquet")


# ------------------------------------------------------------------ 6. reporte
def pintar(n: str, tipo: str = "VARIABLE") -> str:
    return f"`{n}`" if tipo == "VARIABLE" else n


def con_y(partes: list[str]) -> str:
    """«a, b y c»; vacío, si no hay nada."""
    return " y ".join([", ".join(partes[:-1]), partes[-1]] if len(partes) > 1 else partes)


def enumerar(nombres: list[str], c: dict) -> str:
    """Las variables y los códigos por separado, o una raya si no hay."""
    de = {t: [pintar(n, t) for n in nombres if c["tipo"][c["lugar"][n]] == t] for t in ("VARIABLE", "CODIGO")}
    partes = ([", ".join(de["VARIABLE"])] if de["VARIABLE"] else []) + ([("códigos " if len(de["CODIGO"]) > 1 else "código ") + ", ".join(de["CODIGO"])] if de["CODIGO"] else [])
    return "; ".join(partes) or "—"


def celda_puesto(r: dict, q: int, i: int, fuera: int) -> str:
    """El puesto en un modelo: el propio, el del grupo si entró por el resguardo, o una raya si el modelo no la usa."""
    propio, usado = r["propio"][q, i], r["usado"][q, i]
    solo = f"{int(propio)}" if np.isfinite(propio) else "—"
    return f"{int(usado)} (su grupo; sola, {solo})" if usado != propio and usado != fuera else solo


def tabla_elegidas(z: dict, v: str, cuales: list[int], par: dict, s20, limitrofes: bool) -> str:
    r, c, vueltas, fuera = z["res"][(v, "CON")], z["cand"][(v, "CON")], z["vueltas"][(v, "CON")], par["ks"][-1] + 1
    pesa = lambda i: " / ".join(s20.num(100 * float(z["entradas"][(v, "CON", m)]["candidatas"][i]), 1) for m in MODELOS)
    como = {SOLA: "Sola", RESGUARDO: "Por el resguardo", REPARTIDOS: "Votos repartidos"}
    filas = []
    for o, i in enumerate(cuales, 1):
        filas.append([int(r["k"][i]) if limitrofes else o, pintar(c["nombres"][i], c["tipo"][i])] + [celda_puesto(r, q, i, fuera) for q in range(len(MODELOS))]
                     + [pesa(i), s20.num(float(r["promedio"][i]), 1), f"{int(r['segundo'][i])}.º", como[str(r["como"][i])], int(r["listas"][i]), int(vueltas[i])])
    return s20.tabla_md(["Entra con k =" if limitrofes else "Orden", "Candidata"] + [NOMBRE_MODELO[m] for m in MODELOS]
                        + ["Importancia en cada uno (%)", "Promedio", "Segundo voto", "Cómo entró", f"Listas (de {len(MODELOS) * len(par['ks'])})", f"Vueltas en que sería estable (de {par['pliegues']})"], filas)


def seccion_hipotesis(res: dict, cand: dict, par: dict, s20) -> str:
    filas = []
    for n, texto in HIPOTESIS.items():
        fila = [f"`{n}`", texto]
        for v in par["variables"]:
            r, c = res[(v, "CON")], cand[(v, "CON")]
            i = c["lugar"][n]
            celda = "No entra" if not np.isfinite(r["k"][i]) else "Estable" if r["k"][i] == par["ks"][0] else f"Desde k = {int(r['k'][i])}"
            grupo = next((g for g in c["grupos"] if i in g), [])
            otras = [c["nombres"][j] for j in grupo if j != i and r["k"][j] == par["ks"][0]]
            if celda != "Estable" and otras:
                celda += f"; {'estables, sus casi iguales' if len(otras) > 1 else 'estable, su casi igual'} {con_y([pintar(x) for x in otras])}"
            fila.append(celda)
        filas.append(fila)
    return s20.tabla_md(["Variable", "En la hipótesis"] + [f"`{v}`" for v in par["variables"]], filas)


def frases_seguidas(res: dict, cand: dict, par: dict) -> list[str]:
    """Si el resguardo actuó en la diálisis o en el parto, los grupos que llegan al umbral de D77 por poco (H46), y si cambió algo."""
    lineas = []
    for titulo, codigos in GRUPOS_SEGUIDOS.items():
        partes, hay, actuo = [], [], False
        for v in par["variables"]:
            r, c = res[(v, "CON")], cand[(v, "CON")]
            j = next((j for j, g in enumerate(c["grupos"]) if {c["nombres"][i] for i in g} <= codigos), None)
            if j is None:
                continue
            hay.append(f"`{v}`")
            puso = con_y([f"a {c['nombres'][a['quien']]} en la lista {DE_MODELO[a['modelo']]} (k = {con_y([str(k) for k in a['ks']])})"
                          for a in donde_actuo(r, c, par["ks"]) if a["grupo"] == j])
            cambia = con_y([f"{c['nombres'][i]} entra con k = {int(r['k'][i])}" + (f" en vez de {int(r['k_sola'][i])}" if np.isfinite(r["k_sola"][i]) else ", y sola no entraría")
                            + (", por votos repartidos" if r["como"][i] == REPARTIDOS else "") for i in c["grupos"][j] if r["k"][i] < r["k_sola"][i]])
            actuo |= bool(puso)
            if puso:
                partes.append(f"En `{v}`, puso {puso}" + (f". Con eso, {cambia}." if cambia else ", sin cambiar qué candidatas quedan elegidas."))
            elif cambia:
                partes.append(f"En `{v}`, {cambia}.")
        dice = "actuó." if actuo else "no actuó, pero sí la regla de los votos repartidos." if partes else "no actuó."
        lineas.append(f"- En {titulo}" + (f" (grupo en {con_y(hay)}), el resguardo {' '.join([dice] + partes)}" if hay else ", las candidatas no forman ningún grupo."))
    return lineas


def escribir_reporte(par, version, git, info23, verif, fallo, duracion, s20, z: dict | None = None) -> None:
    """z: todo lo calculado (candidatas, importancias, votación, subconjuntos y acuerdos), o nada si se detuvo antes."""
    num, tabla = s20.num, s20.tabla_md
    ks, variables = par["ks"], par["variables"]
    lin = ["# La votación de los tres modelos (script 24)", "",
           f"Generado el {datetime.now():%Y-%m-%d %H:%M} con el commit `{git[0]}` (cambios sin confirmar en los scripts o las reglas: {git[1]}), en "
           f"{num(duracion, 0)} segundos. Tablas para los modelos: versión {version['version']}. Importancias del script 23: {info23}.", "",
           f"Cada modelo vota por sus k primeras candidatas, con k = {', '.join(map(str, ks))}. Una candidata queda elegida con k si junta {par['votos_minimos']} "
           f"votos, así que decide su segundo mejor puesto. El subconjunto estable es el de k = {ks[0]}; las que entran con un k mayor son limítrofes (D78). "
           "Con qué puesto cuenta una candidata casi igual a otras, qué pasa si los votos de un grupo se reparten y cómo se ordenan está en D77 y D86.", ""]
    if fallo:
        lin += [f"**Se detuvo:** {fallo}", ""]
    lin += ["## 1. Verificaciones", ""] + [f"- {'✓' if ok else '✗ FALLÓ'} {TEXTOS[k]}" for k, ok in verif.items()] + [""]
    if z is None:
        return s20.escribir_texto(REPORTE, "\n".join(lin))
    cand, res, subs, frecuencia, compite, acuerdos = (z[n] for n in ("cand", "res", "subs", "frecuencia", "compite", "acuerdos"))
    explica = ("La columna de cada modelo trae el puesto de la candidata; una raya, si su importancia ahí no es mayor que 0. La importancia es cuánto cae la AUPRC al "
               f"desordenarla, en XGBoost, el Random Forest y el LASSO (D76). El promedio es el de los puestos, y cuenta con {ks[-1] + 1} a quien no está entre las {ks[-1]} primeras de un modelo. Las listas son las veces que aparece entre las k primeras, en los tres modelos y "
               f"los {len(ks)} valores de k. El segundo voto es el puesto con que lo junta: el suyo o, si entró por el resguardo o por votos repartidos, el de su grupo. Las "
               f"vueltas son en cuántas de las {par['pliegues']} sería estable si se votara solo con esa vuelta: solo informa.")
    lin += [f"## 2. El subconjunto estable (k = {ks[0]}), con hospital", "", explica, ""]
    for v in variables:
        lista = [cand[(v, "CON")]["lugar"][n] for n in subs[("CON", v, ESTABLE)]]
        lin += [f"**`{v}`**: {len(lista)} candidatas.", "", tabla_elegidas(z, v, lista, par, s20, False), ""]
    lin += ["## 3. Las limítrofes, con hospital", "", f"Entran con un k mayor que {ks[0]}: su lugar depende de cuánto se mire en cada modelo.", ""]
    for v in variables:
        r = res[(v, "CON")]
        lista = sorted((i for i in en_orden(r, range(len(r["k"]))) if np.isfinite(r["k"][i]) and r["k"][i] > ks[0]), key=lambda i: r["k"][i])
        lin += [f"**`{v}`**: {len(lista)} candidatas.", "", tabla_elegidas(z, v, lista, par, s20, True) if lista else "Ninguna.", ""]
    contar = lambda h, v, s: (lambda t: f"{len(t)} ({sum(x == 'CODIGO' for x in t)})")([cand[(v, h)]["tipo"][cand[(v, h)]["lugar"][n]] for n in subs[(h, v, s)]])
    nombres = [f"K{k}" for k in ks] + [NUCLEO, AMPLIADO]
    lin += ["## 4. Cuántas candidatas tiene cada subconjunto", "", "Entre paréntesis, cuántas de ellas son códigos.", "",
            tabla(["Variable", "Hospital"] + [f"k = {k}" for k in ks] + ["Núcleo", "Ampliado"],
                  [[f"`{v}`", h] + [contar(h, v, s) for s in nombres] for h in VERSIONES for v in variables]), ""]
    # las cuatro definiciones
    tipo = {n: t for c in cand.values() for n, t in zip(c["nombres"], c["tipo"])}
    medio = lambda h, n: float(np.mean([res[(v, h)]["promedio"][cand[(v, h)]["lugar"][n]] for v in variables if n in cand[(v, h)]["lugar"]]))
    estables_en = lambda h, minimo: sorted((n for n, x in frecuencia[h].items() if x >= minimo), key=lambda n: (-frecuencia[h][n], -frecuencia[h][n] / compite[h][n], medio(h, n), n))
    alguna = estables_en("CON", 1)
    filas = []
    for n in alguna:
        celdas = []
        for v in variables:
            c = cand[(v, "CON")]
            celdas.append("No compite" if n not in c["lugar"] else num(float(res[(v, "CON")]["promedio"][c["lugar"][n]]), 1) if n in subs[("CON", v, ESTABLE)] else "—")
        filas.append([pintar(n, tipo[n])] + celdas + [f"{frecuencia['CON'][n]} de {compite['CON'][n]}"])
    lin += ["## 5. Las cuatro definiciones", "", "Las candidatas estables en al menos una definición, con su promedio de puestos en cada una; una raya, si ahí no es estable. La "
            "última columna dice en cuántas es estable, de aquellas en que compite: un código compite solo si está en la lista A de esa definición (D80).", "",
            tabla(["Candidata"] + [f"`{v}`" for v in variables] + ["Estable en"], filas), ""]
    for h, frase in (("CON", "Con hospital"), ("SIN", "Sin hospital")):
        ampliado = estables_en(h, par["definiciones_ampliado"])
        nucleo = [n for n in ampliado if frecuencia[h][n] == len(variables)]
        mas = [pintar(n, tipo[n]) for n in ampliado if n not in nucleo]
        lin += [f"- {frase}. Núcleo común, {len(nucleo)}: {con_y([pintar(n, tipo[n]) for n in nucleo]) if nucleo else 'ninguna'}. Ampliado, {len(ampliado)}: "
                + (f"además, {con_y(mas)}." if mas else "las mismas.")]
        falta = [f"{pintar(n, tipo[n])} en `{v}`" for n in ampliado for v in variables if n not in cand[(v, h)]["lugar"]]
        if falta:
            lin += [f"  - El ampliado va sin {con_y(falta)}, porque ahí {'no compiten' if len(falta) > 1 else 'no compite'}."]
    de = lambda que, **x: [a for a in acuerdos if a["comparacion"] == que and all(a[k] == y for k, y in x.items())]
    par_def = [(a["a"], a["b"], a, next(b for b in de("DEFINICIONES", hospital="SIN") if (b["a"], b["b"]) == (a["a"], a["b"]))) for a in de("DEFINICIONES", hospital="CON")]
    lin += ["", "El índice de Jaccard de cada par: las estables en las dos, divididas por las que lo son en alguna.", "",
            tabla(["Par", "Con hospital", "Sin hospital"], [[f"`{a}` y `{b}`"] + [f"{num(x['jaccard'], 2)} ({x['comunes']} de {x['en_alguna']})" for x in (x1, x2)]
                                                           for a, b, x1, x2 in par_def]), ""]
    lin += ["## 6. Las cinco variables de la hipótesis, con hospital", "", "El subconjunto al que alude la hipótesis es el núcleo común. Aquí se ve qué pasó con las cinco que "
            "nombra la propuesta.", "", seccion_hipotesis(res, cand, par, s20), ""]
    lin += ["## 7. Con y sin hospital", "", "Los modelos sin hospital votan igual. `HOSPITAL` no se cuenta en la comparación, porque sin él no puede estar. Solo informa.", ""]
    for v in variables:
        filas = []
        for k in ks:
            con, sin = subs[("CON", v, f"K{k}")], subs[("SIN", v, f"K{k}")]
            a = de("CON Y SIN HOSPITAL", variable=v, k=k)[0]
            filas.append([k, "Sí" if par["col_hospital"] in con else "No", enumerar([n for n in con if n not in sin and n != par["col_hospital"]], cand[(v, "CON")]),
                          enumerar([n for n in sin if n not in con], cand[(v, "SIN")]), f"{a['comunes']} de {a['en_alguna']} ({num(a['jaccard'], 2)})"])
        lin += [f"**`{v}`**", "", tabla(["k", "`HOSPITAL` elegida", "Salen al quitar el hospital", "Entran al quitar el hospital", "Comunes (Jaccard)"], filas), ""]
    lin += ["## 8. El acuerdo entre los tres modelos, con hospital", "", "Cuántas candidatas comparten entre sus k primeras, y el índice de Jaccard. La propuesta lo pide como "
            "criterio de estabilidad.", ""]
    filas = []
    for v in variables:
        for k in ks:
            tres = de("LOS TRES MODELOS", hospital="CON", variable=v, k=k)[0]
            pares = de("MODELOS", hospital="CON", variable=v, k=k)
            filas.append([f"`{v}`", k, f"{tres['comunes']} de {tres['en_alguna']}"] + [f"{a['comunes']} ({num(a['jaccard'], 2)})" for a in pares])
    lin += [tabla(["Variable", "k", "En los tres"] + [f"{NOMBRE_MODELO[a]} y {NOMBRE_MODELO[b]}" for a, b in combinations(MODELOS, 2)], filas), ""]
    lin += ["## 9. Dónde actuaron el resguardo y los votos repartidos (D77 y D86)", ""] + frases_seguidas(res, cand, par) + [""]
    filas = []
    for h in VERSIONES:
        for v in variables:
            r, c = res[(v, h)], cand[(v, h)]
            for a in donde_actuo(r, c, ks):
                i = a["quien"]
                cambia = r["k"][i] < r["k_sola"][i]
                filas.append([f"`{v}`", h, NOMBRE_MODELO[a["modelo"]], " + ".join(pintar(c["nombres"][j], c["tipo"][j]) for j in c["grupos"][a["grupo"]]), f"{int(a['puesto_grupo'])}.º",
                              pintar(c["nombres"][i], c["tipo"][i]) + (f" ({int(a['puesto_propio'])}.º)" if np.isfinite(a["puesto_propio"]) else " (sin puesto)"),
                              ", ".join(map(str, a["ks"])), f"Sí: entra con k = {int(r['k'][i])}" + (f" en vez de {int(r['k_sola'][i])}" if np.isfinite(r["k_sola"][i]) else "; sola no entraría")
                              if cambia else "No"])
    lin += ["El resguardo puso a un miembro en la lista de un modelo en estos casos. La última columna dice si eso cambió con qué k queda elegida.", "",
            tabla(["Variable", "Hospital", "Modelo", "Grupo", "Puesto del grupo", "Entra (su puesto, sola)", "Con k =", "¿Cambia el subconjunto?"], filas) if filas else "Ninguno.", ""]
    filas = []
    for h in VERSIONES:
        for v in variables:
            r, c = res[(v, h)], cand[(v, h)]
            for i in np.flatnonzero(r["como"] == REPARTIDOS):
                grupo = next(g for g in c["grupos"] if i in g)
                filas.append([f"`{v}`", h, pintar(c["nombres"][i], c["tipo"][i]), int(r["k"][i]), " + ".join(pintar(c["nombres"][j], c["tipo"][j]) for j in grupo)])
    lin += ["Entraron por votos repartidos: su grupo juntó dos votos y ningún miembro los juntó solo.", "",
            tabla(["Variable", "Hospital", "Entra", "Con k =", "Grupo"], filas) if filas else "Ninguna.", ""]
    vacios = [f"{n} de `{v}`" for v in variables for n in nombres if not subs[("CON", v, n)]]
    lin += ["## 10. Lo que sigue", "", "El paso 4 (D79): el script 21 con `--etapa subconjuntos` entrena los tres modelos solo con las candidatas de cada subconjunto con hospital, y el 22 "
            "los compara con el modelo completo." + (f" Sin candidatas, y por eso no se entrenan: {', '.join(vacios)}." if vacios else ""), ""]
    s20.escribir_texto(REPORTE, "\n".join(lin))


# ------------------------------------------------------------------ principal
def main() -> None:
    inicio = time.time()
    s23 = cargar_modulo("script_23", SCRIPT_23)
    s21 = s23.cargar_modulo("script_21", s23.SCRIPT_21)
    s20, s17, s18 = s21.cargar_scripts()
    par = cargar_parametros(s23, s21, s20, s17, s18)
    version = s17.leer_csv(s17.REGISTRO_TABLAS)[-1]  # no lee los casos: basta que las importancias sean de la última versión
    git = s20.estado_git()
    elegidas, _ = s21.comprobar_elegidas(s20, s17, par, version)
    huellas = {"23": s17.sha256(SCRIPT_23), "21": s17.sha256(s23.SCRIPT_21), "20": s17.sha256(s21.SCRIPT_20), "18": s17.sha256(s20.SCRIPT_18),
               "17": s17.sha256(s20.SCRIPT_17), "candidatas": s17.sha256(par["carpeta_insumos"] / "candidatas.parquet")}
    guardadas, ajenas = s23.leer_guardadas(par, elegidas, version, git, huellas, s20)
    esperadas = len(par["variables"]) * len(MODELOS) * len(VERSIONES)
    verif = {"elegidas": True, "tablas": len(guardadas) == esperadas and not ajenas}

    def salir(fallo: str, info: str = "—", z: dict | None = None) -> SystemExit:
        escribir_reporte(par, version, git, info, verif, fallo, time.time() - inicio, s20, z)
        return SystemExit(f"{fallo} No se guardó ninguna tabla. Revise {REPORTE}.")

    if not verif["tablas"]:
        raise salir(f"Hay {len(guardadas)} de las {esperadas} tablas del script 23" + (f"; estas no corresponden a lo que se pide ahora: {', '.join(ajenas)}" if ajenas else "") + ".")
    metas = [m for _, m in guardadas.values()]
    verif["hechas_bien"] = all(m["script_23"] == huellas["23"] and all(json.loads(m["verificaciones"]).values()) for m in metas)
    info23 = (f"commit `{', '.join(sorted({m['commit'] for m in metas}))}`, del {min(m['fecha'] for m in metas)} al {max(m['fecha'] for m in metas)}")
    cand = cargar_candidatas(par)
    verif["completas"] = all(tabla_completa(t, cand[(v, h)], par) for (v, m, h), (t, _) in guardadas.items())
    if not all(verif.values()):
        raise salir("Las tablas del script 23 no están bien.", info23)
    entradas = {(v, h, m): leer_importancias(t, cand[(v, h)]) for (v, m, h), (t, _) in guardadas.items()}
    res, vueltas = {}, {}
    for v in par["variables"]:
        for h in VERSIONES:
            e, grupos = [entradas[(v, h, m)] for m in MODELOS], cand[(v, h)]["grupos"]
            res[(v, h)] = votar([x["candidatas"] for x in e], [x["grupos"] for x in e], grupos, par["ks"], par["votos_minimos"])
            vueltas[(v, h)] = sum((votar([x["por_vuelta"][p][0] for x in e], [x["por_vuelta"][p][1] for x in e], grupos, par["ks"], par["votos_minimos"])["k"]
                                   == par["ks"][0]).astype(int) for p in range(par["pliegues"]))
    verif["igual_al_csv"] = igual_al_csv(s17, entradas, res, cand)
    verif.update(verificar_votacion(res, cand, entradas, par))
    subs, frecuencia, compite = armar_subconjuntos(res, cand, par)
    acuerdos = medir_acuerdos(res, subs, par)
    tabla = pd.DataFrame([{"VARIABLE": v, "SUBCONJUNTO": n, "ORDEN": o, "CANDIDATA": x} for (h, v, n), lista in subs.items() if h == "CON" for o, x in enumerate(lista, 1)])
    verif.update(verificar_subconjuntos(subs, cand, tabla, par))
    z = {"cand": cand, "entradas": entradas, "res": res, "vueltas": vueltas, "subs": subs, "frecuencia": frecuencia, "compite": compite, "acuerdos": acuerdos}
    if not all(verif.values()):
        raise salir("Falló una verificación de la votación.", info23, z)
    meta = {"semilla": str(par["semilla"]), "version_tablas": version["version"], "k_votacion": "|".join(map(str, par["ks"])), "votos_minimos": str(par["votos_minimos"]),
            "definiciones_ampliado": str(par["definiciones_ampliado"]), "huella_candidatas": huellas["candidatas"], "commit": git[0], "cambios_sin_confirmar": git[1],
            "fecha": f"{datetime.now():%Y-%m-%d %H:%M}", "script_24": s17.sha256(Path(__file__)), "script_23": huellas["23"]}
    guardar_todo(s20, s23, par, *filas_de_votacion(res, cand, entradas, vueltas, frecuencia, compite, par), *filas_de_subconjuntos(subs, res, cand, par), acuerdos, tabla, meta)
    escribir_reporte(par, version, git, info23, verif, None, time.time() - inicio, s20, z)
    for v in par["variables"]:
        print(f"{v}: {len(subs[('CON', v, ESTABLE)])} estables con hospital y {len(subs[('SIN', v, ESTABLE)])} sin él; de k = {par['ks'][0]} a {par['ks'][-1]}: "
              + ", ".join(str(len(subs[("CON", v, f"K{k}")])) for k in par["ks"]), flush=True)
    print(f"Núcleo común: {len(subs[('CON', par['variables'][0], NUCLEO)])}. Listo en {time.time() - inicio:.0f} segundos. Reporte: {REPORTE}", flush=True)


if __name__ == "__main__":
    main()
