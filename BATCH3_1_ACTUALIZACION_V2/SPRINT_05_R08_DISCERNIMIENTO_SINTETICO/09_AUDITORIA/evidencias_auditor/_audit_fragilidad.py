"""Auditoria R08: fragilidad del umbral — el hallazgo central."""
from __future__ import annotations

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))

from engines.r08.metricas import (  # noqa: E402
    auc_roc,
    balanced_accuracy,
    macro_f1,
)

d = json.loads((RAIZ / "_audit_r08_dump.json").read_text(encoding="utf-8"))
U = d["veredicto"]["umbral_decision"]
te = [f for f in d["filas"] if f["particion"] == "TEST" and f["es_evaluable_binario"]]
y = [f["y_ref_synthetic"] for f in te]
p = [f["p_ensemble_raw"] for f in te]

print("=== FORMA DE LA CURVA BA(U) EN TEST ===")
for u in [0.60, 0.65, 0.68, 0.70, 0.705, 0.71, 0.713, 0.7135, U, 0.7139, 0.715, 0.72, 0.73, 0.74, 0.76, 0.80]:
    ba = balanced_accuracy(y, [1 if v >= u else 0 for v in p])
    print("  U=%.6f  BA=%s" % (u, round(ba, 6) if ba is not None else None))

print()
print("=== DISTRIBUCION DE p_ensemble EN TEST ALREDEDOR DEL UMBRAL ===")
vals = sorted(p)
cerca = [v for v in vals if U - 0.01 <= v <= U + 0.01]
print("umbral U =", U)
print("valores de p en [U-0.01, U+0.01]:", len(cerca))
print("  ", [round(v, 5) for v in cerca])
print()
# Cuantos casos cambian de clase con un desplazamiento minimo del umbral
for delta in (1e-9, 1e-6, 1e-4, 1e-3, 1e-2):
    a = balanced_accuracy(y, [1 if v >= U else 0 for v in p])
    b = balanced_accuracy(y, [1 if v >= U + delta else 0 for v in p])
    n_cambian = sum(1 for v in p if U <= v < U + delta)
    print("  U -> U+%.0e : BA %.6f -> %.6f   | casos que cambian de clase: %d" % (
        delta, a, b, n_cambian))

print()
print("=== FRAGILIDAD ESTRUCTURAL: el AUC es alto pero la clasificacion no ===")
print("AUC = %.6f  (ordenamiento bueno)" % auc_roc(y, p))
print("BA(U) = %.6f" % balanced_accuracy(y, [1 if v >= U else 0 for v in p]))
print("BA(0.5) = %.6f" % balanced_accuracy(y, [1 if v >= 0.5 else 0 for v in p]))
print()
print("=> El ensemble comprime las probabilidades en una banda estrecha.")
import statistics
print("   min(p)=%.6f max(p)=%.6f media=%.6f desv=%.6f" % (
    min(p), max(p), statistics.mean(p), statistics.pstdev(p)))
lo = sorted(p)[int(0.05 * len(p))]
hi = sorted(p)[int(0.95 * len(p))]
print("   percentiles 5-95: [%.6f, %.6f]  -> ancho=%.6f" % (lo, hi, hi - lo))

print()
print("=== CUANTOS CASOS DECIDE EL UMBRAL EN LA ZONA DENSA? ===")
print("casos con p en [0.70, 0.73]:", sum(1 for v in p if 0.70 <= v <= 0.73))
print("casos con p en [0.40, 0.45]:", sum(1 for v in p if 0.40 <= v <= 0.45))
print("casos con p < 0.40:", sum(1 for v in p if v < 0.40))
print("casos con p > 0.73:", sum(1 for v in p if v > 0.73))

print()
print("=== 7. PAV: se presenta como mejora de AUC? ===")
pav = d["pasos"]["PASO_07_CALIBRACION_PAV"]
ev = pav["evaluacion_pav_ensemble"]
print("particion_ajuste:", pav["particion_ajuste"], " particion_evaluacion:", pav["particion_evaluacion"])
print("n_ajuste:", pav["n_ajuste"], " n_test:", pav["n_test"])
print("auc antes=%.6f despues=%.6f delta_auc=%s" % (
    ev["antes_pav"]["auc_roc"], ev["despues_pav"]["auc_roc"], ev["delta_auc"]))
print("brier antes=%.6f despues=%.6f" % (ev["antes_pav"]["brier_score"], ev["despues_pav"]["brier_score"]))
print("ece antes=%.6f despues=%.6f" % (ev["antes_pav"]["ece"], ev["despues_pav"]["ece"]))
print("advertencia:", ev["advertencia"])
print("delta_auc POSITIVO o NEGATIVO?", "NEGATIVO (PAV empeora levemente el AUC)" if ev["delta_auc"] < 0 else "POSITIVO")

print()
print("=== 6. PAV ajustado SOLO con TRAIN? ===")
print("n_ajuste =", pav["n_ajuste"])
n_train_eval = sum(1 for f in d["filas"]
                   if f["particion"] == "TRAIN" and f["es_evaluable_binario"])
print("unidades TRAIN evaluables =", n_train_eval, "-> coincide:", pav["n_ajuste"] == n_train_eval)
print("n_test reportado =", pav["n_test"], " TEST evaluable real =", len(te))
