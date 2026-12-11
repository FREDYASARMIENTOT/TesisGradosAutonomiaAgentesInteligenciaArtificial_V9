"""Verificacion diferencial de las metricas R08 contra sklearn (script del auditor)."""
from __future__ import annotations

import random
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))

from engines.r08 import metricas as M  # noqa: E402
from sklearn.metrics import (  # noqa: E402
    average_precision_score,
    balanced_accuracy_score,
    brier_score_loss,
    log_loss as sk_log_loss,
    matthews_corrcoef,
    roc_auc_score,
)

rng = random.Random(20261210)
peor_auc = (0.0, None)
peor_ap = (0.0, None)
peor_brier = (0.0, None)
peor_ll = (0.0, None)
peor_mcc = (0.0, None)
peor_ba = (0.0, None)

for t in range(3000):
    n = rng.randint(2, 200)
    # Distintas granularidades para provocar empates de forma variada.
    gran = rng.choice([1, 2, 3, 5, 10, 20, 100, 10**6])
    p = [round(rng.random(), int(gran.bit_length())) if gran < 100 else rng.random() for _ in range(n)]
    p = [min(0.999, max(0.001, v)) for v in p]
    n1 = rng.randint(1, n - 1)
    y = [1] * n1 + [0] * (n - n1)
    rng.shuffle(y)

    a = M.auc_roc(y, p)
    b = roc_auc_score(y, p)
    d = abs(a - b)
    if d > peor_auc[0]:
        peor_auc = (d, {"n": n, "n1": n1, "propio": a, "sklearn": b,
                        "valores_distintos": len(set(p))})

    a = M.auc_pr(y, p)
    b = average_precision_score(y, p)
    d = abs(a - b)
    if d > peor_ap[0]:
        peor_ap = (d, {"n": n, "n1": n1, "propio": a, "sklearn": b})

    a = M.brier_score(y, p)
    b = brier_score_loss(y, p)
    d = abs(a - b)
    if d > peor_brier[0]:
        peor_brier = (d, {"n": n, "n1": n1, "propio": a, "sklearn": b})

    a = M.log_loss(y, p)
    b = sk_log_loss(y, p, labels=[0, 1])
    d = abs(a - b)
    if d > peor_ll[0]:
        peor_ll = (d, {"n": n, "n1": n1, "propio": a, "sklearn": b})

    ypred = [1 if v >= 0.5 else 0 for v in p]
    a = M.mcc(y, ypred)
    b = matthews_corrcoef(y, ypred)
    if a is not None and b is not None:
        d = abs(a - b)
        if d > peor_mcc[0]:
            peor_mcc = (d, {"n": n, "n1": n1, "propio": a, "sklearn": b})

    a = M.balanced_accuracy(y, ypred)
    b = balanced_accuracy_score(y, ypred)
    if a is not None and b is not None:
        d = abs(a - b)
        if d > peor_ba[0]:
            peor_ba = (d, {"n": n, "n1": n1, "propio": a, "sklearn": b})

print("=== PEOR DISCREPANCIA CONTRA SKLEARN EN 3000 CASOS ALEATORIOS ===")
for nombre, (d, info) in [
    ("auc_roc", peor_auc),
    ("auc_pr", peor_ap),
    ("brier_score", peor_brier),
    ("log_loss", peor_ll),
    ("mcc", peor_mcc),
    ("balanced_accuracy", peor_ba),
]:
    print(f"{nombre:20s} max|delta|={d:.3e}   {info}")
