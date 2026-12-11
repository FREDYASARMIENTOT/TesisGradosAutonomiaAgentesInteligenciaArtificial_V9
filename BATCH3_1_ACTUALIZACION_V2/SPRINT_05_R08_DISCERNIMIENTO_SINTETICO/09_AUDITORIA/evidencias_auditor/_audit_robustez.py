"""Auditoria R08: robustez del 75%, criterio de umbral y honestidad de metas."""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))

from engines.r08.metricas import (  # noqa: E402
    auc_roc,
    balanced_accuracy,
    macro_f1,
    mcc,
)

d = json.loads((RAIZ / "_audit_r08_dump.json").read_text(encoding="utf-8"))
U = d["veredicto"]["umbral_decision"]
te = [f for f in d["filas"] if f["particion"] == "TEST" and f["es_evaluable_binario"]]
y = [f["y_ref_synthetic"] for f in te]
p = [f["p_ensemble_raw"] for f in te]

print("=== CRITERIO DEL OBJETIVO PRESENTADO COMO 'BALANCED ACCURACY' ===")
print("El enunciado dice: superar el 75 % de rendimiento (Balanced Accuracy).")
print("El codigo exige ADEMAS macro_f1>=0.75 y auc_roc>=0.75 (los tres a la vez).")
print("macrof1(U)=", round(macro_f1(y, [1 if v >= U else 0 for v in p]), 6))
print("mcc(U)   =", round(mcc(y, [1 if v >= U else 0 for v in p]), 6))
print("auc(U)   =", round(auc_roc(y, p), 6))
print("ba(U)    =", round(balanced_accuracy(y, [1 if v >= U else 0 for v in p]), 6))

print()
print("=== 11. DESBALANCE: el 0.79 es real? ===")
print("prevalencia TEST:", round(sum(y) / len(y), 6))
print("clase mayoritaria (todo 0): exactitud=%.6f BA=0.5" % (sum(1 for v in y if v == 0) / len(y)))
print("-> BA es una metrica balanceada; 0.79 NO es artefacto de desbalance.")
print("-> La exactitud simple seria ~%.4f, INFERIOR a la BA: el desbalance no infla." % (
    sum(1 for a, b in zip(y, [1 if v >= U else 0 for v in p]) if a == b) / len(y)))

print()
print("=== ROBUSTEZ: cuanto hay que degradar el ensemble para caer bajo 0.75? ===")
for frac in (0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40):
    rng = random.Random(12345)
    n_flip = int(round(frac * len(p)))
    idx = rng.sample(range(len(p)), n_flip)
    p2 = list(p)
    for i in idx:
        p2[i] = 1.0 - p2[i]
    ba2 = balanced_accuracy(y, [1 if v >= U else 0 for v in p2])
    print("  perturbando %.0f%% de las probabilidades (inversion): BA=%.6f  %s" % (
        frac * 100, ba2, "BAJO 0.75" if ba2 < 0.75 else ""))

print()
print("=== SENSIBILIDAD AL UMBRAL (resultado no es un pico afilado?) ===")
for u in (0.65, 0.68, 0.70, 0.71372397, 0.72, 0.74, 0.76):
    print("  U=%.4f BA=%.6f f1=%.6f" % (
        u, balanced_accuracy(y, [1 if v >= u else 0 for v in p]),
        macro_f1(y, [1 if v >= u else 0 for v in p])))

print()
print("=== 8. CORP: es un procedimiento real? ===")
corp = d["pasos"]["PASO_08_EVALUACION_CORP"]["corp"]
print("version_corp:", corp["version_corp"], "particion:", corp["particion"])
print("senales evaluadas:", corp["n_senales"], list(corp["por_senal"].keys()))
una = corp["por_senal"]["flujo_humano_simulado"]
print("flujo_humano_simulado no_calculable?", una.get("no_calculable"), una.get("motivo"))
primera = corp["por_senal"]["J1_IDENTIFICACION_CONTENIDO"]
print("linea_base_constante presente:", "linea_base_constante" in primera)
print("prevalencia_train de la constante:", primera["linea_base_constante"]["prevalencia_train"])
print("supuestos:", len(primera["supuestos"]), "limitaciones:", len(primera["limitaciones"]))
print("descomposicion_brier:", json.dumps(primera["descomposicion_brier"], ensure_ascii=False)[:300])
print()
print("tabla comparativa (supera la constante trivial?):")
for fila in corp["tabla_comparativa"]:
    print("  %-26s auc=%-9s brier=%-9s ece=%-9s supera_brier=%s supera_ece=%s" % (
        fila["senal"],
        round(fila["auc_roc"], 6) if fila.get("auc_roc") is not None else None,
        round(fila["brier_score"], 6) if fila.get("brier_score") is not None else None,
        round(fila["ece"], 6) if fila.get("ece") is not None else None,
        fila.get("supera_constante_brier"), fila.get("supera_constante_ece")))
