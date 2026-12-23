"""Prueba independiente del XGBoost con un procesador por ajuste de la actividad 3.3 (script 27).

Revisa por otro camino lo que dejó el script 27, sin usar sus funciones. Lo que tienen en común todas las tablas del script 25
(casos, medidas, elecciones y veredictos) lo revisa la prueba del 25; aquí se revisa lo propio del 27: que entrenar con un
procesador da lo mismo, y que cada tabla es la de su combinación, su conjunto y sus vueltas aunque muchos ajustes corran a la
vez. Para volver a entrenar, de los scripts se usan solo las matrices (las funciones de los scripts 17, 20 y 21, que sus
pruebas ya revisaron); el modelo se arma aquí.

  1. Versión y parámetros. Las tablas para los modelos son la versión registrada, los parámetros que usa XGBoost coinciden con
     una segunda transcripción escrita en este programa, y las elegidas son las que el script 20 marcó ELEGIDA.
  2. Control. Hay una tabla por variable, hecha con los scripts 27, 20 y 17 de ahora (la misma huella SHA-256), con un
     procesador por ajuste y frente a la tabla del script 20 de ahora; tiene exactamente los casos con dato en su variable, con
     su pliegue, y sus probabilidades, comparadas aquí caso por caso, son las del script 20.
  3. reportes/27_control.csv dice lo mismo que se calcula aquí, y los segundos del script 20 son los de 20_registro.csv.
  4. Tablas. En los conjuntos revisados están todas las combinaciones de XGBoost. Cada tabla dice quién la entrenó; las del
     script 27, con su huella de ahora, un procesador por ajuste y cinco tiempos de procesador que no pasan de los de reloj, y
     ninguna es anterior al control.
  5. Repetición. La vuelta 1 del control de REING_7D_CDM, y tres ajustes sorteados entre los del script 27, entrenados otra vez
     aquí, uno tras otro y con las respuestas de validación desordenadas, dan las probabilidades guardadas.

Solo lee. Deja reportes/pruebas_xgboost_en_procesos.md, o con los conjuntos revisados en el nombre si se piden solo algunos. Con
--sin-repetir no vuelve a entrenar (la parte 5) y lo dice en el nombre del reporte: sirve para una revisión rápida, no reemplaza
a la prueba. Si una parte se corta por un error, sus comprobaciones quedan como no cumplidas y el error se informa.

Uso (desde la carpeta Codigo; en el servidor, con el Python del entorno de D65), después del script 27:
    python 3.3_hiperparametros_subconjunto/pruebas/verificar_27_xgboost_en_procesos.py
    python 3.3_hiperparametros_subconjunto/pruebas/verificar_27_xgboost_en_procesos.py --conjuntos K10,NUCLEO,HIPOTESIS

Termina con código 0 si todas las comprobaciones se cumplen y con 1 si alguna falla.
"""

import argparse
import csv
import hashlib
import importlib.util
import json
import sys
import time
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import xgboost

ACTIVIDAD = Path(__file__).resolve().parents[1]  # carpeta de la actividad
RAIZ = ACTIVIDAD.parent                          # carpeta Codigo
DATOS = RAIZ / "data" / "processed"
CASOS = DATOS / "modelos_casos.parquet"
CODIGOS = DATOS / "modelos_codigos.parquet"
LISTAS = DATOS / "listas_codigos.parquet"
REGISTRO_TABLAS = RAIZ / "docs" / "version_tablas_modelos.csv"
PARAMETROS = ACTIVIDAD / "reglas" / "parametros.csv"
PARAMETROS_32 = RAIZ / "3.2_entrenamiento_modelos" / "reglas" / "parametros.csv"
PARAMETROS_23 = RAIZ / "2.3_validacion_particion" / "reglas" / "parametros.csv"
SCRIPT_27 = ACTIVIDAD / "scripts" / "27_xgboost_en_procesos.py"
SCRIPT_21 = ACTIVIDAD / "scripts" / "21_entrenamiento.py"
SCRIPT_20 = ACTIVIDAD / "scripts" / "20_ajuste.py"
SCRIPT_17 = RAIZ / "3.2_entrenamiento_modelos" / "scripts" / "17_entrenar_modelos.py"
CSV_COMBINACIONES = ACTIVIDAD / "reportes" / "20_combinaciones.csv"
CSV_AJUSTE_20 = ACTIVIDAD / "reportes" / "20_ajuste.csv"
CSV_REGISTRO_20 = ACTIVIDAD / "reportes" / "20_registro.csv"
CSV_CONTROL = ACTIVIDAD / "reportes" / "27_control.csv"

