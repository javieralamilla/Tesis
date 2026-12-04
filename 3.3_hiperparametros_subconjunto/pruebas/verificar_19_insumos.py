"""Prueba independiente de los insumos de la actividad 3.3 (script 19).

Revisa por otro camino lo que dejó el script 19: las listas de referencia, las candidatas con sus grupos y los pares
parecidos. Lo que se puede rehacer sin el script se rehace aquí con pandas, pyarrow y scipy, sin sus funciones; la
penúltima comprobación usa el script, con las respuestas desordenadas.

  1. Versión y parámetros. Las tablas para los modelos son la versión registrada, y los parámetros del script 19 en
     reglas/parametros.csv coinciden con una segunda transcripción escrita en este programa.
  2. Tamaños y universo. Cada lista de referencia tiene, en cada variable y vuelta, tantos códigos como la lista A de esa
     vuelta, todos de la lista sin filtro de todo el desarrollo.
  3. Las más frecuentes. Los casos de cada código se cuentan otra vez con pandas (casos distintos con dato en la
     variable), y la lista se arma de nuevo ordenando con pandas.
  4. Las al azar. Se sortean otra vez con su semilla, sobre el universo ordenado con pandas.
  5. Candidatas. Las 30 variables (29 sin hospital) y los códigos de la lista elegida de todo el desarrollo, con su
     clase, sus columnas, sus casos y las vueltas cuya lista trae cada código, recalculados con pandas.
  6. Parecidos y grupos. Se calculan otra vez (Spearman con pandas, V de Cramér con scipy, phi con la tabla de dos por
     dos y matrices llenas, y los que se informan aparte), y los grupos, con las componentes conexas de scipy.
  7. Sin mirar el reingreso. El script calcula todo otra vez con las respuestas desordenadas entre los casos con dato de
     cada variable: tiene que dejar exactamente lo mismo, y eso tiene que ser lo que guardó.

Solo lee; con las rutas por defecto deja reportes/pruebas_insumos.md. Si una parte se corta por un error, sus
comprobaciones quedan como no cumplidas y el error se informa.

Uso (desde la carpeta Codigo; en el servidor, con el Python del entorno de D65), después del script 19:
    python 3.3_hiperparametros_subconjunto/pruebas/verificar_19_insumos.py

Termina con código 0 si todas las comprobaciones se cumplen y con 1 si alguna falla.
"""

import csv
import hashlib
import importlib.util
import sys
import time
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.stats.contingency import association

ACTIVIDAD = Path(__file__).resolve().parents[1]  # carpeta de la actividad
RAIZ = ACTIVIDAD.parent                          # carpeta Codigo
DATOS = RAIZ / "data" / "processed"
CASOS = DATOS / "modelos_casos.parquet"
CODIGOS = DATOS / "modelos_codigos.parquet"
LISTAS = DATOS / "listas_codigos.parquet"
REGISTRO_TABLAS = RAIZ / "docs" / "version_tablas_modelos.csv"
PARAMETROS = ACTIVIDAD / "reglas" / "parametros.csv"
SCRIPT_19 = ACTIVIDAD / "scripts" / "19_insumos.py"
CSV_PARES = ACTIVIDAD / "reportes" / "19_pares.csv"
SALIDA = ACTIVIDAD / "reportes" / "pruebas_insumos.md"

# Segunda transcripción de D57, D60, D75, D77 y D80 (no se lee de los archivos del script)
VARIABLES = ["REING_7D", "REING_7D_CDM", "REING_30D", "REING_30D_CDM"]
PLIEGUES = [1, 2, 3, 4, 5]
SEMILLA = 2026
LISTAS_REFERENCIA = ["FRECUENTES", "AZAR_1", "AZAR_2", "AZAR_3", "AZAR_4", "AZAR_5"]
NUMERICAS = ["ESTADIA", "PESO_GRD", "HOSP_PREVIAS", "HOSP_PREVIAS_NO_PLANIF", "CMA_PREVIAS", "SESIONES_PREVIAS", "EDAD",
             "INDICE_COMORBILIDAD", "DIAS_ULTIMA_HOSP", "N_DIAGNOSTICOS", "N_PROCEDIMIENTOS", "SEVERIDAD",
             "RIESGO_MORTALIDAD", "UCI_UTI", "TRASLADO", "VENTANA_CORTADA"]  # 13 numéricas y 3 sí/no
