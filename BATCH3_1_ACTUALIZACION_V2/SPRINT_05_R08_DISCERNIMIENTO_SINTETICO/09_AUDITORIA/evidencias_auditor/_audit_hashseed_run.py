"""Auditoria R08: no reproducibilidad entre procesos por PYTHONHASHSEED."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))

from engines.r08.pipeline import ejecutar_pipeline_r08  # noqa: E402

r = ejecutar_pipeline_r08(
    escenario="A_IDEAL_CONTROLADO", semilla=20261208,
    n_unidades_por_periodo=2000, n_replicas_bootstrap=200,
    conservar_vector_bootstrap=False,
)
v = r.pasos["PASO_10_ITERACION_GOBERNANZA"]["veredicto_objetivo"]
print(json.dumps({
    "PYTHONHASHSEED": os.environ.get("PYTHONHASHSEED", "(no fijado)"),
    "hash_resultado": r.hash_resultado,
    "hash_referencia": r.pasos["PASO_04_REFERENCIA_SINTETICA"]["hash_referencia"],
    "pesos": [round(w, 8) for w in r.pasos["PASO_07_PESOS_Y_COMBINACION"]["pesos"]],
    "umbral": r.pasos["PASO_08_EVALUACION_CORP"]["umbral_decision"]["umbral_seleccionado"],
    "auc_roc": v["metricas_puntuales"]["auc_roc"],
    "balanced_accuracy": v["metricas_puntuales"]["balanced_accuracy"],
    "macro_f1": v["metricas_puntuales"]["macro_f1"],
    "objetivo_alcanzado": v["objetivo_alcanzado"],
    "ic95_ba_inf": v["ic95_agrupado"]["balanced_accuracy"]["ic95_inferior"],
    "auc_j1": r.pasos["PASO_05_JUECES_ARTIFICIALES"]["analisis"]["por_juez"][
        "J1_IDENTIFICACION_CONTENIDO"]["auc_contra_referencia"],
}, ensure_ascii=False))