# Segunda transcripción (no se lee de los archivos del script)
VARIABLES = ["REING_7D", "REING_7D_CDM", "REING_30D", "REING_30D_CDM"]
SEMILLA = 2026
PLIEGUES = [1, 2, 3, 4, 5]
CONJUNTOS = ["K10", "NUCLEO", "HIPOTESIS", "SIN_FILTRO", "FRECUENTES"]  # los del 25 que tienen XGBoost
HIPOTESIS = ["HOSP_PREVIAS", "INDICE_COMORBILIDAD", "ESTADIA", "CDM", "EDAD"]
VALORES_33 = {"lista_comparada": "A", "carpeta_insumos": "data/processed/insumos_3.3",
              "carpeta_predicciones_ajuste": "data/processed/predicciones_3.3/ajuste",
              "carpeta_subconjuntos": "data/processed/subconjuntos_3.3", "candidatas_hipotesis": "|".join(HIPOTESIS),
              "carpeta_predicciones_conjuntos": "data/processed/predicciones_3.3/conjuntos"}
VALORES_32 = {"xgb_tree_method": "hist", "xgb_device": "cpu", "ponderar_XGB": "NO", "ensayo_resuelto": "SI"}
VALORES_23 = {"semilla": "2026", "pliegues_validacion_cruzada": "5"}
VERSION_XGBOOST = "3.3.0"              # la de la propuesta y de D65
VARIABLE_REPETICION = "REING_7D_CDM"   # la más chica
SORTEADOS = 3
TOLERANCIA = 1e-12
ENTEROS = {"n_estimators", "max_depth"}
PERILLAS = ["n_estimators", "learning_rate", "max_depth", "min_child_weight", "subsample", "colsample_bytree"]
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


def numero(texto) -> float:
    return float("nan") if texto in ("", None) else float(str(texto).replace(",", "."))


def leer_meta(ruta: Path) -> dict:
    return {k.decode(): v.decode() for k, v in (pq.read_schema(ruta).metadata or {}).items()}


def algunas(malas) -> str:
    malas = sorted(set(malas))
    return f"({len(malas)}, por ejemplo {', '.join(malas[:3])})" if malas else ""


def predicciones(ruta: Path) -> pd.Series:
    return pd.read_parquet(ruta).set_index("ID_EGRESO")["PROBABILIDAD"]


# ------------------------------------------------------------------ 5. repetición, con un modelo armado aquí
def cargar_matrices():
    """Los scripts 21, 20 y 17, solo para armar las matrices."""
    spec = importlib.util.spec_from_file_location("script_21", SCRIPT_21)
    m21 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m21)
    s20, s17, s18 = m21.cargar_scripts()
    par = m21.cargar_parametros(s20, s17, s18)
    col = s17.cargar_predictoras(par)
    datos = s17.cargar_datos(par, col)
    m21.agregar_listas_referencia(par, datos)
    tabla = RAIZ / VALORES_33["carpeta_subconjuntos"] / "subconjuntos.parquet"
    subs = m21.cargar_subconjuntos(par, datos) if tabla.exists() else {}
    for v in VARIABLES:  # las cinco de la hipótesis: un subconjunto sin códigos
        datos["lista_de"][(v, "SUB_HIPOTESIS", 0)] = np.array([], dtype=np.int64)
    return s20, s17, par, col, datos, subs