SI_NO = ["UCI_UTI", "TRASLADO", "VENTANA_CORTADA"]
CATEGORIAS = ["SEXO", "PREVISION_GRUPO", "REGION", "TIPO_INGRESO", "CDM", "TIPO_ALTA", "ESPECIALIDAD_INTERVENCION",
              "ESPECIALIDAD", "TIPO_PROCEDENCIA", "SERVICIO_INGRESO", "SERVICIO_ALTA", "PUEBLO_ORIGINARIO",
              "NACIONALIDAD_EXTRANJERA", "HOSPITAL"]
HOSPITAL = "HOSPITAL"
UMBRAL = 0.7
CLAVE = ["BLOQUE", "NIVEL", "CODIGO"]
VALORES = {"lista_comparada": "A", "lista_elegida": "A", "lista_universo": "SIN_FILTRO", "listas_azar": "5",
           "umbral_casi_iguales": "0,7", "carpeta_insumos": "data/processed/insumos_3.3"}
FORMAN_GRUPO = {"NUMERICAS", "CATEGORIAS", "CODIGOS"}
TOLERANCIA = 1e-4  # los valores del CSV de pares van con cuatro decimales
TEXTOS = {
    "tamanos": "Cada lista de referencia tiene, en cada variable y vuelta, tantos códigos como la lista A de esa vuelta, sin repetir",
    "universo": "Todos los códigos de las listas de referencia son de la lista sin filtro de todo el desarrollo",
    "frecuentes": "Las más frecuentes coinciden con las armadas otra vez: casos distintos con dato en la variable, contados con pandas, y orden por casos y luego alfabético",
    "azar": "Las listas al azar coinciden con las sorteadas otra vez con las semillas [2026, 1] a [2026, 5]",
    "candidatas": "Las candidatas son las 30 variables (29 sin hospital) y los códigos de la lista A de todo el desarrollo, con su clase, sus columnas, sus casos y las vueltas cuya lista los trae",
    "pares": "Los pares que forman grupo (Spearman, V de Cramér y phi de 0,7 o más) son los calculados otra vez, con los mismos valores",
    "aparte": "Los parecidos entre familias que se informan aparte son los calculados otra vez, con los mismos valores",
    "grupos": "Los grupos son las componentes conexas de esos pares, con y sin hospital, numerados desde 1 en el orden de su primera candidata",
}
resultados, errores = [], []


def comprobar(nombre: str, cumple, detalle: str = "") -> None:
    resultados.append((f"{nombre} {detalle}".rstrip(), bool(cumple)))
    print(f"[{'OK' if cumple else 'FALLA'}] {nombre} {detalle}".rstrip(), flush=True)


def leer_csv(ruta: Path) -> list[dict]:
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def sha256(ruta: Path) -> str:
    resumen = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            resumen.update(bloque)
    return resumen.hexdigest()


def fmt(n) -> str:
    return f"{int(n):,}".replace(",", ".")


def normalizar(tabla: pd.DataFrame) -> list[list]:
    """Las celdas de una tabla como valores de Python, con los vacíos como None, para comparar sin mirar los tipos."""
    return [[None if pd.isna(x) else (x.item() if hasattr(x, "item") else x) for x in fila]
            for fila in tabla.astype(object).itertuples(index=False)]


def phi_dos_por_dos(n11: np.ndarray, n1_: np.ndarray, n_1: np.ndarray, n: int) -> np.ndarray:
    """phi con la tabla de dos por dos: (n11·n00 − n10·n01) / raíz(n1·n0·n·1·n·0)."""
    n10 = n1_[:, None] - n11
    n01 = n_1[None, :] - n11
    n00 = n - n11 - n10 - n01
    with np.errstate(invalid="ignore", divide="ignore"):
        return (n11 * n00 - n10 * n01) / np.sqrt(np.outer(n1_ * (n - n1_), n_1 * (n - n_1)))


def productos(A: np.ndarray, B: np.ndarray, ancho: int = 64) -> np.ndarray:
    """A'B por bloques de columnas, para no llenar la memoria."""
    salida = np.zeros((A.shape[1], B.shape[1]))
    for i in range(0, A.shape[1], ancho):
        Ai = A[:, i:i + ancho].astype(np.float64)
        for j in range(0, B.shape[1], ancho):
            salida[i:i + ancho, j:j + ancho] = Ai.T @ B[:, j:j + ancho].astype(np.float64)
    return salida


