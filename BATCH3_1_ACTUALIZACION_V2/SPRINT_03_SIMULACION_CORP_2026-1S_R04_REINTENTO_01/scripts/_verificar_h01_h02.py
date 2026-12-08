# -*- coding: utf-8 -*-
"""Verifica H-01 y H-02 de la reauditoría antes de corregir."""
import json
import sys
from pathlib import Path

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
RT = Path(__file__).resolve().parent.parent
rf = pd.read_json(RT / "05_EJECUCIONES/RESULTADOS_FINALES.jsonl", lines=True)
u = pd.read_parquet(RT / "01_FUENTE_SEUDONIMIZADA/UNIDADES_2026_1S.parquet")
o = pd.read_parquet(RT / "02_ESCENARIOS_SINTETICOS/Y_ORACULO_SINTETICO_R04.parquet")

m = rf.merge(u[["UNIDAD_TOKEN", "n_docentes"]], left_on="unidad_id",
             right_on="UNIDAD_TOKEN", how="left")
m = m.merge(o[["expediente_id", "corregible", "novedad_residual"]], on="expediente_id")
esc = m["escalamiento"].astype(bool)

print("=" * 76)
print("H-01: ¿el escalamiento se explica SOLO por la ausencia de docente?")
print("=" * 76)
sin_doc = m["n_docentes"].fillna(0) == 0
print(f"  escalamientos totales            : {int(esc.sum())}")
print(f"  escalan SIN docente              : {int((esc & sin_doc).sum())}")
print(f"  escalan CON docente              : {int((esc & ~sin_doc).sum())} "
      f"({100*(esc & ~sin_doc).sum()/esc.sum():.2f} % del total)")

# Forzados por diseño: escenarios con corregible NO exitoso
corr = m["corregible"].astype(str)
forzados = corr.isin(["parcial", "reincide", "SIN_DATO"])
e05 = m["escenario"] == "E05_INFORMACION_INCOMPLETA"
e12 = m["escenario"] == "E12_CASO_LIMITROFE"
print()
print(f"  escalan por 'parcial'/'reincide' : {int((esc & corr.isin(['parcial','reincide'])).sum())}")
print(f"  escalan en E05_INFORMACION_INCOMPLETA: {int((esc & e05).sum())}")
print(f"  escalan en E12_CASO_LIMITROFE    : {int((esc & e12).sum())}")
design = (esc & (corr.isin(["parcial", "reincide"]) | e05 | e12))
print(f"  TOTAL forzados por diseño        : {int(design.sum())} "
      f"({100*design.sum()/esc.sum():.2f} % del escalamiento)")

print()
print("  E05 detalle:")
e05m = m[e05]
print(f"    n={len(e05m)} escalan={int(e05m['escalamiento'].sum())} "
      f"corregible={e05m['corregible'].unique()}")

print()
print("=" * 76)
print("H-02: ¿el bucle de corrección resuelve algo en E05?")
print("=" * 76)
aj = pd.read_json(RT / "05_EJECUCIONES/AJUSTES_COORDINADOR.jsonl", lines=True)
aj_m = aj.merge(m[["expediente_id", "escenario"]], on="expediente_id")
e05_aj = aj_m[aj_m["escenario"] == "E05_INFORMACION_INCOMPLETA"]
print(f"  ajustes en E05: {len(e05_aj)}")
efectivos = 0
for _, r in e05_aj.iterrows():
    for c in r["cambios"]:
        if c.get("valor_nuevo") != c.get("valor_anterior"):
            efectivos += 1
            break
print(f"  ajustes con algún cambio EFECTIVO: {efectivos}")
print("  -> Si es 0, el coordinador nunca corrige: los ciclos son copias.")