def entrenar_aqui(ctx, variable: str, conjunto: str, valores: dict, k: int) -> tuple[pd.Series, int]:
    """La vuelta k con un procesador, uno tras otro, y las respuestas de validación desordenadas."""
    s20, s17, par, col, datos, subs = ctx
    vd = s17.preparar_variable(datos, variable)
    y = vd["y"].copy()
    filas = np.flatnonzero(vd["pliegue"] == k)
    nuevas = np.random.default_rng(SEMILLA).permutation(y[filas])
    cambiadas = int((nuevas != y[filas]).sum())
    y[filas] = nuevas
    lista = conjunto if conjunto in ("A", "SIN_FILTRO", "FRECUENTES") else "SUB_" + conjunto
    vueltas, _ = s20.preparar_vueltas({**vd, "y": y}, datos, col, {**par, "lista_ajuste": lista}, s17, False, [k])
    vt = vueltas[0]
    X_ent, X_val = vt["X_ent"], vt["X_val"]
    if lista.startswith("SUB_"):
        quedan = set(HIPOTESIS) if conjunto == "HIPOTESIS" else set(subs[(variable, conjunto)]["variables"])
        usar = np.array([c in quedan or str(c).startswith("codigo ") for c in vt["candidata"]], dtype=bool)
        X_ent, X_val = X_ent[:, usar], X_val[:, usar]
    m = xgboost.XGBClassifier(tree_method="hist", device="cpu", objective="binary:logistic", random_state=SEMILLA, n_jobs=1,
                              **valores)
    m.fit(X_ent, vt["y_ent"])
    p = m.predict_proba(X_val)[:, 1].astype(np.float64)
    return pd.Series(p, index=np.asarray(vd["id_egreso"])[vt["valid_idx"]]), cambiadas


