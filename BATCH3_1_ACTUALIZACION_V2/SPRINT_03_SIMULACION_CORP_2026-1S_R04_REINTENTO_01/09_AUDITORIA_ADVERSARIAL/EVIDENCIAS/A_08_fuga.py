# -*- coding: utf-8 -*-
"""
A_08_fuga.py — Fuga entre versiones/particiones, y coherencia del oraculo.

Ataques:
  * Ninguna unidad en dos particiones (recalculo independiente desde el parquet).
  * Ninguna UNIDAD_TOKEN en dos particiones y ninguna version compartida.
  * Coherencia entre la definicion declarada del oraculo y su derivacion real.
  * ¿El evento Y_OFERTA_LISTA_PARA_PUBLICACION depende del flujo o del escenario?
  * ¿El escenario E09 (requiere_devolucion=False) genera devoluciones igualmente?
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

RT = Path(__file__).resolve().parents[2]
D02 = RT / "02_ESCENARIOS_SINTETICOS"
D05 = RT / "05_EJECUCIONES"
D06 = RT / "06_ESTADISTICA"
SCRIPTS = RT / "scripts"
sys.path.insert(0, str(SCRIPTS))
from actores_rt01 import RUBRICA_A, RUBRICA_B  # noqa

salida: dict = {}
prob = pd.read_parquet(D06 / "probabilidades" / "PROBABILIDADES_RT01.parquet")

# ---- 1. Fuga entre particiones --------------------------------------------
g = prob.groupby("unidad_id")["particion"].nunique()
salida["fuga_unidades_en_2_particiones"] = int((g > 1).sum())
salida["n_unidades"] = int(prob["unidad_id"].nunique())
salida["n_expedientes"] = int(prob["expediente_id"].nunique())
salida["unidad_igual_expediente"] = bool(
    (prob["unidad_id"] == prob["expediente_id"]).all())
salida["particiones"] = prob["particion"].value_counts().to_dict()

# Fuga por EXPEDIENTE (no solo por unidad)
g2 = prob.groupby("expediente_id")["particion"].nunique()
salida["fuga_expedientes_en_2_particiones"] = int((g2 > 1).sum())

# Fuga entre VERSIONES: todas las versiones de un expediente en la misma particion
vers = [json.loads(l) for l in open(D05 / "OFERTAS_VERSIONADAS.jsonl", encoding="utf-8") if l.strip()]
vd = pd.DataFrame(vers)
part_de = prob.set_index("expediente_id")["particion"].to_dict()
vd["particion"] = vd["expediente_id"].map(part_de)
gv = vd.groupby("expediente_id")["particion"].nunique()
salida["fuga_versiones_en_2_particiones"] = int((gv > 1).sum())
salida["n_versiones_mapeadas"] = int(vd["particion"].notna().sum())

# Fuga entre conjuntos de EVALUACION: la particion se asigna por unidad y las
# reevaluaciones usan el mismo expediente -> mismo grupo.
salida["nota_fuga"] = (
    "La particion se asigna por unidad_id y cada expediente == una unidad. Como "
    "todas las versiones comparten expediente_id/unidad_id, no hay fuga entre "
    "versiones ni entre particiones.")

# ---- 2. Coherencia del oraculo --------------------------------------------
orac = pd.read_parquet(D02 / "Y_ORACULO_SINTETICO_R04.parquet")
reglas = json.loads((D02 / "REGLAS_GENERACION_ESCENARIOS.json").read_text(encoding="utf-8"))
esc = reglas["escenarios"]

# ¿requiere_devolucion del oraculo coincide con la regla declarada?
mal = []
for _, r in orac.iterrows():
    esperado = esc[r["escenario"]]["requiere_devolucion"]
    if bool(r["requiere_devolucion"]) != bool(esperado):
        mal.append(r["expediente_id"])
salida["oraculo_requiere_devolucion_coherente"] = len(mal) == 0
salida["oraculo_incoherencias"] = len(mal)

# ¿novedad_residual coincide con la regla declarada (corregible)?
mal2 = []
for _, r in orac.iterrows():
    e = esc[r["escenario"]]
    nov = bool(e["novedad"])
    corr = e["corregible"]
    if not nov:
        esperado_res = False
    else:
        esperado_res = corr is not True
    if bool(r["novedad_residual"]) != esperado_res:
        mal2.append({"exp": r["expediente_id"], "esc": r["escenario"],
                     "corregible": str(corr), "residual_obs": bool(r["novedad_residual"]),
                     "residual_esperado": esperado_res})
salida["oraculo_novedad_residual_coherente"] = len(mal2) == 0
salida["oraculo_novedad_residual_incoherencias"] = len(mal2)
salida["ejemplos_incoherencia_residual"] = mal2[:5]

# ---- 3. El evento 2 depende de la regla declarada, no del flujo -----------
salida["evento2_por_escenario"] = {
    k: {"n": int((orac["escenario"] == k).sum()),
        "residual": int(orac.loc[orac["escenario"] == k, "novedad_residual"].sum()),
        "requiere_dev": int(orac.loc[orac["escenario"] == k, "requiere_devolucion"].sum())}
    for k in sorted(esc)}

# ¿El evento 2 puede predecirse desde el flujo? AUC de p_dev_FLUJO sobre y_lista
from estadistica_rt01 import auc  # noqa
prob["y_lista"] = prob["expediente_id"].map(
    orac.set_index("expediente_id")["novedad_residual"].to_dict())
prob["y_lista"] = ~prob["y_lista"].astype(bool)
m_te = (prob["particion"] == "TEST").values
salida["auc_evento2_TEST_FLUJO"] = round(
    auc(prob.loc[m_te, "y_lista"].astype(int).values,
        prob.loc[m_te, "p_dev_FLUJO"].values), 6)

# ---- 4. Matriz de contingencia flujo vs oraculo (evento 1) ---------------
da = (prob["p_dev_A"] >= RUBRICA_A["umbral_devolucion"]).astype(int)
db = (prob["p_dev_B"] >= RUBRICA_B["umbral_devolucion"]).astype(int)
flujo = (da | db).astype(int)
y = prob["y_dev"].astype(int)
salida["flujo_vs_oraculo_evento1"] = {
    "tp": int(((flujo == 1) & (y == 1)).sum()),
    "fp": int(((flujo == 1) & (y == 0)).sum()),
    "fn": int(((flujo == 0) & (y == 1)).sum()),
    "tn": int(((flujo == 0) & (y == 0)).sum()),
    "exactitud": round(float((flujo == y).mean()), 6),
    "tasa_positivos_flujo": round(float(flujo.mean()), 6),
    "tasa_positivos_oraculo": round(float(y.mean()), 6),
}

# ---- 5. La devolucion se decide por el FLUJO, no por el oraculo ----------
devs = [json.loads(l) for l in open(D05 / "DEVOLUCIONES.jsonl", encoding="utf-8") if l.strip()]
dev_exp = {d["expediente_id"] for d in devs}
salida["devoluciones_vs_oraculo"] = {
    "n_expedientes_con_devolucion": len(dev_exp),
    "oraculo_positivos": int(y.sum()),
    "coinciden": len(dev_exp) == int((y == 1).sum()),
    "flujo_predice_positivo": int((flujo == 1).sum()),
    "nota": ("Si el numero de expedientes con devolucion coincide con los positivos "
             "del oraculo pero el flujo tiene otro numero de positivos, la simulacion "
             "esta usando el oraculo para decidir (fuga de la referencia al flujo)."),
}
# ¿El numero de devoluciones por expediente coincide con el flujo?
cnt_dev = Counter(d["expediente_id"] for d in devs)
salida["devoluciones_por_expediente_max"] = max(cnt_dev.values()) if cnt_dev else 0
salida["distribucion_ciclos_devolucion"] = dict(Counter(cnt_dev.values()))

print(json.dumps(salida, ensure_ascii=False, indent=2, default=str))
Path(__file__).with_name("A_08_fuga.salida.json").write_text(
    json.dumps(salida, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
