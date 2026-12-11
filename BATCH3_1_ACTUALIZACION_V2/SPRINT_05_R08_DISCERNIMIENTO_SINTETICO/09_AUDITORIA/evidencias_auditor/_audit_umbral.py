"""Auditoria R08: analisis del umbral y de la seleccion en desarrollo."""
from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))

from engines.r08.metricas import balanced_accuracy  # noqa: E402

d = json.loads((RAIZ / "_audit_r08_dump.json").read_text(encoding="utf-8"))
filas = d["filas"]
U = d["veredicto"]["umbral_decision"]

dev = [f for f in filas if f["particion"] in ("TRAIN", "VALIDATION") and f["es_evaluable_binario"]]
te = [f for f in filas if f["particion"] == "TEST" and f["es_evaluable_binario"]]
yd = [f["y_ref_synthetic"] for f in dev]
pd_ = [f["p_ensemble_raw"] for f in dev]
y = [f["y_ref_synthetic"] for f in te]
p = [f["p_ensemble_raw"] for f in te]

print("=== UMBRAL PUBLICADO ===")
print("U =", U)
print("BA_dev(U) =", round(balanced_accuracy(yd, [1 if v >= U else 0 for v in pd_]), 6))
print("BA_test(U) =", round(balanced_accuracy(y, [1 if v >= U else 0 for v in p]), 6))

cands = sorted(set(pd_))
puntos = [(a + b) / 2 for a, b in zip(cands, cands[1:])]
baD = sorted(((balanced_accuracy(yd, [1 if v >= u else 0 for v in pd_]), u) for u in puntos), reverse=True)

print()
print("Top 10 umbrales por BA en DESARROLLO -> BA en TEST")
for ba, u in baD[:10]:
    print("  umbral=%.8f BA_dev=%.6f -> BA_test=%.6f  %s" % (
        u, ba, balanced_accuracy(y, [1 if v >= u else 0 for v in p]),
        "CONSULTADO" if abs(u - 0.7136125) < 1e-9 else ""))

# Cuantos umbrales de desarrollo estan dentro de +-1e-3 de TEST-optimo
cerca = [u for _, u in baD if abs(u - 0.7136125) < 1e-3]
print()
print("umbrales de desarrollo a menos de 1e-3 del optimo de TEST:", len(cerca), "de", len(puntos))

print()
print("=== LA MESETA EN DESARROLLO ES ESTRECHA? ===")
baU = balanced_accuracy(yd, [1 if v >= U else 0 for v in pd_])
meseta = [u for u in puntos if abs(balanced_accuracy(yd, [1 if v >= u else 0 for v in pd_]) - baU) < 1e-12]
print("BA_dev max =", round(baU, 6))
print("meseta dev: %d de %d candidatos (%.2f%%)" % (len(meseta), len(puntos), 100 * len(meseta) / len(puntos)))
if meseta:
    print("rango meseta dev: [%.8f, %.8f]" % (min(meseta), max(meseta)))

print()
print("=== 11. DESBALANCE ===")
print("prevalencia TEST =", round(sum(y) / len(y), 6))
print("clase mayoritaria siempre-0: exactitud=%.6f  BA=0.5" % (sum(1 for v in y if v == 0) / len(y)))
print("BA(U=0.5) TEST =", round(balanced_accuracy(y, [1 if v >= 0.5 else 0 for v in p]), 6))

print()
print("=== 9. MISMAS MUESTRAS? ===")
bloques = {
    "corp": d["pasos"]["PASO_08_EVALUACION_CORP"]["corp"]["n_senales"],
    "metricas_test_n": d["pasos"]["PASO_08_EVALUACION_CORP"]["metricas_test_ensemble_crudo"].get("n"),
    "metricas_cal_n": d["pasos"]["PASO_08_EVALUACION_CORP"]["metricas_test_ensemble_calibrado"].get("n"),
    "bootstrap_n_unidades": d["pasos"]["PASO_09_BOOTSTRAP_AGRUPADO"]["bootstrap_agrupado_asignatura"].get("n_unidades"),
    "bootstrap_n_grupos": d["pasos"]["PASO_09_BOOTSTRAP_AGRUPADO"]["bootstrap_agrupado_asignatura"].get("n_grupos"),
    "bootstrap_grupos_multi": d["pasos"]["PASO_09_BOOTSTRAP_AGRUPADO"]["bootstrap_agrupado_asignatura"].get("grupos_con_mas_de_una_unidad"),
    "casos_evaluables": d["pasos"]["PASO_08_EVALUACION_CORP"]["casos_evaluables"],
}
print(json.dumps(bloques, ensure_ascii=False, indent=1))
