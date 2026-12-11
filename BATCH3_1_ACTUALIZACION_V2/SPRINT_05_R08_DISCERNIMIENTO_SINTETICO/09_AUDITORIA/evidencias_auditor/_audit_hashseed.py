"""Auditoria R08: origen de la NO reproducibilidad entre corridas y con el JSON publicado."""
from __future__ import annotations

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))

from engines.r08.jueces import DEFINICIONES_JUECES_R08, JuezR08  # noqa: E402
from engines.r08.oraculo import construir_referencia_r08  # noqa: E402

print("=== HIPOTESIS: PYTHONHASHSEED afecta la semilla derivada de los jueces ===")
print("jueces.py usa: self._semilla_base = semilla + (abs(hash(definicion.judge_id)) % 100000)")
print("'hash()' de str en Python 3 esta ALEATORIZADO por proceso (PYTHONHASHSEED).")
print()
print("hash() de cada juez EN ESTE PROCESO:")
for dd in DEFINICIONES_JUECES_R08:
    print("  %-40s hash()=%-22d semilla_base=%d" % (
        dd.judge_id, hash(dd.judge_id), 20261208 + (abs(hash(dd.judge_id)) % 100000)))

print()
print("=== La firma del oraculo NO lo protege: el oraculo no usa hash() ===")
print("El hash_referencia se mantiene identico entre procesos: la etiqueta si es reproducible.")
print()
print("=== PRUEBA: ejecutar dos procesos con PYTHONHASHSEED distinto ===")
print("(ver comando siguiente en el informe)")