# ------------------------------------------------------------------ 2 a 6, sin el script
def revisar_variable(v, casos, listas, codigos, L, C, P, ok, detalle) -> None:
    con = casos[casos[v].notna()].reset_index(drop=True)
    n = len(con)
    lv = listas[listas["VARIABLE"] == v]
    a_k = {k: lv[(lv["LISTA"] == "A") & (lv["PLIEGUE"] == k)][CLAVE] for k in [0] + PLIEGUES}
    universo = lv[(lv["LISTA"] == "SIN_FILTRO") & (lv["PLIEGUE"] == 0)][CLAVE]
    # 2. tamaños y universo
    refs = L[L["VARIABLE"] == v]
    ok["tamanos"] &= set(refs["LISTA"]) == set(LISTAS_REFERENCIA) and set(refs["PLIEGUE"]) == set(PLIEGUES)
    for (lista, k), g in refs.groupby(["LISTA", "PLIEGUE"]):
        ok["tamanos"] &= len(g) == len(a_k[k]) and not g.duplicated(CLAVE).any()
        ok["universo"] &= len(g.merge(universo, on=CLAVE)) == len(g)
    # 3. las más frecuentes: casos distintos con dato en la variable
    cod_v = codigos[codigos["ID_EGRESO"].isin(con["ID_EGRESO"])]
    cuenta = cod_v.groupby(CLAVE)["ID_EGRESO"].nunique().rename("CASOS").reset_index()
    u = universo.merge(cuenta, on=CLAVE, how="left").fillna({"CASOS": 0})
    u["CASOS"] = u["CASOS"].astype(np.int64)
    orden_frec = u.sort_values(["CASOS"] + CLAVE, ascending=[False, True, True, True]).reset_index(drop=True)
    orden_texto = u.sort_values(CLAVE).reset_index(drop=True)
    for k in PLIEGUES:
        g = refs[(refs["LISTA"] == "FRECUENTES") & (refs["PLIEGUE"] == k)].sort_values("ORDEN")
        esperada = orden_frec.head(len(a_k[k]))
        igual = (g[CLAVE + ["CASOS"]].to_numpy().tolist() == esperada[CLAVE + ["CASOS"]].to_numpy().tolist()
                 and g["ORDEN"].tolist() == list(range(1, len(g) + 1)))
        ok["frecuentes"] &= igual
        if not igual:
            detalle["frecuentes"].append(f"{v} vuelta {k}")
        # 4. las al azar: un sorteo por lista, y en la vuelta k sus primeros |A_k| códigos
        for r in range(1, 6):
            g = refs[(refs["LISTA"] == f"AZAR_{r}") & (refs["PLIEGUE"] == k)].sort_values("ORDEN")
            perm = np.random.default_rng([SEMILLA, r]).permutation(len(orden_texto))
            esperada = orden_texto.iloc[perm[:len(a_k[k])]]
            ok["azar"] &= (g[CLAVE + ["CASOS"]].to_numpy().tolist() == esperada[CLAVE + ["CASOS"]].to_numpy().tolist()
                           and g["ORDEN"].tolist() == list(range(1, len(g) + 1)))
    # 5. candidatas
    a0 = a_k[0].merge(cuenta, on=CLAVE, how="left").fillna({"CASOS": 0})
    a0["CASOS"] = a0["CASOS"].astype(np.int64)
    for k in PLIEGUES:
        marca = a0.merge(a_k[k].assign(EN=1), on=CLAVE, how="left")["EN"]
        a0[f"EN_PLIEGUE_{k}"] = marca.notna().to_numpy()
    for h in ("CON", "SIN"):
        cv = C[(C["VARIABLE"] == v) & (C["HOSPITAL"] == h)].sort_values("ORDEN")
        variables = [x for x in NUMERICAS + CATEGORIAS if h == "CON" or x != HOSPITAL]
        vv = cv[cv["TIPO"] == "VARIABLE"].set_index("CANDIDATA")
        ok["candidatas"] &= (set(vv.index) == set(variables) and len(cv) == len(variables) + len(a0)
                             and cv["ORDEN"].tolist() == list(range(1, len(cv) + 1))
                             and not cv["CANDIDATA"].duplicated().any())
        for x in variables:
            if x not in vv.index:
                continue
            clase = "SI_NO" if x in SI_NO else "NUMERICA" if x in NUMERICAS else "CATEGORIA"
            columnas = casos[x].astype(str).nunique() if clase == "CATEGORIA" else 1
            ok["candidatas"] &= vv.loc[x, "CLASE"] == clase and vv.loc[x, "COLUMNAS"] == columnas
        cc = cv[cv["TIPO"] == "CODIGO"].merge(a0, on=CLAVE, how="outer", suffixes=("", "_ESPERADO"), indicator=True)
        if not (cc["_merge"] == "both").all():
            ok["candidatas"] = False
            continue
        ok["candidatas"] &= bool((cc["CASOS"].astype(np.int64) == cc["CASOS_ESPERADO"]).all()
                                 and (cc["CANDIDATA"] == cc["CODIGO"]).all() and (cc["CLASE"] == cc["BLOQUE"]).all()
                                 and (cc["COLUMNAS"] == 1).all())
        for k in PLIEGUES:
            ok["candidatas"] &= bool((cc[f"EN_PLIEGUE_{k}"].astype(bool) == cc[f"EN_PLIEGUE_{k}_ESPERADO"]).all())
        vueltas = cc[[f"EN_PLIEGUE_{k}_ESPERADO" for k in PLIEGUES]].sum(axis=1)
        ok["candidatas"] &= bool((cc["VUELTAS"] == vueltas).all())
    # 6. parecidos, con todos los casos con dato en la variable
    esperados = []  # (familia, a, b, valor)
    S = con[NUMERICAS].corr(method="spearman")  # pandas: con los casos que tienen los dos datos
    for i, a in enumerate(NUMERICAS):
        for b in NUMERICAS[i + 1:]:
            esperados.append(("NUMERICAS", a, b, S.loc[a, b]))
    for i, a in enumerate(CATEGORIAS):
        for b in CATEGORIAS[i + 1:]:
            t = pd.crosstab(con[a].astype(str), con[b].astype(str)).to_numpy()
            esperados.append(("CATEGORIAS", a, b, association(t, method="cramer", correction=False)
                              if min(t.shape) > 1 else np.nan))
    rangos = con[NUMERICAS].rank(method="average")
    rangos = rangos.fillna((rangos.count() + 1) / 2)  # un dato faltante, al rango promedio de su columna
    for a in NUMERICAS:
        r = rangos[a]
        total = ((r - r.mean()) ** 2).sum()
        for b in CATEGORIAS:
            por_valor = r.groupby(con[b].astype(str))
            entre = (por_valor.count() * (por_valor.mean() - r.mean()) ** 2).sum()
            esperados.append(("NUMERICA_Y_CATEGORIA", a, b, np.sqrt(entre / total) if total > 0 else np.nan))
    nombres = a0["CODIGO"].tolist()
    ids = pd.Index(con["ID_EGRESO"])
    pares_cod = cod_v.merge(a0[CLAVE].reset_index().rename(columns={"index": "J"}), on=CLAVE)
    X = np.zeros((n, len(nombres)), dtype=np.uint8)
    X[ids.get_indexer(pares_cod["ID_EGRESO"]), pares_cod["J"].to_numpy()] = 1
    n1 = X.sum(axis=0).astype(np.float64)
    F = phi_dos_por_dos(productos(X, X), n1, n1, n)
    for i in range(len(nombres)):
        for j in range(i + 1, len(nombres)):
            esperados.append(("CODIGOS", nombres[i], nombres[j], F[i, j]))
    for b in CATEGORIAS:
        valores = np.sort(casos[b].astype(str).unique())
        G = np.zeros((n, len(valores)), dtype=np.uint8)
        G[np.arange(n), pd.Categorical(con[b].astype(str), categories=valores).codes] = 1
        Q = phi_dos_por_dos(productos(X, G), n1, G.sum(axis=0).astype(np.float64), n)
        for i, a in enumerate(nombres):
            for j, valor in enumerate(valores):
                esperados.append(("CODIGO_Y_VALOR", a, f"{b} = {valor}", Q[i, j]))
    Rm = rangos.to_numpy()
    with np.errstate(invalid="ignore", divide="ignore"):
        cov = productos(X, Rm) / n - np.outer(n1 / n, Rm.mean(axis=0))
        K = cov / np.sqrt(np.outer(n1 / n * (1 - n1 / n), Rm.var(axis=0)))
    for i, a in enumerate(nombres):
        for j, b in enumerate(NUMERICAS):
            esperados.append(("CODIGO_Y_NUMERICA", a, b, K[i, j]))
    E = pd.DataFrame(esperados, columns=["FAMILIA", "A", "B", "VALOR"])
    E = E[E["VALOR"].abs() >= UMBRAL]
    pv = P[P["VARIABLE"] == v]
    esperado = {(f, frozenset((a, b))): x for f, a, b, x in zip(E["FAMILIA"], E["A"], E["B"], E["VALOR"])}
    guardado = {(f, frozenset((a, b))): x for f, a, b, x in zip(pv["FAMILIA"], pv["CANDIDATA_1"], pv["CANDIDATA_2"], pv["VALOR"])}
    en_grupo = {k for k in esperado if k[0] in FORMAN_GRUPO}
    aparte = set(esperado) - en_grupo
    ok["pares"] &= ({k for k in guardado if k[0] in FORMAN_GRUPO} == en_grupo and len(guardado) == len(pv)
                    and all(abs(guardado[k] - esperado[k]) <= TOLERANCIA for k in en_grupo))
    ok["aparte"] &= ({k for k in guardado if k[0] not in FORMAN_GRUPO} == aparte
                     and all(abs(guardado[k] - esperado[k]) <= TOLERANCIA for k in aparte)
                     and bool((pv["FORMA_GRUPO"] == np.where(pv["FAMILIA"].isin(FORMAN_GRUPO), "SI", "NO")).all()))
    # 6. grupos: componentes conexas de los pares que forman grupo
    for h in ("CON", "SIN"):
        cv = C[(C["VARIABLE"] == v) & (C["HOSPITAL"] == h)].sort_values("ORDEN")
        nombres_h = cv["CANDIDATA"].tolist()
        posicion = {x: i for i, x in enumerate(nombres_h)}
        aristas = [tuple(k[1]) for k in en_grupo if k[1] <= set(nombres_h)]
        grafo = coo_matrix((np.ones(len(aristas)), ([posicion[a] for a, _ in aristas], [posicion[b] for _, b in aristas])),
                           shape=(len(nombres_h), len(nombres_h)))
        _, etiqueta = connected_components(grafo, directed=False)
        tam = np.bincount(etiqueta)
        esperados_g = {frozenset(x for x, e in zip(nombres_h, etiqueta) if e == g) for g in np.flatnonzero(tam > 1)}
        con_grupo = cv[cv["GRUPO"].notna()]
        guardados_g = {frozenset(g["CANDIDATA"]) for _, g in con_grupo.groupby("GRUPO")}
        primeras = con_grupo.groupby("GRUPO")["ORDEN"].min().sort_index()
        ok["grupos"] &= (esperados_g == guardados_g and primeras.tolist() == sorted(primeras.tolist())
                         and primeras.index.tolist() == list(range(1, len(primeras) + 1)))
        detalle["grupos"].append(f"{v} {h.lower()} hospital {len(esperados_g)}")