# ------------------------------------------------------------------ las comprobaciones
def principal(pedidos: list[str], sin_repetir: bool) -> None:
    # 1. versión, parámetros y elegidas
    version = leer_csv(REGISTRO_TABLAS)[-1]
    comprobar("Las tablas para los modelos son la versión registrada",
              sha256(CASOS) == version["sha256_casos"] and sha256(CODIGOS) == version["sha256_codigos"]
              and sha256(LISTAS) == version["sha256_listas_codigos"], f"(versión {version['version']})")
    distintos, leidos_33 = {}, {}
    for ruta, valores in [(PARAMETROS_32, VALORES_32), (PARAMETROS_23, VALORES_23), (PARAMETROS, VALORES_33)]:
        leidos_33 = {f["parametro"]: f["valor"].strip() for f in leer_csv(ruta)}  # al final quedan los de la 3.3
        distintos.update({k: leidos_33.get(k) for k, x in valores.items() if leidos_33.get(k) != x})
    comprobar("Los parámetros que usa XGBoost y las carpetas coinciden con la segunda transcripción", not distintos,
              f"(distintos: {distintos})" if distintos else "")
    valores_de = {f["codigo"]: {p: int(f[p]) if p in ENTEROS else numero(f[p]) for p in PERILLAS}
                  for f in leer_csv(CSV_COMBINACIONES) if f["modelo"] == "XGB"}
    marcadas = {f["variable"]: f["codigo"] for f in leer_csv(CSV_AJUSTE_20) if f["ELEGIDA"] == "SI" and f["modelo"] == "XGB"}
    elegidas = {v: leidos_33.get(f"elegida_{v}_XGB") for v in VARIABLES}
    comprobar("La combinación del control de cada variable es la que el script 20 marcó ELEGIDA",
              marcadas == elegidas and all(c in valores_de for c in elegidas.values()),
              f"({', '.join(str(elegidas[v]) for v in VARIABLES)})")

    # 2. control
    carpeta_conj = RAIZ / VALORES_33["carpeta_predicciones_conjuntos"]
    carpeta_control = carpeta_conj.parent / "control_27"
    hay = sorted(r.name for r in carpeta_control.glob("*.parquet")) if carpeta_control.exists() else []
    esperados = sorted(f"{v}__{c}.parquet" for v, c in elegidas.items())
    comprobar("Hay una tabla del control por variable, y ninguna otra", hay == esperados, "" if hay == esperados else f"(hay {hay})")
    h27, h20, h17 = sha256(SCRIPT_27), sha256(SCRIPT_20), sha256(SCRIPT_17)
    casos = pd.read_parquet(CASOS, columns=["ID_EGRESO", "PLIEGUE"] + VARIABLES)
    malas_meta, malas_casos, malas_dif, aqui, fechas = [], [], [], {}, []
    for v, codigo in elegidas.items():
        ruta = carpeta_control / f"{v}__{codigo}.parquet"
        ruta_20 = RAIZ / VALORES_33["carpeta_predicciones_ajuste"] / f"{v}__{codigo}.parquet"
        if not ruta.exists() or not ruta_20.exists():
            malas_meta.append(v)
            continue
        meta = leer_meta(ruta)
        fechas.append(meta.get("fecha", ""))
        if not (meta.get("etapa") == "control" and meta.get("variable") == v and meta.get("codigo") == codigo
                and json.loads(meta.get("valores", "null")) == valores_de.get(codigo) and meta.get("lista") == "A"
                and meta.get("semilla") == str(SEMILLA) and meta.get("procesadores_por_ajuste") == "1"
                and meta.get("version_tablas") == version["version"] and meta.get("tabla_20") == sha256(ruta_20)
                and (meta.get("script_27"), meta.get("script_20"), meta.get("script_17")) == (h27, h20, h17)
                and meta.get("xgboost") == VERSION_XGBOOST):
            malas_meta.append(v)
        con = casos[casos[v].notna()].set_index("ID_EGRESO")
        t, t20 = pd.read_parquet(ruta).set_index("ID_EGRESO"), pd.read_parquet(ruta_20).set_index("ID_EGRESO")
        t, t20 = t[~t.index.duplicated()], t20[~t20.index.duplicated()]
        p = t["PROBABILIDAD"].to_numpy(np.float64)
        if not (len(pd.read_parquet(ruta, columns=["ID_EGRESO"])) == len(con) == len(t) and set(t.index) == set(con.index)
                and bool((t["PLIEGUE"].astype(int) == con["PLIEGUE"].reindex(t.index).astype(int)).all())
                and bool(np.isfinite(p).all() and (p >= 0).all() and (p <= 1).all())):
            malas_casos.append(v)
            continue
        dif = (t["PROBABILIDAD"] - t20["PROBABILIDAD"].reindex(t.index)).abs()
        for k in PLIEGUES:
            d = dif[t["PLIEGUE"] == k]
            aqui[(v, k)] = (len(d), float(d.max()) if d.notna().all() and len(d) else float("nan"), int((d != 0).sum()))
            if not aqui[(v, k)][1] <= TOLERANCIA:
                malas_dif.append(f"{v} vuelta {k}")
    comprobar("Cada tabla del control se hizo con los scripts 27, 20 y 17 de ahora (la misma huella SHA-256), con la combinación, "
              f"la semilla y la lista de su nombre, un procesador por ajuste, XGBoost {VERSION_XGBOOST} y frente a la tabla del "
              "script 20 de ahora", len(fechas) == len(VARIABLES) and not malas_meta, algunas(malas_meta))
    comprobar("Cada tabla del control tiene exactamente los casos con dato en su variable, cada uno con su pliegue, y "
              "probabilidades entre 0 y 1", len(fechas) == len(VARIABLES) and not malas_casos, algunas(malas_casos))
    comprobar("Comparadas aquí caso por caso, las 20 vueltas con un procesador dan las probabilidades del script 20",
              len(aqui) == len(VARIABLES) * len(PLIEGUES) and not malas_dif, algunas(malas_dif) or
              (f"(mayor diferencia, {max(d for _, d, _ in aqui.values()):.1e}; cambian {sum(n for _, _, n in aqui.values())} de "
               f"{sum(n for n, _, _ in aqui.values())} casos)" if aqui else ""))

    # 3. el CSV del control
    try:
        filas = {(f["variable"], int(f["pliegue"])): f for f in leer_csv(CSV_CONTROL)}
        s20 = {(f["variable"], f["codigo"], int(f["pliegue"])): numero(f["segundos"]) for f in leer_csv(CSV_REGISTRO_20)}
        malas = [f"{v} vuelta {k}" for (v, k), (n, d, c) in aqui.items()
                 if (v, k) not in filas or filas[(v, k)]["codigo"] != elegidas[v] or int(filas[(v, k)]["casos_comparados"]) != n
                 or f"{d:.3e}" != filas[(v, k)]["diferencia_maxima"].replace(",", ".")
                 or int(filas[(v, k)]["casos_que_cambian"]) != c
                 or abs(numero(filas[(v, k)]["segundos_script_20"]) - s20[(v, elegidas[v], k)]) > 0.051]
        ok = set(filas) == set(aqui) and len(leer_csv(CSV_CONTROL)) == len(aqui) and not malas
    except Exception as e:
        errores.append(f"al leer los CSV: {type(e).__name__}: {e}")
        ok, malas = False, []
    comprobar(f"reportes/{CSV_CONTROL.name} trae las 20 vueltas, con lo que se calcula aquí y los segundos de 20_registro.csv",
              ok and aqui, algunas(malas))

    # 4. las tablas de los conjuntos
    igual_k10 = set()
    tabla_24 = RAIZ / VALORES_33["carpeta_subconjuntos"] / "subconjuntos.parquet"
    if tabla_24.exists():
        t24 = pd.read_parquet(tabla_24)
        de = {(v, s): set(g["CANDIDATA"].astype(str)) for (v, s), g in t24.groupby(["VARIABLE", "SUBCONJUNTO"])}
        igual_k10 = {v for v in VARIABLES if de.get((v, "NUCLEO")) == de.get((v, "K10"))}
    faltan, malas_nota, antes, del_27, del_25 = [], [], [], [], 0
    for v in VARIABLES:
        for cj in pedidos:
            if cj == "NUCLEO" and v in igual_k10:  # no se entrena dos veces lo mismo (D87)
                continue
            for codigo in valores_de:
                ruta = carpeta_conj / f"{v}__{cj}__{codigo}.parquet"
                if not ruta.exists():
                    faltan.append(ruta.stem)
                    continue
                meta = leer_meta(ruta)
                nota = json.loads(meta.get("detalle", "{}")).get("entrenamiento")
                if nota is None:
                    del_25 += 1
                    continue
                del_27.append((v, cj, codigo, ruta))
                reloj, cpu = nota.get("segundos") or [], nota.get("segundos_procesador") or []
                if not (nota.get("script") == SCRIPT_27.name and nota.get("script_27") == h27
                        and nota.get("procesadores_por_ajuste") == 1 and len(reloj) == len(cpu) == len(PLIEGUES)
                        and all(c <= 1.05 * r + 0.6 for r, c in zip(reloj, cpu))
                        and json.loads(meta.get("valores", "null")) == valores_de[codigo]):
                    malas_nota.append(ruta.stem)
                if not fechas or meta.get("fecha", "") < max(fechas):
                    antes.append(ruta.stem)
    comprobar("En los conjuntos revisados están todas las combinaciones de XGBoost", not faltan and (del_27 or del_25),
              algunas(faltan) or f"({len(del_27)} del script 27 y {del_25} del 25)")
    comprobar("Cada tabla del script 27 dice cómo se entrenó: su huella de ahora, un procesador por ajuste, cinco tiempos de "
              "procesador que no pasan de los de reloj, y los valores de su combinación", del_27 and not malas_nota,
              algunas(malas_nota))
    comprobar("Ninguna tabla del script 27 es anterior al control", del_27 and not antes, algunas(antes))

    # 5. repetición
    if sin_repetir:
        return
    try:
        ctx = cargar_matrices()
    except Exception as e:
        errores.append(f"al armar las matrices: {type(e).__name__}: {e}")
        ctx = None

    def repetir(v, cj, codigo, k, ruta) -> tuple[bool, str]:
        print(f"Entrenando otra vez la vuelta {k} de {v} {cj} {codigo}, con un procesador y las respuestas de validación "
              "desordenadas...", flush=True)
        nueva, cambiadas = entrenar_aqui(ctx, v, cj, valores_de[codigo], k)
        dif = float(np.max(np.abs(nueva.to_numpy() - predicciones(ruta).reindex(nueva.index).to_numpy())))
        return cambiadas > 0 and dif <= TOLERANCIA, f"{v} {cj} {codigo} vuelta {k}: {dif:.1e}, con {cambiadas} respuestas cambiadas"

    ok, detalle = False, ""
    try:
        v = VARIABLE_REPETICION
        ok, detalle = repetir(v, "A", elegidas[v], 1, carpeta_control / f"{v}__{elegidas[v]}.parquet")
    except Exception as e:
        errores.append(f"repetición del control: {type(e).__name__}: {e}")
    comprobar("La vuelta 1 del control entrenada otra vez aquí, con un modelo armado en esta prueba, da las probabilidades "
              "guardadas", ok, f"({detalle})")
    ok, detalles = bool(del_27), []
    try:
        rng = np.random.default_rng([SEMILLA, 27])
        costo = {c: x["n_estimators"] * x["max_depth"] for c, x in valores_de.items()}
        mitad = sorted(costo.values())[(len(costo) - 1) // 2]
        cortos = [t for t in del_27 if costo[t[2]] <= mitad]  # la mitad más corta de la grilla, para que no tarde de más
        for i in rng.choice(len(cortos), size=min(SORTEADOS, len(cortos)), replace=False) if cortos else []:
            v, cj, codigo, ruta = cortos[int(i)]
            bien, texto = repetir(v, cj, codigo, int(rng.integers(1, len(PLIEGUES) + 1)), ruta)
            ok = ok and bien
            detalles.append(texto)
        ok = ok and bool(detalles)
    except Exception as e:
        errores.append(f"repetición de los sorteados: {type(e).__name__}: {e}")
        ok = False
    comprobar(f"{SORTEADOS} ajustes sorteados entre los del script 27, entrenados otra vez aquí, uno tras otro, dan las "
              "probabilidades guardadas", ok, f"({'; '.join(detalles)})")


def main() -> None:
    p = argparse.ArgumentParser(description="Prueba independiente del script 27 (D91).")
    p.add_argument("--conjuntos", help="Solo estos conjuntos, separados por coma")
    p.add_argument("--sin-repetir", action="store_true", help="no vuelve a entrenar: una revisión rápida, sin la parte 5")
    args = p.parse_args()
    pedidos = args.conjuntos.split(",") if args.conjuntos else CONJUNTOS
    if set(pedidos) - set(CONJUNTOS):
        raise SystemExit(f"Conjuntos posibles: {', '.join(CONJUNTOS)}.")
    todo = set(pedidos) == set(CONJUNTOS)
    salida = ACTIVIDAD / "reportes" / (f"pruebas_xgboost_en_procesos{'' if todo else '_' + '_'.join(pedidos)}"
                                       f"{'_sin_repetir' if args.sin_repetir else ''}.md")
    inicio = time.time()
    try:
        principal(pedidos, args.sin_repetir)
    except Exception as e:
        errores.append(f"{type(e).__name__}: {e}")
    comprobar("La prueba corrió entera, sin errores", not errores, f"({'; '.join(errores)})" if errores else "")
    todo_bien = all(ok for _, ok in resultados)
    print(f"\nRESULTADO: {'todas las comprobaciones se cumplen' if todo_bien else 'HAY FALLAS'} ({time.time() - inicio:.0f} s)")
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text("\n\n".join([
        "# Prueba independiente del XGBoost con un procesador por ajuste (script 27)",
        f"Generado por `{ACTIVIDAD.name}/pruebas/verificar_27_xgboost_en_procesos.py` el {date.today():%d-%m-%Y}, para los "
        f"conjuntos {', '.join(pedidos)}. Revisa por otro camino lo que dejó el script 27: compara el control con las tablas del "
        "script 20 caso por caso y revisa cómo dice cada tabla que se entrenó" +
        (". **Revisión rápida: sin volver a entrenar (falta la parte 5).**" if args.sin_repetir else
         "; y vuelve a entrenar cuatro vueltas, una tras otra, con un modelo armado aquí y las respuestas de validación "
         "desordenadas."),
        f"**Resultado: {'todas las comprobaciones se cumplen' if todo_bien else 'HAY FALLAS'}** ({len(resultados)} "
        f"comprobaciones, {sum(not ok for _, ok in resultados)} fallas, {time.time() - inicio:.0f} s).",
        "\n".join(f"- {texto}: **{'sí' if ok else 'NO'}**." for texto, ok in resultados),
    ]) + "\n", encoding="utf-8", newline="\n")
    print(f"Reporte guardado en {salida}")
    sys.exit(0 if todo_bien else 1)


if __name__ == "__main__":
    main()
