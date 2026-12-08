# -*- coding: utf-8 -*-
"""Verifica la coherencia entre el escalamiento y la regla del oráculo."""
import json
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
RT = Path(__file__).resolve().parent.parent
D = RT / "05_EJECUCIONES"
O = RT / "02_ESCENARIOS_SINTETICOS"

rf = pd.read_json(D / "RESULTADOS_FINALES.jsonl", lines=True)
o = pd.read_parquet(O / "Y_ORACULO_SINTETICO_R04.parquet")
m = rf.merge(o[["expediente_id", "corregible", "novedad", "escenario",
                "novedad_residual"]], on="expediente_id", suffixes=("", "_o"))

print("=" * 74)
print("COHERENCIA ENTRE ESCALAMIENTO Y REGLA DEL ORACULO")
print("=" * 74)
print(f"expedientes: {len(m)}")
print(f"escalamientos: {int(m['escalamiento'].sum())} ({100*m['escalamiento'].mean():.2f} %)")
print()
print("Por 'corregible' declarado en el oraculo:")
g = m.groupby("corregible").agg(
    n=("escalamiento", "size"),
    escalan=("escalamiento", "sum"),
    residual_oraculo=("novedad_residual", "sum"),
    n_ciclos_medio=("n_ciclos", "mean")).reset_index()
for _, r in g.iterrows():
    pct = 100 * r["escalan"] / r["n"] if r["n"] else 0
    print(f"  {str(r['corregible']):10s} n={r['n']:5d} escalan={r['escalan']:5d} ({pct:5.1f} %) "
          f"residual_oraculo={r['residual_oraculo']:5d} ciclos_medio={r['n_ciclos_medio']:.2f}")
print()
print("Top escenarios que escalan:")
esc = m[m["escalamiento"]].groupby("escenario_x" if "escenario_x" in m.columns
                                   else "escenario").size().sort_values(ascending=False).head(8)
for k, v in esc.items():
    print(f"  {k:32s} {v}")
print()
print("=== DIAGNOSTICO ===")
n_no_corregible = int(((m["corregible"].astype(str) == "SIN_DATO") |
                       (m["corregible"].astype(str) == "parcial") |
                       (m["corregible"].astype(str) == "reincide")).sum())
print(f"expedientes con 'corregible' NO exitoso en el oraculo: {n_no_corregible}")
print(f"  de ellos escalan: "
      f"{int(m[m['corregible'].astype(str).isin(['SIN_DATO','parcial','reincide'])]['escalamiento'].sum())}")
print("  -> Un expediente cuya novedad NO es corregible por declaracion del oraculo")
print("     NO PUEDE resolverse, y por tanto escala. Es el comportamiento correcto.")
print()
print(f"expedientes con 'corregible'=True: {int((m['corregible'].astype(str)=='True').sum())}")
print(f"  de ellos escalan: {int(m[m['corregible'].astype(str)=='True']['escalamiento'].sum())}")
print("  -> Estos SÍ deberian resolverse; si escalan, el fallo es del ciclo.")
