"""Verificación del benchmark R07. Script temporal."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engines.r07.benchmark import (
    NIVELES_RUIDO,
    especificacion,
    evaluar_benchmark_completo,
    generar_benchmark,
    permutar_etiquetas,
)

print("=== GENERACION POR NIVEL DE RUIDO ===")
for ruido in NIVELES_RUIDO:
    ds = generar_benchmark(n_muestras=600, ruido=ruido)
    print(
        f"  ruido={ruido:.2f}  n={ds.X.shape[0]}  prev={ds.y.mean():.4f}  "
        f"pos={int((ds.y == 1).sum())} neg={int((ds.y == 0).sum())}  "
        f"hash={ds.hash_dataset[:12]}..."
    )

print()
print("=== VARIACION REAL DE CARACTERISTICAS (ruido=0.05) ===")
ds = generar_benchmark(n_muestras=600, ruido=0.05)
for i, nombre in enumerate(ds.nombres_caracteristicas):
    col = ds.X[:, i]
    print(f"  {nombre}: min={col.min():.3f} max={col.max():.3f} desv={col.std():.3f} distintos={len(set(col.round(6)))}")

print()
print("=== PRUEBA DE PERMUTACION (no fuga) ===")
perm = permutar_etiquetas(ds, n_permutaciones=100)
print(f"  n_permutaciones={perm['n_permutaciones']}")
print(f"  auc_medio={perm['auc_medio']}  desv={perm['auc_desviacion']}")
print(f"  desviacion_de_azar={perm['desviacion_de_azar']}  tolerancia={perm['tolerancia']}")
print(f"  veredicto={perm['veredicto']}")

print()
print("=== NIVEL DE RUIDO NO DECLARADO (debe fallar) ===")
try:
    especificacion(ruido=0.10)
    print("  PROBLEMA: acepto un nivel no declarado")
except ValueError as exc:
    print(f"  OK, ValueError: {str(exc)[:90]}...")

print()
print("=== BENCHMARK COMPLETO ===")
res = evaluar_benchmark_completo(n_muestras=600, n_permutaciones=100)
for k, v in res["resultados_por_ruido"].items():
    print(f"  {k}: auc={v['auc_validacion_cruzada']} prev={v['prevalencia']} objetivo090={v['alcanza_objetivo_090']}")
print(f"  prueba_permutacion={res['prueba_permutacion']['veredicto']}")
print(f"  objetivo_auc_090_ruido_bajo={res['objetivo_auc_090_ruido_bajo']}")
print(f"  veredicto={res['veredicto']}")
