"""AUDITORÍA R06 — Diagnóstico del discriminador sobre los artefactos reales.

Este script NO modifica nada: lee los JSON y el Excel de R06 y mide. Su salida
alimenta el diagnóstico de R07.

Preguntas que responde:
  1. ¿Por qué el AUC del combinado quedó en ~0,53?
  2. ¿Qué juez aporta señal y cuál es redundante?
  3. ¿Cómo se correlacionan los jueces entre sí y con la referencia?
  4. ¿Se puede construir un discriminador mejor con las señales existentes?
  5. ¿Cuál es la prevalencia y el balance de clases real?
"""

from __future__ import annotations

import json
from itertools import combinations
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[2]
SPRINT = (RAIZ / "BATCH3_1_ACTUALIZACION_V2"
          / "SPRINT_03_R06_SIMULACION_DECISIONES_Y_CALIBRACION")

JUECES = [
    "J1_IDENTIFICACION_CONTENIDO",
    "J2_PROCEDENCIA",
    "J3_RELACIONES",
    "J4_CONDICIONES_INSTITUCIONALES",
    "J5_USO_REAL_Y_AUTORIDAD",
]


def auc(y: np.ndarray, p: np.ndarray) -> float | None:
    """AUC por Mann-Whitney con empates a 0,5 (implementación propia)."""
    n_pos = int((y == 1).sum())
    n_neg = int((y == 0).sum())
    if n_pos == 0 or n_neg == 0:
        return None
    orden = np.argsort(p, kind="mergesort")
    p_ord = p[orden]
    rangos = np.empty(len(p), dtype=float)
    i = 0
    while i < len(p_ord):
        j = i
        while j + 1 < len(p_ord) and p_ord[j + 1] == p_ord[i]:
            j += 1
        rangos[orden[i:j + 1]] = (i + j) / 2.0 + 1.0
        i = j + 1
    suma = float(rangos[y == 1].sum())
    return (suma - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg)


