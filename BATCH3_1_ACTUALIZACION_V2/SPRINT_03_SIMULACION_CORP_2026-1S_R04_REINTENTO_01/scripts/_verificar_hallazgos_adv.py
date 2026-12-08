# -*- coding: utf-8 -*-
"""Verifica los 4 hallazgos críticos del auditor antes de corregir."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rutas_rt01 import D02, D06  # noqa: E402
from estadistica_rt01 import auc, pav_ajustar, pav_aplicar  # noqa: E402

df = pd.read_parquet(D06 / "probabilidades" / "PROBABILIDADES_RT01.parquet")
o = pd.read_parquet(D02 / "Y_ORACULO_SINTETICO_R04.parquet")
m = df.merge(o[["expediente_id", "novedad_residual", "corregible", "escenario"]],
             on="expediente_id")

print("=" * 76)
print("ADV-RT01-01: ¿sensibilidad_por_dimension es código muerto?")
print("=" * 76)
import re
src = (Path(__file__).resolve().parent / "actores_rt01.py").read_text(encoding="utf-8")
usos = re.findall(r"sensibilidad_por_dimension", src)
fuera_rubrica = [u for u in re.finditer(r"sensibilidad_por_dimension", src)]
# ¿Se usa en evaluar_A / evaluar_B?
bloque_a = src.split("def evaluar_A")[1].split("def evaluar_B")[0]
bloque_b = src.split("def evaluar_B")[1].split("def main")[0]
print(f"  ocurrencias de 'sensibilidad_por_dimension' en actores_rt01.py: {len(usos)}")
print(f"  ¿aparece en evaluar_A? {'sensibilidad_por_dimension' in bloque_a}")
print(f"  ¿aparece en evaluar_B? {'sensibilidad_por_dimension' in bloque_b}")
print("  -> Si sólo aparece en las definiciones de rúbrica, es código muerto.")

print()
print("=" * 76)
print("ADV-RT01-02: ¿el ECE calibrado del Evento 2 es peor que una constante?")
print("=" * 76)
m_te = (m["particion"] == "TEST").values
y2 = m.loc[m_te, "y_lista"].astype(int).values
p2 = m.loc[m_te, "p_dev_FLUJO"].values


def ece_s(y, p, nb=10):
    y, p = np.asarray(y, int), np.asarray(p, float)
    b = np.linspace(0, 1, nb + 1)
    tot, e = len(y), 0.0
    for i in range(nb):
        mm = (p >= b[i]) & (p < b[i + 1] if i < nb - 1 else p <= b[i + 1])
        if mm.sum() == 0:
            continue
        e += mm.sum() / tot * abs(y[mm].mean() - p[mm].mean())
    return float(e)


m_tr = (m["particion"] == "TRAIN").values
bl2 = pav_ajustar(m.loc[m_tr, "p_dev_FLUJO"].values, m.loc[m_tr, "y_lista"].astype(int).values)
p2c = pav_aplicar(p2, bl2)
print(f"  bloques PAV para Evento 2: {len(bl2)}")
for b in bl2:
    print(f"    n={b['n_obs']:5d} eventos={b['n_eventos']:.0f} p_bloque={b['p_bloque']:.4f}")
print(f"  ECE con calibracion PAV : {ece_s(y2, p2c):.6f}")
print(f"  ECE con CONSTANTE (media): {ece_s(y2, np.full_like(p2, y2.mean())):.6f}")
print(f"  AUC con PAV            : {auc(y2, p2c):.6f}")
print(f"  AUC SIN calibrar       : {auc(y2, p2):.6f}")
print("  -> Si la constante da ECE menor, el PAV EMPEORA la calibracion.")

print()
print("=" * 76)
print("ADV-RT01-03: ¿el AUC 0.5 del Evento 2 es artefacto del PAV?")
print("=" * 76)
print(f"  valores distintos de p2c: {len(set(p2c.round(6)))} -> {sorted(set(p2c.round(6)))[:5]}")
print(f"  AUC crudo (sin PAV) = {auc(y2, p2):.6f}")
print(f"  AUC con PAV         = {auc(y2, p2c):.6f}")
print("  -> Si el AUC crudo != 0.5, el 0.5 es artefacto del colapso del PAV.")

print()
print("=" * 76)
print("ADV-RT01-04: ¿el oráculo se contradice en E12?")
print("=" * 76)
e12 = m[m["escenario"] == "E12_CASO_LIMITROFE"]
print(f"  expedientes E12: {len(e12)}")
print(f"  'corregible' en E12: {e12['corregible'].unique()}")
print(f"  novedad_residual en E12: {e12['novedad_residual'].sum()} de {len(e12)}")
print(f"  y_lista en E12: {e12['y_lista'].sum()} de {len(e12)}")
print()
reglas = json.loads((D02 / "REGLAS_GENERACION_ESCENARIOS.json").read_text(encoding="utf-8"))
print(f"  E12 corregible declarado: {reglas['escenarios']['E12_CASO_LIMITROFE']['corregible']}")
print("  Regla del oraculo: novedad_residual = True si corregible in (False,'parcial','reincide',None)")
print("  -> None serializado como 'SIN_DATO' NO esta en la tupla => residual=False")
print("  -> 125 falsos positivos sistematicos en el Evento 2")
