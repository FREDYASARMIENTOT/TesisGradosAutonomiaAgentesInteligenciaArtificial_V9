"""AUDITORÍA R06 — ¿Existe señal aprovechable en las evidencias reales?

Mide la relación entre las evidencias de origen (no las probabilidades de los
jueces) y la referencia simulada, para determinar si el problema es de
MODELADO o de DATOS.

Si ninguna evidencia de origen se relaciona con la referencia, el problema es de
DISEÑO DE LA REFERENCIA, no del discriminador.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[2]
SPRINT = (RAIZ / "BATCH3_1_ACTUALIZACION_V2"
          / "SPRINT_03_R06_SIMULACION_DECISIONES_Y_CALIBRACION")

# Evidencias de origen disponibles en el adaptador de R06.
EVIDENCIAS = [
    "creditos", "n_docentes", "n_filas", "tiene_horario", "capacidad",
    "inscritos", "nivel_unidad", "nivel_mixto", "sobrecupo",
    "evidencia_suficiente", "densidad_actividades", "ocupacion",
    "creditos_relativos", "cobertura_docente", "diversidad_temporal",
    "completitud_campos",
]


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


def norm(x: np.ndarray) -> np.ndarray:
    """Normaliza a [0,1] preservando los NaN (no los convierte en cero)."""
    v = x.astype(float)
    fin = np.isfinite(v)
    if fin.sum() == 0:
        return np.full_like(v, np.nan)
    lo, hi = np.nanmin(v), np.nanmax(v)
    out = np.full_like(v, np.nan)
    if hi > lo:
        out[fin] = (v[fin] - lo) / (hi - lo)
    else:
        out[fin] = 0.5
    return out


def main() -> int:
    for per, c in (("2026-1S", "03_RESULTADOS"),
                   ("2026-1E", "03_RESULTADOS_2026_1E")):
        d = SPRINT / c
        uni = json.loads(
            (d / "RESULTADOS_UNIDADES_R06.json").read_text(encoding="utf-8"))
        regs = uni["registros"]
        y = np.array([r["Y_ref_simulada"] for r in regs], dtype=int)

        print("=" * 74)
        print("PERIODO", per, "| n =", len(regs),
              "| prevalencia = %.4f" % y.mean())
        print("=" * 74)
        print("¿Qué decisiones finales existen y con qué frecuencia?")
        from collections import Counter
        print("  ", dict(Counter(r["decision_final_simulada"] for r in regs)))
        print()
        print("  Decisión de la AUTORIDAD:")
        print("  ", dict(Counter(r["decision_autoridad"] for r in regs)))
        print()
        print("  Decisión de REGISTRO:")
        print("  ", dict(Counter(r["decision_registro"] for r in regs)))
        print()
        print("  Decisión de SECRETARÍA:")
        print("  ", dict(Counter(r["decision_secretaria"] for r in regs)))

        # Evidencias de origen: no están en RESULTADOS_UNIDADES, se reconstruyen
        # desde el adaptador.
        print("\n--- Relación de cada evidencia de ORIGEN con la referencia ---")
        print("  (AUC con la evidencia como predictor; None = evidencia ausente)")

        import sys
        sys.path.insert(0, str(RAIZ / "PLATAFORMA_VALIDACION_EXPERIMENTAL_TESIS"))
        from app.services.oferta_reader import LectorOferta
        from app.services.r06_adaptador_oferta import AdaptadorOfertaR06

        ruta = (RAIZ / "10_RefeConten" / "data 25-26" / "data 26"
                / f"Oferta academica por {per}.xlsx")
        if not ruta.exists():
            print("  FUENTE NO DISPONIBLE:", ruta)
            continue
        lector = LectorOferta(ruta)
        adapt = AdaptadorOfertaR06(lector, periodo=per)
        ctxs = {u: adapt.contexto_de_unidad(u) for u in
                [r["id_unidad"] for r in regs]}

        resultados = []
        for nombre in EVIDENCIAS:
            vals = []
            tipos = set()
            for r in regs:
                ev = ctxs[r["id_unidad"]].evidencias.get(nombre)
                tipos.add(ev.tipo if ev else "NO_EXISTE")
                if ev is None or ev.valor is None:
                    vals.append(np.nan)
                elif isinstance(ev.valor, bool):
                    vals.append(1.0 if ev.valor else 0.0)
                elif isinstance(ev.valor, (int, float)):
                    vals.append(float(ev.valor))
                else:
                    vals.append(np.nan)
            v = np.array(vals, dtype=float)
            fin = np.isfinite(v)
            if fin.sum() < 30:
                resultados.append((nombre, None, int(fin.sum()),
                                   "sin datos suficientes", sorted(tipos)))
                continue
            a = auc(y[fin], v[fin])
            # Correlación puntual con la referencia donde hay dato.
            r_pb = float(np.corrcoef(v[fin], y[fin])[0, 1])
            unicos = len(np.unique(v[fin]))
            resultados.append((nombre, a, int(fin.sum()),
                               "r=%+.3f distintos=%d" % (r_pb, unicos),
                               sorted(tipos)))

        for nombre, a, n, nota, tipos in sorted(
                resultados, key=lambda x: -(x[1] or 0)):
            print("  %-24s AUC=%-7s n=%-4d %-28s tipos=%s" % (
                nombre,
                "%.4f" % a if a is not None else "n/d",
                n, nota, ",".join(tipos)))

        # ¿La evidencia ausente se relaciona con la referencia?
        print("\n--- ¿La AUSENCIA de evidencia predice la referencia? ---")
        for nombre in ("n_docentes", "inscritos", "nombre_area", "activo"):
            aus = np.array([
                0 if (ctxs[r["id_unidad"]].evidencias.get(nombre) is None
                      or ctxs[r["id_unidad"]].evidencias[nombre].valor is None)
                else 1 for r in regs
            ], dtype=float)
            a = auc(y, aus)
            print("  %-16s presente=%3d  AUC(presencia)=%.4f  "
                  "prev|presente=%.3f  prev|ausente=%.3f" % (
                      nombre, int(aus.sum()), a or float("nan"),
                      y[aus == 1].mean() if (aus == 1).any() else float("nan"),
                      y[aus == 0].mean() if (aus == 0).any() else float("nan")))
        print()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