def analizar(periodo: str, carpeta: str) -> dict:
    d = SPRINT / carpeta
    uni = json.loads((d / "RESULTADOS_UNIDADES_R06.json").read_text(encoding="utf-8"))
    regs = uni["registros"]

    y = np.array([r["Y_ref_simulada"] for r in regs], dtype=int)
    particion = np.array([r["particion"] for r in regs], dtype=object)
    P = np.column_stack([
        [float(r["probabilidades_jueces"][j]) for r in regs] for j in JUECES
    ])
    comb = np.array([float(r["probabilidad_combinada_aia"]) for r in regs])
    hsim = np.array([float(r["probabilidad_ponderada_hsim"]) for r in regs])
    cal = np.array([
        float(r["probabilidad_calibrada"])
        if r.get("probabilidad_calibrada") is not None else np.nan
        for r in regs
    ])

    print("=" * 72)
    print("PERIODO", periodo, "| n =", len(regs))
    print("=" * 72)
    print("Prevalencia positiva: %d/%d = %.4f" % (y.sum(), len(y), y.mean()))
    print("Distribución por partición:", {
        p: int((particion == p).sum()) for p in ("TRAIN", "VALIDATION", "TEST")
    })
    for p in ("TRAIN", "VALIDATION", "TEST"):
        m = particion == p
        if m.sum():
            print("  %-11s n=%3d  positivos=%3d  negativos=%3d  prev=%.4f" % (
                p, m.sum(), int(y[m].sum()), int((y[m] == 0).sum()), y[m].mean()))

    print("\n--- AUC por señal (todas las unidades) ---")
    filas = [(j, auc(y, P[:, i])) for i, j in enumerate(JUECES)]
    filas.append(("ALGORITMO_COMBINADO", auc(y, comb)))
    filas.append(("H-SIM (roles)", auc(y, hsim)))
    for nombre, v in sorted(filas, key=lambda x: -(x[1] or 0)):
        print("  %-34s %.4f" % (nombre, v if v is not None else float("nan")))

    print("\n--- AUC por señal, SOLO en TEST ---")
    mt = particion == "TEST"
    yt = y[mt]
    for i, j in enumerate(JUECES):
        print("  %-34s %.4f  (empates: %d valores distintos)" % (
            j, auc(yt, P[mt, i]) or float("nan"), len(np.unique(P[mt, i]))))
    print("  %-34s %.4f" % ("ALGORITMO_COMBINADO", auc(yt, comb[mt]) or float("nan")))

    print("\n--- Valores distintos por juez (varianza de la señal) ---")
    for i, j in enumerate(JUECES):
        u = np.unique(P[:, i])
        print("  %-34s distintos=%3d  min=%.4f max=%.4f desv=%.4f" % (
            j, len(u), P[:, i].min(), P[:, i].max(), P[:, i].std()))

    print("\n--- Matriz de correlación entre jueces ---")
    C = np.corrcoef(P.T)
    print("      " + " ".join("%7s" % ("J%d" % (i + 1)) for i in range(len(JUECES))))
    for i, j in enumerate(JUECES):
        print("  J%d  " % (i + 1) + " ".join("%7.3f" % C[i, k]
                                             for k in range(len(JUECES))))
    print("\n  Correlación de cada juez con la referencia Y_ref:")
    for i, j in enumerate(JUECES):
        print("    %-34s r = %+.4f" % (j, np.corrcoef(P[:, i], y)[0, 1]))
    print("    %-34s r = %+.4f" % ("ALGORITMO_COMBINADO", np.corrcoef(comb, y)[0, 1]))

    print("\n--- Correlación con la decisión de la AUTORIDAD (contraste) ---")
    aut = np.array([
        1 if r["decision_autoridad"] in ("APROBAR", "APROBAR_CON_OBSERVACIONES") else 0
        for r in regs
    ])
    print("  Autoridad == Y_ref en %d/%d unidades" % (int((aut == y).sum()), len(y)))
    for i, j in enumerate(JUECES):
        print("    %-34s r = %+.4f" % (j, np.corrcoef(P[:, i], aut)[0, 1]))

    print("\n--- ¿Se puede mejorar el AUC con una combinación lineal? ---")
    print("  (Se ajusta SOLO con TRAIN+VALIDATION y se mide en TEST)")
    dev = (particion == "TRAIN") | (particion == "VALIDATION")
    # Regresión logística mínima por descenso de gradiente (sin dependencias).
    Xd = np.column_stack([np.ones(dev.sum()), P[dev]])
    yd = y[dev].astype(float)
    w = np.zeros(Xd.shape[1])
    for _ in range(4000):
        z = Xd @ w
        pz = 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))
        g = Xd.T @ (pz - yd) / len(yd)
        w -= 0.5 * g
    Xt = np.column_stack([np.ones(mt.sum()), P[mt]])
    pt = 1.0 / (1.0 + np.exp(-np.clip(Xt @ w, -30, 30)))
    print("  Pesos aprendidos (intercepto + 5 jueces):",
          " ".join("%+.3f" % v for v in w))
    print("  AUC del combinado en TEST:        %.4f" % (auc(yt, comb[mt]) or float("nan")))
    print("  AUC de la combinación aprendida:  %.4f" % (auc(yt, pt) or float("nan")))
    # Mejor juez individual en TEST
    mejores = sorted(
        ((j, auc(yt, P[mt, i]) or 0.0) for i, j in enumerate(JUECES)),
        key=lambda x: -x[1])
    print("  Mejor juez individual en TEST:    %.4f (%s)" % (mejores[0][1], mejores[0][0]))

    print("\n--- AUC del ORÁCULO trivial: reproducir la decisión de autoridad ---")
    print("  AUC(authority_decision) = %.4f" % (auc(y, aut.astype(float)) or float("nan")))
    print("  AUC de la referencia contra sí misma = 1.0000 (por construcción)")

    return {"periodo": periodo, "n": len(regs), "prev": float(y.mean())}


def main() -> int:
    res = []
    for per, c in (("2026-1S", "03_RESULTADOS"),
                   ("2026-1E", "03_RESULTADOS_2026_1E")):
        res.append(analizar(per, c))
        print()
    print("=" * 72)
    print("RESUMEN")
    print("=" * 72)
    for r in res:
        print("  %s: n=%d prevalencia=%.4f" % (r["periodo"], r["n"], r["prev"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