def revisar_tablas(L, C, P) -> None:
    casos = pd.read_parquet(CASOS, columns=["ID_EGRESO"] + NUMERICAS + CATEGORIAS + VARIABLES)
    listas = pd.read_parquet(LISTAS)
    codigos = pq.read_table(CODIGOS, columns=["ID_EGRESO"] + CLAVE).to_pandas()
    for c in CLAVE:
        codigos[c] = codigos[c].astype(str)
    ok = {k: True for k in TEXTOS}
    detalle = {"frecuentes": [], "grupos": []}
    for v in VARIABLES:
        print(f"Revisando {v}...", flush=True)
        try:
            revisar_variable(v, casos, listas, codigos, L, C, P, ok, detalle)
        except Exception as e:  # lo que no se pudo revisar no se da por bueno
            errores.append(f"{v}: {type(e).__name__}: {e}")
            ok = {k: False for k in ok}
    extra = {"frecuentes": f"(distintas: {', '.join(detalle['frecuentes'])})" if detalle["frecuentes"] else "",
             "grupos": f"(grupos: {'; '.join(detalle['grupos'])})"}
    for k, texto in TEXTOS.items():
        comprobar(texto, ok[k], extra.get(k, ""))


# ------------------------------------------------------------------ 7, con el script y las respuestas desordenadas
def revisar_sin_reingreso(L, C, P) -> None:
    iguales = guardadas = False
    cambiadas = 0
    try:
        spec = importlib.util.spec_from_file_location("script_19", SCRIPT_19)
        m19 = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m19)
        s17 = m19.cargar_script_17()
        par = m19.cargar_parametros(s17)
        col = s17.cargar_predictoras(par)
        datos = s17.cargar_datos(par, col)
        print("El script calcula todo otra vez con las respuestas tal cual...", flush=True)
        original = m19.calcular_insumos(datos, par, col)
        desordenados = datos["casos"].copy()
        rng = np.random.default_rng(SEMILLA)
        for v in VARIABLES:
            filas = np.flatnonzero(desordenados[v].notna().to_numpy())
            antes = desordenados[v].to_numpy()[filas]
            despues = rng.permutation(antes)
            desordenados.iloc[filas, desordenados.columns.get_loc(v)] = despues
            cambiadas += int((antes != despues).sum())
        print("...y con las respuestas desordenadas entre los casos con dato de cada variable...", flush=True)
        otra = m19.calcular_insumos({**datos, "casos": desordenados}, par, col)
        iguales = cambiadas > 0 and all(normalizar(original[k]) == normalizar(otra[k])
                                        for k in ("listas", "candidatas", "pares"))
        p0 = original["pares"]
        sin_valor = [c for c in p0.columns if c != "VALOR"]
        guardadas = (normalizar(original["listas"]) == normalizar(L.reset_index(drop=True))
                     and normalizar(original["candidatas"]) == normalizar(C.reset_index(drop=True))
                     and list(p0.columns) == list(P.columns) and len(p0) == len(P)
                     and normalizar(p0[sin_valor]) == normalizar(P[sin_valor])
                     and bool(np.all(np.abs(p0["VALOR"].to_numpy(float) - P["VALOR"].to_numpy(float)) <= TOLERANCIA)))
    except Exception as e:
        errores.append(f"con el script: {type(e).__name__}: {e}")
    comprobar("Con las respuestas desordenadas, el script deja exactamente las mismas listas, candidatas y pares: no mira el reingreso",
              iguales, f"(cambiaron {fmt(cambiadas)} respuestas)")
    comprobar("Lo que el script calcula ahora es lo que guardó (las dos tablas y los pares)", guardadas)


