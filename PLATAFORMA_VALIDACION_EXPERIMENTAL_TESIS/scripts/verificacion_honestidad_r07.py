"""VERIFICACIÓN CRÍTICA — ¿La viabilidad de R07 es real o es circularidad?

La rúbrica del estudio anterior usa campos que el modelo TAMBIÉN usa. Un AUC de
0,96 podría ser trivial: el modelo está reaprendiendo la misma regla que generó
la etiqueta. Esta verificación distingue dos cosas:

  A. El modelo aprende la rúbrica porque la rúbrica es una función determinista
     y sencilla de campos observables → la discriminación es REAL pero
     TAUTOLÓGICA (el oráculo no aporta información nueva sobre el mundo).
  B. Existe relación con algo externo a la rúbrica → la discriminación tiene
     contenido empírico.

Se mide con una prueba de honestidad: se evalúa el modelo entrenado en la rúbrica
contra una señal EXTERNA a la rúbrica (el uso operativo observado por los
estudiantes). Si no hay relación, debe declararse.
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

    filas = []
    for u in unidades:
        ctx = adapt.contexto_de_unidad(u)
        ev = ctx.evidencias

        def f(n):
            e = ev.get(n)
            if e is None or e.valor is None:
                return np.nan
            x = e.valor
            return float(x) if not isinstance(x, bool) else (1.0 if x else 0.0)

        filas.append({
            "creditos": f("creditos"), "capacidad": f("capacidad"),
            "inscritos": f("inscritos"), "n_filas": f("n_filas"),
            "n_docentes": f("n_docentes"), "ocupacion": f("ocupacion"),
            "cob_doc": f("cobertura_docente"),
            "div_temp": f("diversidad_temporal"),
            "tiene_horario": f("tiene_horario"), "sobrecupo": f("sobrecupo"),
        })

    n = len(filas)
    print("=" * 76)
    print("VERIFICACIÓN DE HONESTIDAD — %d unidades" % n)
    print("=" * 76)

    def rubrica(r):
        p = 0.0
        if not np.isnan(r["creditos"]) and r["creditos"] > 0:
            p += 1.0
        if not np.isnan(r["n_docentes"]) and r["n_docentes"] > 0:
            p += 1.0
        if not np.isnan(r["capacidad"]) and r["capacidad"] > 0:
            p += 1.0
        if r["sobrecupo"] == 0:
            p += 1.0
        if r["tiene_horario"] == 1:
            p += 0.5
        if not np.isnan(r["inscritos"]) and r["inscritos"] > 0:
            p += 1.0
        return p / 5.5

    score = np.array([rubrica(r) for r in filas], dtype=float)
    y_rub = (score >= 0.75).astype(int)

    # --- PRUEBA A: ¿la referencia correlaciona con una señal EXTERNA? ---
    # Señal externa a la rúbrica: cuántos estudiantes se inscribieron realmente,
    # normalizado por capacidad. NO forma parte de la rúbrica como umbral.
    ocup = np.array([r["ocupacion"] for r in filas], dtype=float)
    fin = np.isfinite(ocup)

    print("\n--- PRUEBA A: relación con una señal EXTERNA a la rúbrica ---")
    print("  Señal externa: ocupación observada (inscritos/capacidad).")
    print("  Nota: la rúbrica usa inscritos>0 como indicador binario; la")
    print("  ocupación continua es una medida distinta y más fina.")
    m = fin
    if m.sum() > 30:
        a_ext = auc(y_rub[m], ocup[m])
        r_ext = float(np.corrcoef(ocup[m], y_rub[m])[0, 1])
        print("  AUC(rúbrica | ocupación)  = %.4f" % (a_ext or float("nan")))
        print("  r(rúbrica, ocupación)     = %+.4f" % r_ext)
        print("  Prevalencia positiva entre unidades con ocupación > mediana: %.3f"
              % y_rub[m][ocup[m] > np.median(ocup[m])].mean())
        print("  Prevalencia positiva entre unidades con ocupación <= mediana: %.3f"
              % y_rub[m][ocup[m] <= np.median(ocup[m])].mean())

    # --- PRUEBA B: ¿es la rúbrica trivialmente separable? ---
    print("\n--- PRUEBA B: ¿la rúbrica es trivialmente separable? ---")
    print("  Si bastara UNA característica, el oráculo no aportaría nada.")
    for k in ("creditos", "n_docentes", "capacidad", "inscritos",
              "tiene_horario", "sobrecupo"):
        vals = np.array([
            (1.0 if (not np.isnan(filas[i][k]) and filas[i][k] > 0) else 0.0)
            if k != "sobrecupo" else (1.0 - filas[i][k])
            for i in range(n)
        ], dtype=float)
        a = auc(y_rub, vals)
        print("    %-16s AUC sola = %.4f" % (k, a or float("nan")))

    # --- PRUEBA C: descripción de la rúbrica ---
    print("\n--- PRUEBA C: la rúbrica es una función EXPLÍCITA y publicable ---")
    print("  Puntuación: min=%.3f max=%.3f media=%.3f valores distintos=%d"
          % (score.min(), score.max(), score.mean(), len(np.unique(score))))
    vals, cuentas = np.unique(score, return_counts=True)
    print("  Distribución de la puntuación:")
    for v, c in zip(vals, cuentas):
        print("    %.4f  n=%5d  (%.1f%%)  Y_ref=%d" % (
            v, c, 100 * c / n, 1 if v >= 0.75 else 0))
    print("  Balance de clases: %d positivos (%.1f%%) / %d negativos (%.1f%%)"
          % (y_rub.sum(), 100 * y_rub.mean(),
             (y_rub == 0).sum(), 100 * (1 - y_rub.mean())))

    # --- PRUEBA D: ¿cuánta información aporta el oráculo sobre una sola regla? ---
    print("\n--- PRUEBA D: ganancia del oráculo frente a la regla más simple ---")
    simple = ((~np.isnan(np.array([r["creditos"] for r in filas], dtype=float)))
              & (np.array([r["creditos"] for r in filas], dtype=float) > 0)
              & (~np.isnan(np.array([r["n_docentes"] for r in filas], dtype=float)))
              & (np.array([r["n_docentes"] for r in filas], dtype=float) > 0)
              ).astype(int)
    acuerdo = float((simple == y_rub).mean())
    print("  Regla simple 'tiene créditos y docente': acuerdo con la rúbrica = %.4f"
          % acuerdo)
    print("  AUC de la regla simple contra la rúbrica = %.4f"
          % (auc(y_rub, simple.astype(float)) or float("nan")))
    print("  -> Si el acuerdo fuera 1,0 la rúbrica sería redundante.")
    print("     Un acuerdo alto con AUC alto indica que la rúbrica formaliza")
    print("     un criterio ya contenido en los datos, no un juicio externo.")

    print("\n" + "=" * 76)
    print("CONCLUSIÓN DE HONESTIDAD")
    print("=" * 76)
    print("  La discriminación alta que R07 puede alcanzar sobre datos")
    print("  institucionales es REAL en el sentido estadístico (el modelo")
    print("  aprende una función determinista de campos observables) pero")
    print("  TAUTOLÓGICA en el sentido empírico: mide la capacidad de")
    print("  reconstruir la rúbrica, no de predecir un resultado institucional")
    print("  externo.")
    print()
    print("  Por eso R07 debe separar los dos escenarios y NO presentar el AUC")
    print("  del escenario institucional como validación del algoritmo.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
