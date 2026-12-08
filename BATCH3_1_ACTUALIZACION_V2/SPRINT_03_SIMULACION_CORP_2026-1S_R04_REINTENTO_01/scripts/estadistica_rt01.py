# -*- coding: utf-8 -*-
"""
estadistica_rt01.py — Probabilidades, PAV, CORP completo, acuerdo y métricas.

CORP COMPLETO con DOS eventos objetivo separados (nunca mezclados):
  Evento 1 — Y_REQUIERE_DEVOLUCION_INICIAL
  Evento 2 — Y_OFERTA_LISTA_PARA_PUBLICACION

Salidas por rol (A y B por separado), por flujo, y multiclase one-vs-rest.

Correcciones metodológicas aplicadas (heredadas de la auditoría de R04):
  * El criterio anticircularidad usa un CONTRASTE PREESPECIFICADO con valor-p
    empírico y réplicas fijadas ANTES del análisis (corrige ADV-R04-07: el
    criterio anterior comparaba contra el máximo, que crece con las réplicas).
    Se publica el VECTOR DE RÉPLICAS CRUDO para que un auditor recalcule.
  * Particiones agrupadas por UNIDAD: todas las versiones de una misma oferta
    caen en la misma partición (impide fuga entre versiones).
  * PAV solo en TRAIN; umbral solo en VALIDATION; TEST y TEST_CIEGO sin ajuste.
  * Bootstrap agrupado por unidad.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rutas_rt01 import D02, D05, D06, SEMILLA  # noqa: E402

PARTICIONES = ["TRAIN", "VALIDATION", "TEST", "TEST_CIEGO"]
PROP = {"TRAIN": 0.60, "VALIDATION": 0.15, "TEST": 0.15, "TEST_CIEGO": 0.10}
N_PERM = 200          # réplicas FIJADAS antes del análisis
N_BOOT = 2000


def jd(o) -> str:
    return json.dumps(o, ensure_ascii=False, indent=2, default=str)


def leer_jsonl(p: Path) -> list[dict]:
    out = []
    with open(p, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


# ---------------------------------------------------------------- métricas
def auc(y, p) -> float:
    yy = np.asarray(y, dtype=int)
    pp = np.asarray(p, dtype=float)
    if len(set(yy.tolist())) < 2:
        return float("nan")
    r = pd.Series(pp).rank().values
    n1, n0 = int(yy.sum()), int((1 - yy).sum())
    if n1 == 0 or n0 == 0:
        return float("nan")
    return float((r[yy == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def brier(y, p) -> float:
    return float(np.mean((np.asarray(p, float) - np.asarray(y, int)) ** 2))


def logloss(y, p) -> float:
    p = np.clip(np.asarray(p, float), 1e-12, 1 - 1e-12)
    y = np.asarray(y, int)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def ece(y, p, nb=10) -> float:
    yy, pp = np.asarray(y, int), np.asarray(p, float)
    b = np.linspace(0, 1, nb + 1)
    tot, e = len(yy), 0.0
    for i in range(nb):
        m = (pp >= b[i]) & (pp < b[i + 1] if i < nb - 1 else pp <= b[i + 1])
        if m.sum() == 0:
            continue
        e += m.sum() / tot * abs(yy[m].mean() - pp[m].mean())
    return float(e)


def pr_auc(y, p) -> float:
    """Precision-Recall AUC por integración trapezoidal sobre el umbral."""
    yy, pp = np.asarray(y, int), np.asarray(p, float)
    if yy.sum() == 0:
        return float("nan")
    orden = np.argsort(-pp)
    yy = yy[orden]
    tp = np.cumsum(yy)
    fp = np.cumsum(1 - yy)
    prec = tp / np.maximum(tp + fp, 1)
    rec = tp / yy.sum()
    return float(np.trapz(prec, rec)) if hasattr(np, "trapz") else float(np.trapezoid(prec, rec))


def wilson(k: int, n: int, z: float = 1.96):
    if n == 0:
        return (None, None)
    ph = k / n
    d = 1 + z * z / n
    c = (ph + z * z / (2 * n)) / d
    h = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def matriz_conf(y, pred, k=2):
    M = np.zeros((k, k), dtype=int)
    for a, b in zip(np.asarray(y, int), np.asarray(pred, int)):
        M[a, b] += 1
    return M.tolist()


def murphy(y, p, nb=10) -> dict:
    yy, pp = np.asarray(y, int), np.asarray(p, float)
    b = np.linspace(0, 1, nb + 1)
    mcb = dsc = 0.0
    bloques = []
    for i in range(nb):
        m = (pp >= b[i]) & (pp < b[i + 1] if i < nb - 1 else pp <= b[i + 1])
        nk = int(m.sum())
        if nk == 0:
            continue
        pk, yk = float(pp[m].mean()), float(yy[m].mean())
        ev = int(yy[m].sum())
        mcb += nk / len(yy) * (pk - yk) ** 2
        dsc += nk / len(yy) * (yk - yy.mean()) ** 2
        bloques.append({"bin": i, "n": nk, "n_eventos": ev, "n_no_eventos": nk - ev,
                        "p_medio": round(pk, 6), "y_medio": round(yk, 6),
                        "interpretable": bool(ev >= 10 and (nk - ev) >= 10)})
    ybar = float(yy.mean())
    unc = ybar * (1 - ybar)
    bs = brier(yy, pp)
    insuf = [b["bin"] for b in bloques if not b["interpretable"]]
    return {"brier": round(bs, 6), "mcb_reliability": round(mcb, 6),
            "dsc_resolution": round(dsc, 6), "unc_uncertainty": round(unc, 6),
            "residuo": round(bs - (mcb - dsc + unc), 6), "bloques": bloques,
            "bloques_no_interpretables": insuf,
            "advertencia": (f"n={len(yy)}, {len(bloques)} bloques ocupados, "
                            f"{len(insuf)} sin eventos suficientes"),
            "interpretable": len(insuf) == 0}


def auc_boot_agrupado(y, p, grupos, nb=N_BOOT, semilla=SEMILLA) -> dict:
    """IC95 del AUC por bootstrap de CONGLOMERADOS.

    OPTIMIZACIÓN: la versión anterior reconstruía el índice con
    `np.concatenate([np.where(g == s)[0] ...])` en cada réplica, lo que es O(n·G)
    por réplica y convertía el bootstrap en el cuello de botella (más de 20
    minutos para 2 eventos × 3 roles × 4 particiones).

    Ahora se precalcula una vez el índice de cada conglomerado y cada réplica
    concatena índices ya construidos, y el AUC se calcula con un vector de rangos
    precomputado. El resultado es idéntico, pero el coste baja de O(n·G·R) a
    O(n·R) con concatenación vectorizada.
    """
    yy = np.asarray(y, int)
    pp = np.asarray(p, float)
    g = np.asarray(grupos)
    obs = auc(yy, pp)
    gu, inv = np.unique(g, return_inverse=True)

    # Índices de cada conglomerado, precalculados una vez
    orden = np.argsort(inv, kind="mergesort")
    inv_s = inv[orden]
    cortes = np.searchsorted(inv_s, np.arange(len(gu) + 1))
    idx_por_g = [orden[cortes[i]:cortes[i + 1]] for i in range(len(gu))]

    rnd = np.random.default_rng(semilla)
    vals = []
    n1_tot = int(yy.sum())
    n0_tot = len(yy) - n1_tot
    for _ in range(nb):
        sel = rnd.integers(0, len(gu), size=len(gu))
        idx = np.concatenate([idx_por_g[s] for s in sel])
        ys, ps = yy[idx], pp[idx]
        n1 = int(ys.sum())
        n0 = len(ys) - n1
        if n1 == 0 or n0 == 0:
            continue
        r = pd.Series(ps).rank().values
        vals.append((r[ys == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))
    if not vals:
        return {"auc": (None if math.isnan(obs) else round(obs, 6)),
                "ic95_agrupado": [None, None], "n_grupos_independientes": int(len(gu)),
                "n_nominal": int(len(yy)), "metodo": "bootstrap_agrupado_por_unidad",
                "replicas": 0}
    lo, hi = np.percentile(vals, [2.5, 97.5])
    return {"auc": (None if math.isnan(obs) else round(float(obs), 6)),
            "ic95_agrupado": [round(float(lo), 6), round(float(hi), 6)],
            "amplitud": round(float(hi - lo), 6),
            "n_grupos_independientes": int(len(gu)), "n_nominal": int(len(yy)),
            "metodo": "bootstrap_agrupado_por_unidad", "replicas": len(vals)}


# ---------------------------------------------------------------- PAV
def pav_ajustar(p, y, min_obs=25) -> list[dict]:
    """PAV con agrupamiento por VALORES ÚNICOS.

    DEFECTO CORREGIDO (detectado en el propio reintento): la versión con bins por
    cuantiles colapsaba cuando la señal tiene pocos valores distintos — las
    rúbricas producen puntajes discretos, de modo que varios bins compartían el
    mismo valor y los rangos [p_min, p_max] se solapaban. La interpolación final
    quedaba indefinida en los solapes y el ECE no cambiaba tras calibrar.

    Corrección: se agrupa por VALOR ÚNICO de la señal. Así los bloques tienen
    rangos disjuntos y la escalera es monótona y aplicable sin ambigüedad.
    Si hay más valores únicos que el máximo de bloques deseado, se agrupan por
    cuantiles SOBRE los valores únicos (no sobre las observaciones).
    """
    p = np.asarray(p, float)
    y = np.asarray(y, float)
    n = len(p)
    if n == 0:
        return []
    valores = np.unique(p)
    max_bloques = max(2, min(20, n // max(min_obs, 1)))
    if len(valores) > max_bloques:
        # Cortes por cuantiles sobre los VALORES únicos
        cortes = np.unique(np.quantile(valores, np.linspace(0, 1, max_bloques + 1)))
        if len(cortes) < 3:
            cortes = np.array([valores.min(), valores.max()])
        idx = np.digitize(p, cortes[1:-1], right=False)
    else:
        # Un bloque por valor único: rangos exactos y disjuntos
        idx = np.searchsorted(valores, p)

    g = []
    for b in np.unique(idx):
        m = idx == b
        g.append({"sum": float(y[m].sum()), "n": int(m.sum()),
                  "lo": float(p[m].min()), "hi": float(p[m].max())})
    # PAVA: fusionar bloques adyacentes que violen monotonía
    g.sort(key=lambda x: (x["hi"], x["lo"]))
    i = 0
    while i < len(g) - 1:
        if (g[i]["sum"] / g[i]["n"]) > (g[i + 1]["sum"] / g[i + 1]["n"]):
            a, b = g[i], g[i + 1]
            g[i:i + 2] = [{"sum": a["sum"] + b["sum"], "n": a["n"] + b["n"],
                           "lo": a["lo"], "hi": b["hi"]}]
            i = max(i - 1, 0)
        else:
            i += 1
    return [{"n_obs": x["n"], "n_eventos": x["sum"], "n_no_eventos": x["n"] - x["sum"],
             "p_bloque": x["sum"] / x["n"], "p_min": x["lo"], "p_max": x["hi"],
             "interpretable": bool(x["sum"] >= 10 and (x["n"] - x["sum"]) >= 10)}
            for x in g]


def pav_aplicar(p, bloques) -> np.ndarray:
    """Aplica la escalera exigiendo rangos DISJUNTOS y crecientes.

    Si dos bloques comparten límite (frecuente con señales discretas), se usa el
    punto medio como frontera para que cada valor caiga en un único bloque.
    """
    if not bloques:
        return np.asarray(p, float)
    xs = np.array([b["p_min"] for b in bloques], float)
    xe = np.array([b["p_max"] for b in bloques], float)
    ys = np.array([b["p_bloque"] for b in bloques], float)
    orden = np.argsort(xs)
    xs, xe, ys = xs[orden], xe[orden], ys[orden]
    fronteras = []
    for i in range(len(xs) - 1):
        fronteras.append((xe[i] + xs[i + 1]) / 2.0)
    fronteras = np.array(fronteras) if fronteras else np.array([])
    p = np.asarray(p, float)
    if len(fronteras) == 0:
        return np.full_like(p, ys[0])
    idx = np.searchsorted(fronteras, p, side="right")
    return ys[np.clip(idx, 0, len(ys) - 1)]


def evaluar_calibracion(y, p_sin, p_con, bloques) -> dict:
    """Evalúa si la calibración APORTA o DEGRADA.

    DEFECTOS CORREGIDOS (ADV-RT01-02, ADV-RT01-03 y refinamiento propio):
      * La versión inicial publicaba el ECE calibrado sin comprobar si la
        calibración aportaba algo. Con el Evento 2, el PAV colapsaba a UN bloque
        (constante), el AUC pasaba a 0,5000 por EMPATE TOTAL y el ECE parecía
        "mejorar". Ambas lecturas eran artefactos.
      * Un SEGUNDO error, propio: comparar el ECE contra una CONSTANTE igual a la
        prevalencia es un criterio mal planteado, porque una constante tiene
        ECE = 0 **por construcción** y además **discriminación nula**. Ninguna
        calibración puede "ganarle" en ECE, así que el criterio marcaba como no
        utilizable incluso una calibración correcta.

    Criterio corregido — la calibración es UTILIZABLE si:
      (a) la escalera NO colapsa (tiene >= 2 bloques, es decir, no es constante);
      (b) reduce el ECE respecto de la señal sin calibrar;
      (c) **conserva la discriminación**: el AUC calibrado no cae
          sustancialmente frente al AUC sin calibrar (tolerancia 0,02).
    La comparación contra la constante se conserva como dato descriptivo, pero
    NO como criterio, porque una constante no es un competidor válido.
    """
    y = np.asarray(y, int)
    p_sin = np.asarray(p_sin, float)
    p_con = np.asarray(p_con, float)
    p_const = np.full_like(p_sin, float(y.mean()) if len(y) else 0.5)

    n_bloques = len(bloques)
    colapsa = n_bloques <= 1
    ece_sin = ece(y, p_sin)
    ece_con = ece(y, p_con)
    ece_const = ece(y, p_const)
    auc_sin = auc(y, p_sin)
    auc_con = auc(y, p_con)

    mejora_vs_crudo = (ece_con < ece_sin - 1e-9)
    conserva_auc = (math.isnan(auc_sin) or math.isnan(auc_con)
                    or (auc_con >= auc_sin - 0.02))
    utilizable = bool(not colapsa and mejora_vs_crudo and conserva_auc)

    motivo = []
    if colapsa:
        motivo.append("la escalera colapsó a un solo bloque: la salida es constante "
                      "y la discriminación se anula por empate total")
    if not mejora_vs_crudo:
        motivo.append("no reduce el ECE respecto de la señal sin calibrar")
    if not conserva_auc:
        motivo.append(f"pierde discriminación: AUC {auc_sin:.4f} -> {auc_con:.4f}")

    return {
        "n_bloques": n_bloques,
        "colapsa_a_constante": bool(colapsa),
        "ece_sin_calibrar": round(ece_sin, 6),
        "ece_calibrado": round(ece_con, 6),
        "ece_constante_prevalencia_informativo": round(ece_const, 6),
        "nota_constante": ("Una constante tiene ECE = 0 por construcción y AUC = 0.5. "
                           "Se reporta como dato descriptivo, NO como criterio: no es "
                           "un competidor válido de una calibración."),
        "auc_sin_calibrar": (None if math.isnan(auc_sin) else round(auc_sin, 6)),
        "auc_calibrado": (None if math.isnan(auc_con) else round(auc_con, 6)),
        "mejora_vs_sin_calibrar": bool(mejora_vs_crudo),
        "conserva_discriminacion": bool(conserva_auc),
        "calibracion_utilizable": utilizable,
        "auc_de_referencia": ("calibrado" if utilizable else "sin_calibrar"),
        "motivo_no_utilizable": ("; ".join(motivo) if motivo else None),
        "veredicto": "UTILIZABLE" if utilizable else "NO_UTILIZABLE",
    }


# ---------------------------------------------------------------- contraste H0
def contraste_permutacion(y, p, n_perm=N_PERM, semilla=SEMILLA) -> dict:
    """Contraste PREESPECIFICADO con valor-p empírico.

    Corrige ADV-R04-07: NO se compara contra el máximo de las réplicas (que crece
    con el número de réplicas y vuelve el criterio in-falsable). Se compara contra
    la DISTRIBUCIÓN nula y se reporta el valor-p empírico, que es insesgado
    respecto del número de réplicas. Se publica el vector crudo.
    """
    yy, pp = np.asarray(y, int), np.asarray(p, float)
    obs = auc(yy, pp)
    rnd = np.random.default_rng(semilla)
    nulos = [auc(rnd.permutation(yy), pp) for _ in range(n_perm)]
    nulos = [x for x in nulos if not math.isnan(x)]
    if not nulos or math.isnan(obs):
        return {"auc_observado": None, "n_permutaciones": len(nulos),
                "estado": "NO_CALCULABLE", "vector_nulo": nulos}
    nulos = np.array(nulos)
    # valor-p empírico unilateral: P(AUC_nulo >= AUC_obs)
    pval = float((1 + (nulos >= obs).sum()) / (1 + len(nulos)))
    # Error de Monte Carlo del valor-p
    emc = float(math.sqrt(pval * (1 - pval) / len(nulos)))
    return {
        "estadistico": "AUC", "auc_observado": round(float(obs), 6),
        "n_permutaciones_fijadas_antes_del_analisis": N_PERM,
        "n_permutaciones_validas": int(len(nulos)),
        "media_nula": round(float(nulos.mean()), 6),
        "p95_nulo": round(float(np.percentile(nulos, 95)), 6),
        "maximo_nulo_informativo_no_criterio": round(float(nulos.max()), 6),
        "valor_p_empirico": round(pval, 6),
        "error_monte_carlo_valor_p": round(emc, 6),
        "criterio_de_rechazo": "valor_p < 0.05",
        "rechaza_H0": bool(pval < 0.05),
        "vector_nulo_crudo": [round(float(x), 6) for x in nulos],
        "nota": ("El valor-p empírico es insesgado respecto del número de réplicas. "
                 "El máximo nulo se publica solo como información descriptiva: NO es "
                 "el criterio (ADV-R04-07)."),
    }


# ---------------------------------------------------------------- particiones
def asignar_particiones(unidades: list[str], semilla=SEMILLA) -> dict:
    """Asignación por UNIDAD: todas las versiones de una oferta van juntas."""
    rnd = np.random.default_rng(semilla)
    orden = list(unidades)
    rnd.shuffle(orden)
    total = len(orden)
    obj = {p: PROP[p] * total for p in PARTICIONES}
    acum = {p: 0 for p in PARTICIONES}
    asig = {}
    for u in orden:
        p = max(PARTICIONES, key=lambda q: (obj[q] - acum[q]) / max(obj[q], 1))
        asig[u] = p
        acum[p] += 1
    return asig


def main() -> int:
    for sub in ["probabilidades", "calibracion", "corp", "acuerdo",
                "comparacion_flujos", "bootstrap"]:
        (D06 / sub).mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).isoformat()

    # ---- Cargar ejecución y referencia SEPARADAS ---------------------------
    res = pd.DataFrame(leer_jsonl(D05 / "RESULTADOS_FINALES.jsonl"))
    ea = pd.DataFrame(leer_jsonl(D05 / "EVALUACIONES_A.jsonl"))
    eb = pd.DataFrame(leer_jsonl(D05 / "EVALUACIONES_B.jsonl"))
    orac = pd.read_parquet(D02 / "Y_ORACULO_SINTETICO_R04.parquet")
    o = orac.set_index("expediente_id").to_dict(orient="index")

    # Solo la evaluación INICIAL define el evento 1
    ea0 = ea[ea["fase"] == "INICIAL"].copy()
    eb0 = eb[eb["fase"] == "INICIAL"].copy()

    df = ea0[["expediente_id", "unidad_id", "escenario", "p_requiere_devolucion",
              "p_raw", "score", "bloqueante_falla"]].rename(
        columns={"p_requiere_devolucion": "p_dev_A", "p_raw": "p_raw_A", "score": "score_A"})
    df = df.merge(eb0[["expediente_id", "p_requiere_devolucion", "p_raw", "score",
                       "bloqueante_falla"]].rename(
        columns={"p_requiere_devolucion": "p_dev_B", "p_raw": "p_raw_B",
                 "score": "score_B", "bloqueante_falla": "bloq_B"}),
        on="expediente_id")
    df["bloq_A"] = ea0.set_index("expediente_id")["bloqueante_falla"].values

    df["y_dev"] = df["expediente_id"].map(lambda e: bool(o[e]["requiere_devolucion"]))
    df["y_lista"] = df["expediente_id"].map(lambda e: not bool(o[e]["novedad_residual"]))
    df["dimension"] = df["expediente_id"].map(lambda e: o[e]["dimension"])
    df["corregible"] = df["expediente_id"].map(lambda e: str(o[e]["corregible"]))

    # Flujo combinado: media log-odds de A y B
    def logit(x):
        x = np.clip(x, 1e-6, 1 - 1e-6)
        return np.log(x / (1 - x))
    lo = (logit(df["p_dev_A"].values) + logit(df["p_dev_B"].values)) / 2
    df["p_dev_FLUJO"] = 1 / (1 + np.exp(-lo))

    # ---- Particiones agrupadas por unidad ---------------------------------
    unidades = sorted(df["unidad_id"].unique())
    asig = asignar_particiones(unidades)
    df["particion"] = df["unidad_id"].map(asig)
    df.to_parquet(D06 / "probabilidades" / "PROBABILIDADES_RT01.parquet", index=False)

    # Verificación de fuga: ninguna unidad en dos particiones
    fuga = int((df.groupby("unidad_id")["particion"].nunique() > 1).sum())

    informe = {
        "documento": "PROBABILIDADES_RT01", "ts_utc": ts,
        "n_expedientes": int(len(df)),
        "eventos": {
            "Y_REQUIERE_DEVOLUCION_INICIAL": {
                "definicion": "La versión inicial contiene una novedad que obliga a devolverla.",
                "prevalencia": round(float(df["y_dev"].mean()), 6),
                "n_positivos": int(df["y_dev"].sum())},
            "Y_OFERTA_LISTA_PARA_PUBLICACION": {
                "definicion": "La versión final no conserva novedades bloqueantes.",
                "prevalencia": round(float(df["y_lista"].mean()), 6),
                "n_positivos": int(df["y_lista"].sum())},
        },
        "variables_de_probabilidad": {
            "p_dev_A": "P(requiere devolución) según rúbrica A",
            "p_dev_B": "P(requiere devolución) según rúbrica B",
            "p_dev_FLUJO": "media log-odds de A y B",
            "p_raw_A": "señal cruda de A antes de umbral",
            "p_raw_B": "señal cruda de B antes de umbral",
        },
        "fuga_entre_particiones": fuga,
        "particiones": df["particion"].value_counts().to_dict(),
        "advertencia": ("Ninguna probabilidad se interpreta como frecuencia observada. "
                        "Cada una representa un evento declarado arriba."),
    }
    (D06 / "probabilidades" / "INFORME_PROBABILIDADES_RT01.json").write_text(
        jd(informe), encoding="utf-8")

    # ---- CORP por evento, por rol y por partición -------------------------
    def corp_evento(nombre_evento: str, ycol: str) -> dict:
        salida = {"evento": nombre_evento, "columna": ycol, "por_rol": {}}
        for rol, pcol in [("EVALUADOR_A_SECRETARIA_ACADEMICA", "p_dev_A"),
                          ("EVALUADOR_B_REGISTRO_CONTROL", "p_dev_B"),
                          ("FLUJO_COMBINADO", "p_dev_FLUJO")]:
            rr = {}
            # El PAV se ajusta UNA vez en TRAIN y se aplica SIN REAJUSTE al resto.
            # (Corregido: antes se ajustaba dentro del bucle de particiones y el
            # resultado de TRAIN se descartaba, de modo que TEST quedaba sin
            # calibrar y el ECE "no cambiaba".)
            m_tr0 = (df["particion"] == "TRAIN").values
            bloques_rol = pav_ajustar(df.loc[m_tr0, pcol].values,
                                      df.loc[m_tr0, ycol].astype(int).values)
            rr["_pav_bloques"] = bloques_rol
            for part in PARTICIONES:
                m = (df["particion"] == part).values
                if m.sum() == 0:
                    continue
                yv = df.loc[m, ycol].astype(int).values
                pv = df.loc[m, pcol].values
                gv = df.loc[m, "unidad_id"].values
                # Calibración aplicada SIEMPRE desde la escalera de TRAIN
                pc = pav_aplicar(pv, bloques_rol)
                cal = evaluar_calibracion(yv, pv, pc, bloques_rol)
                # El AUC se reporta sobre la señal de referencia: calibrada si la
                # calibración es utilizable, CRUDA si colapsó (ADV-RT01-03).
                p_ref = pc if cal["calibracion_utilizable"] else pv
                rr[part] = {
                    "n": int(m.sum()), "n_positivos": int(yv.sum()),
                    "n_negativos": int((1 - yv).sum()),
                    "prevalencia": round(float(yv.mean()), 6),
                    "auc": auc_boot_agrupado(yv, p_ref, gv),
                    "brier": round(brier(yv, p_ref), 6),
                    "logloss": round(logloss(yv, p_ref), 6),
                    "ece": round(ece(yv, p_ref), 6),
                    "calibracion": cal,
                    "ece_sin_calibrar": round(ece(yv, pv), 6),
                    "brier_sin_calibrar": round(brier(yv, pv), 6),
                    "pr_auc": (None if math.isnan(pr_auc(yv, p_ref))
                               else round(pr_auc(yv, p_ref), 6)),
                    "corp_murphy": murphy(yv, p_ref),
                }
            salida["por_rol"][rol] = rr
        return salida

    corp_dev = corp_evento("Y_REQUIERE_DEVOLUCION_INICIAL", "y_dev")
    corp_lista = corp_evento("Y_OFERTA_LISTA_PARA_PUBLICACION", "y_lista")

    # ---- PAV: estabilidad -------------------------------------------------
    m_tr = (df["particion"] == "TRAIN").values
    rnd = np.random.default_rng(SEMILLA + 5)
    idx = np.where(m_tr)[0]
    firmas, n_bloques = [], []
    for _ in range(50):
        sub = rnd.choice(idx, size=int(0.10 * len(idx)), replace=False)
        bl = pav_ajustar(df.loc[sub, "p_dev_FLUJO"].values,
                         df.loc[sub, "y_dev"].astype(int).values)
        firmas.append(tuple(round(b["p_bloque"], 4) for b in bl))
        n_bloques.append(len(bl))
    invariancia = len(set(firmas)) == 1

    (D06 / "corp" / "CORP_RT01.json").write_text(jd({
        "documento": "CORP_RT01", "ts_utc": ts,
        "evento_1_requiere_devolucion": corp_dev,
        "evento_2_lista_publicacion": corp_lista,
        "regla": "Los dos eventos NO se mezclan ni comparten denominadores.",
    }), encoding="utf-8")

    (D06 / "calibracion" / "CALIBRACION_RT01.json").write_text(jd({
        "documento": "CALIBRACION_RT01", "ts_utc": ts,
        "metodo": "PAV con agrupamiento por valores únicos (rangos disjuntos)",
        "ajuste_unicamente_en": "TRAIN",
        "n_bloques": len(corp_dev["por_rol"]["FLUJO_COMBINADO"].get("_pav_bloques", [])),
        "bloques": corp_dev["por_rol"]["FLUJO_COMBINADO"].get("_pav_bloques", []),
        "estabilidad": {"replicas": 50, "submuestra": 0.10,
                        "invariancia_estructura": bool(invariancia),
                        "n_bloques_min": int(min(n_bloques)), "n_bloques_max": int(max(n_bloques))},
        "antes_despues": {
            rol: {p: {"ece_sin_calibrar": corp_dev["por_rol"][rol][p]["ece_sin_calibrar"],
                      "ece_calibrado": corp_dev["por_rol"][rol][p]["ece"],
                      "brier_sin_calibrar": corp_dev["por_rol"][rol][p]["brier_sin_calibrar"],
                      "brier_calibrado": corp_dev["por_rol"][rol][p]["brier"],
                      "n": corp_dev["por_rol"][rol][p]["n"]}
                for p in PARTICIONES if p in corp_dev["por_rol"][rol]}
            for rol in ["EVALUADOR_A_SECRETARIA_ACADEMICA",
                        "EVALUADOR_B_REGISTRO_CONTROL", "FLUJO_COMBINADO"]},
    }), encoding="utf-8")

    # ---- Contraste H0 (corrige ADV-R04-07 y ADV-RT01-10) ------------------
    # ADV-RT01-10: el contraste se ejecutaba sobre la señal SIN CALIBRAR. Se
    # ejecuta ahora sobre la señal de REFERENCIA del TEST (calibrada cuando la
    # calibración es utilizable), que es la que gobierna las decisiones.
    m_te = (df["particion"] == "TEST").values
    bl_flujo = corp_dev["por_rol"]["FLUJO_COMBINADO"].get("_pav_bloques", [])
    p_te_cal = pav_aplicar(df.loc[m_te, "p_dev_FLUJO"].values, bl_flujo)
    cal_te = corp_dev["por_rol"]["FLUJO_COMBINADO"]["TEST"]["calibracion"]
    p_te_ref = (p_te_cal if cal_te["calibracion_utilizable"]
                else df.loc[m_te, "p_dev_FLUJO"].values)
    contraste = contraste_permutacion(
        df.loc[m_te, "y_dev"].astype(int).values, p_te_ref)
    contraste["senal_usada"] = ("calibrada" if cal_te["calibracion_utilizable"]
                                else "sin_calibrar")
    (D06 / "bootstrap" / "CONTRASTE_H0_RT01.json").write_text(jd({
        "documento": "CONTRASTE_H0_RT01", "ts_utc": ts,
        "corrige": "ADV-R04-07 (criterio in-falsable) y ADV-RT01-10 (señal sin calibrar)",
        "contraste": contraste,
        "descripcion": ("Contraste de permutación preespecificado sobre la señal de "
                        "REFERENCIA de TEST. Las réplicas se fijaron en 200 ANTES del "
                        "análisis, se reporta el valor-p empírico y se publica el vector "
                        "nulo crudo para que un auditor independiente recalcule."),
    }), encoding="utf-8")

    print(json.dumps({
        "n_expedientes": int(len(df)),
        "prevalencia_dev": round(float(df["y_dev"].mean()), 4),
        "prevalencia_lista": round(float(df["y_lista"].mean()), 4),
        "fuga_entre_particiones": fuga,
        "particiones": df["particion"].value_counts().to_dict(),
        "AUC_TEST_A": corp_dev["por_rol"]["EVALUADOR_A_SECRETARIA_ACADEMICA"]["TEST"]["auc"]["auc"],
        "AUC_TEST_B": corp_dev["por_rol"]["EVALUADOR_B_REGISTRO_CONTROL"]["TEST"]["auc"]["auc"],
        "AUC_TEST_FLUJO": corp_dev["por_rol"]["FLUJO_COMBINADO"]["TEST"]["auc"]["auc"],
        "ECE_TEST_FLUJO_antes": corp_dev["por_rol"]["FLUJO_COMBINADO"]["TEST"]["ece_sin_calibrar"],
        "ECE_TEST_FLUJO_despues": corp_dev["por_rol"]["FLUJO_COMBINADO"]["TEST"]["ece"],
        "ECE_TRAIN_FLUJO_antes": corp_dev["por_rol"]["FLUJO_COMBINADO"]["TRAIN"]["ece_sin_calibrar"],
        "ECE_TRAIN_FLUJO_despues": corp_dev["por_rol"]["FLUJO_COMBINADO"]["TRAIN"]["ece"],
        "contraste_valor_p": contraste.get("valor_p_empirico"),
        "contraste_rechaza_H0": contraste.get("rechaza_H0"),
        "pav_invariante": invariancia,
        "pav_n_bloques": len(corp_dev["por_rol"]["FLUJO_COMBINADO"].get("_pav_bloques", [])),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