def main() -> None:
    inicio = time.time()
    version = leer_csv(REGISTRO_TABLAS)[-1]
    comprobar("Las tablas para los modelos son la versión registrada",
              sha256(CASOS) == version["sha256_casos"] and sha256(CODIGOS) == version["sha256_codigos"]
              and sha256(LISTAS) == version["sha256_listas_codigos"], f"(versión {version['version']})")
    parametros = {f["parametro"]: f["valor"].strip() for f in leer_csv(PARAMETROS)}
    distintos = {k: parametros.get(k) for k, v in VALORES.items() if parametros.get(k) != v}
    comprobar("Los parámetros del script 19 coinciden con la segunda transcripción", not distintos,
              f"(distintos: {distintos})" if distintos else "")
    carpeta = RAIZ / VALORES["carpeta_insumos"]
    try:
        L = pd.read_parquet(carpeta / "listas_referencia.parquet")
        C = pd.read_parquet(carpeta / "candidatas.parquet")
        P = pd.read_csv(CSV_PARES, sep=";", dtype=str, keep_default_na=False, encoding="utf-8-sig")
        P["VALOR"] = P["VALOR"].str.replace(",", ".").astype(float)
    except Exception as e:
        errores.append(f"al leer lo que dejó el script 19: {type(e).__name__}: {e}")
    else:
        revisar_tablas(L, C, P)
        revisar_sin_reingreso(L, C, P)
    comprobar("La prueba corrió entera, sin errores", not errores, f"({'; '.join(errores)})" if errores else "")

    todo_bien = all(ok for _, ok in resultados)
    print(f"\nRESULTADO: {'todas las comprobaciones se cumplen' if todo_bien else 'HAY FALLAS'} ({time.time() - inicio:.0f} s)")
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text("\n\n".join([
        "# Prueba independiente de los insumos de la 3.3",
        f"Generado por `{ACTIVIDAD.name}/pruebas/verificar_19_insumos.py` el {date.today():%d-%m-%Y}. Revisa por otro "
        "camino las listas de referencia, las candidatas, los pares parecidos y los grupos que dejó el script 19: los "
        "rehace con pandas, pyarrow y scipy, sin las funciones del script, y le pide al script que calcule todo otra vez "
        "con las respuestas desordenadas, para mostrar que no mira el reingreso.",
        f"Tablas para los modelos: versión {version['version']}.",
        f"**Resultado: {'todas las comprobaciones se cumplen' if todo_bien else 'HAY FALLAS'}** ({len(resultados)} "
        f"comprobaciones, {sum(not ok for _, ok in resultados)} fallas).",
        "\n".join(f"- {texto}: **{'sí' if ok else 'NO'}**." for texto, ok in resultados),
    ]) + "\n", encoding="utf-8")
    print(f"Reporte guardado en {SALIDA}")
    sys.exit(0 if todo_bien else 1)


if __name__ == "__main__":
    main()
