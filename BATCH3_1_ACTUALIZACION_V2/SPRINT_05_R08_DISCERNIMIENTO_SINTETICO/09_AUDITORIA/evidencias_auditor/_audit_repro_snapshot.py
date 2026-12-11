"""Auditoria R08: reproducibilidad bajo la revision CONGELADA (_audit_snapshot_r08).

Demuestra que hash() de str (aleatorizado por PYTHONHASHSEED) entra en la semilla
de los jueces y de los roles, y que por tanto el resultado cambia entre procesos
aunque la semilla declarada sea la misma.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))

# Se reemplaza el paquete vivo por el snapshot congelado.
import importlib  # noqa: E402

import engines.r08 as _vivo  # noqa: E402

_vivo.__path__ = [str(RAIZ / "_audit_snapshot_r08")]

from engines.r08.jueces import DEFINICIONES_JUECES_R08  # noqa: E402
from engines.r08.pipeline import ejecutar_pipeline_r08  # noqa: E402
from engines.r08.roles_humanos import DEFINICIONES_ROLES_R08  # noqa: E402

r = ejecutar_pipeline_r08(
    escenario="A_IDEAL_CONTROLADO", semilla=20261208,
    n_unidades_por_periodo=2000, n_replicas_bootstrap=200,
    conservar_vector_bootstrap=False,
)
v = r.pasos["PASO_10_ITERACION_GOBERNANZA"]["veredicto_objetivo"]
ging = r.pasos["PASO_07_PESOS_Y_COMBINACION"]
print(json.dumps({
    "PYTHONHASHSEED": os.environ.get("PYTHONHASHSEED", "NO_FIJADO"),
    "semilla_declarada": r.semilla,
    "semillas_jueces": {
        d.judge_id: 20261208 + (abs(hash(d.judge_id)) % 100000)
        for d in DEFINICIONES_JUECES_R08
    },
    "semillas_roles": {
        d.rol_id: 20261208 + (abs(hash(d.rol_id)) % 100000)
        for d in DEFINICIONES_ROLES_R08
    },
    "hash_referencia": r.pasos["PASO_04_REFERENCIA_SINTETICA"]["hash_referencia"],
    "hash_resultado": r.hash_resultado,
    "pesos": [round(w, 8) for w in ging["pesos"]],
    "umbral": r.pasos["PASO_08_EVALUACION_CORP"]["umbral_decision"]["umbral_seleccionado"],
    "auc_roc": v["metricas_puntuales"]["auc_roc"],
    "balanced_accuracy": v["metricas_puntuales"]["balanced_accuracy"],
    "macro_f1": v["metricas_puntuales"]["macro_f1"],
    "mcc": v["metricas_puntuales"]["mcc"],
    "objetivo_alcanzado": v["objetivo_alcanzado"],
    "ic95_ba_inf": v["ic95_agrupado"]["balanced_accuracy"]["ic95_inferior"],
    "limite_inferior_supera": v["limite_inferior_ic_supera_umbral"],
}, ensure_ascii=False))
