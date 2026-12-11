"""Verificacion de que el guard temporal detecta realmente el defecto A-01."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engines.r07 import oraculo
from engines.r07.contratos import EvidenciaR07
from engines.r07.rubrica import DimensionRubrica


def ev(n, v, t="PREVIA", e="POSITIVA", c="C1"):
    return EvidenciaR07(
        evidencia_id="a." + n, nombre=n, valor=v, tipo=t, estado=e,
        procedencia="AUD", constructo=c,
    )


base = [
    ev("creditos", 3), ev("docentes", 2), ev("capacidad", 30),
    ev("sobrecupo", 0, c="C2"), ev("horario", 1, c="C2"), ev("aula", 0, c="C2"),
    ev("inscritos", 25, "POSTERIOR", "POSTERIOR", "C3"),
]

print("=== 1. Rubrica actual (corregida) ===")
r = oraculo.verificar_independencia_temporal_rubrica(base)
print(f"  veredicto={r['veredicto']}")
print(f"  requeridas={r['evidencias_requeridas_por_rubrica']}")
print(f"  posteriores={r['evidencias_posteriores_presentes']}")
print(f"  interseccion={r['interseccion_prohibida']}")

print()
print("=== 2. Rubrica DEFECTUOSA (reintroduce 'inscritos' como requerida) ===")
# Se parchea el objeto que oraculo realmente consulta. La dimension simulada
# reutiliza el evaluador de una dimension existente para aislar el efecto
# temporal: lo unico que cambia es que ahora REQUIERE 'inscritos'.
de = oraculo.DIMENSIONES
oraculo.DIMENSIONES = de + (
    DimensionRubrica(
        clave="completitud_efectiva",  # reutiliza un evaluador real
        nombre="Dimension con fuga simulada",
        constructo="C2",
        peso=1.0,
        evidencias_requeridas=("creditos", "docentes", "capacidad", "inscritos"),
        regla_id="RUB-FUGA-001",
        descripcion="Simula el defecto A-01 para verificar que el guard lo detecta.",
    ),
)
r2 = oraculo.verificar_independencia_temporal_rubrica(base)
print(f"  veredicto={r2['veredicto']}")
print(f"  requeridas={r2['evidencias_requeridas_por_rubrica']}")
print(f"  interseccion={r2['interseccion_prohibida']}")
print(f"  posteriores que afectan={r2['evidencias_posteriores_que_afectan']}")

oraculo.DIMENSIONES = de

print()
print("=== 3. Tambien valida la perturbacion por evidencia ===")
r3 = oraculo.verificar_independencia_temporal_rubrica(base)
print(f"  n_perturbaciones={len(r3['perturbaciones_por_evidencia'])}")
for p in r3["perturbaciones_por_evidencia"]:
    print(f"    {p['evidencia']:12s} tipo={p['tipo']:10s} afecta={p['afecta_la_referencia']}")

print()
print("=== 4. El guard con rubrica correcta: veredicto final ===")
print(f"  {r['veredicto']}")
print(f"  {r['explicacion'][:100]}...")
