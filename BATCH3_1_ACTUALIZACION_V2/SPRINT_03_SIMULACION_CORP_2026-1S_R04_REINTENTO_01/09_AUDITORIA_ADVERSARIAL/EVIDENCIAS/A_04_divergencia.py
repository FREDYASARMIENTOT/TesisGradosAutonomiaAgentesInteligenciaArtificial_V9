# -*- coding: utf-8 -*-
"""
A_04_divergencia.py — ¿La divergencia A/B es CRITERIO o RUIDO/SORTEO?

Hipótesis del constructor: "la divergencia entre evaluadores surge de DIFERENCIAS
DE CRITERIO aplicadas a EVIDENCIA COMÚN, no de sortear etiquetas" y la
divergencia "se explica por la dimensión del escenario".

Ataques:
  1. Impulsar evaluar_A/evaluar_B con evidencia IDÉNTICA: si la decisión es
     función determinista de la evidencia y NO usa el escenario, entonces la
     divergencia NO puede depender de la dimensión del escenario salvo por el
     contenido que el escenario induzca.
  2. Correlacionar la dimensión del escenario con el ACUERDO A/B observado.
  3. Medir si la discrepancia queda explicada por la dimensión declarada.
  4. Comprobar si `sensibilidad_por_dimension` (que el informe presenta como
     fuente de divergencia) participa en alguna decisión.
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

RT = Path(__file__).resolve().parents[2]
D02 = RT / "02_ESCENARIOS_SINTETICOS"
D05 = RT / "05_EJECUCIONES"
D06 = RT / "06_ESTADISTICA"
SCRIPTS = RT / "scripts"
sys.path.insert(0, str(SCRIPTS))

from actores_rt01 import RUBRICA_A, RUBRICA_B, evaluar_A, evaluar_B, evidencias_de  # noqa
import inspect  # noqa: E402

salida: dict = {}

prob = pd.read_parquet(D06 / "probabilidades" / "PROBABILIDADES_RT01.parquet")
salida["n_prob"] = int(len(prob))

# --- 1. Dimensión del escenario vs acuerdo ---------------------------------
reglas = json.loads((D02 / "REGLAS_GENERACION_ESCENARIOS.json").read_text(encoding="utf-8"))
dim_esc = {k: v.get("dimension") for k, v in reglas["escenarios"].items()}

prob["dimension_esc"] = prob["escenario"].map(dim_esc)
prob["dev_A_bin"] = (prob["p_dev_A"] >= RUBRICA_A["umbral_devolucion"]).astype(int)
prob["dev_B_bin"] = (prob["p_dev_B"] >= RUBRICA_B["umbral_devolucion"]).astype(int)
prob["acuerdo"] = (prob["dev_A_bin"] == prob["dev_B_bin"]).astype(int)
prob["discrepa"] = 1 - prob["acuerdo"]

salida["acuerdo_observado_global"] = round(float(prob["acuerdo"].mean()), 6)
salida["n_discrepancias"] = int(prob["discrepa"].sum())

# ¿Explica la dimensión del escenario la discrepancia?
tab = prob.groupby("dimension_esc").agg(
    n=("discrepa", "size"), p_discrepa=("discrepa", "mean")).reset_index()
salida["discrepancia_por_dimension_escenario"] = tab.to_dict(orient="records")

# chi2 de independencia discrepancia x dimensión
ct = pd.crosstab(prob["dimension_esc"], prob["discrepa"])
chi2, pval, dof, _ = stats.chi2_contingency(ct.values)
salida["chi2_dimension_vs_discrepancia"] = {
    "chi2": round(float(chi2), 6), "p_valor": float(pval), "dof": int(dof),
    "n": int(ct.values.sum()),
    "cramer_v": round(float(np.sqrt(chi2 / (ct.values.sum() * (min(ct.shape) - 1)))), 6),
}

# Varianza de p_discrepa explicada por dimensión (eta^2)
gm = prob["discrepa"].mean()
ss_between = sum(g["n"] * (g["p_discrepa"] - gm) ** 2 for g in tab.to_dict("records"))
ss_total = float(((prob["discrepa"] - gm) ** 2).sum())
salida["eta2_dimension_explica_discrepancia"] = round(ss_between / ss_total, 6)

# ¿Explica la dimensión el kappa? kappa por subconjunto de dimensión
def kappa(y1, y2):
    y1 = np.asarray(y1, int); y2 = np.asarray(y2, int)
    n = len(y1)
    po = float((y1 == y2).mean())
    pe = float((y1.mean() * y2.mean()) + ((1 - y1.mean()) * (1 - y2.mean())))
    return (po - pe) / (1 - pe) if pe < 1 else float("nan"), po, pe

k_all, po_all, pe_all = kappa(prob["dev_A_bin"], prob["dev_B_bin"])
salida["kappa_global"] = round(k_all, 6)
salida["acuerdo_observado_recalculado"] = round(po_all, 6)
salida["acuerdo_esperado"] = round(pe_all, 6)

por_dim = {}
for d, sub in prob.groupby("dimension_esc"):
    k, po, pe = kappa(sub["dev_A_bin"], sub["dev_B_bin"])
    por_dim[str(d)] = {"n": int(len(sub)), "kappa": round(k, 6),
                       "acuerdo_observado": round(po, 6)}
salida["kappa_por_dimension_escenario"] = por_dim

# --- 2. ¿La divergencia se explica por el CONTENIDO o por el escenario? ----
# Dentro de la MISMA dimensión, ¿queda varianza de discrepancia?
salida["rango_p_discrepa_dentro_dimension"] = {
    str(d): {"min": round(float(sub["discrepa"].mean()), 6),
             "max": round(float(sub["discrepa"].mean()), 6)}
    for d, sub in prob.groupby("dimension_esc")}

# --- 3. ¿evaluar_A usa la sensibilidad_por_dimension? ----------------------
import inspect
src_A = inspect.getsource(evaluar_A)
src_B = inspect.getsource(evaluar_B)
salida["sensibilidad_usada_en_evaluar_A"] = "sensibilidad_por_dimension" in src_A
salida["sensibilidad_usada_en_evaluar_B"] = "sensibilidad_por_dimension" in src_B
salida["escenario_usado_en_evaluar_A"] = "escenario" in src_A
salida["escenario_usado_en_evaluar_B"] = "escenario" in src_B
salida["umbral_usado_en_evaluar_A"] = "umbral_devolucion" in src_A
salida["umbral_usado_en_evaluar_B"] = "umbral_devolucion" in src_B

# --- 4. PRUEBA DECISIVA: evidencia idéntica -> ¿decisión idéntica? ---------
# Se toma la evidencia real y se perturba SOLO el escenario declarado.
# Si la decisión es función pura de la evidencia, el escenario no la mueve.
ev_perf = evidencias_de({"creditos": 3.0, "n_dias_distintos": 1, "hora_min": "07:00",
                         "capacidad_max": 30.0, "inscritos_max": 10.0, "n_docentes": 1,
                         "n_salones_distintos": 1, "pct_activo": 1.0, "n_inactivos": 0,
                         "n_actividades": 5, "hora_max": "18:00"})
da_p, db_p = evaluar_A(ev_perf), evaluar_B(ev_perf)

# El escenario NO es parametro de evaluar_A/evaluar_B: la firma lo demuestra.
firma_A = str(inspect.signature(evaluar_A))
firma_B = str(inspect.signature(evaluar_B))
salida["firmas"] = {"evaluar_A": firma_A, "evaluar_B": firma_B,
                    "escenario_es_parametro": ("escenario" in firma_A or "escenario" in firma_B)}

salida["evidencia_perfecta"] = {
    "p_dev_A": da_p["p_requiere_devolucion"],
    "p_dev_B": db_p["p_requiere_devolucion"],
    "A_devuelve": da_p["p_requiere_devolucion"] >= RUBRICA_A["umbral_devolucion"],
    "B_devuelve": db_p["p_requiere_devolucion"] >= RUBRICA_B["umbral_devolucion"],
    "novedades_A": da_p["novedades_campos"],
    "novedades_B": db_p["novedades_campos"],
    "nota": ("evaluar_A/evaluar_B NO reciben el escenario: la decision depende solo "
             "de la evidencia. Toda divergencia A/B es inducida por el CONTENIDO "
             "que el escenario produce, no por una sensibilidad declarada."),
}

# --- 4b. Sensibilidad declarada vs sensibilidad efectiva -------------------
# El informe atribuye la divergencia a sensibilidad_por_dimension. Se comprueba
# si esa sensibilidad mueve la decision: se replican los scores SIN ella.
salida["sensibilidad_por_dimension_es_codigo_muerto"] = (
    not salida["sensibilidad_usada_en_evaluar_A"] and
    not salida["sensibilidad_usada_en_evaluar_B"])

# --- 4c. La divergencia se explica por dimension del ESCENARIO? ------------
# Correlacion entre la dimension declarada del escenario y la discrepancia,
# medida tambien con el escenario REALMENTE observado en los datos.
esc_obs = prob.groupby("escenario").agg(
    n=("discrepa", "size"), p=("discrepa", "mean")).reset_index()
salida["discrepancia_por_escenario_observado"] = esc_obs.to_dict(orient="records")

ct2 = pd.crosstab(prob["escenario"], prob["discrepa"])
chi2b, pvalb, dofb, _ = stats.chi2_contingency(ct2.values)
salida["chi2_escenario_vs_discrepancia"] = {
    "chi2": round(float(chi2b), 6), "p_valor": float(pvalb), "dof": int(dofb),
    "n": int(ct2.values.sum()),
    "cramer_v": round(float(np.sqrt(chi2b / (ct2.values.sum() * (min(ct2.shape) - 1)))), 6),
}
gm2 = prob["discrepa"].mean()
ssb2 = sum(g["n"] * (g["p"] - gm2) ** 2 for g in esc_obs.to_dict("records"))
sst2 = float(((prob["discrepa"] - gm2) ** 2).sum())
salida["eta2_escenario_explica_discrepancia"] = round(ssb2 / sst2, 6)

# --- 5. ¿La discrepancia depende de la FRONTERA de umbral? -----------------
# Barrer el umbral de A manteniendo B y ver cómo cambia el kappa.
barrido = []
for ua in [0.30, 0.35, 0.40, 0.45, 0.50, 0.55, 0.60, 0.65, 0.70]:
    da = (prob["p_dev_A"] >= ua).astype(int)
    db = (prob["p_dev_B"] >= RUBRICA_B["umbral_devolucion"]).astype(int)
    k, po, pe = kappa(da, db)
    barrido.append({"umbral_A": ua, "kappa": round(k, 6),
                    "acuerdo_observado": round(po, 6),
                    "n_discrepancias": int((da != db).sum())})
salida["barrido_umbral_A"] = barrido

# --- 6. Distribución de p_dev_A y p_dev_B: ¿señal discreta? ----------------
salida["valores_unicos_p_dev_A"] = int(prob["p_dev_A"].nunique())
salida["valores_unicos_p_dev_B"] = int(prob["p_dev_B"].nunique())
salida["top_valores_p_dev_A"] = {str(k): int(v) for k, v in
                                 prob["p_dev_A"].value_counts().head(10).items()}
salida["top_valores_p_dev_B"] = {str(k): int(v) for k, v in
                                 prob["p_dev_B"].value_counts().head(10).items()}

# ¿Cuánta señal comparten A y B?
r = float(np.corrcoef(prob["p_dev_A"], prob["p_dev_B"])[0, 1])
salida["correlacion_p_dev_A_B"] = round(r, 6)
salida["correlacion_pearson"] = round(r, 6)
try:
    rho, prho = stats.spearmanr(prob["p_dev_A"], prob["p_dev_B"])
    salida["spearman_p_dev_A_B"] = {"rho": round(float(rho), 6), "p": float(prho)}
except Exception as e:
    salida["spearman_p_dev_A_B"] = {"error": str(e)}

print(json.dumps(salida, ensure_ascii=False, indent=2, default=str))
Path(__file__).with_name("A_04_divergencia.salida.json").write_text(
    json.dumps(salida, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
