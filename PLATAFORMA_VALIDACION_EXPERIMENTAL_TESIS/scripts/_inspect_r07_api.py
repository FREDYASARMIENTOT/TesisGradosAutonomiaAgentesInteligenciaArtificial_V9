"""Inspección temporal de firmas reutilizables para R07. No es entregable."""
from __future__ import annotations

import inspect
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engines.corp import corp
from engines.statistics import calibration, metrics, uncertainty

print("=== calibration ===")
for f in (
    calibration.ajustar_pav,
    calibration.aplicar_calibracion,
    calibration.comparar_antes_despues,
    calibration.derivar_umbral,
):
    print(" ", f.__name__, inspect.signature(f))
print("  ModeloIsotonico:", [a for a in dir(calibration.ModeloIsotonico) if not a.startswith("_")])

print("=== metrics ===")
for f in (
    metrics.calcular_metricas_binarias,
    metrics.auc_roc,
    metrics.curva_precision_recall,
    metrics.ece,
    metrics.descomposicion_brier,
    metrics.matriz_confusion,
):
    print(" ", f.__name__, inspect.signature(f))

print("=== uncertainty ===")
for f in (
    uncertainty.bootstrap_metrica,
    uncertainty.bootstrap_auc_por_grupos,
    uncertainty.bootstrap_diferencia_pareada,
):
    print(" ", f.__name__, inspect.signature(f))

print("=== corp ===")
print("  evaluar_corp", inspect.signature(corp.evaluar_corp))
print("  InformeCORP:", [a for a in dir(corp.InformeCORP) if not a.startswith("_")])
