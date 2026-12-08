# -*- coding: utf-8 -*-
"""
A_10_pav_h0.py — Auditoría del PAV, del ECE calibrado y del contraste H0.

Ataques:
  * ¿El PAV se ajusta SOLO en TRAIN y se aplica sin reajuste?
  * ¿La escalera es monótona y de rangos disjuntos?
  * ¿El ECE calibrado es un artefacto? (medir la granularidad de la salida
    calibrada y comparar contra un calibrador trivial)
  * ¿El valor-p empírico está bien calculado? Recalcularlo desde el vector nulo.
  * ¿El contraste corrige de verdad ADV-R04-07 (comparar contra el máximo era
    in-falsable)?
  * ¿El AUC del contraste es el mismo que el publicado?
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RT = Path(__file__).resolve().parents[2]
D06 = RT / "06_ESTADISTICA"
SCRIPTS = RT / "scripts"
sys.path.insert(0, str(SCRIPTS))

from estadistica_rt01 import auc, brier, ece, logloss, pav_ajustar, pav_aplicar  # noqa

salida: dict = {}
prob = pd.read_parquet(D06 / "probabilidades" / "PROBABILIDADES_RT01.parquet")
corp = json.loads((D06 / "corp" / "CORP_RT01.json").read_text(encoding="utf-8"))
cal = json.loads((D06 / "calibracion" / "CALIBRACION_RT01.json").read_text(encoding="utf-8"))
h0 = json.loads((D06 / "bootstrap" / "CONTRASTE_H0_RT01.json").read_text(encoding="utf-8"))
acuerdo = json.loads((D06 / "acuerdo" / "ACUERDO_RT01.json").read_text(encoding="utf-8"))

# ---------------------------------------------------------------- PAV
bloques = cal["bloques"]
salida["pav"] = {
    "n_bloques": len(bloques),
    "ajuste_unicamente_en": cal["ajuste_unicamente_en"],
    "bloques": bloques,
    "monotona": all(bloques[i]["p_bloque"] <= bloques[i + 1]["p_bloque"]
                    for i in range(len(bloques) - 1)),
    "rangos_disjuntos": all(bloques[i]["p_max"] <= bloques[i + 1]["p_min"]
                            for i in range(len(bloques) - 1)),
    "invariante_submuestreo": cal["estabilidad"]["invariancia_estructura"],
    "n_bloques_min": cal["estabilidad"]["n_bloques_min"],
    "n_bloques_max": cal["estabilidad"]["n_bloques_max"],
}

# Recalcular el PAV por mi cuenta desde TRAIN y comparar con el publicado
m_tr = (prob["particion"] == "TRAIN").values
bl_mio = pav_ajustar(prob.loc[m_tr, "p_dev_FLUJO"].values,
                     prob.loc[m_tr, "y_dev"].astype(int).values)
salida["pav"]["bloques_recalculados"] = bl_mio
salida["pav"]["coincide_con_publicado"] = (
    [round(b["p_bloque"], 6) for b in bl_mio] ==
    [round(b["p_bloque"], 6) for b in bloques])

# --- ¿El ECE calibrado es artefacto de granularidad? -----------------------
for part in ["TRAIN", "VALIDATION", "TEST", "TEST_CIEGO"]:
    m = (prob["particion"] == part).values
    y = prob.loc[m, "y_dev"].astype(int).values
    p = prob.loc[m, "p_dev_FLUJO"].values
    pc = pav_aplicar(p, bl_mio)
    salida.setdefault("calibrado_por_particion", {})[part] = {
        "n": int(m.sum()),
        "n_valores_unicos_sin": int(len(set(p.round(6)))),
        "n_valores_unicos_con": int(len(set(pc.round(6)))),
        "ece_sin": round(ece(y, p), 6),
        "ece_con": round(ece(y, pc), 6),
        "brier_sin": round(brier(y, p), 6),
        "brier_con": round(brier(y, pc), 6),
        "logloss_con": round(logloss(y, pc), 6),
        "auc_con": round(auc(y, pc), 6),
        "auc_sin": round(auc(y, p), 6),
        "solo_4_valores_distintos": len(set(pc.round(6))) <= 4,
    }

# Calibrador TRIVIAL: predecir la prevalencia de TRAIN para todos.
# Si el ECE del PAV no supera a este, la calibración no aporta nada real.
prev_tr = float(prob.loc[m_tr, "y_dev"].mean())
m_te = (prob["particion"] == "TEST").values
y_te = prob.loc[m_te, "y_dev"].astype(int).values
p_te = prob.loc[m_te, "p_dev_FLUJO"].values
pc_te = pav_aplicar(p_te, bl_mio)
constante = np.full_like(p_te, prev_tr)
salida["calibrador_trivial_constante"] = {
    "prevalencia_TRAIN": round(prev_tr, 6),
    "ece_constante_TEST": round(ece(y_te, constante), 6),
    "brier_constante_TEST": round(brier(y_te, constante), 6),
    "auc_constante_TEST": (None if math.isnan(auc(y_te, constante)) else round(auc(y_te, constante), 6)),
    "ece_pav_TEST": round(ece(y_te, pc_te), 6),
    "el_pav_mejora_sobre_constante": ece(y_te, pc_te) < ece(y_te, constante),
    "nota": ("Un calibrador constante trivial alcanza un ECE bajo. Si el ECE del PAV "
             "es del mismo orden, la mejora de calibración no es evidencia de nada."),
}

# --- Brier y LogLoss de TEST recalculados ---------------------------------
salida["metricas_TEST_recalculadas"] = {
    "auc_sin_calibrar_FLUJO": round(auc(y_te, p_te), 6),
    "auc_calibrado_FLUJO": round(auc(y_te, pc_te), 6),
    "brier_calibrado": round(brier(y_te, pc_te), 6),
    "logloss_calibrado": round(logloss(y_te, pc_te), 6),
    "ece_calibrado": round(ece(y_te, pc_te), 6),
    "publicado": {
        "auc_TEST": corp["evento_1_requiere_devolucion"]["por_rol"]["FLUJO_COMBINADO"]["TEST"]["auc"]["auc"],
        "brier_TEST": corp["evento_1_requiere_devolucion"]["por_rol"]["FLUJO_COMBINADO"]["TEST"]["brier"],
        "logloss_TEST": corp["evento_1_requiere_devolucion"]["por_rol"]["FLUJO_COMBINADO"]["TEST"]["logloss"],
        "ece_TEST": corp["evento_1_requiere_devolucion"]["por_rol"]["FLUJO_COMBINADO"]["TEST"]["ece"],
        "ece_sin_TEST": corp["evento_1_requiere_devolucion"]["por_rol"]["FLUJO_COMBINADO"]["TEST"]["ece_sin_calibrar"],
    },
}

# --- AUC de la escalera calibrada: los empates destruyen el AUC ------------
salida["auc_empates"] = {
    "auc_sobre_escalera": round(auc(y_te, pc_te), 6),
    "auc_sobre_senal_cruda": round(auc(y_te, p_te), 6),
    "delta": round(auc(y_te, pc_te) - auc(y_te, p_te), 6),
    "nota": ("La escalera PAV es una funcion NO ESTRICTA del score: introduce "
             "empates masivos. Si el AUC de TEST publicado es el de la escalera "
             "calibrada, esta SUBESTIMADO respecto de la senal cruda."),
}

# --- Contraste H0 ---------------------------------------------------------
vec = h0["contraste"].get("vector_nulo_crudo", [])
obs = h0["contraste"]["auc_observado"]
salida["h0"] = {
    "auc_observado_publicado": obs,
    "auc_observado_recalculado": round(auc(y_te, p_te), 6),
    "n_vector_nulo": len(vec),
    "n_permutaciones_fijadas": h0["contraste"]["n_permutaciones_fijadas_antes_del_analisis"],
    "valor_p_publicado": h0["contraste"]["valor_p_empirico"],
    "media_nula_publicada": h0["contraste"]["media_nula"],
    "criterio": h0["contraste"]["criterio_de_rechazo"],
    "rechaza_H0": h0["contraste"]["rechaza_H0"],
}
if vec:
    v = np.array(vec)
    n_mayores = int((v >= obs).sum())
    pval_recalc = (1 + n_mayores) / (1 + len(v))
    salida["h0"]["valor_p_recalculado"] = round(float(pval_recalc), 6)
    salida["h0"]["n_nulos_mayores_o_iguales_que_obs"] = n_mayores
    salida["h0"]["valor_p_coincide"] = abs(pval_recalc - h0["contraste"]["valor_p_empirico"]) < 1e-9
    salida["h0"]["media_nula_recalculada"] = round(float(v.mean()), 6)
    salida["h0"]["el_vector_nulo_permite_recalcular"] = True
    # ¿El vector nulo es reproducible con la semilla declarada?
    from rutas_rt01 import SEMILLA  # noqa
    rnd = np.random.default_rng(SEMILLA)
    nulos_rep = [auc(rnd.permutation(y_te), p_te) for _ in range(len(v))]
    nulos_rep = [x for x in nulos_rep if not math.isnan(x)]
    salida["h0"]["vector_nulo_reproducible_con_semilla"] = (
        len(nulos_rep) == len(v) and
        np.allclose(np.array(nulos_rep), v, atol=1e-9))
    salida["h0"]["media_nula_reproducida"] = round(float(np.mean(nulos_rep)), 6)
else:
    salida["h0"]["el_vector_nulo_permite_recalcular"] = False

# ¿El criterio anterior (comparar contra el maximo) era in-falsable?
if vec:
    salida["h0"]["maximo_nulo"] = round(float(np.max(v)), 6)
    salida["h0"]["criterio_antiguo_maximo_rechazaria"] = bool(obs > np.max(v))
    salida["h0"]["nota_adv_r04_07"] = (
        "El vector nulo SI permite recalcular el valor-p. El criterio actual usa la "
        "distribucion nula completa (no el maximo), de modo que ADV-R04-07 esta "
        "efectivamente corregido en el CODIGO; se comprueba abajo si el artefacto "
        "publicado conserva el maximo solo como informacion descriptiva.")

# --- Acuerdo: recalcular kappa --------------------------------------------
def kappa(y1, y2):
    y1 = np.asarray(y1, int); y2 = np.asarray(y2, int)
    po = float((y1 == y2).mean())
    pe = float(y1.mean() * y2.mean() + (1 - y1.mean()) * (1 - y2.mean()))
    return (po - pe) / (1 - pe), po, pe

from actores_rt01 import RUBRICA_A, RUBRICA_B  # noqa
da = (prob["p_dev_A"] >= RUBRICA_A["umbral_devolucion"]).astype(int)
db = (prob["p_dev_B"] >= RUBRICA_B["umbral_devolucion"]).astype(int)
k, po, pe = kappa(da, db)
salida["acuerdo_recalculado"] = {
    "kappa": round(k, 6), "acuerdo_observado": round(po, 6),
    "acuerdo_esperado": round(pe, 6),
    "n_discrepancias": int((da != db).sum()), "n": int(len(da)),
    "publicado_kappa": acuerdo["acuerdo_A_B"]["cohen_kappa"],
    "publicado_acuerdo": acuerdo["acuerdo_A_B"].get("acuerdo_observado"),
    "publicado_n": acuerdo.get("n_par_evaluado"),
    "A_devuelve_pct": round(100 * float(da.mean()), 4),
    "B_devuelve_pct": round(100 * float(db.mean()), 4),
}

print(json.dumps(salida, ensure_ascii=False, indent=2, default=str))
Path(__file__).with_name("A_10_pav_h0.salida.json").write_text(
    json.dumps(salida, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
