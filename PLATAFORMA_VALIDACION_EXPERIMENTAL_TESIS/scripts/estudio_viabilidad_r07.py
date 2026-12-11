"""ESTUDIO DE VIABILIDAD R07 — ¿Puede una rúbrica determinista discriminar?

ANTES de diseñar R07 se comprueba si las evidencias reales permiten construir una
referencia que un modelo pueda predecir. Si no lo permiten, el diseño debe
declararlo en lugar de prometer un AUC que los datos no soportan.

Este script NO forma parte de R07: es un estudio previo de viabilidad. No genera
resultados experimentales de R07 ni modifica ningún artefacto.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS"))

from app.services.oferta_reader import LectorOferta  # noqa: E402
from app.services.r06_adaptador_oferta import AdaptadorOfertaR06  # noqa: E402

FUENTE = (RAIZ / "10_RefeConten" / "data 25-26" / "data 26"
          / "Oferta academica por 2026-1S.xlsx")


def auc(y, p):
    n_pos, n_neg = int((y == 1).sum()), int((y == 0).sum())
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
    s = float(rangos[y == 1].sum())
    return (s - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg)


def main() -> int:
    lector = LectorOferta(FUENTE)
    adapt = AdaptadorOfertaR06(lector, periodo="2026-1S")
    unidades = adapt.unidades()

    # Se construye la tabla de características numéricas por unidad.
    filas = []
    for u in unidades:
        ctx = adapt.contexto_de_unidad(u)
        ev = ctx.evidencias

        def v(n):
            e = ev.get(n)
            return None if (e is None or e.valor is None) else e.valor

        def f(n):
            x = v(n)
            if x is None:
                return np.nan
            return float(x) if not isinstance(x, bool) else (1.0 if x else 0.0)

        filas.append({
            "uid": u,
            "creditos": f("creditos"),
            "capacidad": f("capacidad"),
            "inscritos": f("inscritos"),
            "n_filas": f("n_filas"),
            "n_docentes": f("n_docentes"),
            "densidad": f("densidad_actividades"),
            "ocupacion": f("ocupacion"),
            "cred_rel": f("creditos_relativos"),
            "cob_doc": f("cobertura_docente"),
            "div_temp": f("diversidad_temporal"),
            "completitud": f("completitud_campos"),
            "tiene_horario": f("tiene_horario"),
            "tiene_aula": f("tiene_aula"),
            "sobrecupo": f("sobrecupo"),
            "suficiente": f("evidencia_suficiente"),
        })

    n = len(filas)
    print("=" * 74)
    print("ESTUDIO DE VIABILIDAD — %d unidades de 2026-1S" % n)
    print("=" * 74)

    # --- 1. ¿Qué características tienen varianza real? ---
    print("\n--- Varianza de cada característica ---")
    claves = [k for k in filas[0] if k != "uid"]
    utiles = []
    for k in claves:
        vals = np.array([r[k] for r in filas], dtype=float)
        fin = np.isfinite(vals)
        n_dist = len(np.unique(vals[fin])) if fin.sum() else 0
        prop_nan = 1 - fin.mean()
        estado = "CONSTANTE" if n_dist <= 1 else ("OK" if n_dist >= 5 else "POCA VARIANZA")
        if n_dist > 1:
            utiles.append(k)
        print("  %-16s distintos=%3d  nan=%.0f%%  desv=%7.4f  %s" % (
            k, n_dist, 100 * prop_nan,
            float(np.nanstd(vals)) if fin.sum() else 0.0, estado))

    print("\n  Características con varianza aprovechable: %d de %d"
          % (len(utiles), len(claves)))

    # --- 2. ¿Se puede construir una rúbrica determinista con señal? ---
    print("\n--- Rúbrica determinista candidata ---")
    print("  Se construye una rúbrica EXPLÍCITA sobre la evidencia y se mide su AUC")
    print("  contra sí misma (debe ser 1,0) y la de un modelo que la aproxime.")

    # Rúbrica: puntúa completitud y coherencia estructural de la unidad.
    def rubrica(r):
        puntos = 0.0
        # Estructura académica declarada
        if not np.isnan(r["creditos"]) and r["creditos"] > 0:
            puntos += 1.0
        # Actividad docente declarada
        if not np.isnan(r["n_docentes"]) and r["n_docentes"] > 0:
            puntos += 1.0
        # Capacidad declarada y coherente
        if not np.isnan(r["capacidad"]) and r["capacidad"] > 0:
            puntos += 1.0
        # Sin contradicción verificable
        if r["sobrecupo"] == 0:
            puntos += 1.0
        # Se dicta con horario y aula
        if r["tiene_horario"] == 1:
            puntos += 0.5
        if r["tiene_aula"] == 1:
            puntos += 0.5
        # Uso operativo observado
        if not np.isnan(r["inscritos"]) and r["inscritos"] > 0:
            puntos += 1.0
        return puntos / 6.0

    score = np.array([rubrica(r) for r in filas], dtype=float)
    # La referencia determinista: aprueba si la rúbrica alcanza el umbral.
    y_rub = (score >= 0.75).astype(int)
    print("  Puntuación de rúbrica: min=%.3f max=%.3f media=%.3f distintos=%d" % (
        score.min(), score.max(), score.mean(), len(np.unique(score))))
    print("  Referencia resultante: positivos=%d (%.1f%%) negativos=%d (%.1f%%)" % (
        y_rub.sum(), 100 * y_rub.mean(), (y_rub == 0).sum(), 100 * (1 - y_rub.mean())))
    print("  AUC de la rúbrica contra su propia referencia: %.4f"
          % (auc(y_rub, score) or float("nan")))

    # --- 3. ¿Puede un modelo APROXIMAR esa rúbrica? ---
    print("\n--- ¿Puede un modelo aproximar la rúbrica? ---")
    print("  (Validación cruzada de 5 pliegues, regresión logística simple)")
    X = np.column_stack([
        np.nan_to_num(np.array([r[k] for r in filas], dtype=float))
        for k in utiles
    ])
    # Se normaliza para estabilidad numérica.
    X = (X - X.mean(axis=0)) / (X.std(axis=0) + 1e-9)
    folds = np.array_split(np.arange(n), 5)
    correctos = 0
    aucs = []
    for i in range(5):
        te = folds[i]
        tr = np.concatenate([folds[j] for j in range(5) if j != i])
        Xd = np.column_stack([np.ones(len(tr)), X[tr]])
        yd = y_rub[tr].astype(float)
        w = np.zeros(Xd.shape[1])
        for _ in range(3000):
            p = 1.0 / (1.0 + np.exp(-np.clip(Xd @ w, -30, 30)))
            w -= 0.3 * (Xd.T @ (p - yd) / len(yd))
        Xt = np.column_stack([np.ones(len(te)), X[te]])
        pt = 1.0 / (1.0 + np.exp(-np.clip(Xt @ w, -30, 30)))
        pred = (pt >= 0.5).astype(int)
        correctos += int((pred == y_rub[te]).sum())
        a = auc(y_rub[te], pt)
        if a is not None:
            aucs.append(a)
    print("  Exactitud media en validación cruzada: %.4f" % (correctos / n))
    print("  AUC medio en validación cruzada:        %.4f"
          % (float(np.mean(aucs)) if aucs else float("nan")))
    print("  AUC por pliegue: %s" % " ".join("%.3f" % a for a in aucs))

    # --- 4. Comprobar que no hay fuga: ¿la rúbrica depende de campos no observables? ---
    print("\n--- Verificación de fuga ---")
    print("  La rúbrica usa SOLO: creditos, n_docentes, capacidad, sobrecupo,")
    print("  tiene_horario, tiene_aula, inscritos.")
    print("  Ninguno de ellos se deriva de la etiqueta ni de predicciones.")
    print("  Características usadas por el modelo: %d" % len(utiles))

    # --- 5. Veredicto de viabilidad ---
    print("\n" + "=" * 74)
    print("VEREDICTO DE VIABILIDAD")
    print("=" * 74)
    a_cv = float(np.mean(aucs)) if aucs else 0.0
    if a_cv >= 0.90:
        print("  VIABLE: la evidencia permite construir y aproximar una referencia")
        print("  determinista con AUC >= 0,90 en validación cruzada.")
    elif a_cv >= 0.70:
        print("  PARCIALMENTE VIABLE: la referencia tiene señal y un modelo la")
        print("  aproxima con AUC %.3f. NO se debe prometer AUC >= 0,90 sobre" % a_cv)
        print("  datos institucionales; ese objetivo solo es alcanzable en el")
        print("  benchmark sintético controlado.")
    else:
        print("  NO VIABLE sobre datos institucionales: AUC %.3f. La evidencia" % a_cv)
        print("  disponible no contiene información suficiente para discriminar.")
        print("  R07 debe declararlo y concentrar el objetivo AUC>=0,90 en el")
        print("  benchmark sintético, con la regla generadora bajo control.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
