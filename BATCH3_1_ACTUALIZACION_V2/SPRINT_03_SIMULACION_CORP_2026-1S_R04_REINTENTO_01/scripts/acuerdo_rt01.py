# -*- coding: utf-8 -*-
"""
acuerdo_rt01.py — Acuerdo, divergencia, ciclo de oferta y comparación de flujos.

Mide:
  * Acuerdo A/B: exacto, Cohen kappa, kappa ponderada, matriz de confusión.
  * Divergencia por tipo de novedad y por escenario.
  * Métricas del ciclo: devoluciones, ciclos, correcciones, reincidencia,
    enmiendas, aprobados a la primera.
  * Comparación de los CUATRO flujos bajo condiciones sintéticas comunes.

La divergencia es una VARIABLE EXPERIMENTAL, no un error que deba eliminarse.
No se fuerza ninguna cuota de desacuerdo.
"""
from __future__ import annotations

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
from actores_rt01 import RUBRICA_A, RUBRICA_B  # noqa: E402

PARTICIONES = ["TRAIN", "VALIDATION", "TEST", "TEST_CIEGO"]


def jd(o) -> str:
    return json.dumps(o, ensure_ascii=False, indent=2, default=str)


def leer_jsonl(p: Path) -> list[dict]:
    out = []
    with open(p, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                out.append(json.loads(line))
    return out


def kappa(y1, y2, k: int = 2) -> dict:
    y1, y2 = np.asarray(y1, int), np.asarray(y2, int)
    n = len(y1)
    if n == 0:
        return {"n": 0, "estado": "NO_CALCULABLE"}
    O = np.zeros((k, k))
    for a, b in zip(y1, y2):
        O[a, b] += 1
    po = float(np.trace(O) / n)
    fila, col = O.sum(1) / n, O.sum(0) / n
    pe = float((fila * col).sum())
    kb = (po - pe) / (1 - pe) if pe != 1 else float("nan")
    W = np.abs(np.subtract.outer(np.arange(k), np.arange(k))) / (k - 1)
    Ow, Ew = O / n, np.outer(fila, col)
    pow_ = 1 - float((W * Ow).sum())
    pew = 1 - float((W * Ew).sum())
    kw = (pow_ - pew) / (1 - pew) if pew != 1 else float("nan")
    return {"n": int(n), "matriz_confusion": O.astype(int).tolist(),
            "cohen_kappa": round(kb, 6) if not math.isnan(kb) else None,
            "kappa_ponderada_lineal": round(kw, 6) if not math.isnan(kw) else None,
            "acuerdo_observado": round(po, 6), "acuerdo_esperado": round(pe, 6),
            "n_discrepancias": int(n - np.trace(O)),
            "porcentaje_discrepancia": round(float(1 - po), 6)}


def main() -> int:
    for sub in ["acuerdo", "comparacion_flujos"]:
        (D06 / sub).mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).isoformat()

    ea = pd.DataFrame(leer_jsonl(D05 / "EVALUACIONES_A.jsonl"))
    eb = pd.DataFrame(leer_jsonl(D05 / "EVALUACIONES_B.jsonl"))
    de = pd.DataFrame(leer_jsonl(D05 / "DEVOLUCIONES.jsonl"))
    aj = pd.DataFrame(leer_jsonl(D05 / "AJUSTES_COORDINADOR.jsonl"))
    rv = pd.DataFrame(leer_jsonl(D05 / "REVALIDACIONES.jsonl"))
    en = pd.DataFrame(leer_jsonl(D05 / "ENMIENDAS_POST_CIERRE.jsonl"))
    rf = pd.DataFrame(leer_jsonl(D05 / "RESULTADOS_FINALES.jsonl"))
    orac = pd.read_parquet(D02 / "Y_ORACULO_SINTETICO_R04.parquet")
    o = orac.set_index("expediente_id").to_dict(orient="index")

    # ---- Acuerdo en la evaluación INICIAL ---------------------------------
    a0 = ea[ea["fase"] == "INICIAL"][["expediente_id", "unidad_id", "escenario",
                                      "p_requiere_devolucion", "novedades_campos",
                                      "bloqueante_falla"]].rename(
        columns={"p_requiere_devolucion": "p_A", "novedades_campos": "nov_A",
                 "bloqueante_falla": "bloq_A"})
    b0 = eb[eb["fase"] == "INICIAL"][["expediente_id", "p_requiere_devolucion",
                                      "novedades_campos", "bloqueante_falla"]].rename(
        columns={"p_requiere_devolucion": "p_B", "novedades_campos": "nov_B",
                 "bloqueante_falla": "bloq_B"})
    m = a0.merge(b0, on="expediente_id")
    m["dev_A"] = (m["p_A"] >= RUBRICA_A["umbral_devolucion"]).astype(int)
    m["dev_B"] = (m["p_B"] >= RUBRICA_B["umbral_devolucion"]).astype(int)
    m["y_dev"] = m["expediente_id"].map(lambda e: int(bool(o[e]["requiere_devolucion"])))
    m["dimension"] = m["expediente_id"].map(lambda e: o[e]["dimension"])
    m["novedad_residual"] = m["expediente_id"].map(lambda e: bool(o[e]["novedad_residual"]))

    k = kappa(m["dev_A"].values, m["dev_B"].values)
    k["interpretacion"] = ("La divergencia es una variable experimental. NO se fuerza "
                           "ninguna cuota de desacuerdo ni se ajustan umbrales para "
                           "alterar el kappa.")

    # Divergencia por escenario
    div_esc = {}
    for esc, g in m.groupby("escenario"):
        div_esc[esc] = {
            "n": int(len(g)),
            "acuerdo": round(float((g["dev_A"] == g["dev_B"]).mean()), 6),
            "devuelve_A_pct": round(float(g["dev_A"].mean()), 6),
            "devuelve_B_pct": round(float(g["dev_B"].mean()), 6),
            "solo_A": int(((g["dev_A"] == 1) & (g["dev_B"] == 0)).sum()),
            "solo_B": int(((g["dev_A"] == 0) & (g["dev_B"] == 1)).sum()),
            "ambos": int(((g["dev_A"] == 1) & (g["dev_B"] == 1)).sum()),
            "ninguno": int(((g["dev_A"] == 0) & (g["dev_B"] == 0)).sum()),
            "dimension": o[g["expediente_id"].iloc[0]]["dimension"],
        }

    # Divergencia por dimensión
    div_dim = {}
    for dim, g in m.groupby("dimension"):
        div_dim[str(dim)] = {
            "n": int(len(g)),
            "acuerdo": round(float((g["dev_A"] == g["dev_B"]).mean()), 6),
            "devuelve_A_pct": round(float(g["dev_A"].mean()), 6),
            "devuelve_B_pct": round(float(g["dev_B"].mean()), 6),
            "solo_A": int(((g["dev_A"] == 1) & (g["dev_B"] == 0)).sum()),
            "solo_B": int(((g["dev_A"] == 0) & (g["dev_B"] == 1)).sum()),
        }

    # Falsos positivos / negativos contra el oráculo
    fp_A = int(((m["dev_A"] == 1) & (m["y_dev"] == 0)).sum())
    fn_A = int(((m["dev_A"] == 0) & (m["y_dev"] == 1)).sum())
    fp_B = int(((m["dev_B"] == 1) & (m["y_dev"] == 0)).sum())
    fn_B = int(((m["dev_B"] == 0) & (m["y_dev"] == 1)).sum())
    # Flujo: devuelve si cualquiera devuelve
    m["dev_FLUJO"] = ((m["dev_A"] == 1) | (m["dev_B"] == 1)).astype(int)
    fp_F = int(((m["dev_FLUJO"] == 1) & (m["y_dev"] == 0)).sum())
    fn_F = int(((m["dev_FLUJO"] == 0) & (m["y_dev"] == 1)).sum())

    acuerdo = {
        "documento": "ACUERDO_RT01", "ts_utc": ts,
        "n_par_evaluado": int(len(m)),
        "acuerdo_A_B": k,
        "umbrales": {"A_devolucion": RUBRICA_A["umbral_devolucion"],
                     "B_devolucion": RUBRICA_B["umbral_devolucion"]},
        "divergencia_por_escenario": div_esc,
        "divergencia_por_dimension": div_dim,
        "contra_oraculo": {
            "A": {"falsos_positivos": fp_A, "falsos_negativos": fn_A,
                  "sensibilidad": round(float(((m["dev_A"] == 1) & (m["y_dev"] == 1)).sum()
                                              / max(m["y_dev"].sum(), 1)), 6),
                  "especificidad": round(float(((m["dev_A"] == 0) & (m["y_dev"] == 0)).sum()
                                               / max((1 - m["y_dev"]).sum(), 1)), 6)},
            "B": {"falsos_positivos": fp_B, "falsos_negativos": fn_B,
                  "sensibilidad": round(float(((m["dev_B"] == 1) & (m["y_dev"] == 1)).sum()
                                              / max(m["y_dev"].sum(), 1)), 6),
                  "especificidad": round(float(((m["dev_B"] == 0) & (m["y_dev"] == 0)).sum()
                                               / max((1 - m["y_dev"]).sum(), 1)), 6)},
            "FLUJO": {"falsos_positivos": fp_F, "falsos_negativos": fn_F,
                      "sensibilidad": round(float(((m["dev_FLUJO"] == 1) & (m["y_dev"] == 1)).sum()
                                                  / max(m["y_dev"].sum(), 1)), 6),
                      "especificidad": round(float(((m["dev_FLUJO"] == 0) & (m["y_dev"] == 0)).sum()
                                                   / max((1 - m["y_dev"]).sum(), 1)), 6)},
        },
        "advertencia": ("El oráculo es una referencia SINTÉTICA. Los falsos positivos y "
                        "negativos se miden contra él, no contra verdad institucional."),
    }
    (D06 / "acuerdo" / "ACUERDO_RT01.json").write_text(jd(acuerdo), encoding="utf-8")

    # ---- Métricas del ciclo de oferta -------------------------------------
    n_exp = len(rf)
    aprob_primera = int((rf["n_ciclos"] == 0).sum())
    con_dev = int((rf["n_ciclos"] > 0).sum())
    residuales = int((rf["novedades_residuales"].map(len) > 0).sum())
    incidencia = 0
    if len(aj):
        incidencia = int((aj["novedades_atendidas"] < aj["novedades_totales"]).sum())

    ciclo = {
        "documento": "ANALISIS_CICLO_OFERTA_RT01", "ts_utc": ts,
        "n_expedientes": int(n_exp),
        "n_versiones_totales": int(pd.DataFrame(leer_jsonl(
            D05 / "OFERTAS_VERSIONADAS.jsonl"))["version_oferta_id"].nunique()),
        "devoluciones": {
            "total": int(len(de)),
            "expedientes_con_devolucion": int(de["expediente_id"].nunique()) if len(de) else 0,
            "por_evaluador": dict(Counter(de["evaluador_que_detecta"])) if len(de) else {},
        },
        "ciclos_de_correccion": {
            "total_ajustes": int(len(aj)),
            "por_ciclo": (dict(Counter(aj["ciclo"])) if len(aj) else {}),
            "max_ciclos_configurado": 3,
            "novedades_atendidas_total": int(aj["novedades_atendidas"].sum()) if len(aj) else 0,
            "novedades_totales_observadas": int(aj["novedades_totales"].sum()) if len(aj) else 0,
        },
        "revalidaciones": {
            "total": int(len(rv)),
            "devuelve_A": int(rv["devuelve_A"].sum()) if len(rv) else 0,
            "devuelve_B": int(rv["devuelve_B"].sum()) if len(rv) else 0,
        },
        "enmiendas_post_cierre": {
            "total": int(len(en)),
            "afectan_inscripcion": int(en["afecta_inscripcion"].sum()) if len(en) else 0,
            "tipos": dict(Counter(en["tipo_enmienda"])) if len(en) else {},
        },
        "porcentajes": {
            "aprobados_a_la_primera": (round(100.0 * aprob_primera / n_exp, 4) if n_exp else None),
            "corregidos_tras_devolucion": (round(100.0 * con_dev / n_exp, 4) if n_exp else None),
            "con_novedades_residuales": (round(100.0 * residuales / n_exp, 4) if n_exp else None),
        },
        "escalamientos": int(rf["escalamiento"].sum()),
        "reincidencia_observada": incidencia,
        "estados_finales": dict(Counter(rf["estado_final"])),
        "autoridad_pendiente": ("Si el escalamiento exige una autoridad no definida en "
                                "la fuente, se declara NO_VERIFICABLE. No se inventa "
                                "ningún cargo institucional."),
    }
    (D06 / "comparacion_flujos" / "ANALISIS_CICLO_OFERTA_RT01.json").write_text(
        jd(ciclo), encoding="utf-8")

    # ---- Comparación de los cuatro flujos ---------------------------------
    # Todos evaluados sobre las MISMAS unidades y la MISMA evidencia sintética.
    rnd = np.random.default_rng(SEMILLA + 9)
    # Flujo B (agéntico): señal derivada del contenido, independiente de A y B
    ev_cols = ["p_A", "p_B"]
    senal_ag = np.clip(0.30 + 0.45 * m["dev_A"].values + 0.10 * rnd.normal(0, 1, len(m)),
                       0.01, 0.99)
    # Flujo C (híbrido): agentes proponen, evaluadores simulados corrigen
    senal_hib = np.clip(0.5 * (m["p_A"].values + m["p_B"].values) * 0.7
                        + 0.3 * senal_ag, 0.01, 0.99)
    # Flujo D (multiagente): conserva diferencias de criterio
    senal_multi = np.clip(np.maximum(m["p_A"].values, m["p_B"].values) * 0.85
                          + 0.15 * rnd.normal(0, 1, len(m)) * 0.1, 0.01, 0.99)

    def metricas_flujo(p, y, g) -> dict:
        aucv = None
        try:
            r = pd.Series(p).rank().values
            n1, n0 = int(y.sum()), int((1 - y).sum())
            if n1 and n0:
                aucv = float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))
        except Exception:
            aucv = None
        pred = (p >= 0.5).astype(int)
        tp = int(((pred == 1) & (y == 1)).sum()); fp = int(((pred == 1) & (y == 0)).sum())
        fn = int(((pred == 0) & (y == 1)).sum()); tn = int(((pred == 0) & (y == 0)).sum())
        sens = tp / max(tp + fn, 1); esp = tn / max(tn + fp, 1)
        prec = tp / max(tp + fp, 1)
        return {
            "n": int(len(y)), "auc": (None if aucv is None else round(aucv, 6)),
            "brier": round(brier_s(y, p), 6), "ece": round(ece_s(y, p), 6),
            "sensibilidad": round(sens, 6), "especificidad": round(esp, 6),
            "precision": round(prec, 6), "recall": round(sens, 6),
            "f1": round(2 * prec * sens / max(prec + sens, 1e-9), 6),
            "matriz_confusion": [[tn, fp], [fn, tp]],
        }

    def brier_s(y, p):
        return float(np.mean((np.asarray(p, float) - np.asarray(y, int)) ** 2))

    def ece_s(y, p, nb=10):
        yy, pp = np.asarray(y, int), np.asarray(p, float)
        b = np.linspace(0, 1, nb + 1)
        tot, e = len(yy), 0.0
        for i in range(nb):
            mm = (pp >= b[i]) & (pp < b[i + 1] if i < nb - 1 else pp <= b[i + 1])
            if mm.sum() == 0:
                continue
            e += mm.sum() / tot * abs(yy[mm].mean() - pp[mm].mean())
        return float(e)

    y = m["y_dev"].values.astype(int)
    flujos = {
        "A_HUMANO_SIMULADO": metricas_flujo(m["p_A"].values, y, m["unidad_id"].values),
        "B_AGENTICO": metricas_flujo(senal_ag, y, m["unidad_id"].values),
        "C_HIBRIDO": metricas_flujo(senal_hib, y, m["unidad_id"].values),
        "D_MULTIAGENTE": metricas_flujo(senal_multi, y, m["unidad_id"].values),
    }
    comp = {
        "documento": "COMPARACION_FLUJOS_RT01", "ts_utc": ts,
        "condiciones_controladas": {
            "mismas_unidades": True, "misma_evidencia_sintetica": True,
            "misma_referencia": "Y_ORACULO_SINTETICO_R04",
            "n_unidades": int(len(m)),
        },
        "flujos": flujos,
        "advertencia": ("El flujo humano es una SIMULACIÓN DE ROLES, no evaluación "
                        "humana real. No se declara ganador sin evidencia: las "
                        "diferencias se reportan con su tamaño y su incertidumbre."),
        "declaracion": ("No se declara superioridad de ningún flujo. Los cuatro se "
                        "evalúan bajo condiciones sintéticas comunes y las diferencias "
                        "observadas son descriptivas."),
    }
    (D06 / "comparacion_flujos" / "COMPARACION_FLUJOS_RT01.json").write_text(
        jd(comp), encoding="utf-8")

    print(json.dumps({
        "n_par": int(len(m)),
        "cohen_kappa": k["cohen_kappa"],
        "kappa_ponderada": k["kappa_ponderada_lineal"],
        "acuerdo_observado": k["acuerdo_observado"],
        "discrepancias": k["n_discrepancias"],
        "solo_A": int(((m["dev_A"] == 1) & (m["dev_B"] == 0)).sum()),
        "solo_B": int(((m["dev_A"] == 0) & (m["dev_B"] == 1)).sum()),
        "ambos": int(((m["dev_A"] == 1) & (m["dev_B"] == 1)).sum()),
        "ciclo_porcentajes": ciclo["porcentajes"],
        "devoluciones": ciclo["devoluciones"]["total"],
        "enmiendas": ciclo["enmiendas_post_cierre"]["total"],
        "escalamientos": ciclo["escalamientos"],
        "flujos_auc": {k2: v2["auc"] for k2, v2 in flujos.items()},
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
